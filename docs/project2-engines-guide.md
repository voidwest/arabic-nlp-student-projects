# Project 2 Engine Guide: Ember vs. Modified `llama.cpp` vs. PyTorch

Project 2 asks a scientific question about **quantized weights vs. full-precision weights**, *not* about any single inference engine. You are **not** required to use Ember. This guide explains the three ways to run activation patching across a quantization ladder, what each path tests scientifically, and exact setup instructions for getting started with **`llama.cpp`** as an alternative to Ember.

---

## Quick Comparison

| Engine | Best for | Setup effort | Direct GGUF baseline replication? | Extra scientific value |
|---|---|---|---|---|
| **Ember** (default) | Fastest exact baseline match & Arabic multi-token patching | Low (1 Cargo command, no C++ or hook plumbing) | **Yes** (reproduces the exact 48-run `comparison.csv` & `summary.json`) | Cryptographic bundle verification (`ember experiment verify`) |
| **Modified `llama.cpp`** (`cb_eval` C++ hook) | Systems / C++ students who want mainstream inference tooling | High (C++, CMake, `ggml` graph callbacks) | **Yes** (reads the exact same GGUF files with `llama.cpp`'s own quantized kernels: `q8_0`, `q6_k`, `q4_k_m`; compare rankings & recovered fractions, not bit-exact floats) | **Cross-engine validation** (proves findings are not Ember-specific) |
| **PyTorch** (`transformers` + `register_forward_hook`) | Python-only students who want standard interp tooling | Medium (~40 lines of Python on Colab T4 GPU) | **Partial / Extension** (`bitsandbytes` is a *different* quantizer; HF `gguf_file=` dequantizes to FP16/FP32 on load) | **Cross-quantizer generalization** (`LLM.int8()`, 4-bit NF4) & weight-rounding vs. kernel ablation |

> **Important scientific distinction:**
> - **Ember** and **modified `llama.cpp`** read the **same GGUF files** using their own native quantized matrix-multiplication kernels, so you can cross-check the 48-run baseline by comparing site rankings and recovered fractions across engines (expect small float differences rather than bit-exact equality).
> - **PyTorch + `bitsandbytes`** uses a different quantization format (8-bit `LLM.int8()` / 4-bit `NF4`), so its numbers are a **scientific extension**, not a direct replication of GGUF numbers.
> - **PyTorch + `AutoModelForCausalLM.from_pretrained(..., gguf_file=...)`** loads the exact `llama.cpp` quantized weights, but dequantizes them to FP16/FP32 at load time, cleanly isolating **weight-rounding error** from quantized matmul kernels.

---

## Option A: Ember (Default Baseline Runner)

Use Ember if you want to skip engine plumbing and go straight to reproducing the 48-run baseline or testing the 9 equal-length Arabic country pairs.

```bash
git clone https://github.com/voidwest/ember && cd ember
# CRITICAL: --no-default-features skips desktop GPUI dependencies (works cleanly on Linux/Colab/macOS)
cargo build --release --no-default-features
```

Then follow [Notebook 02 (`02_project2_quantization_patching.ipynb`)](../notebooks/02_project2_quantization_patching.ipynb) Parts 1–3 to:
1. Download the pinned F16 GGUFs in `models/v03-sources/sources.json` and check SHA-256.
2. Quantize `q8_0`, `q6_k`, `q4_k_m` with pinned `llama.cpp` commit `47c786924ad1ab7e91da2cdc72fcdb563780c2bd` (`models/v03-ladder-reproduced/ladder-manifest.json`).
3. Run `python3 research/quant-attribution/run_study.py run --ember target/release/ember --out runs/quant-attribution`.

---

## Option B: Getting Started with Modified `llama.cpp` (`cb_eval`)

If you want to work directly in **`llama.cpp`** (C++) instead of Ember, you do **not** need to fork the model math. `llama.cpp` already provides an official graph evaluation hook: **`llama_context_params.cb_eval`** (`ggml_backend_sched_eval_callback`), which fires before/after every tensor in the computation graph.

### Step 1: Clone and build `llama.cpp` at the exact pinned commit
Using the same commit (`47c786924ad1ab7e91da2cdc72fcdb563780c2bd`) guarantees identical quantization files and deterministic CPU execution:

```bash
git clone https://github.com/ggml-org/llama.cpp.git
cd llama.cpp
git checkout 47c786924ad1ab7e91da2cdc72fcdb563780c2bd

cmake -B build -DGGML_NATIVE=OFF
cmake --build build --target llama-quantize llama-cli -j
```

*(You will use `build/bin/llama-quantize` to build the exact `q8_0`, `q6_k`, `q4_k_m` rungs from the pinned F16 GGUF files in `ember/models/v03-sources/sources.json`.)*

### Step 2: Map Ember's 3 patching sites to `llama.cpp` graph tensor names
In `llama.cpp`'s Llama-3 and Qwen2 graph builders (`src/models/llama.cpp`, `src/models/qwen2.cpp`), intermediate activations are named per layer `L` (`0 .. n_layer - 1`):

| Study site (Ember) | `llama.cpp` tensor name | What it holds |
|---|---|---|
| `residual-pre-attention` (layer `0`) | `inp_embd` | Embedding output entering block 0 |
| `residual-pre-attention` (layer `L > 0`) | `l_out-{L-1}` | Residual stream leaving block `L-1` (entering block `L`) |
| `attention-output` (layer `L`) | `attn_out-{L}` | Attention projection output before residual add |
| `mlp-output` (layer `L`) | `ffn_out-{L}` | FFN / MLP output before residual add |

> **Tip:** Before writing any patching code, run a 10-line debug callback that prints `t->name`, `t->type`, `t->ne[0]`, `t->ne[1]` for one forward pass (`ask == true`) so you confirm the exact tensor names on your target model architecture!

### Step 3: Understand `ggml` tensor layout (don't get bitten by column-major order!)
- In `ggml`, activations are stored **column-major** with shape `[ne[0] = n_embd, ne[1] = n_tokens]` (so token position `pos` is a contiguous slice of `n_embd` `float`s starting at byte offset `pos * t->nb[1]`).
- Intermediate activations (`inp_embd`, `l_out-*`, `attn_out-*`, `ffn_out-*`) are `GGML_TYPE_F32` (`float`, 4 bytes per element), even when the weights are quantized (`Q8_0`, `Q6_K`, `Q4_K_M`).
- Always use `ggml_backend_tensor_get` / `ggml_backend_tensor_set` rather than raw pointer dereferencing so your hook works cleanly across CPU and Metal/CUDA backends.

### Step 4: Minimal `cb_eval` capture-and-patch harness (C++ sketch)
Create a small standalone tool (e.g., `examples/patch-eval/patch-eval.cpp`, linked against `llama` and `ggml` in `CMakeLists.txt`):

```cpp
#include "llama.h"
#include "ggml-backend.h"
#include <cstring>
#include <string>
#include <vector>

struct PatchState {
    std::string target_tensor; // e.g., "attn_out-10", "ffn_out-0", "l_out-9", "inp_embd"
    int         target_pos = -1;
    bool        recording  = false; // true on clean pass, false on patched corrupted pass
    std::vector<float> saved_vec;
};

static bool patch_cb(struct ggml_tensor * t, bool ask, void * user_data) {
    auto * st = static_cast<PatchState *>(user_data);

    // Phase 1 (ask == true): tell the scheduler which tensor we want to inspect/modify.
    if (ask) {
        return st->target_pos >= 0 && t->name && st->target_tensor == t->name;
    }

    // Phase 2 (ask == false): tensor `t` has just been evaluated.
    const int64_t n_embd   = t->ne[0];
    const int64_t n_tokens = t->ne[1];
    if (t->type != GGML_TYPE_F32 || st->target_pos < 0 || st->target_pos >= n_tokens) {
        return true;
    }

    const size_t row_bytes = static_cast<size_t>(n_embd) * sizeof(float);
    const size_t offset    = static_cast<size_t>(st->target_pos) * t->nb[1];

    if (st->recording) {
        st->saved_vec.resize(static_cast<size_t>(n_embd));
        ggml_backend_tensor_get(t, st->saved_vec.data(), offset, row_bytes);
    } else if (st->saved_vec.size() == static_cast<size_t>(n_embd)) {
        ggml_backend_tensor_set(t, st->saved_vec.data(), offset, row_bytes);
    }
    return true;
}
```

### Step 5: Wire it into 3 passes per `(site, layer, position)`
1. Set `cparams.cb_eval = patch_cb; cparams.cb_eval_user_data = &state; cparams.n_threads = 4;`.
2. **Clean pass** (`state.recording = true`): clear KV cache (`llama_memory_clear`), call `llama_decode` on `"The capital of France is the city of"`, read `m_clean = logit(" Paris") - logit(" Rome")` from `llama_get_logits_ith(ctx, -1)`.
3. **Corrupted baseline pass** (`state.target_pos = -1`, hook inactive): clear KV cache, decode `"The capital of Italy is the city of"`, read `m_corr = logit(" Paris") - logit(" Rome")`.
4. **Patched pass** (`state.recording = false`, `state.target_pos = pos`): clear KV cache, decode the corrupted prompt with the hook active, read `m_patched = logit(" Paris") - logit(" Rome")`.
5. Compute `recovered_fraction = (m_patched - m_corr) / (m_clean - m_corr)`.
6. **Sanity check:** Run `france-italy` on `Llama-3.2-1B-Instruct` F16 + Q4_K_M and verify your `clean_metric` (`~8.19`), `corrupted_metric` (`~-8.31`), handoff layer (`10`), and Spearman vs. F16 (`~0.806` all sites, `~0.987` ≥5% sites) match `ember/research/quant-attribution/results/comparison.csv`!

> **Subtle pitfall to check:** Make sure your `llama_batch` processes the **entire prompt in one `llama_decode` call** (prefill) with `logits[n_tokens - 1] = true`, and double-check whether `bos` token handling matches Ember (`add_special = true` for Llama-3.2, `false` for Qwen2.5; check `ember experiment tokenize` output for exact token IDs!).

---

## Option C: PyTorch (`transformers` + `register_forward_hook`)

If you prefer pure Python on Google Colab T4 GPU:
- See **Part 3D** of [`notebooks/02_project2_quantization_patching.ipynb`](../notebooks/02_project2_quantization_patching.ipynb) for a self-contained ~35-line `pytorch_patch_layer(...)` blueprint.
- To patch all 3 sites (matching Ember/`llama.cpp`), register hooks on:
  - `model.model.layers[L]` (pre-hook on input = `residual-pre-attention`)
  - `model.model.layers[L].self_attn` (forward hook on output = `attention-output`)
  - `model.model.layers[L].mlp` (forward hook on output = `mlp-output`)
- **Recommended PyTorch experiments:**
  1. **Cross-quantizer extension:** Compare `torch.bfloat16`/`float16` against `bitsandbytes` 8-bit (`load_in_8bit=True`) and 4-bit NF4 (`load_in_4bit=True, bnb_4bit_quant_type="nf4"`).
  2. **Weight-rounding ablation:** Load the exact `llama.cpp` GGUF files via `AutoModelForCausalLM.from_pretrained(repo_id, gguf_file=...)` and compare against native `llama.cpp`/Ember to separate weight-rounding error from quantized matmul kernels.

# Paper 2 Sketch: When Does Activation Patching Survive Quantization?

> **Status:** Student research paper blueprint (supervised by **Prof. Mourad Mars**, led by **Mohammed Al-Thobaiti**).
> **Completed pilot baseline:** 48 deterministic Ember runs (`2` small models × `4` English capital prompts × `6` GGUF rungs `F16 -> Q4_K_M`, pinned `llama.cpp` commit `47c78692`).
> **Target venues:** BlackboxNLP, ArabicNLP, or EMNLP / ACL Findings (~8 pages main text + appendix), with first deliverables targeted for **mid-January 2027**.

---

## 1. Working Title Options

1. **General Mechanistic Interpretability (BlackboxNLP / EMNLP Findings):**
   *Does Activation Patching Survive Quantization? Faithfulness Boundaries, Cross-Engine Validation, and Architectural Drift*
2. **Arabic & Multilingual Framing (ArabicNLP / ACL Findings):**
   *Do Circuits Survive Compression? Activation Patching Under Quantization Across English and Arabic Language Models*
3. **Practical / Guideline Framing:**
   *Quantized Mechanistic Interpretability: When 4-Bit Weights Preserve Causal Circuits and When They Silently Break*

---

## 2. Core Thesis (Abstract Blueprint)

1. **The Problem:** Mechanistic interpretability increasingly relies on activation patching to localize causal circuits, and practitioners routinely run these studies on 4-bit or 8-bit quantized checkpoints to fit consumer GPUs. That workflow implicitly assumes quantized circuits mirror full-precision (`F16` / `BF16`) computation.
2. **The Pilot Finding:** In our deterministic 48-run GGUF ladder (`F16` to `Q4_K_M`), strict site-by-site replication **fails even at 8-bit (`Q8_0`)** because near-zero sites shuffle randomly and near-tied top-1 components flip. Yet **active-site (`>= 5%` recovery) rankings remain strongly correlated down to `Q4_K_M` (`0.87` to `1.00`)**. Crucially, **architectures diverge**: `Qwen2.5-1.5B` drifts substantially more than `Llama-3.2-1B` at every bit width.
3. **The Paper 2 Contribution:** Students and mentors expand this pilot into a full empirical and mechanistic study answering **when** quantized patching is trustworthy, **where** it breaks (lower bit widths, multi-token Arabic, non-GGUF quantizers), and **why** architectures diverge, ending with a concrete **safe-bit-width protocol** for quantized interpretability.

---

## 3. Formal Research Questions

| RQ | Question | Primary Evidence |
|---|---|---|
| **RQ1 (Task & Arabic Breadth)** | Do quantization faithfulness bounds hold across non-capital tasks (currencies, IOI, syntactic agreement) and **Arabic** (single-token vs. multi-token targets)? | Multi-task English + Arabic patching sweeps, gated on clean logit-diff > 0 |
| **RQ2 (Scale & Breaking Point)** | How does circuit faithfulness scale from 1B to 8B models, and at what bit width (`Q4_K_M`, `Q3_K_M`, `Q2_K`) do even active-site circuits collapse? | Full 8-rung GGUF ladder across 4 to 6 models |
| **RQ3 (Engine & Quantizer Validity)** | Are our findings invariant to the inference engine (**Ember vs. modified `llama.cpp` `cb_eval`**) and quantization family (**GGUF K-quants vs. PyTorch `bitsandbytes` NF4/INT8**)? | Exact GGUF parity audit + PyTorch NF4/INT8 extension |
| **RQ4 (Mechanism of Drift)** | Why does Qwen drift more than Llama at identical bit widths (weight-quantization error, activation outliers, attention-vs-MLP concentration, or near-tie density)? | Layer-wise weight error, outlier kurtosis, component decomposition |

---

## 4. Experimental Matrix (Pilot vs. Full Paper)

| Axis | Completed Pilot (48 runs) | Paper 2 MVP (Mid-Jan 2027) | Paper 2 Stretch (Full Conference) |
|---|---|---|---|
| **Models** | `Llama-3.2-1B`, `Qwen2.5-1.5B` | + `Llama-3.2-3B`, `Qwen2.5-3B` (4 models) | + `Llama-3.1-8B`, `Qwen2.5-7B`, `ALLaM-7B` (6 to 7 models) |
| **Quantization Ladder (GGUF)** | `F16`, `Q8_0`, `Q6_K`, `Q5_K_M`, `Q4_K_M` (+ `Q4_0`) | + **`Q3_K_M`**, **`Q2_K`** (maps the actual failure cliff) | Same + `IQ4_XS` importance-matrix quant |
| **Second Quantizer** | None | **PyTorch `bitsandbytes`** (`BF16` vs. `INT8`, `NF4`) | + AWQ or GPTQ |
| **Cross-Engine Parity** | Ember only | **Modified `llama.cpp` (`cb_eval`)** on 2 to 4 pairs (`F16`, `Q4_K_M`) | Full 6-rung parity check on 2 families |
| **English Prompts** | 4 country-capital pairs | **20 to 30 pairs** across 3 tasks: Capitals (8), Currencies (6), IOI / Agreement (8+) | 40+ pairs across 4 tasks |
| **Arabic Prompts** | 0 (9 pairs tokenized only) | **12 to 16 Arabic pairs**: Capitals (equal-len 1-token + multi-token) + **Arabic gender/number agreement** (clean-accuracy gated) | + Arabic morphology/root contrasts (connects to Paper 1) |
| **Patch Sites** | `resid_pre`, `attn_out`, `ffn_out` | Same 3 sites across all layers × token positions | + Head-level patching on top divergent Qwen/Llama layers |

> **Arabic Clean-Accuracy Gate:** Never patch a prompt where `clean_logit_diff <= 0` in `F16`. Every Arabic prompt must pass a pre-registered clean-accuracy check first (`clean_logit_diff >= 1.0` and top-1 token matches target). If 1B to 1.5B models fail Arabic country-capital recall, report that failure explicitly and either scale to 3B/7B/`ALLaM-7B` or center **Arabic morphosyntactic agreement** where small models maintain strong clean logit margins.

---

## 5. Evaluation Metrics (Upgrading the Pilot's Brittle Rule)

In the pilot, the strict 3-part rule failed at every rung (even `Q8_0`) because near-zero sites dominate all-site Spearman and near-tied top-1 sites flip easily. Paper 2 separates **four complementary faithfulness levels**:

1. **Coarse Circuit Preservation:** Active-site Spearman across thresholds `2%`, `5%`, `10%`, and `20%` (proves results are not cherry-picked to `5%`).
2. **Localization Set Overlap:** **Top-k Jaccard similarity** (`k = 3, 5, 10`) and **Layer-Handoff Agreement** (does the dominant information-transfer layer stay within `+-1` layer?).
3. **Effect Magnitude & Sign Fidelity:** Normalized RMSE of `recovered_fraction` on active sites plus **Sign-Flip Rate** (fraction of active sites switching between helpful and inhibitory under quantization).
4. **Top-1 Fragility Diagnostics:** Margin between rank-1 and rank-2 site in `F16` (`top1_margin`) correlated with whether top-1 flips under quantization (distinguishes harmless near-ties from genuine circuit rewiring).

---

## 6. Mechanistic Hypotheses: Why Does Qwen Drift More Than Llama?

Paper 2 tests four measurable hypotheses per layer `L` using saved weights and forward-pass activations (no new training needed):

- **H1 (Relative Weight Quantization Error):** Compute relative Frobenius rounding error between `F16` and dequantized `W_Q` for attention (`q/k/v/o_proj`) and MLP (`gate/up/down_proj`) projections. Check whether Qwen suffers higher relative error in the exact layers where patching drifts.
- **H2 (Activation Outliers):** Measure layer-wise activation kurtosis and `max(|h|) / median(|h|)`. Check whether sharp outlier channels in Qwen2.5 drive quantization drift.
- **H3 (Component Concentration):** Compare drift separately on `attn_out`, `ffn_out`, and `resid_pre` to isolate whether Qwen's extra drift lives in MLP blocks or attention routing.
- **H4 (Near-Tie Density):** Test whether Qwen distributes causal credit more evenly across adjacent layers/sites than Llama (smaller `F16` rank-1 minus rank-2 gap), making rank order inherently more sensitive to small rounding perturbations.

---

## 7. Section-by-Section 8-Page Paper Outline (ACL / EMNLP Format)

| Section | Budget | Contents | Planned Figures & Tables |
|---|---|---|---|
| **1. Introduction** | 1.0 p | Motivation (quantized mech-interp is widespread yet rarely validated); headline finding (coarse circuits survive `Q4`, fine rankings and Qwen drift, breaking point at `Q3/Q2`, Arabic multi-token traps); 4 contributions. | **Fig. 1 (Hero):** Faithfulness curve (`F16 -> Q2_K`) comparing Llama vs. Qwen on English vs. Arabic (active-site Spearman, Top-5 Jaccard, failure cliff). |
| **2. Related Work** | 0.75 p | Activation patching and causal mediation (Vig et al., Meng et al., Wang et al., Heimersheim & Nanda); LLM quantization and outlier dynamics (Dettmers `LLM.int8()`, `QLoRA`, Lin `AWQ`, Frantar `GPTQ`); multilingual and Arabic interpretability. | None |
| **3. Methodology & Cross-Engine Validation** | 1.25 p | Deterministic 3-pass patching protocol; site definitions (`resid_pre`, `attn_out`, `ffn_out`); multi-token alignment and clean-accuracy gate for Arabic; **Ember vs. modified `llama.cpp` (`cb_eval`) parity verification**; PyTorch `bitsandbytes` setup. | **Table 1:** Experimental matrix (models, tasks, languages, quantizers). **Table 2:** Ember vs. `llama.cpp` `cb_eval` parity audit. |
| **4. Main Results: Task, Scale, and Arabic Faithfulness** | 1.75 p | RQ1 (English multi-task + Arabic single/multi-token), RQ2 (1B to 8B scaling and `Q3_K_M`/`Q2_K` collapse), RQ3 (GGUF vs. `bitsandbytes` NF4/INT8). | **Fig. 2:** Heatmap grid of active-site Spearman and Top-5 Jaccard across models × bit widths. **Table 3:** GGUF vs. `bitsandbytes` comparison. **Fig. 3:** English vs. Arabic (1-token vs. multi-token) stability. |
| **5. Why Does Qwen Drift More Than Llama?** | 1.25 p | Quantitative test of H1 through H4 (layer-wise weight rounding error, outlier ratio, `attn_out` vs. `ffn_out` drift, `top1_margin` vs. flip rate). | **Fig. 4:** Layer-aligned dual plot of quantization error / outlier ratio vs. patching rank drift (Llama vs. Qwen). **Table 4:** Predictor correlations with per-layer drift. |
| **6. Practitioner Guidelines & Safe-Bit-Width Protocol** | 0.5 p | Concrete decision table: when `Q8_0` / `Q6_K` / `Q4_K_M` is safe (coarse layer localization) vs. unsafe (fine top-1 component claims, outlier-heavy models, low-margin multi-token Arabic); recommended metrics (`5%` threshold + Top-k Jaccard). | **Table 5:** Actionable Quantized Mech-Interp Checklist. |
| **7. Limitations & Ethics** | 0.5 p | Single-site vs. path patching and circuit composition; GGUF/NF4 vs. FP8/MXFP4; clean-accuracy ceiling of small models in Arabic. | None |
| **Appendix** | Unlim. | Full prompt list (English + Arabic + token counts), SHA-256 manifests, threshold sweep (`2%, 5%, 10%, 20%`), per-prompt heatmaps, `cb_eval` C++ snippet. | Full per-run tables & reproducibility bundle. |

---

## 8. Student Tracks & Ownership Map (Mid-January 2027)

Every student (or pair) completes **Week 1** (`Notebook 02` Parts 1 and 2 + building Ember or setting up PyTorch/`llama.cpp`), then owns **one clear track** that maps directly to a section and figure of Paper 2:

| Student Track | Best Fit | Compute Needed | Paper Ownership & Mid-Jan Deliverable |
|---|---|---|---|
| **Track A: Arabic & Multi-Task Suite** | Arabic speaker, Python + Ember CLI | Laptop / Colab + ~15 to 25 GB disk | Clean-gated English (20+ pairs) and Arabic (12+ pairs) sweeps, multi-token patching design, **Section 4 + Fig. 3** |
| **Track B: Scale & Failure Cliff** | Python + Ember CLI (GPU access if confirmed) | Colab / cloud GPU for 3B to 8B | 3B to 8B Llama/Qwen/`ALLaM-7B` runs + `Q3_K_M`/`Q2_K` cliff, **Section 4 + Fig. 1 & Fig. 2** |
| **Track C: Cross-Engine (`llama.cpp`) & `bitsandbytes`** | Systems/C++ or PyTorch student | Free Colab T4 GPU (PyTorch) / Laptop CPU (`llama.cpp`) | Ember vs. `llama.cpp` `cb_eval` parity audit (**Table 2**) + PyTorch `BF16` vs. `INT8`/`NF4` (**Table 3**), **Section 3 & 4** |
| **Track D: Why Qwen Drifts & Metrics** | Data analysis / ML math student | Existing CSVs + saved F16/GGUF tensors (CPU) | Threshold sweep (`2%` to `20%`), Top-k Jaccard, H1 to H4 diagnostic plots, **Section 5 & 6 + Fig. 4 & Table 4** |

> **Getting started with the engines:** See [`docs/project2-engines-guide.md`](project2-engines-guide.md) for step-by-step instructions on Ember, modified `llama.cpp` (`cb_eval`), and PyTorch (`register_forward_hook` + `bitsandbytes`).

---

## 9. Anticipated Reviewer Objections (Neutralized Upfront)

1. **"Only 4 capital prompts is too narrow."** Neutralized by expanding to 3 to 4 tasks (20 to 30 English + 12 to 16 Arabic pairs) including IOI and Arabic morphosyntactic agreement.
2. **"Maybe this is just a bug in your custom Rust tool (Ember)."** Neutralized by the **modified `llama.cpp` `cb_eval` parity audit** (Table 2) showing matching activations and recovery scores on identical GGUF files.
3. **"Maybe it is a quirk of GGUF K-quants, not quantization in general."** Neutralized by the **PyTorch `bitsandbytes` (`INT8` / `NF4`)** extension (Table 3).
4. **"You only tested tiny 1B models, and nothing actually broke."** Neutralized by adding **3B to 8B models** and extending the ladder down to **`Q3_K_M` / `Q2_K`** so the paper maps the actual failure cliff.
5. **"Why does Arabic matter beyond translating capitals?"** Neutralized by showing **subword fragmentation** (multi-token Arabic targets) plus **Arabic agreement** expose quantization sensitivity that 1-token English benchmarks miss.

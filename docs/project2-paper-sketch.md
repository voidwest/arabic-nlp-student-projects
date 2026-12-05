# Paper 2 Sketch: Do Arabic Circuits Survive Quantization?

> **Status:** Student research paper blueprint (supervised by **Prof. Mourad Mars**, led by **Mohammed Al-Thobaiti**).
> **Two-paper bridge:** Paper 1 probes Arabic morphology **correlationally** (linear recoverability & lexical leakage). Paper 2 tests Arabic grammar and factual recall **causally** (activation patching) under weight quantization.
> **Completed pilot baseline:** 48 deterministic Ember runs (`2` small models × `6` English capital prompt pairs × `4` GGUF rungs: `F16`, `Q8_0`, `Q6_K`, `Q4_K_M`; pinned `llama.cpp` commit `47c78692`).
> **Target venues:** ArabicNLP, BlackboxNLP, or EMNLP / ACL Findings (~8 pages main text + appendix), with first deliverables targeted for **mid-January 2027**.

---

## 1. Working Title Options

1. **Arabic NLP Primary (ArabicNLP / ACL Findings):**
   *Do Arabic Circuits Survive Compression? Causal Activation Patching Under Quantization Across English and Arabic Language Models*
2. **Morphology & Tokenization Angle:**
   *Quantization, Subword Fragmentation, and Causal Arabic Grammar: When 4-Bit Weights Preserve Interpretability and When They Break*
3. **General Mechanistic Interpretability (BlackboxNLP / EMNLP Findings):**
   *Does Activation Patching Survive Quantization? Faithfulness Boundaries, Multi-Token Arabic Stress Tests, and Architectural Drift*

---

## 2. Core Thesis (Abstract Blueprint)

1. **The Problem:** Practitioners routinely run activation patching on 4-bit or 8-bit quantized models to fit consumer GPUs, assuming quantized circuits mirror full-precision (`F16` / `BF16`) computation. That assumption is almost never tested outside 1-token English prompts, even though **Arabic** introduces rich morphosyntactic agreement (gender, singular/dual/plural) and severe **subword fragmentation** (2 to 5 tokens per word in general LLMs).
2. **The English Pilot Finding:** In our deterministic 48-run GGUF ladder (`F16` to `Q4_K_M`), strict site-by-site replication **fails even at 8-bit (`Q8_0`)** because near-zero sites shuffle randomly and near-tied top-1 components flip. Yet **active-site (`>= 5%` recovery) rankings remain strongly correlated down to `Q4_K_M` (`0.87` to `1.00`)**, while **architectures diverge sharply**: `Qwen2.5-1.5B` drifts much more than `Llama-3.2-1B` at every bit width.
3. **The Paper 2 Contribution:** We turn this calibrated English pilot into a full **Arabic NLP + causal interpretability** study testing:
   - whether 4-bit/3-bit/2-bit quantization breaks **causal Arabic morphosyntactic agreement** (gender, number) and **multi-token Arabic factual recall** faster than 1-token English controls,
   - whether **Arabic-specialist tokenizers and models (`ALLaM-7B`)** protect causal circuits better than general LLMs (`Llama`, `Qwen`),
   - whether findings hold across inference engines (**Ember vs. modified `llama.cpp` `cb_eval`**) and quantization families (**GGUF vs. PyTorch `bitsandbytes` INT8/NF4**), and
   - **why** Qwen drifts more, culminating in a practical **safe-bit-width guide** for Arabic NLP interpretability.

---

## 3. Formal Research Questions

| RQ | Question | Primary Evidence |
|---|---|---|
| **RQ1 (Causal Arabic Grammar & Recall)** | Does quantization break **Arabic morphosyntactic agreement** (gender, singular/dual/plural) and **multi-token Arabic factual recall** faster than 1-token English controls? | Clean-accuracy-gated Arabic agreement + capital suites vs. English controls (capitals, currencies, IOI) |
| **RQ2 (Arabic Tokenizers, Scale & Failure Cliff)** | Do Arabic-specialist models (`ALLaM-7B`) and larger scales (3B to 8B) preserve quantized circuits better than 1B to 1.5B general LLMs, and where (`Q4_K_M`, `Q3_K_M`, `Q2_K`) do active circuits collapse? | 6-rung GGUF ladder across `Llama`, `Qwen`, and `ALLaM-7B` |
| **RQ3 (Engine & Quantizer Validity)** | Are our results invariant across inference engines (**Ember vs. modified `llama.cpp` `cb_eval`**) and quantization methods (**GGUF K-quants vs. PyTorch `bitsandbytes` INT8/NF4**)? | Exact GGUF parity audit + PyTorch NF4/INT8 comparison |
| **RQ4 (Mechanism of Drift)** | Why do Qwen and fragmented Arabic prompts drift more (subword token count, layer weight rounding error, activation outliers, attention vs. MLP concentration, or near-tie density)? | Layer-wise weight error, outlier ratios, fragmentation bins, and component breakdown |

---

## 4. Experimental Matrix (Pilot vs. Full Arabic NLP Paper)

| Axis | Completed Pilot (48 runs) | Paper 2 core study (first results mid-Jan 2027) | Paper 2 Stretch (Full Conference) |
|---|---|---|---|
| **Arabic Prompts** | 0 (9 pairs tokenized only) | **Arabic Gender/Number Agreement** (12 to 16 minimal pairs: e.g., `الطالب كتب / الطالبة كتبت`, sg/du/pl) + **Arabic Capitals** (equal-length 1-token controls `مصر`/`المغرب` + multi-token pairs, clean-accuracy gated) | + Diacritized vs. undiacritized MSA and Dialectal Arabic (Gulf / Egyptian / Levantine) |
| **English Controls** | 6 country-capital pairs | **20+ English pairs** across 3 tasks: Capitals (8), Currencies (6), IOI / Agreement (8) | 40+ pairs across 4 tasks |
| **Models** | `Llama-3.2-1B`, `Qwen2.5-1.5B` | + `Llama-3.2-3B`, `Qwen2.5-3B` (4 models) | + `ALLaM-7B` (Arabic specialist), `Llama-3.1-8B`, `Qwen2.5-7B` |
| **Quantization Ladder (GGUF)** | `F16`, `Q8_0`, `Q6_K`, `Q4_K_M` | + **`Q3_K_M`**, **`Q2_K`** (maps the actual failure cliff) | Same + `IQ4_XS` importance-matrix quant |
| **Second Quantizer** | None | **PyTorch `bitsandbytes`** (`BF16` vs. `INT8`, `NF4`) | + AWQ or GPTQ |
| **Cross-Engine Parity** | Ember only | **Modified `llama.cpp` (`cb_eval`)** on 2 to 4 pairs (`F16`, `Q4_K_M`) | Full 6-rung parity check on 2 families |
| **Patch Sites** | `resid_pre`, `attn_out`, `ffn_out` | Same 3 sites across all layers × token positions | + Head-level patching on top divergent layers |

> **Arabic Clean-Accuracy Gate:** Never patch a prompt where `clean_logit_diff <= 0` in `F16`. Every Arabic prompt must pass a pre-registered clean-accuracy check first (`clean_logit_diff >= 1.0` and top-1 token matches target). We expect Arabic gender and number agreement to pass this gate more often than factual recall in 1B to 3B models, but this is a hypothesis to test, not a known result. Factual recall may need 3B to 8B models or `ALLaM-7B`. Two tokenization checks come first: (1) clean and corrupted prompts must have the same token length in every tokenizer (in Qwen2.5, `الطالب` is 2 tokens and `الطالبة` is 3), and (2) targets that share a first subword need a full-word log-probability metric (in Llama-3.2, ` كتب` and ` كتبت` start with the same token).

---

## 5. Evaluation Metrics (Upgrading the Pilot's Brittle Rule)

In the pilot, the strict 3-part rule failed at every rung (even `Q8_0`) because near-zero sites dominate all-site Spearman and near-tied top-1 sites flip easily. Paper 2 reports **four complementary faithfulness levels**:

1. **Coarse Circuit Preservation:** Active-site Spearman across thresholds `2%`, `5%`, `10%`, and `20%` (proves findings are not cherry-picked to `5%`).
2. **Localization Set Overlap:** **Top-k Jaccard similarity** (`k = 3, 5, 10`) and **Layer-Handoff Agreement** (does the dominant transfer layer stay within `+-1` layer?).
3. **Effect Magnitude & Sign Fidelity:** Normalized RMSE of `recovered_fraction` on active sites plus **Sign-Flip Rate** (active sites switching between helpful and inhibitory under quantization).
4. **Multi-Token & Fragility Diagnostics:** Compare 1-token vs. 2+ subword Arabic targets (first-subword logit diff vs. full-word log-prob diff) and correlate `F16` `top1_margin` with top-1 flip rate.

---

## 6. Why Do Qwen and Multi-Token Arabic Prompts Drift More? (Testable Hypotheses)

Paper 2 tests five concrete hypotheses from saved weights and forward activations (no new training needed):

- **H1 (Subword Fragmentation):** Arabic words split into 3+ subwords spread causal information across multiple token positions, amplifying cumulative quantization noise compared to 1-token words (directly comparable between `ALLaM-7B` and `Llama`/`Qwen`).
- **H2 (Relative Weight Quantization Error):** Relative Frobenius rounding error between `F16` and dequantized `W_Q` per projection (`q/k/v/o_proj`, `gate/up/down_proj`) predicts which layers drift.
- **H3 (Activation Outliers):** Layer-wise activation kurtosis and `max(|h|) / median(|h|)` explain whether sharp outlier channels in Qwen2.5 drive its extra drift.
- **H4 (Attention vs. MLP Concentration):** Separating drift on `attn_out`, `ffn_out`, and `resid_pre` isolates whether Arabic grammar vs. factual recall breaks first in attention routing or MLP memory.
- **H5 (Near-Tie Density):** Smaller `F16` margins between rank-1 and rank-2 sites make top-1 rankings intrinsically more sensitive to small rounding noise.

---

## 7. Section-by-Section 8-Page Paper Outline (ACL / EMNLP / ArabicNLP Format)

| Section | Budget | Contents | Planned Figures & Tables |
|---|---|---|---|
| **1. Introduction** | 1.0 p | Motivation (quantized interpretability is common, rarely checked in Arabic); bridge to Paper 1 (correlational probing vs. causal patching); headline findings & 4 contributions. | **Fig. 1 (Hero):** Faithfulness curve (`F16 -> Q2_K`) comparing English 1-token vs. Arabic agreement & multi-token recall across Llama, Qwen, and ALLaM. |
| **2. Related Work** | 0.75 p | Activation patching & causal mediation (Vig et al., Meng et al., Wang et al., Heimersheim & Nanda); quantization & outliers (Dettmers `LLM.int8()`, `QLoRA`, Lin `AWQ`, Frantar `GPTQ`); Arabic morphology & multilingual interpretability. | None |
| **3. Methodology & Cross-Engine Validation** | 1.25 p | Deterministic 3-pass patching protocol; Arabic clean-accuracy gate & multi-token span alignment; **Ember vs. modified `llama.cpp` (`cb_eval`) parity check**; PyTorch `bitsandbytes` setup. | **Table 1:** Benchmark & model matrix. **Table 2:** Ember vs. `llama.cpp` `cb_eval` parity audit. |
| **4. Main Results: Arabic Grammar, Multi-Token Recall & Scale** | 1.75 p | RQ1 (Arabic agreement & capitals vs. English controls), RQ2 (`ALLaM-7B` & 3B to 8B scaling + `Q3_K_M`/`Q2_K` breaking cliff), RQ3 (GGUF vs. `bitsandbytes` INT8/NF4). | **Fig. 2:** Heatmap grid of active-site Spearman and Top-5 Jaccard across models × bit widths. **Fig. 3:** 1-token vs. multi-token Arabic & agreement vs. factual recall breakdown. **Table 3:** GGUF vs. `bitsandbytes`. |
| **5. Why Qwen & Fragmented Arabic Drift More** | 1.25 p | Quantitative test of H1 through H5 (subword fragmentation, layer weight error, outlier ratios, `attn_out` vs. `ffn_out` drift, `top1_margin`). | **Fig. 4:** Layer-aligned plot of quantization error / outliers vs. patching drift (Llama vs. Qwen vs. ALLaM). **Table 4:** Predictor correlations. |
| **6. Safe Bit-Width Guidelines for Arabic Interpretability** | 0.5 p | Decision table: when `Q8_0` / `Q6_K` / `Q4_K_M` is safe (coarse layer localization) vs. unsafe (fine top-1 claims, fragmented multi-token Arabic, outlier-heavy models); metric checklist (`5%` threshold + Top-k Jaccard). | **Table 5:** Practitioner Checklist. |
| **7. Limitations & Ethics** | 0.5 p | Single-site vs. path patching; GGUF/NF4 vs. FP8; clean-accuracy limits of small models in Arabic. | None |
| **Appendix** | Unlim. | Full Arabic & English prompt lists (with token splits), SHA-256 manifests, threshold sweep (`2%, 5%, 10%, 20%`), per-prompt heatmaps, `cb_eval` C++ snippet. | Full reproducibility bundle. |

---

## 8. Student Tracks & Ownership Map (Mid-January 2027)

Every student (or pair) finishes **Week 1** (`Notebook 02` Parts 1 and 2 + building Ember or setting up PyTorch/`llama.cpp`), then owns **one track** that maps directly to a section and figure of Paper 2:

| Student Track | Best Fit | Compute Needed | Paper Ownership & Mid-Jan Deliverable |
|---|---|---|---|
| **Track A: Causal Arabic Grammar & Multi-Token Recall** | Arabic speaker, NLP/Python + Ember CLI | Laptop / Colab + ~15 to 25 GB disk | Clean-gated Arabic agreement (12 to 16 pairs) + Arabic capitals + 20+ English controls, **Section 4 + Fig. 3** |
| **Track B: Arabic LLMs (`ALLaM-7B`), Scale & Failure Cliff** | Python + Ember CLI (GPU if confirmed) | Colab / cloud GPU for 3B to 8B | `ALLaM-7B` + 3B to 8B Llama/Qwen runs & `Q3_K_M`/`Q2_K` cliff, **Section 4 + Fig. 1 & Fig. 2** |
| **Track C: Cross-Engine (`llama.cpp`) & PyTorch NF4** | Systems/C++ or PyTorch student | Free Colab T4 GPU (PyTorch) / Laptop CPU (`llama.cpp`) | Ember vs. `llama.cpp` `cb_eval` parity audit (**Table 2**) + PyTorch `BF16` vs. `INT8`/`NF4` (**Table 3**), **Section 3 & 4** |
| **Track D: Drift Diagnosis & Safe Arabic Rule** | Data analysis / ML math student | Existing CSVs + saved F16/GGUF tensors (CPU) | Fragmentation + H1 to H5 diagnosis, threshold sweep (`2%` to `20%`), Top-k Jaccard, **Section 5 & 6 + Fig. 4 & Table 4** |

> **Getting started with the engines:** See [`docs/project2-engines-guide.md`](project2-engines-guide.md) for step-by-step setup of Ember, modified `llama.cpp` (`cb_eval`), and PyTorch (`register_forward_hook` + `bitsandbytes`).

---

## 9. Anticipated Reviewer Objections (Neutralized Upfront)

1. **"Only 6 English capital prompt pairs is too narrow."** Neutralized by centering **Arabic morphosyntactic agreement** + **multi-token Arabic capitals** alongside 20+ English controls across 3 tasks.
2. **"Why does Arabic matter here beyond translating English prompts?"** Neutralized by testing two genuinely Arabic phenomena: **morphosyntactic agreement** (gender, singular/dual/plural) and **subword fragmentation** (comparing `ALLaM-7B` against general tokenizers).
3. **"Maybe this is a quirk of Ember or GGUF only."** Neutralized by the **modified `llama.cpp` `cb_eval` parity check** (Table 2) and **PyTorch `bitsandbytes` INT8/NF4** extension (Table 3).
4. **"You only tested tiny 1B models, and nothing broke."** Neutralized by adding **3B to 8B models** (`ALLaM-7B`, `Llama`, `Qwen`) and extending the ladder down to **`Q3_K_M` / `Q2_K`** to map the actual failure cliff.
5. **"Small models do not know Arabic facts."** Neutralized by the pre-registered **clean-accuracy gate** (`clean_logit_diff >= 1.0` in `F16`) and pairing factual recall with Arabic agreement pairs, which we expect small models to pass more often (to be tested).

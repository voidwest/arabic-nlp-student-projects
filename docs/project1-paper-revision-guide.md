# Project 1 Detailed Revision Guide: Turning Draft 1 into a Resubmission

> **Baseline repository:** https://github.com/voidwest/arabic-morphology-probing-lre
> **Upstream dataset & analyzer:** UD Arabic-PADT (https://github.com/UniversalDependencies/UD_Arabic-PADT) · CAMeL Tools (https://github.com/CAMeL-Lab/camel_tools)
> **Draft manuscript:** Draft 1 PDF (24 pages, complete BF16 matrix across 11 decoder-only models). It is not in this public repo; Mohammed shares it directly.
> **Workbench notebook:** `notebooks/03_project1_week2_4_workbench.ipynb` · **Reference & citations:** `docs/arabic-nlp-reference.md`

---

## 1. Where Paper 1 Stands Today (Exact Facts)

Paper 1 (*Lexical Split Design and Representation-Interface Validity in Decoder-Only Morphology Probing: An Arabic Evaluation Study*) already has a complete, audited experimental backbone:

- **Dataset:** `4,701` normalized rows from UD Arabic-PADT (`330` sentences, `11,437` source tokens, disambiguated with CAMeL Tools 1.6.0 `calima-msa-r13` MLE model). Contains `1,519` unique lemmas, `707` unique roots, `2,331` unique surface forms.
  - **POS:** `2,957` NOUN, `910` ADJ, `834` VERB (`4,701` rows).
  - **Gender:** `2,942` masc, `1,757` fem (`4,699` rows, 2 missing).
  - **Number:** `3,954` sg, `700` pl, `45` dual (`du`, stored historically as `def` in the frozen JSONL and canonicalized at task load; `4,699` rows, 2 missing).
- **Models:** `11` pinned **decoder-only** LLMs in BF16 (`Qwen3-0.6B`, `Qwen2.5-1.5B-Instruct`, `Qwen3-8B`, `Llama-3.2-1B-Instruct`, `Llama-3.2-3B-Instruct`, `Llama-3.1-8B-Instruct`, `Gemma-4-E2B-it`, `Phi-3-mini-4k-instruct`, `Mistral-7B-Instruct-v0.3`, `Jais-13B`, `ALLaM-7B-Instruct-preview`).
- **Probe & Splits:** `StandardScaler` + `RidgeClassifier(alpha=1.0)`, nested 5-fold outer CV with dev-only layer selection; `3` splits (`random`, `lemma-heldout`, `root-heldout`) × `4` interfaces (`full_prompt_final`, `metadata_free_prompt_final`, `target_final_subtoken`, `target_mean_span`) × `3` tasks (`pos`, `gender`, `number`) = `396` summary rows / `132` split-delta comparisons.
- **Headline Result:** `132/132` positive random-minus-grouped macro-F1 gaps (mean `+0.1059` lemma, `+0.1179` root; range `+0.0127` to `+0.2863`); `360/360` shuffled-label controls stay at or below the train-only majority baseline.
- **Submission status:** Desk-rejected at *Language Resources and Evaluation* (LRE) with no reviewer comments. Our goal is to strengthen the manuscript's weak spots below for resubmission (e.g., ArabicNLP, LREC-COLING, or EMNLP/ACL Findings).

---

## 2. Exact Map of Archived Artifacts in the Repo

All CSVs below live under `evidence/bf16-analysis-20260826-v2/snapshot/analysis/results/` (free to download and analyze on Colab CPU, no GPU required):

| File | Key Columns | What You Can Build From It |
|---|---|---|
| `summary.csv` (396 rows) | `model_id`, `feature_set`, `task`, `split`, `accuracy_mean`, `macro_f1_mean`, `macro_f1_std`, `majority_accuracy_mean`, `above_majority_mean`, `selected_layer_mean` | **Absolute Random / Lemma / Root F1 table** next to Table 2 gaps; metadata-reversal audit (`meta_free > full_prompt_final`); selected-layer depth comparison. |
| `macro_f1_split_deltas.csv` (132 rows) | `model_id`, `task`, `feature_set`, `random_minus_lemma_macro_f1`, `random_minus_root_macro_f1` | Reproduces Table 2, Table 3, Fig. 1, and Fig. 2. |
| `layer_curves.csv` | `model_id`, `feature_set`, `task`, `split`, `fold`, `label_mode`, `layer`, `dev_accuracy`, `dev_macro_f1` | **Missing paper figure:** Layer-by-layer emergence of lexical leakage across normalized model depth (`0%` to `100%`). |
| `class_pos_error_analysis.csv` | `model_id`, `feature_set`, `task`, `split`, `fold`, `pos_stratum`, `label`, `precision`, `recall`, `f1`, `support`, `confusion_matrix` | **Missing paper table/figure:** Per-class breakdown showing why `ADJ`, `fem`, and `du` leak most (note: filter `pos_stratum == "all"` for overall per-class F1, or by `"NOUN"`/`"ADJ"`/`"VERB"` for POS-stratified errors). |
| `fragmentation.csv` | `model_id`, `feature_set`, `task`, `split`, `fragmentation_bin`, `n`, `accuracy`, `macro_f1` | **Missing paper figure:** Comparing 1-token vs. 2-token vs. 3+-token target words (currently covers `llama-3.2-1b` and `qwen3-0.6b`). |
| `shuffled_controls.csv` (360 rows) | `model_id`, `feature_set`, `task`, `split`, `fold`, `real_accuracy`, `shuffled_accuracy`, `shuffled_majority_accuracy` | Confirms 0/360 shuffled controls exceed train-only majority baseline. |
| `bf16_q8_comparison.csv` | `model_id`, `location`, `task`, `split`, `bf16_macro_f1`, `q8_macro_f1`, `above_majority_sign_agrees` | Bonus bridge to Project 2: compares BF16 vs. 8-bit probing stability. |
| `../dataset/paper1_normalized.jsonl` (4,701 rows) | `id`, `surface`, `surface_dediac`, `lemma`, `root`, `abstract_pattern`, `concrete_pattern`, `pos`, `gender`, `number` | Arabic word examples, dual/rare-cell inspection, and constructing new `abstract_pattern` / `surface_dediac` GroupKFold splits. |

---

## 3. Detailed Breakdown of Student Tracks (A through D)

### Track A: Missing Figures, Absolute Scores & Metadata-Reversal Audit (Free Colab CPU)
**Why this matters for resubmission:** Draft 1 archives `layer_curves.csv`, `class_pos_error_analysis.csv`, and `fragmentation.csv`, mentions them in 2 sentences in Section 7.6, and does not plot or tabulate any values from them yet. Also, Table 2 shows only the *gaps* (`Random - Lemma`), never the *absolute* F1 scores, so reviewers immediately ask whether `ALLaM-7B`'s small gap (`+0.0637`) comes from better heldout generalization or a lower random score.

**Concrete deliverables (all started in `notebooks/03_project1_week2_4_workbench.ipynb`):**
1. **Table 2b (Absolute F1 + Gap Summary):** One clean table per model showing `Random F1`, `Lemma F1`, `Root F1`, `Delta_lemma`, and `Delta_root` (averaged over tasks/interfaces, plus split by interface in Appendix).
2. **New Fig. 3 (Layer-Depth Leakage Curves):** Plot normalized depth (`layer / max_layer`) on the x-axis and `dev_macro_f1` on the y-axis for `random` vs. `lemma-heldout` vs. `root-heldout` across representative models (`Llama-3.2-1B`, `Llama-3.1-8B`, `Qwen3-8B`, `ALLaM-7B`, `Jais-13B`). Quantify **where** the gap opens (early embedding vs. mid layers vs. late layers).
3. **New Fig. 4 / Table (Per-Class & Fragmentation Breakdown):** Side-by-side plot of per-class random-minus-root F1 drop (`NOUN`/`ADJ`/`VERB`, `masc`/`fem`, `sg`/`pl`/`du`) and 1 vs. 2 vs. 3+ subword fragmentation bins.
4. **Metadata-Reversal Audit Table:** List every `(model, task, split)` where `metadata_free_prompt_final` beats `full_prompt_final` (expanding the 1-example note on `Jais-13B` in Section 7.4 into a full pattern analysis).

---

### Track B: Related Work Expansion & Arabic Linguistic Error Analysis (Literature + Free Colab CPU)
**Why this matters for resubmission:** Draft 1 cites only **12 papers** across 24 pages and does not even cite the model papers for the 11 LLMs it evaluates (`Llama`, `Qwen`, `Gemma`, `Phi`, `Mistral`, `Jais`, `ALLaM`) or classic Arabic probing studies. Expanding Related Work to ~30 solid citations and grounding Section 7 in concrete Arabic word examples immediately elevates the paper from an internal audit to a genuine Arabic NLP publication.

**Concrete deliverables:**
1. **Expanded Section 2 (~25 to 35 citations in BibTeX):** Group new citations cleanly into:
   - *Probing theory & alternatives:* Belinkov (2022), Belinkov et al. (2017), Pimentel et al. (2020), Voita & Titov (2020), Elazar et al. (2021) amnesic probing.
   - *Arabic morphology & Arabic LLM probing:* Habash (2010), Antoun et al. (2020, AraBERT), Inoue et al. (2021, CAMeLBERT), Abdul-Mageed et al. (2021, MARBERT), plus recent Arabic morphology probing studies.
   - *Evaluated model papers:* Qwen2.5 / Qwen3, Llama 3, Gemma, Phi-3, Mistral 7B, Jais (Sengupta et al. 2023), ALLaM (Bari et al. 2024).
2. **Arabic Linguistic Case Studies (using `notebooks/03` + `paper1_normalized.jsonl`):** Pull 6 to 10 concrete Arabic examples illustrating:
   - Repeated root/lemma families that leak across random folds (e.g., high-frequency roots in PADT newswire),
   - Why `ADJ` and `fem` show larger drops (e.g., feminine agreement suffixes vs. lexicalized broken plurals),
   - The `45` dual items (what words they are, why `ADJ + Masc + du` has `n=1`, and how that destabilizes macro-F1).

---

### Track C: Reviewer-Proof Controls on Saved BF16 Bundles (CPU Only, `weights_required=false`)
**Why this matters for resubmission:** Directly closes **Limitations #3, #5, and #6** in Section 9 without touching a GPU. Note on bundle access: raw BF16 `.safetensors` hidden-state bundles are external artifacts and are not stored inside the public GitHub clone (see `EXTERNAL_ARTIFACTS.md`). Start by running the verified templates in `notebooks/03` on the local demo, then email Mohammed to request a bundle for your target model(s) (for Llama, Jais, and ALLaM, accept each model's license on Hugging Face first). Once loaded, every control below runs on CPU in minutes.

**Concrete deliverables (drop-in functions already implemented in `notebooks/03`):**
1. **True Hewitt & Liang (2019) Type-Level Control Tasks:** Unlike shuffled labels (which randomize every *token occurrence*), assign each unique `lemma` (or `surface_dediac`) one consistent random label across all its occurrences, fit the exact same `StandardScaler + RidgeClassifier(alpha=1.0)` pipeline, and report **selectivity = real macro-F1 minus control macro-F1** across random vs. lemma-heldout vs. root-heldout splits.
2. **Nonlinear & Alternative Probe Comparison (Limitation #3):** Compare fixed `RidgeClassifier(alpha=1.0)` against (a) `RidgeClassifier` with dev-tuned `alpha` (`0.01, 0.1, 1, 10, 100`), (b) `LogisticRegression(max_iter=1000)`, and (c) a 1-hidden-layer `MLPClassifier(hidden_layer_sizes=(128,))` to prove the split gap is not a Ridge artifact.
3. **Pattern-Heldout & Surface-Heldout Splits (Limitation #5):** Run nested 5-fold `GroupKFold` grouped by `abstract_pattern` (*wazn*) and by `surface_dediac` to disentangle exact surface memorization from Arabic template generalization.
4. **Grouped Bootstrap 95% CIs (Limitation #6):** Resample lemma/root clusters (1,000+ replicates) over outer test predictions to attach proper 95% confidence intervals to the model-level deltas in Table 2.
5. **Alternative Target-Span Pooling (Section 5.3):** Compare `first_subtoken` and `max_span` against `target_final_subtoken` and `target_mean_span` from the already-saved `[sum T_i, H]` target-span tensors.
6. **`NTWS` Rootless-Group Ablation:** In Draft 1, `254` rows (`5.4%`) have CAMeL's `NTWS` placeholder (words with no Arabic root, such as foreign names), and `GroupKFold(groups=root)` places all `254` rows into one shared group. Re-run `root-heldout` either excluding `NTWS` or assigning each `NTWS` lemma its own group to confirm the root gap holds cleanly, and note this in Section 9 (Limitations).

---

### Track D: Conclusion Rewrite & Level 3 GPU Scaling (Framing + Optional GPU)
**Why this matters for resubmission:** Right now Section 11 (Conclusion) is 2 short paragraphs of caveats, and the #1 experimental critique any ACL/ArabicNLP reviewer will raise is that Draft 1 probes **isolated word cards** (`330` PADT sentences, only `45` duals) rather than words inside real Arabic sentences.

**Concrete deliverables:**
1. **Upgraded Section 11 (No GPU needed, Week 2 to 3):**
   - Crisp recap of headline numbers (`132/132` positive gaps, `+0.1059`/`+0.1179` means, `ALLaM-7B`/`Jais-13B` lowest lemma gaps, POS > Number > Gender).
   - A concrete **4-Point Practitioner Checklist** for decoder-only morphology probing papers.
   - Tightened Section 10 / Data Availability (trimming repeated `weights_required=false` / manifest boilerplate).
   - Clear Future Work paragraph bridging correlational probing (Paper 1) to causal activation patching (Paper 2).
2. **Level 3 GPU Pilot (Only after GPU funding/access is confirmed):**
   - **In-context full PADT sentences:** Extract target-span hidden states when each word appears inside its original PADT sentence (start with 2 fast models like `Qwen3-0.6B` and `Llama-3.2-1B` on Colab T4, then scale up). Compare random/lemma/root gaps in-context vs. isolated word.
   - **Scale past 330 sentences:** Run the PADT extraction pipeline over the full UD Arabic-PADT corpus so `dual` grows from `45` items to hundreds of examples.
   - **Bonus (if time allows):** Matched base vs. instruct pair (e.g., `Llama-3.2-1B` base vs. `Llama-3.2-1B-Instruct`) or an Arabic encoder baseline (`CAMeLBERT-MSA`).

# Weeks 2 to 4 Playbook: From Onboarding to First Results

> **Lead:** Mohammed Al-Thobaiti (`mthobaiti@outlook.com`) | **Supervisor:** Prof. Mourad Mars
> **Target pace:** 6 to 8 hours/week alongside classes + 1 weekly sync (1 hour)
> **Milestone target:** Verified first results, figures, and reproducible code by **mid-January 2027**

This playbook covers everything that happens **after** you email your Week 1 Milestone Check. Read the weekly rhythm below, copy the 1-page preregistration template in Week 2, and keep a 5-line weekly log before every sync.

---

## 1. Week-by-Week Roadmap

| Week | Goal | Concrete Output |
|---|---|---|
| **Week 1 (Done)** | Reproduce one baseline number on free Colab CPU and pick a track. | Milestone Check email (`+0.1059`/`+0.1179` for P1; verified `summary.json` for P2) + top 1 to 2 track preferences. |
| **Week 2 (Plan & Prototype)** | Lock your track with Mohammed, explore your track's Week 2 to 4 workbench notebook (`03` or `04`), and **freeze a 1-page preregistration plan** before running main experiments. | Approved 1-page plan (template below) + 1 small dry-run plot or table proving your pipeline works end-to-end. |
| **Week 3 (Main Runs & Controls)** | Execute your planned analyses, controls, or sweeps cleanly. Keep every raw CSV/JSON artifact saved with exact seeds and commands. | Complete raw output tables/CSVs + first draft of your main figure/table + control checks. |
| **Week 4 (Audit & Package)** | Run an **independent recomputation** of your headline numbers from saved files, add error analysis / Arabic examples, and polish your figures and write-up. | Verified numbers + clean figures + short write-up section ready for the Paper 1 revision or Paper 2 core study. |
| **Mid-January 2027** | Freeze first-results deliverable with Mohammed and Prof. Mourad Mars. | Self-contained folder (code/notebook, saved CSVs/JSONs, figures, and 1 to 2 page results summary). |

---

## 2. All 8 Student Tracks at a Glance

Each student (or pair) owns **one distinct track** so nobody duplicates work:

### Project 1: Arabic Morphology Probing (Paper 1 Resubmission)
*Workbench:* `notebooks/03_project1_week2_4_workbench.ipynb` · *Detailed guide:* `docs/project1-paper-revision-guide.md`

| Track | Focus | Compute | Primary Paper 1 Section |
|---|---|---|---|
| **P1 Track A** | Missing CSV figures (`layer_curves`, `class_pos_error_analysis`, `fragmentation`), absolute F1 table next to Table 2 gaps, metadata-reversal audit. | Free Colab CPU | Section 7 (Results) |
| **P1 Track B** | Expand Related Work from 12 to ~30 citations (probing methods, Arabic BERT probing, the 11 evaluated LLM papers) + Arabic word error case studies. | Free Colab CPU + Reading | Section 2 & Section 7.6 |
| **P1 Track C** | Reviewer-proof controls on saved BF16 bundles: Hewitt & Liang selectivity, MLP/Logistic probes, pattern- & surface-held-out splits, grouped bootstrap 95% CIs. | CPU + saved BF16 bundles (~6 GB/model) | Section 4 & Section 7.6 |
| **P1 Track D** | Rewrite Section 11 (Conclusion + 4-point practitioner checklist); if GPU time is confirmed, run full PADT sentences and scale past 45 dual items. | Writing + optional GPU | Section 11 & Level 3 extension |

### Project 2: Causal Arabic Patching & Quantization (Paper 2)
*Workbench:* `notebooks/04_project2_week2_4_workbench.ipynb` · *Paper sketch:* `docs/project2-paper-sketch.md` · *Engines:* `docs/project2-engines-guide.md`

| Track | Focus | Compute | Primary Paper 2 Section |
|---|---|---|---|
| **P2 Track A** | Clean-accuracy-gated Arabic patching suite (gender/number agreement + multi-token capitals, checking equal token length and full-word log-prob) + English controls. | Laptop / Colab + Ember CLI (~15 to 25 GB disk) | Section 4 & Fig. 3 |
| **P2 Track B** | Scale past 1B to 1.5B to 3B to 8B models (`Llama`, `Qwen`, `ALLaM-7B`) and extend GGUF down to `Q3_K_M` / `Q2_K` to map where circuits collapse. | Colab / cloud GPU (if confirmed) + Ember CLI | Section 4, Fig. 1 & Fig. 2 |
| **P2 Track C** | Cross-engine validation via modified `llama.cpp` (`cb_eval`) on identical GGUF files + PyTorch `bitsandbytes` (`INT8` / `NF4`) extension. | Free Colab T4 GPU (PyTorch) / Laptop CPU (`llama.cpp`) | Section 3 & Table 2 / Table 3 |
| **P2 Track D** | Why Qwen & fragmented Arabic drift more (subword count, weight error, outliers, attention vs. MLP, top-1 near-ties) + threshold sweep (`2%` to `20%`) + safe Arabic guide. | Free Colab CPU (pilot CSVs + saved weights) | Section 5 & Section 6 |

---

## 3. Copy-Paste Template: 1-Page Preregistration Plan (Due End of Week 2)

Email or share this filled out **before** running your Week 3 main sweep. Keeping it to one page forces clarity and prevents changing the test after seeing the numbers.

```markdown
# Preregistration Plan: [Project 1 or 2] - [Track Letter & Short Title]

- **Student(s):** [Your name(s)]
- **Date frozen:** [YYYY-MM-DD]
- **Baseline reproduced in Week 1:** [e.g., "+0.1059 lemma / +0.1179 root from summary.csv" or "48-run summary.json verified"]

## 1. Research Question
[One specific, testable question. Example P1: "Across all 11 models, at what normalized depth (0% to 100%) does the random-minus-root macro-F1 gap first exceed +0.05, and does it peak in middle or final layers?"]
[Example P2: "On clean-accuracy-gated Arabic gender agreement minimal pairs (equal token length, full-word log-prob scoring), does Q4_K_M preserve active-site Spearman >= 0.80 in Llama-3.2-1B and Qwen2.5-1.5B?"]

## 2. Data, Models, and Scope
- **Dataset / Prompts:** [Exact file or prompt count + filtering/gating rules]
- **Models:** [Exact model names + revisions / GGUF quantizations]
- **Tool / Engine:** [Colab CPU / Ember headless / PyTorch bitsandbytes / modified llama.cpp]

## 3. Primary Measure & Controls
- **Primary metric:** [e.g., 5-fold outer test macro-F1 delta; or active-site Spearman at >= 5% + Top-5 Jaccard]
- **Sanity / control checks:** [e.g., majority baseline, shuffled or Hewitt & Liang control task; or clean-accuracy gate >= 1.0, equal prompt token length, full-word scoring]

## 4. Decision Rule (Written Before Seeing Results)
- **Supported if:** [Concrete numeric threshold]
- **Not supported / null result if:** [Concrete condition; note that null results stay on the record.]

## 5. Planned Output Artifacts
- **Table(s):** [e.g., Table of absolute Random / Lemma / Root F1 for all 11 models]
- **Figure(s):** [e.g., Layer-depth leakage curve across 11 models]
- **Verification script:** [How a second script will recompute the headline numbers from saved CSV/JSON]
```

---

## 4. Copy-Paste Template: 5-Line Weekly Log (Send Before Every Weekly Sync)

Keep it short (under 5 minutes to write):

```text
Week [N] Log - [Your Name] - [Track]
1. Done this week: [e.g., Built layer_curves plot for all 11 models and checked metadata reversals]
2. Key number / finding: [e.g., Jais-13B reverses on lemma-heldout number: 0.8272 meta-free vs 0.7249 full]
3. Saved artifacts: [link to Colab notebook copy / CSV / figure]
4. Stuck on / questions: [e.g., Need HF access check for Llama-3.2-1B bundle, or "none"]
5. Plan for next week: [1 concrete deliverable]
```

---

## 5. Mid-January 2027 Deliverable Checklist

Before calling your track "done" in Week 4, verify every box below:

- [ ] **Reproducible notebook or script:** Runs cleanly top-to-bottom (`Runtime -> Restart session and run all`) with zero manual cell reordering.
- [ ] **Raw results saved:** Every number in your write-up comes from a saved `.csv` or `.json` file (never copied manually from print logs without a saved table).
- [ ] **Independent check:** A short audit cell recomputes your headline summary numbers directly from the saved CSV/JSON and asserts exact agreement.
- [ ] **Publication-ready figures:** Crisp axis labels, readable fonts (11pt+ when scaled to paper column width), colorblind-safe palette, saved at `300 DPI` PNG (or PDF/SVG).
- [ ] **Controls & failures included:** Null results, clean-accuracy failures, and edge cases (e.g., 45 dual items in P1, shared first subword in P2) are reported honestly.
- [ ] **Short results write-up (1 to 2 pages):** Question, exact setup, 1 to 2 tables/figures, key takeaways, and limitations ready to drop into Paper 1 or Paper 2.

---

## 6. Key References & Getting Unblocked Fast

- **Baseline repos:** Project 1 (https://github.com/voidwest/arabic-morphology-probing-lre) and Project 2 (https://github.com/voidwest/ember · write-up: https://voidwest.dev/research-notes/patching-survives-quantization.html).
- **Reference material:** See `Reference Material/arabic-nlp-reference.md` for plain-English definitions of Arabic morphology, probing, patching, quantization, and direct links to all 30+ papers, datasets, and Hugging Face model cards.
- **30-minute rule:** If you hit a setup bug, tokenizer mismatch, or confusing result and are stuck for 30 minutes, stop grinding and email `mthobaiti@outlook.com` with:
  1. What you tried (1 sentence),
  2. Screenshot or exact traceback, and
  3. Link to your Colab copy (set to viewer).
- **Compute check:** Never pay out of pocket for Colab Pro or cloud GPUs. Free Colab CPU handles all of P1 Tracks A/B and P2 Track D; free Colab T4 handles small PyTorch runs in P2 Track C. Any 7B to 13B GPU extraction runs only after compute is confirmed with Prof. Mourad Mars.

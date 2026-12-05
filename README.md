# Arabic NLP & Mechanistic Interpretability: Student Research Projects

Onboarding hub, Google Colab notebooks, student handouts, professor-facing abstracts, and kickoff meeting slides for student research projects with **Mohammed Al-Thobaiti** (`mthobaiti@outlook.com`) under thesis supervisor **Prof. Mourad Mars**.

> **New to research?** You do **not** need prior research experience or a GPU to start. Every project begins with a guided Google Colab notebook on the free CPU tier, a concrete headline number to reproduce, and clear starter questions you can run in Week 1.

---

## First-Time Visitor? Start in 3 Steps

1. **Pick a track** (read the [Student Handout PDF](Student-research-projects-NLP-Arabic.pdf) or preview the [kickoff slide deck](#3-documents--kickoff-slide-deck)):
   - **Project 1 (Best entry point · Arabic NLP):** *Lexical leakage in Arabic morphology probing*: join the live revision of an LRE submission (rejected on draft 1, actively strengthening for resubmission).
   - **Project 2 (Causal Arabic NLP & quantization):** *Do Arabic circuits survive quantization?* Extend a deterministic 48-run GGUF activation-patching pilot to causal Arabic agreement (gender/number), multi-token Arabic recall (`ALLaM-7B` vs. Llama/Qwen), or cross-engine validation (`llama.cpp` / PyTorch).
2. **Open the Colab notebook** in the table below and run it top-to-bottom (~15–20 minutes on free Colab CPU).
3. **Email the printed `Milestone Check` block** from the last cell to `mthobaiti@outlook.com` along with one starter question you want to explore.

*Expected pace:* **1-hour weekly sync** + **6–8 hours/week** alongside classes, targeting **mid-January 2027** deliverables.

---

## 1. Onboarding Notebooks (`notebooks/`)

Run these directly in Google Colab (free **CPU** runtime, no GPU or local installs needed for Week 1):

| Notebook | Open | Time | What you do |
|---|---|---|---|
| [`notebooks/00_welcome_and_concepts.ipynb`](notebooks/00_welcome_and_concepts.ipynb) | [Open in Colab](https://colab.research.google.com/github/voidwest/arabic-nlp-student-projects/blob/main/notebooks/00_welcome_and_concepts.ipynb) | ~15 min | **New to probes or patching? Start here:** hands-on intro to hidden states, linear probes, the random-split leakage trap, quantization rank noise, and the 1-page preregistration template. |
| [`notebooks/01_project1_arabic_morphology_probing.ipynb`](notebooks/01_project1_arabic_morphology_probing.ipynb) | [Open in Colab](https://colab.research.google.com/github/voidwest/arabic-nlp-student-projects/blob/main/notebooks/01_project1_arabic_morphology_probing.ipynb) | ~20 min | **Project 1 (`arabic-morphology-probing-lre`):** clone repo, verify the 4,701-row Arabic PADT dataset & freeze checksums, independently recompute **+0.1059** / **+0.1179** from `summary.csv`, and run starter analyses on layer curves, subword fragmentation, and per-class errors. |
| [`notebooks/02_project2_quantization_patching.ipynb`](notebooks/02_project2_quantization_patching.ipynb) | [Open in Colab](https://colab.research.google.com/github/voidwest/arabic-nlp-student-projects/blob/main/notebooks/02_project2_quantization_patching.ipynb) | 5 min (Parts 1–2) / ~15 min (Part 3) | **Project 2 (`ember` / `llama.cpp` / PyTorch):** independently audit the 48-run `quant-attribution` results (`summary.json`), test **Arabic multi-token tokenization** across Llama-3.2 & Qwen2.5 (zero downloads; 9 equal-length pairs), and run live patching via headless Ember or the PyTorch hook blueprint. |

---

## 2. Attached Research Repositories & Engine Choices

### Project 1: Lexical Leakage in Arabic Morphology Probing (Live LRE Revision)
- **Repository:** [`github.com/voidwest/arabic-morphology-probing-lre`](https://github.com/voidwest/arabic-morphology-probing-lre)
- **Status:** Draft 1 was submitted to *Language Resources and Evaluation* (LRE) and was **not accepted**. Students joining Project 1 collaborate directly on the strengthened revision for resubmission (as co-authors, with venue & author order confirmed with Prof. Mourad Mars) or spin off a standalone follow-up paper.
- **Open tracks:**
  - *Level 1 (public CSVs, free Colab):* layer-wise leakage emergence (`layer_curves.csv`), per-class drivers (`ADJ`, `dual`, `fem`), 1-token vs. 3+-token fragmentation, and Llama vs. Qwen2.5/Qwen3 scaling.
  - *Level 2 (saved BF16 hidden states, CPU only):* nonlinear MLP probes, true Hewitt & Liang (2019) selectivity control tasks, grouped (lemma/root) bootstrap 95% CIs, and pattern-held-out splits.
  - *Level 3 (new GPU runs):* full **in-context PADT sentences** (replacing isolated-word cards), scaling past 330 sentences / 45 dual items, and dialectal or Classical Arabic.
- **Setup note:** For local Level 1–2 analysis, install lightweight packages (`pip install pandas numpy matplotlib scikit-learn pytest`) rather than `requirements-bf16.lock.txt` (which pins CUDA 13 PyTorch for cloud BF16 extraction). `make data-verify` passes cleanly (`4,701` rows, `0` lemma/root overlaps); two omitted manuscript `.tex` files in `SHA256SUMS` are handled transparently by Notebook 01 while verifying 100% of committed CSV/JSON/code artifacts.

### Project 2: Quantization & Activation Patching (Ember, `llama.cpp`, or PyTorch)
- **Repository:** [`github.com/voidwest/ember`](https://github.com/voidwest/ember) · [Study write-up](https://voidwest.dev/research-notes/patching-survives-quantization.html)
- **Paper 2 roadmap & student tracks:** See [**`docs/project2-paper-sketch.md`**](docs/project2-paper-sketch.md) for the full Arabic NLP paper plan (causal Arabic gender/number agreement linking Paper 1, multi-token Arabic recall, `ALLaM-7B` vs. Llama/Qwen scaling & `Q3_K_M`/`Q2_K` cliff, cross-engine validation, and drift diagnosis).
- **Engine guide (Ember vs. modified `llama.cpp` vs. PyTorch):** See [**`docs/project2-engines-guide.md`**](docs/project2-engines-guide.md) for a full technical walkthrough, including how to hook `inp_embd` / `l_out-(L-1)`, `attn_out-L`, and `ffn_out-L` inside `llama.cpp` via `cb_eval` in C++, when to use Ember (`cargo build --release --no-default-features`) for exact GGUF baseline reproduction, and how PyTorch + `bitsandbytes` works as an extension beyond GGUF.
- **Models:** Both pinned F16 GGUF sources in `models/v03-sources/sources.json` (`second-state/Llama-3.2-1B-Instruct-GGUF` and `Qwen/Qwen2.5-1.5B-Instruct-GGUF`) are public GGUF repos and SHA-256 verified by Notebook 02.

---

## 3. Documents & Kickoff Slide Deck

| File | Audience | Source |
|---|---|---|
| [`Student-research-projects-NLP-Arabic.pdf`](Student-research-projects-NLP-Arabic.pdf) | **Students** (public 6-project handout, Arabic/NLP first) | [`build_handout.py`](build_handout.py) |
| [`Research-abstracts-NLP-Arabic.pdf`](Research-abstracts-NLP-Arabic.pdf) | **Professors / thesis supervisors** (LRE manuscript + 6 academic abstracts) | [`build_abstracts.py`](build_abstracts.py) |
| [`deck/index.html`](deck/index.html) | **Student kickoff meeting** ([live slides](https://voidwest.github.io/arabic-nlp-student-projects/deck/), 21 interactive HTML slides) | [`deck/project/slides/`](deck/project/slides/) |
| [`docs/project2-engines-guide.md`](docs/project2-engines-guide.md) | **Project 2 students** (Ember vs. modified `llama.cpp` vs. PyTorch guide) | Markdown |
| [`docs/project2-paper-sketch.md`](docs/project2-paper-sketch.md) | **Project 2 students** (Paper 2 blueprint & student work-packages) | Markdown |

### Previewing the kickoff slide deck locally
```bash
python3 -m http.server 8765 --directory deck
# then open http://localhost:8765/ (keys: ←/→ navigate, N notes, G grid, F fullscreen)
```

### Rebuilding the PDFs
```bash
pip install reportlab
python3 build_handout.py
python3 build_abstracts.py
```

---

## 4. Ground Rules for Every Project

1. **Reproduce first.** Match one published headline number before starting an extension.
2. **Preregister before running.** Write a 1-page plan (question, measure, decision rule, controls) and freeze it before your first extension run.
3. **Recompute independently.** A second script recomputes every headline number from saved files.
4. **Null results stay on the record.** `"No effect"` or a failed pre-registered rule is a publishable scientific finding when the method is solid.
5. **Ask early.** If you are stuck for 30 minutes, send a message to `mthobaiti@outlook.com`.

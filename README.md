# Arabic NLP & Mechanistic Interpretability — Student Research Projects

Onboarding materials, Google Colab notebooks, handouts, professor-facing abstracts, and kickoff meeting slides for student research projects supervised with **Mohammed Al-Thobaiti** (`mthobaiti@outlook.com`).

> **New to research?** You do not need prior research experience or a GPU to get started. Open the Colab notebooks below directly on a free Google Colab CPU runtime.

---

## 1. Quick Start — Onboarding Notebooks (`notebooks/`)

Run these in order (all designed for **free Google Colab CPU**):

| Notebook | Open | Time | What you do |
|---|---|---|---|
| [`notebooks/00_welcome_and_concepts.ipynb`](notebooks/00_welcome_and_concepts.ipynb) | [Open in Colab](https://colab.research.google.com/github/voidwest/arabic-nlp-student-projects/blob/main/notebooks/00_welcome_and_concepts.ipynb) | ~15 min | **Start here if you're new:** hands-on intro to hidden states, linear probes, the random-split leakage trap, quantization rank noise, and the Week 3 preregistration template. |
| [`notebooks/01_project1_arabic_morphology_probing.ipynb`](notebooks/01_project1_arabic_morphology_probing.ipynb) | [Open in Colab](https://colab.research.google.com/github/voidwest/arabic-nlp-student-projects/blob/main/notebooks/01_project1_arabic_morphology_probing.ipynb) | ~20 min | **Project 1 onboarding (`arabic-morphology-probing-lre`):** clone repo, verify the 4,701-row Arabic PADT dataset & freeze checksums, independently recompute **+0.1059** / **+0.1179** from `summary.csv`, and explore starter code for layer curves, subword fragmentation, and per-class errors. |
| [`notebooks/02_project2_quantization_patching.ipynb`](notebooks/02_project2_quantization_patching.ipynb) | [Open in Colab](https://colab.research.google.com/github/voidwest/arabic-nlp-student-projects/blob/main/notebooks/02_project2_quantization_patching.ipynb) | 5 min (Parts 1–2) / ~15 min (Part 3) | **Project 2 onboarding (`ember`):** independently audit the 48-run `quant-attribution` results (`summary.json`), test **Arabic multi-token prompt tokenization** in Llama-3.2 and Qwen2.5 (zero downloads), and optionally build headless Ember (`--no-default-features`) to reproduce `france-italy` (F16 vs. Q4_K_M) live. |

### How to open a notebook in Google Colab
1. Click **Open in Colab** in the table above. (Or upload the `.ipynb` file at [colab.research.google.com](https://colab.research.google.com/) with **File → Upload notebook**.)
2. Make sure the runtime is set to **CPU** (default — free tier is plenty!).
3. Run cells top-to-bottom and email the printed **Milestone Check** block from the last cell to `mthobaiti@outlook.com`.

---

## 2. Attached Research Repositories

- **Project 1 — Lexical leakage in Arabic morphology probing (live paper revision):** [`github.com/voidwest/arabic-morphology-probing-lre`](https://github.com/voidwest/arabic-morphology-probing-lre)
  - *Status:* The first draft was submitted to *Language Resources and Evaluation* (LRE) and was **not accepted** — students joining Project 1 collaborate directly on the strengthened revision for resubmission (as co-authors) or spin off a standalone follow-up paper.
  - *Setup tip:* For Weeks 1–2 local analysis, install lightweight packages (`pip install pandas numpy matplotlib scikit-learn pytest`) rather than `requirements-bf16.lock.txt` (which pins CUDA 13 PyTorch for cloud BF16 extraction).
  - *Checksum note:* `make data-verify` passes cleanly (4,701 rows, 0 lemma/root overlaps). Two manuscript `.tex` files listed in `evidence/bf16-analysis-20260826-v2/SHA256SUMS` were omitted from the public GitHub archive; the Colab notebook verifies 100% of all committed CSV/JSON/code artifacts directly.
- **Project 2 — Quantization & activation patching (tool-agnostic):** [`github.com/voidwest/ember`](https://github.com/voidwest/ember) · [Study write-up](https://voidwest.dev/research-notes/patching-survives-quantization.html)
  - *Tool choice:* Students are **not** locked into Ember. Ember is pre-wired for the 48-run GGUF baseline (build headless with `cargo build --release --no-default-features`), or you can use **PyTorch** (`transformers` + `register_forward_hook` / `bitsandbytes` — starter helper included in Notebook 02) or **modified `llama.cpp`** (`cb_eval` hooks for C++ cross-engine validation).
  - *Models:* The two pinned F16 GGUF sources in `models/v03-sources/sources.json` (`second-state/Llama-3.2-1B-Instruct-GGUF` and `Qwen/Qwen2.5-1.5B-Instruct-GGUF`) are public GGUF repos and SHA-256 verified by the onboarding notebook.

---

## 3. Documents & Meeting Deck

| File | Audience | Source script / folder |
|---|---|---|
| [`Student-research-projects-NLP-Arabic.pdf`](Student-research-projects-NLP-Arabic.pdf) | **Students** (public 6-project handout, Arabic/NLP first) | [`build_handout.py`](build_handout.py) |
| [`Research-abstracts-NLP-Arabic.pdf`](Research-abstracts-NLP-Arabic.pdf) | **Professors / thesis supervisors** (LRE manuscript + 6 academic abstracts) | [`build_abstracts.py`](build_abstracts.py) |
| [`deck/project/`](deck/project/deck.json) | **Student kickoff meeting** (19 HTML slides + speaker notes) | [`deck/project/slides/`](deck/project/slides/) |

### Rebuilding the PDFs
```bash
PYTHONPATH=.pdfvenv/lib/python3.14/site-packages python3.14 build_handout.py
PYTHONPATH=.pdfvenv/lib/python3.14/site-packages python3.14 build_abstracts.py
```

---

## 4. Ground Rules for Every Project

1. **Reproduce first.** Match one published headline number before starting an extension.
2. **Preregister before running.** Write a 1-page plan (question, measure, decision rule, controls) and freeze it before your first extension run.
3. **Recompute independently.** A second script recomputes every headline number from saved files.
4. **Null results stay on the record.** `"No effect"` or a failed rule is a publishable scientific finding when the method is solid.
5. **Ask early.** If you are stuck for 30 minutes, send a message to `mthobaiti@outlook.com`.

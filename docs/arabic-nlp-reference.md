# Reference Guide: Arabic Morphology, Probing, Patching & Quantization

A plain-English cheat sheet + annotated reading list for both projects. Bookmark this whenever a linguistic term, metric, or citation comes up during Weeks 2 to 4.

---

## 1. Arabic Morphology Basics (Project 1 & Arabic Project 2)

| Term | Plain-English Meaning | Arabic Example | Why It Matters in Our Research |
|---|---|---|---|
| **Consonant vs. Vowel** | Vowels are open sounds (`a, e, i, o, u`; in Arabic: short diacritics like *fatha/kasra/damma* + long `ا و ي`). Consonants are all other letters (`ك، ت، ب`). | `ك-ت-ب` (*k-t-b*) | Arabic word families are anchored by consonant skeletons, while vowels/diacritics are usually omitted in everyday Modern Standard Arabic (MSA). |
| **Root (`جذر`)** | Typically a 3-consonant core carrying broad semantic meaning across an entire derivational family. | `ك-ت-ب` (writing) -> `كَتَبَ` (wrote), `كِتَاب` (book), `مَكْتَبَة` (library), `كَاتِب` (writer) | In **root-heldout** splits, the entire family stays on one side of train/test, preventing a probe from cheating via derivational neighbors. |
| **Pattern / Template (`وزن`)** | The vowel and affix template that a root plugs into to create a word with a specific grammatical role. | `فَعَلَ` (*fa'ala*, past verb), `مَفْعَلَة` (*maf'ala*, place noun) | Stored in `paper1_normalized.jsonl` as `abstract_pattern` and `concrete_pattern`. Holding out patterns tests whether probes generalize beyond morphological templates. |
| **Lemma** | The base dictionary headword grouping all inflectional forms of one word. | Lemma `كِتَاب` covers `كِتَاب` (book), `كِتَابَان` (two books), `كُتُب` (books) | In **lemma-heldout** splits, no inflected form of a test word ever appears in training. |
| **Surface Form** | The exact word token as written in text (`surface` with diacritics, `surface_dediac` after removing diacritics/formatting marks). | `كتابان` vs. `كِتَابَان` | Most LLM text is undiacritized MSA (`surface_dediac`), increasing morphological ambiguity. |
| **POS (Part of Speech)** | Grammatical category. Paper 1 probes 3 classes: **NOUN**, **VERB**, **ADJ**. | `كِتَاب` (NOUN), `كَتَبَ` (VERB), `كَبِير` (ADJ) | Shows the largest average random-minus-grouped gap in Paper 1 (`+0.1339` lemma, `+0.1498` root). |
| **Gender** | Binary grammatical gender in Arabic: **masc** vs. **fem** (marked on nouns, adjectives, and verbs). | `طالب` (masc) vs. `طالبة` (fem); `كتب` vs. `كتبت` | Core target for both Paper 1 probing and Paper 2 causal agreement patching. |
| **Number & Dual (`مثنى`)** | Arabic has **three** grammatical numbers: **singular** (`sg`, 1), **dual** (`du`, exactly 2), and **plural** (`pl`, 3+). | `كتاب` (1), `كتابان` (2), `كتب` (3+) | In Paper 1's 4,701-row PADT slice, `du` has only **45 rows** (stored historically as `def` and canonicalized to `du` at load time), making `number` macro-F1 sensitive to minority-class errors while raw accuracy looks deceptively high (`84.15%` majority baseline). |
| **Subword Fragmentation** | BPE/SentencePiece tokenizers often split one Arabic word into 2 to 5 pieces whose boundaries do not match Arabic root/affix boundaries. | In Qwen2.5: `الطالب` = 2 tokens, `الطالبة` = 3 tokens | Drives target-span pooling choices in Paper 1 (`target_final_subtoken` vs. `target_mean_span`) and breaks naive 1-token patching in Paper 2. |

**Data & analyzer provenance (Project 1):**
- **UD Arabic-PADT:** Universal Dependencies Prague Arabic Dependency Treebank (MSA newswire). Paper 1 consumes the first 330 sentences / 11,437 source tokens, stops at 5,000 candidates, and filters strictly to 4,701 unambiguous `NOUN`/`VERB`/`ADJ` rows.
- **CAMeL Tools (`calima-msa-r13`):** Open-source Arabic morphological disambiguator used to assign lemma, root, pattern, POS, gender, and number.

---

## 2. Probing & Evaluation Validity Cheat Sheet (Project 1)

- **Hidden state (`[N, H]`):** At every transformer layer, each token is a vector of `H` numbers (e.g., `2048` in `Llama-3.2-1B`, `4096` in `ALLaM-7B`).
- **Fixed probe in Paper 1:** `StandardScaler` fit on train only + `RidgeClassifier(alpha=1.0)`. Development accuracy selects the layer (dev macro-F1 tie-breaker, then lowest layer); the chosen layer is refit on `train + dev` and evaluated **once** on the outer test fold. Test metrics never select layers or hyperparameters.
- **Why Macro-F1 matters alongside Accuracy:** Accuracy rewards always guessing the majority class (`84.15%` singular in `number`). Macro-F1 averages F1 equally across classes (`sg`, `pl`, `du`), immediately exposing minority-class collapse.
- **Four Representation Interfaces in Paper 1:**
  1. `full_prompt_final`: Last token of the full prompt (which *explicitly lists* lemma, root, and pattern after the target word).
  2. `metadata_free_prompt_final`: Last token of the prompt with lemma/root/pattern removed (isolates information availability).
  3. `target_final_subtoken`: Last subword overlapping the target word itself (causal prefix only, no later prompt text).
  4. `target_mean_span`: Mean over all subwords overlapping the target word (derived locally from the saved full target-span bundle).
- **Shuffled-Label Control vs. Hewitt & Liang (2019) Selectivity:**
  - *Shuffled-label control (already in Draft 1, 360/360 pass):* Randomly permutes labels across individual rows. Proves the evaluation pipeline has no bug or target leakage; scores stay at or below the majority baseline.
  - *Hewitt & Liang type-level control task (Track C upgrade):* Assigns every **unique word type** (e.g., every unique `lemma`) one consistent random label across all its occurrences. A probe that memorizes word identities can still score high on random splits, so **selectivity = real macro-F1 minus control macro-F1** directly measures linguistic structure over memorization.
- **Scope boundary (crucial for writing):** A successful linear probe proves **linear recoverability** under a named prompt, split, span, and estimator. It does **not** prove the model causally uses that feature during generation; testing causal use requires interventions like activation patching (Project 2).

---

## 3. Activation Patching & Quantization Cheat Sheet (Project 2)

- **3-Pass Activation Patching Protocol:**
  1. **Clean run:** Run the clean prompt (e.g., `"The capital of France is the city of"`) and record clean activations + clean metric $m_{\text{clean}}$.
  2. **Corrupted run:** Run the corrupted prompt (`"The capital of Italy is the city of"`) and record corrupted metric $m_{\text{corr}}$.
  3. **Patched run:** Re-run the corrupted prompt while overwriting **one site** `(layer, token_pos, site)` with the saved clean activation, giving $m_{\text{patched}}$.
  - **Recovered fraction:** $\text{recovered} = \frac{m_{\text{patched}} - m_{\text{corr}}}{m_{\text{clean}} - m_{\text{corr}}}$ (`0` = no recovery, `1` = full recovery).
- **The 3 Patch Sites (and exact `llama.cpp` tensor names):**
  - `resid_pre`: Residual stream entering layer `L` (`inp_embd` for `L = 0`, `l_out-(L-1)` for `L > 0` in `llama.cpp`; `layer.register_forward_pre_hook` in PyTorch).
  - `attn_out`: Self-attention block output before residual addition (`attn_out-L` in `llama.cpp`; `layer.self_attn.register_forward_hook` in PyTorch).
  - `ffn_out`: MLP/FFN block output before residual addition (`ffn_out-L` in `llama.cpp`; `layer.mlp.register_forward_hook` in PyTorch).
- **Two Mandatory Arabic Patching Checks:**
  1. **Equal prompt token length:** Clean and corrupted prompts must produce the exact same number of tokens in every tested tokenizer so positions align 1-to-1 (`الطالب` = 2 tokens vs. `الطالبة` = 3 tokens in Qwen2.5 fails unless rewritten or paired differently).
  2. **Full-word log-probability scoring:** If clean target and corrupted foil share their first subword (` كتب` and ` كتبت` in Llama-3.2), first-token logit difference is identically `0.0`. Score the full completion instead: $\sum_j \log P(t_j \mid \text{prompt}, t_{<j})$.
- **Clean-Accuracy Gate:** Never patch a prompt where `F16` fails to prefer the clean target (`clean_margin < 1.0` or top-1 mismatch). Patching a prompt the model does not know measures noise.
- **Quantization Families (Keep These Distinct):**
  - **GGUF K-quants (`llama.cpp` & Ember):** `F16` (16-bit reference), `Q8_0` (8-bit), `Q6_K` (~6-bit), `Q4_K_M` (~4-bit), plus the lower rungs `Q3_K_M` and `Q2_K` (not tested yet; P2 Track B tests whether a failure cliff exists there). Ember and modified `llama.cpp` (`cb_eval`) read the **same GGUF files**, so you can cross-check the two engines on identical weights. The two engines use different kernels, so compare site rankings and recovered fractions, not bit-exact values.
  - **PyTorch `bitsandbytes` (`INT8`, `NF4`):** A **different** quantization algorithm (normal-float 4-bit / vector-wise int8). Comparing `BF16` vs. `bitsandbytes` is a **cross-quantizer extension**, not a direct GGUF replication.
- **Why All-Sites Spearman Drops While Active Sites Stay High:** In the 48-run pilot (`2 models x 6 prompt pairs x 4 GGUF rungs`), `75%` of sites in Llama and `87%` in Qwen move the answer by less than `2%`. Tiny rounding noise shuffles those near-zero sites randomly (pulling all-sites Spearman down to `0.43` in Qwen `Q6_K`), while active sites (`>= 5%` recovery) stay strongly correlated (`0.87` to `1.00`).

---

## 4. Annotated Reading & Citation List (With Direct Links)

### Essential Repositories, Datasets & Toolkits
- **Project 1 Baseline Repo:** https://github.com/voidwest/arabic-morphology-probing-lre (4,701-row dataset, all 396 summary rows, layer curves, class errors, fragmentation CSVs, `EXTERNAL_ARTIFACTS.md`).
- **Project 2 Baseline Repo (Ember):** https://github.com/voidwest/ember (48-run `research/quant-attribution/` study, committed Llama-3.2 & Qwen2.5 tokenizers, pinned `models/v03-sources/sources.json`).
- **Project 2 Pilot Write-Up:** https://voidwest.dev/research-notes/patching-survives-quantization.html
- **UD Arabic-PADT Treebank:** https://github.com/UniversalDependencies/UD_Arabic-PADT (CC BY-NC-SA 3.0; Paper 1 matches r2.17/r2.18).
- **CAMeL Tools:** https://github.com/CAMeL-Lab/camel_tools (MSA morphological disambiguator `calima-msa-r13`).
- **Pinned `llama.cpp` Quantizer:** https://github.com/ggml-org/llama.cpp/tree/47c786924ad1ab7e91da2cdc72fcdb563780c2bd (commit `47c78692` used to build the pilot GGUF ladder).
- **Hugging Face Gated Model Cards (accept license before requesting P1 Track C bundles or running gated weights):**
  - Llama 3.2 / 3.1: https://huggingface.co/meta-llama/Llama-3.2-1B-Instruct · https://huggingface.co/meta-llama/Llama-3.2-3B-Instruct · https://huggingface.co/meta-llama/Meta-Llama-3.1-8B-Instruct
  - Jais-13B: https://huggingface.co/inceptionai/Jais-13B
  - ALLaM-7B: https://huggingface.co/ALLaM-AI/ALLaM-7B-Instruct-preview
  - Non-gated public models (no approval needed): https://huggingface.co/Qwen/Qwen3-0.6B · https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct · https://huggingface.co/Qwen/Qwen3-8B · https://huggingface.co/mistralai/Mistral-7B-Instruct-v0.3

### Already Cited in Paper 1 Draft 1 (12 Papers)
1. **Bostrom & Durrett (2020)**, *Byte pair encoding is suboptimal for language model pretraining* (Findings of EMNLP). https://aclanthology.org/2020.findings-emnlp.414/: Why subword boundaries diverge from morphology.
2. **Gorman & Bedrick (2019)**, *We need to talk about standard splits* (ACL). https://aclanthology.org/P19-1267/: Classic paper showing standard/random splits misrepresent generalization.
3. **Hewitt & Liang (2019)**, *Designing and interpreting probes with control tasks* (EMNLP). https://aclanthology.org/D19-1275/: Introduces type-level control tasks and probe selectivity.
4. **Hewitt & Manning (2019)**, *A structural probe for finding syntax in word representations* (NAACL). https://aclanthology.org/N19-1419/: Foundational syntax probing paper.
5. **Khairallah et al. (2024)**, *Camel Morph MSA* (LREC-COLING). https://aclanthology.org/2024.lrec-main.240/: Recent large-scale Arabic morphological analyzer.
6. **Obeid et al. (2020)**, *CAMeL Tools* (LREC). https://aclanthology.org/2020.lrec-1.868/: The Arabic NLP toolkit used to build Paper 1's dataset.
7. **Ravichander et al. (2021)**, *Probing the Probing Paradigm: Does Probing Accuracy Entail Task Relevance?* (EACL). https://aclanthology.org/2021.eacl-main.295/: Why probing accuracy does not imply causal use.
8. **Sennrich et al. (2016)**, *Neural Machine Translation of Rare Words with Subword Units* (ACL). https://aclanthology.org/P16-1162/: Original BPE tokenization reference.
9. **Søgaard et al. (2021)**, *We need to talk about random splits* (EACL). https://aclanthology.org/2021.eacl-main.156/: Companion to Gorman & Bedrick showing random splits overestimate out-of-lexicon performance.
10. **Taji et al. (2017)**, *Universal Dependencies for Arabic* (WANLP). https://aclanthology.org/W17-1320/: Source paper for UD Arabic-PADT.
11. **Tenney et al. (2019a)**, *BERT rediscovers the classical NLP pipeline* (ACL). https://aclanthology.org/P19-1452/: Layer-wise probing across depth.
12. **Tenney et al. (2019b)**, *What do you learn from context? Probing for sentence structure in contextualized word representations* (ICLR). https://openreview.net/forum?id=SJzSgnRcKX: Edge probing framework.

### High-Priority Additions for Paper 1 Resubmission (Track B)
- **Belinkov (2022)**, *Probing Classifiers: Promises, Shortcomings, and Advances* (*Computational Linguistics*). https://aclanthology.org/2022.cl-1.7/: **Read first for Project 1**; standard survey on probing limitations.
- **Belinkov et al. (2017)**, *What do Neural Machine Translation Models Learn about Morphology?* (ACL). https://aclanthology.org/P17-1080/: Seminal morphology probing paper, specifically including Arabic.
- **Pimentel et al. (2020)**, *Information-Theoretic Probing for Linguistic Structure* (ACL). https://aclanthology.org/2020.acl-main.420/: Information-theoretic critique of probe complexity and selectivity.
- **Voita & Titov (2020)**, *Information-Theoretic Probing with Minimum Description Length* (EMNLP). https://aclanthology.org/2020.emnlp-main.14/: MDL probing alternative to fixed-alpha linear probes.
- **Elazar et al. (2021)**, *Amnesic Probing: Behavioral Explanation with Amnesic Counterfactuals* (TACL). https://aclanthology.org/2021.tacl-1.10/: Bridges correlational probing to causal removal.
- **Habash (2010)**, *Introduction to Arabic Natural Language Processing* (Morgan & Claypool). Standard linguistics reference for Arabic roots, patterns, clitics, and MSA morphology.
- **Antoun et al. (2020)**, *AraBERT* (OSACT / LREC): https://aclanthology.org/2020.osact-1.2/ ; **Inoue et al. (2021)**, *CAMeLBERT* (WANLP): https://aclanthology.org/2021.wanlp-1.10/ ; **Abdul-Mageed et al. (2021)**, *ARBERT & MARBERT* (ACL): https://aclanthology.org/2021.acl-long.551/: Core Arabic pretrained model baselines.
- **Arabic-Specialist & Evaluated LLM Technical Reports:** Jais (Sengupta et al., 2023: https://arxiv.org/abs/2308.16149 ), ALLaM (Bari et al., 2024: https://arxiv.org/abs/2407.15390 ), Llama 3 (https://arxiv.org/abs/2407.21783 ), Qwen2.5 (https://arxiv.org/abs/2412.15115 ), Mistral 7B (https://arxiv.org/abs/2310.06825 ), Phi-3 (https://arxiv.org/abs/2404.14219 ).

### Core Reading & Citations for Project 2 (Paper 2)
- **Heimersheim & Nanda (2024)**, *How to use and interpret activation patching* (arXiv). https://arxiv.org/abs/2404.15255: **Read first for Project 2**; practical guide to metrics, corruption choices, and pitfalls.
- **Zhang & Nanda (2024)**, *Towards Best Practices of Activation Patching in Language Models: Metrics and Methods* (ICLR). https://arxiv.org/abs/2309.16042: Compares logit difference vs. probability and patching protocols.
- **Vig et al. (2020)**, *Investigating Gender Bias in Language Models Using Causal Mediation Analysis* (NeurIPS). https://arxiv.org/abs/2004.12265: Early causal mediation framework for transformer internals.
- **Meng et al. (2022)**, *Locating and Editing Factual Associations in GPT* (NeurIPS, ROME). https://arxiv.org/abs/2202.05262: Introduced causal tracing on factual recall.
- **Wang et al. (2023)**, *Interpretability in the Wild: a Circuit for Indirect Object Identification in GPT-2 small* (ICLR). https://arxiv.org/abs/2211.00593: Classic IOI circuit benchmark for multi-task Paper 2 controls.
- **Dettmers et al. (2022)**, *LLM.int8(): 8-bit Matrix Multiplication for Transformers at Scale* (NeurIPS: https://arxiv.org/abs/2208.07339 ) & **Dettmers et al. (2023)**, *QLoRA* (NeurIPS: https://arxiv.org/abs/2305.14314 ): Emergent activation outliers and 4-bit NF4 quantization (`bitsandbytes`).
- **Frantar et al. (2023)**, *GPTQ* (ICLR: https://arxiv.org/abs/2210.17323 ) & **Lin et al. (2024)**, *AWQ: Activation-aware Weight Quantization* (MLSys: https://arxiv.org/abs/2306.00978 ): Key quantization baselines explaining why activation outliers matter.

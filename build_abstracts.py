#!/usr/bin/env python3
"""Research project abstracts for a professor.

One manuscript (submitted to LRE; not accepted; under revision for resubmission
with student co-authors) plus six proposed student projects, each as an academic
abstract.
"""
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_JUSTIFY
from reportlab.platypus import (
    BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Table, TableStyle,
    KeepTogether, PageBreak,
)

OUT = "Research-abstracts-NLP-Arabic.pdf"

INK = colors.HexColor("#14213d")
SLATE = colors.HexColor("#334155")
MUTE = colors.HexColor("#64748b")
LINE = colors.HexColor("#e2e8f0")
EMBER = colors.HexColor("#c2410c")
PAPER_BG = colors.HexColor("#eef2ff")
PAPER_LN = colors.HexColor("#c7d2fe")
TAG_BG = colors.HexColor("#f1f5f9")

styles = getSampleStyleSheet()


def S(name, **kw):
    base = kw.pop("parent", styles["Normal"])
    styles.add(ParagraphStyle(name, parent=base, **kw))


S("Cover", parent=styles["Title"], fontName="Helvetica-Bold", fontSize=26, leading=30,
  textColor=INK, spaceAfter=4)
S("Byline", fontName="Helvetica", fontSize=11, leading=15, textColor=SLATE)
S("Meta", fontName="Helvetica", fontSize=9.3, leading=13, textColor=MUTE)
S("Lead", fontName="Helvetica", fontSize=10.3, leading=15, textColor=SLATE, spaceAfter=6,
  alignment=TA_JUSTIFY)
S("EntryTitle", fontName="Helvetica-Bold", fontSize=11.6, leading=14.5, textColor=INK)
S("EntryMeta", fontName="Helvetica-Oblique", fontSize=8.2, leading=10.8, textColor=MUTE, spaceAfter=3)
S("Abs", fontName="Helvetica", fontSize=9.2, leading=12.8, textColor=SLATE, alignment=TA_JUSTIFY)
S("Tag", fontName="Helvetica-Bold", fontSize=7.3, leading=9, textColor=SLATE, alignment=1)
S("SecH", fontName="Helvetica-Bold", fontSize=11, leading=14, textColor=EMBER,
  spaceBefore=6, spaceAfter=6, keepWithNext=True)

PW, PH = letter
MARGIN = 19 * mm


def footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 7.5)
    canvas.setFillColor(MUTE)
    canvas.drawString(MARGIN, 12 * mm, "Research project abstracts · M. Al-Thobaiti")
    canvas.drawRightString(PW - MARGIN, 12 * mm, "Page %d" % doc.page)
    canvas.setStrokeColor(LINE)
    canvas.setLineWidth(0.5)
    canvas.line(MARGIN, 15 * mm, PW - MARGIN, 15 * mm)
    canvas.restoreState()


frame = Frame(MARGIN, 17 * mm, PW - 2 * MARGIN, PH - 34 * mm, id="main")
doc = BaseDocTemplate(OUT, pagesize=letter, title="Research project abstracts", author="Mohammed Al-Thobaiti")
doc.addPageTemplates([PageTemplate(id="std", frames=[frame], onPage=footer)])
story = []

TAGW = 104


def entry(label, title, tag, meta, abstract, paper=False):
    inner = []
    head = Table([[Paragraph("%s&nbsp;&nbsp;%s" % (label, title), styles["EntryTitle"]),
                   Paragraph(tag, styles["Tag"])]],
                 colWidths=[PW - 2 * MARGIN - 24 - TAGW, TAGW])
    head.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (0, 0), 0), ("RIGHTPADDING", (0, 0), (0, 0), 0),
        ("TOPPADDING", (0, 0), (-1, -1), 0), ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
        ("BACKGROUND", (1, 0), (1, 0), PAPER_BG if paper else TAG_BG),
        ("BOX", (1, 0), (1, 0), 0.6, PAPER_LN if paper else LINE),
        ("LEFTPADDING", (1, 0), (1, 0), 4), ("RIGHTPADDING", (1, 0), (1, 0), 4),
        ("TOPPADDING", (1, 0), (1, 0), 3), ("BOTTOMPADDING", (1, 0), (1, 0), 3),
    ]))
    inner.append(head)
    inner.append(Spacer(1, 3))
    inner.append(Paragraph(meta, styles["EntryMeta"]))
    inner.append(Paragraph(abstract, styles["Abs"]))
    t = Table([[inner]], colWidths=[PW - 2 * MARGIN])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#fbfcfe") if paper else colors.white),
        ("BOX", (0, 0), (-1, -1), 0.8, PAPER_LN if paper else LINE),
        ("LINEABOVE", (0, 0), (-1, 0), 2.4, colors.HexColor("#4f46e5") if paper else EMBER),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 12), ("RIGHTPADDING", (0, 0), (-1, -1), 12),
        ("TOPPADDING", (0, 0), (-1, -1), 7), ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
    ]))
    return KeepTogether([t, Spacer(1, 6)])


# ===================== HEADER =====================
bar = Table([[""]], colWidths=[60], rowHeights=[4])
bar.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), EMBER)]))
story.append(bar)
story.append(Spacer(1, 10))
story.append(Paragraph("Research project abstracts", styles["Cover"]))
story.append(Paragraph("Mohammed Al-Thobaiti · mthobaiti@outlook.com", styles["Byline"]))
story.append(Spacer(1, 3))
story.append(Paragraph("NLP and Arabic focus · updated 2026-12-04", styles["Meta"]))
story.append(Spacer(1, 12))
story.append(Paragraph(
    "These projects are open to students who want hands-on research experience in NLP, interpretability, and "
    "model communication, including as an undergraduate or graduate thesis. Each project has an existing "
    "experimental baseline and a defined next question. A student begins by reproducing a recorded result "
    "(with ready-to-run Google Colab onboarding notebooks for the primary Arabic NLP and quantization tracks), "
    "then preregisters and runs an extension. Prior research experience is useful, but it is not required for "
    "every project.",
    styles["Lead"]))
story.append(Paragraph(
    "This document gives one manuscript under revision (submitted to LRE; not accepted — open for student "
    "co-authors) and six proposed projects as abstracts. Each proposed project "
    "builds on existing experimental work, with public code, data, or audit materials available where "
    "applicable. The set centers on Arabic NLP and mechanistic interpretability (projects 1–4), and also includes "
    "broader machine-learning work: multi-agent communication security (project 5) and split-learning privacy "
    "(project 6). Each abstract lists a difficulty level, the first milestone, and the compute footprint.",
    styles["Lead"]))
story.append(Spacer(1, 6))

# ===================== MANUSCRIPT UNDER REVISION =====================
story.append(Paragraph("Manuscript under revision (open for student co-authors)", styles["SecH"]))
story.append(entry(
    "P.",
    "Lexical Split Design and Representation-Interface Validity in Decoder-Only "
    "Morphology Probing: An Arabic Evaluation Study",
    "UNDER REVISION",
    "Mohammed Al-Thobaiti · journal <i>Language Resources and Evaluation</i> (Springer sn-jnl format) · "
    "<b>submitted; not accepted — under revision for resubmission (students joining as co-authors)</b><br/>"
    "<b>Reproducibility archive:</b> github.com/voidwest/arabic-morphology-probing-lre",
    "Diagnostic classifiers are often evaluated with random instance splits even when lexical identity is "
    "correlated with the target label. This paper treats split design and representation-interface design as "
    "measurement choices in decoder-only morphology probing. Using Arabic morphology (4,701 normalized tokens from "
    "UD Arabic-PADT) as a testbed, we evaluate eleven pinned Hugging Face models with BF16 hidden-state captures, "
    "three morphology tasks (POS, gender, number), three split conditions (random, lemma-held-out, root-held-out), "
    "and four representation interfaces. The evaluation uses deterministic five-fold outer evaluation with "
    "development-only layer selection, a fixed Ridge classifier, shuffled-label controls (360 cells, all below "
    "majority baseline), token-alignment validation, and checksummed artifacts. Across all 132 model–task–interface "
    "comparisons, random-split macro-F1 exceeds both lemma-held-out and root-held-out macro-F1 (random minus "
    "lemma 0.0127 to 0.2863, mean 0.1059; random minus root 0.0255 to 0.2796, mean 0.1179). The size of the "
    "difference varies nearly threefold across models and interfaces, so a single summary penalty hides the "
    "heterogeneity. The results support claims about linear recoverability under named prompts, splits, token "
    "spans, and estimators; questions about causal use and linguistic competence need separate evidence.",
    paper=True,
))

# Clean page break so "Proposed projects" never orphans at bottom of Page 1
story.append(PageBreak())

# ===================== PROPOSED PROJECTS =====================
story.append(Paragraph("Proposed projects", styles["SecH"]))

REC = "symbolonlabs.com/research"

story.append(entry(
    "1.",
    "Lexical leakage, scale, and interface in Arabic morphology probing",
    "ARABIC · NLP",
    "<b>Level:</b> beginner–intermediate — undergraduate or graduate · <font color='#c2410c'><b>best entry "
    "point · join the revision</b></font><br/>"
    "<b>First task:</b> verify the dataset and independently recompute the +0.1059 and +0.1179 mean gaps from summary.csv<br/>"
    "<b>Basis:</b> live revision of manuscript P (rejected at LRE, revising for resubmission) · "
    "github.com/voidwest/arabic-morphology-probing-lre · Colab / laptop CPU",
    "Manuscript P was submitted to LRE and rejected; students joining this project collaborate directly on the "
    "strengthened revision for resubmission (or spin off a follow-up paper). The baseline shows that random splits "
    "inflate macro-F1 over lemma- and root-held-out splits in all 132 comparisons, with nearly threefold variation "
    "across eleven pinned models. Students work directly on the public archive and saved BF16 representations along "
    "three tiered tracks: (1) weight-free analyses of layer-wise leakage emergence, per-class drivers (such as dual "
    "number and feminine forms), subword fragmentation (3+ tokens), and cross-family scaling (Llama vs. Qwen2.5/Qwen3); "
    "(2) saved-state extensions testing nonlinear MLP probes, pattern-held-out splits, grouped bootstrap confidence "
    "intervals, and true Hewitt &amp; Liang selectivity controls; and (3) new GPU runs moving from isolated-word "
    "templates to full in-context PADT sentences, scaling past 330 sentences (45 dual items), and adding dialectal "
    "or Classical Arabic. A student can contribute publishable revision experiments on a laptop CPU.",
))

story.append(entry(
    "2.",
    "Does activation patching survive quantization? An Arabic extension",
    "ARABIC · INTERP.",
    "<b>Level:</b> intermediate–advanced — graduate or strong undergraduate · "
    "<font color='#c2410c'><b>strong, easy-to-explain question</b></font><br/>"
    "<b>First task:</b> verify the published 48-run summary.json and reproduce one F16-vs-quantized pair (Ember, PyTorch hooks, or llama.cpp)<br/>"
    "<b>Basis:</b> deterministic 48-run study · github.com/voidwest/ember · tool-agnostic (Colab CPU/GPU or laptop)",
    "Interpretability results are often measured on a quantized model that fits a laptop, then read as facts "
    "about the source model. The completed baseline compares full activation-patching maps across a controlled "
    "quantization ladder (F16, Q8_0, Q6_K, Q4_K_M, all quantized from the same F16 file) in Llama-3.2-1B and "
    "Qwen2.5-1.5B on six English country/capital pairs (48 deterministic runs). A strict pre-registered rule "
    "failed on every quantized rung because 75–87% of sites recover under 2% (rank noise) and top-1/top-2 are "
    "nearly tied, yet sites recovering ≥5% agree closely (Spearman ≥0.97 Llama, ≥0.87 Qwen) and the handoff "
    "layer matches in 34/36 comparisons. While an earlier Ember pilot checked Arabic accuracy across precision "
    "rungs, activation-patching attribution has not yet been tested on Arabic. The main student project designs "
    "and runs the Arabic multi-token patching protocol, tests cross-engine/quantizer transfer (PyTorch/bitsandbytes "
    "or modified llama.cpp), or investigates why Qwen degrades more than Llama.",
))

story.append(entry(
    "3.",
    "Does a latent message carry uncertainty better than text?",
    "NLP",
    "<b>Level:</b> intermediate — strong undergraduate or graduate<br/>"
    "<b>First task:</b> recompute the audited numbers from the saved per-item arrays and test finer text formats<br/>"
    "<b>Basis:</b> preregistered, audited result · " + REC + "/uncertainty-carrier/ · mixed compute",
    "A latent message is a hidden-state vector passed from one frozen language model to another instead of text. "
    "This project asks whether a latent message can carry a model's answer uncertainty to a receiver better "
    "than the model's own text. In a preregistered, audited study on closed-book TriviaQA, a plain latent "
    "message does not beat the best text that the sender writes from its own outputs (+0.0009 nats; interval "
    "crosses zero), while text reporting a probe on the sender state does (+0.0213 nats). The project starts "
    "from an independent recomputation of the audited numbers, then tests whether a finer text format, a new "
    "task, or a larger receiver closes or widens the gap. The contribution is a rigorous account of when a "
    "vector interface adds nothing over well-built text for uncertainty communication.",
))

story.append(entry(
    "4.",
    "The binding failure in learned latent channels",
    "NLP · INTERP.",
    "<b>Level:</b> advanced — graduate · <font color='#c2410c'><b>sharp unresolved question</b></font><br/>"
    "<b>First task:</b> reproduce the 0/32 unseen-ID failure, then localize it and evaluate compositional codes<br/>"
    "<b>Basis:</b> public record · " + REC + "/binding-failure/ · laptop-scale models",
    "A small trained bridge (569,857 parameters) carries a discrete two-bit symbol from one frozen language "
    "model to another across model families. The bridge binds identifiers seen in training, but it fails on new "
    "identifiers (0 of 32), while a plain text handoff succeeds. Supervised oracle codes reach 32 of 32, so the "
    "receiver can bind when given a suitable code. Removing 99.1% of one probe's readable signal changes no "
    "outcome, leaving the internal failure path unresolved. This project locates the mechanism of the binding "
    "failure with activation patching and probing, and tests whether a compositional code generalizes to unseen "
    "identifiers. The contribution is mechanistic evidence on why a learned vector interface fails to generalize "
    "compositionally between language models.",
))

story.append(entry(
    "5.",
    "Replay attacks and defenses in learned message channels",
    "MULTI-AGENT",
    "<b>Level:</b> advanced — graduate<br/>"
    "<b>First task:</b> match the published R.10 success rates, then implement and benchmark replay defenses<br/>"
    "<b>Basis:</b> preregistered, audited result · " + REC + "/message-replay/ · laptop CPU, ~37 min/run",
    "Two agents learn to exchange a continuous 64-dimensional message vector to solve a shared task. This "
    "project asks what a replayed but valid past message does, and whether a monitor can detect it. In a "
    "preregistered, audited study, a valid message replayed from another episode cuts team success from 0.987 "
    "to 0.245, below silence, and wire monitors cannot flag it (AUROC 0.09–0.51). A message authentication code "
    "with a nonce and a step counter rejects replays, but hard rejection of a stale message still costs 0.31 of "
    "success. The project designs and evaluates a listener with memory, a freshness window that keeps useful "
    "stale content, or a detector that reads the receiver's own view rather than the wire.",
))

story.append(entry(
    "6.",
    "Privacy at equal bits in split learning",
    "VISION · PRIVACY",
    "<b>Level:</b> advanced — graduate · <font color='#c2410c'><b>vision and privacy, not NLP</b></font><br/>"
    "<b>First task:</b> reproduce one seed of the equal-bit baseline and test stronger reconstruction attackers<br/>"
    "<b>Basis:</b> replicated result · " + REC + "/split-equal-bits/ · one GPU or Apple MPS, 30–40 min/seed",
    "In split learning a client runs a frozen front-end and sends one fixed-length message per input to a "
    "server. This project asks which uplink leaks less about the input at an equal bit budget: a symbolic "
    "message or a learned activation code. On CIFAR-10 at 64 bits, a symbolic top-k message is 13.7 points more "
    "accurate than a learned bottleneck and leaks 0.61 dB less under a trained reconstruction attacker, and the "
    "leakage gap replicates over six seeds. The project strengthens the attacker, moves the cut point earlier, "
    "and trains the client end to end to test how robust the symbolic advantage is. The contribution is an "
    "equal-bit account of the accuracy–privacy trade-off in split learning.",
))

doc.build(story)
print("wrote", OUT)

#!/usr/bin/env python3
"""Shareable student-projects handout: research projects only, NLP/Arabic first.

Public material only. Text follows ASD-STE100 Simplified Technical English.
"""
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Table, TableStyle,
    HRFlowable, KeepTogether, PageBreak,
)

OUT = "Student-research-projects-NLP-Arabic.pdf"

INK = colors.HexColor("#14213d")
SLATE = colors.HexColor("#334155")
MUTE = colors.HexColor("#64748b")
LINE = colors.HexColor("#e2e8f0")
EMBER = colors.HexColor("#c2410c")
BEST = colors.HexColor("#b45309")
BG = colors.HexColor("#f8fafc")
TAG_BG = colors.HexColor("#fef3c7")
TAG_LN = colors.HexColor("#fcd34d")

styles = getSampleStyleSheet()


def S(name, **kw):
    base = kw.pop("parent", styles["Normal"])
    styles.add(ParagraphStyle(name, parent=base, **kw))


S("Cover", parent=styles["Title"], fontName="Helvetica-Bold", fontSize=30,
  leading=34, textColor=INK, spaceAfter=6)
S("CoverSub", fontName="Helvetica", fontSize=13, leading=18, textColor=SLATE)
S("CoverMeta", fontName="Helvetica", fontSize=9.5, leading=14, textColor=MUTE)
S("H2", fontName="Helvetica-Bold", fontSize=15, leading=18, textColor=INK,
  spaceBefore=4, spaceAfter=6, keepWithNext=True)
S("Body", fontName="Helvetica", fontSize=9.6, leading=13.6, textColor=SLATE, spaceAfter=3)
S("Lead", fontName="Helvetica", fontSize=10.5, leading=15, textColor=SLATE, spaceAfter=6)
S("Step", fontName="Helvetica", fontSize=9.8, leading=14, textColor=SLATE, spaceAfter=2)
S("CardTitle", fontName="Helvetica-Bold", fontSize=12.5, leading=15, textColor=INK)
S("CardTag", fontName="Helvetica-Bold", fontSize=7.4, leading=9, textColor=BEST, alignment=1)
S("Cell", fontName="Helvetica", fontSize=8.2, leading=10.5, textColor=SLATE)
S("Foot", fontName="Helvetica", fontSize=7.5, leading=10, textColor=MUTE)
S("Link", fontName="Helvetica", fontSize=8.3, leading=11.5, textColor=colors.HexColor("#1d4ed8"))

PW, PH = letter
MARGIN = 17 * mm


def footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 7.5)
    canvas.setFillColor(MUTE)
    canvas.drawString(MARGIN, 12 * mm, "Research projects for students · mthobaiti@outlook.com")
    canvas.drawRightString(PW - MARGIN, 12 * mm, "Page %d" % doc.page)
    canvas.setStrokeColor(LINE)
    canvas.setLineWidth(0.5)
    canvas.line(MARGIN, 15 * mm, PW - MARGIN, 15 * mm)
    canvas.restoreState()


frame = Frame(MARGIN, 17 * mm, PW - 2 * MARGIN, PH - 34 * mm, id="main")
doc = BaseDocTemplate(OUT, pagesize=letter, title="Student research projects (NLP & Arabic)",
                      author="Mohammed Al-Thobaiti")
doc.addPageTemplates([PageTemplate(id="std", frames=[frame], onPage=footer)])
story = []

TAGW = 118


def labelpara(label, text):
    return Paragraph("<font name='Helvetica-Bold' color='#c2410c'>%s&nbsp;&nbsp;</font>%s" % (label, text),
                     styles["Body"])


def card(num, title, tag, question, known, paper, milestone, need, links):
    inner = []
    head = Table([[Paragraph("%d.&nbsp;&nbsp;%s" % (num, title), styles["CardTitle"]),
                   Paragraph(tag, styles["CardTag"])]],
                 colWidths=[PW - 2 * MARGIN - 22 - TAGW, TAGW])
    head.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (0, 0), 0), ("RIGHTPADDING", (0, 0), (0, 0), 0),
        ("TOPPADDING", (0, 0), (-1, -1), 0), ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
        ("BACKGROUND", (1, 0), (1, 0), TAG_BG), ("BOX", (1, 0), (1, 0), 0.6, TAG_LN),
        ("LEFTPADDING", (1, 0), (1, 0), 4), ("RIGHTPADDING", (1, 0), (1, 0), 4),
        ("TOPPADDING", (1, 0), (1, 0), 3), ("BOTTOMPADDING", (1, 0), (1, 0), 3),
    ]))
    inner.append(head)
    inner.append(Spacer(1, 5))
    inner.append(labelpara("Question.", question))
    inner.append(labelpara("What is known.", known))
    inner.append(labelpara("Why it can be a paper.", paper))
    inner.append(labelpara("Your first milestone.", milestone))
    inner.append(labelpara("You need.", need))
    inner.append(Spacer(1, 2))
    inner.append(Paragraph("<font name='Helvetica-Bold' color='#64748b' size=8>Links&nbsp;&nbsp;</font>" + links,
                           styles["Link"]))
    t = Table([[inner]], colWidths=[PW - 2 * MARGIN])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.white),
        ("BOX", (0, 0), (-1, -1), 0.8, LINE),
        ("LINEABOVE", (0, 0), (-1, 0), 2.4, EMBER),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 12), ("RIGHTPADDING", (0, 0), (-1, -1), 12),
        ("TOPPADDING", (0, 0), (-1, -1), 10), ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
    ]))
    return KeepTogether([t, Spacer(1, 9)])


# ===================== COVER =====================
story.append(Spacer(1, 34))
bar = Table([[""]], colWidths=[64], rowHeights=[5])
bar.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), EMBER)]))
story.append(bar)
story.append(Spacer(1, 14))
story.append(Paragraph("Research projects for students", styles["Cover"]))
story.append(Paragraph("Arabic NLP, interpretability, and latent-space research", styles["CoverSub"]))
story.append(Spacer(1, 16))
story.append(Paragraph(
    "Each project is an original research project that can become a paper or thesis. Each one starts from "
    "finished experimental work with public code, data, or audited records. You first reproduce one published "
    "number. Then you preregister your own extension and run it. A null result and a failed test stay on "
    "the record.", styles["Lead"]))
story.append(Spacer(1, 10))
story.append(HRFlowable(width="100%", thickness=0.6, color=LINE))
story.append(Spacer(1, 8))
story.append(Paragraph(
    "Six research projects · updated 2026-12-04. The order favors Arabic NLP and interpretability: projects "
    "1 and 2 have guided Google Colab onboarding notebooks, projects 3 and 4 extend NLP latent-channel work, "
    "and projects 5 and 6 are strong research bets in nearby areas. All material in this handout is public.",
    styles["CoverMeta"]))
story.append(Spacer(1, 18))

story.append(Paragraph("How a project runs", styles["H2"]))
for n, s in enumerate([
    "<b>Read</b> the project repository, study note, or preregistration.",
    "<b>Reproduce</b> one recorded number with the existing code (or start in the Colab onboarding notebook).",
    "<b>Preregister</b> your extension: the question, the measure, the decision rule, and the controls. "
    "Freeze it before the first run.",
    "<b>Run</b> it. Then let a second script recompute every number from the saved files.",
    "<b>Report</b> what the rule says, also when the result is null.",
], start=1):
    story.append(Paragraph("%d.&nbsp;&nbsp;%s" % (n, s), styles["Step"]))
story.append(Spacer(1, 10))
story.append(Paragraph(
    "You do not need prior research experience. For an Arabic NLP or interpretability focus, start with "
    "Project 1 or Project 2. Write to <b>mthobaiti@outlook.com</b> (or <b>contact@symbolonlabs.com</b> "
    "for Symbolon records) to begin.", styles["Body"]))

story.append(PageBreak())

RIDX = "https://symbolonlabs.com/research/"
LRE_GH = "https://github.com/voidwest/arabic-morphology-probing-lre"
EMBER_GH = "https://github.com/voidwest/ember"
QUANT_NOTE = "https://voidwest.dev/research-notes/patching-survives-quantization.html"

story.append(Paragraph("The projects", styles["H2"]))
story.append(Paragraph("Projects 1 and 2 are the primary Arabic NLP and interpretability tracks (with Colab "
                       "onboarding notebooks). Projects 3 and 4 cover NLP latent communication, and projects 5 "
                       "and 6 are strong research bets in nearby areas.", styles["Body"]))
story.append(Spacer(1, 8))

# ---- 1. Lexical leakage in Arabic morphology probing ----
story.append(card(
    1, "Lexical leakage in Arabic morphology probing", "ARABIC · NLP",
    "When you probe a language model for Arabic grammar (POS, gender, number), how much of the score comes "
    "from remembering words rather than reading grammar, and what drives the size of the leak?",
    "Across 11 pinned BF16 models (Llama-3.2 1B/3B, Llama-3.1 8B, Qwen2.5/3, Gemma-4-E2B, Phi-3-mini, "
    "Mistral-7B, Jais-13B, ALLaM-7B), 3 tasks, and 4 read-out points (132 comparisons, 5 folds), random splits "
    "beat lemma-held-out (mean +0.106) and root-held-out (mean +0.118) in 132 of 132 cases. The gap varies "
    "nearly 3× across models, and all 360 shuffled-label controls stay below the majority baseline.",
    "The first draft was submitted to LRE and rejected — students joining this project collaborate directly on "
    "the revision for resubmission (as co-authors) or spin off a follow-up paper by tackling key gaps: "
    "layer-wise emergence, per-class drivers (ADJ, dual, feminine), 1-token vs. 3+-token fragmentation, nonlinear "
    "MLP probes, grouped bootstrap CIs, true Hewitt &amp; Liang controls, or full in-context PADT sentences.",
    "Run the Project 1 Colab notebook, verify the 4,701-row dataset, and match +0.106 and +0.118 from summary.csv.",
    "Python, pandas, and scikit-learn. Any laptop or free Google Colab CPU for Levels 1–2; GPU only for Level 3.",
    "Repo " + LRE_GH + " · Notebook notebooks/01_project1_arabic_morphology_probing.ipynb",
))

# ---- 2. Quantization x interpretability (Arabic extension) ----
story.append(card(
    2, "Does activation patching survive quantization?", "ARABIC · INTERP.",
    "People run activation patching on the quantized GGUF model that fits a laptop. Does it give the same "
    "answer as the F16 model it came from — and does that still hold for multi-token Arabic prompts?",
    "Across 48 deterministic runs in Ember (Llama-3.2-1B and Qwen2.5-1.5B, F16/Q8_0/Q6_K/Q4_K_M, six English "
    "country/capital pairs, every site patched for real), the strict pre-registered rule failed on all six "
    "quantized files because 75–87% of sites recover under 2% (noise) and top-1/top-2 are nearly tied. On "
    "sites recovering ≥5%, agreement stays high (Spearman ≥0.97 Llama, ≥0.87 Qwen) and the handoff layer "
    "matches F16 in 34 of 36 comparisons. Arabic activation patching has not been tested yet.",
    "This is a methods result for mechanistic interpretability. Designing and testing the Arabic multi-token "
    "patching protocol, replicating across engines/quantizers (PyTorch/bitsandbytes or modified llama.cpp), or "
    "explaining why Qwen shifts more than Llama is a clean, publishable study.",
    "Run the Project 2 Colab notebook to verify summary.json &amp; explore the 9 Arabic pairs, then run one live "
    "pair in Ember, PyTorch hooks, or modified llama.cpp.",
    "Python with PyTorch hooks/bitsandbytes, Ember (cargo build --release --no-default-features), or modified "
    "llama.cpp — your choice of tool. Free Colab CPU/T4 GPU or laptop CPU.",
    "Repo " + EMBER_GH + " · Note " + QUANT_NOTE,
))

# ---- 3. Uncertainty carrier (R.08) NLP ----
story.append(card(
    3, "Can a latent message carry uncertainty better than text?", "NLP",
    "Can a latent message from a frozen language model carry its uncertainty to a frozen receiver better than "
    "text from the same model?",
    "On closed-book TriviaQA, the latent message does not beat the best text that the sender writes from its own "
    "outputs (+0.0009 nats; the interval crosses zero). Text with probe numbers beats the sender text by +0.0213 "
    "nats. A separate agent recomputed every number from the saved arrays.",
    "This is a careful, audited negative result in NLP. It shows that a plain latent message carries no more "
    "than well-built text for uncertainty. A new text format or a new task can test the edge of the finding.",
    "Recompute the audited numbers from the saved per-item arrays.",
    "Python, and time to read a preregistration closely. The analysis is light; some arms need language-model "
    "runs.",
    "Entry " + RIDX + "uncertainty-carrier/",
))

# ---- 4. Binding failure (R.01/R.06) NLP interpretability ----
story.append(card(
    4, "Latent channels and the binding failure", "NLP · INTERP.",
    "A trained bridge between two language models binds the IDs it saw in training, but it fails on new IDs. Why?",
    "A small trained bridge (569,857 parameters) carries a two-bit symbol from one frozen language model to "
    "another, across model families. It binds familiar IDs, but it scores 0 of 32 on new IDs, while a plain text "
    "handoff passes. Supervised codes reach 32 of 32, so the receiver can bind when it gets a suitable code. The "
    "removal of 99.1% of one probe signal changed no outcome, so the internal path of the failure is still open.",
    "This is an interpretability and compositionality question about language models, with a clear mechanism "
    "target. An answer is a strong paper.",
    "Reproduce the new-ID failure from the public records.",
    "Python and PyTorch. Laptop-scale language models.",
    "Entries " + RIDX + "latent-channel/" + " and " + RIDX + "binding-failure/",
))

# ---- 5. Replay (R.10) multi-agent ----
story.append(card(
    5, "Replay in learned message channels", "MULTI-AGENT",
    "When two agents learn to send vectors to each other, what does a replayed old message do, and can a monitor "
    "catch it?",
    "Two agents share a learned 64-number message at each step on a small catch task. A valid message replayed "
    "from another episode cuts team success from 0.987 to 0.245. Wire monitors cannot flag it. A message "
    "authentication code with a nonce and a step counter rejects replays, but a rejected stale message still "
    "costs 0.31 of success.",
    "This is a security result for emergent communication and multi-agent reinforcement learning. The next step "
    "is open: a listener with memory, or a freshness window instead of a hard rejection.",
    "Run the frozen code and match the published success rates.",
    "Python, PyTorch, and basic reinforcement learning (A2C). A laptop CPU is enough; the full run takes about "
    "37 min.",
    "Entry " + RIDX + "message-replay/",
))

# ---- 6. Equal bits (R.09) vision/privacy ----
story.append(card(
    6, "Privacy at equal bits in split learning", "VISION · PRIVACY",
    "At the same number of bits, which uplink leaks less about the input: a symbolic message or a learned code?",
    "A client runs a frozen part of a small image network on CIFAR-10 and sends one message per image. At 64 "
    "bits, a symbolic top-k message is 13.7 points more accurate than a learned bottleneck, and the learned code "
    "leaks 0.61 dB more under a trained decoder. Six new seeds replicate the leakage gap.",
    "This is a privacy result for split learning. Open points: a stronger decoder attacker, an earlier cut "
    "point, and an end-to-end trained client that did not run.",
    "Run one seed of the frozen code and match its accuracy and leakage gap.",
    "PyTorch, and a laptop GPU (Apple MPS) or one CUDA GPU. One seed takes 30 to 40 min.",
    "Entry " + RIDX + "split-equal-bits/",
))

# ---- ground rules ----
gr = Table([[Paragraph("<b>Ground rules</b>", styles["CardTitle"])]], colWidths=[PW - 2 * MARGIN])
gr.setStyle(TableStyle([("BOTTOMPADDING", (0, 0), (-1, -1), 2)]))
story.append(Spacer(1, 2))
story.append(gr)
for g in [
    "Everything in this handout is public: the GitHub repositories, Colab onboarding notebooks, site entries, and symbolon-records (v1.1).",
    "Freeze your plan before the first run. Report the result that the rule gives, also a null.",
    "Start with a reproduction. Begin an extension only after your first milestone matches.",
    "A second script must recompute every headline number from the saved files.",
]:
    story.append(Paragraph("•&nbsp;&nbsp;" + g, styles["Body"]))
story.append(Spacer(1, 6))
story.append(Paragraph(
    "Contact: <b>mthobaiti@outlook.com</b> (Arabic NLP &amp; interpretability) · "
    "<b>contact@symbolonlabs.com</b> (Symbolon records).", styles["Body"]))

doc.build(story)
print("wrote", OUT)

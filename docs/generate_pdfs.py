"""
Generate two portfolio PDFs for Research Orchestrator Agent.

PDF 1 — research_orchestrator_overview.pdf
    Technical documentation: glossary, architecture, why, module logic, conclusions.

PDF 2 — research_orchestrator_reverse_engineering.pdf
    Reverse-engineering guide: project structure, data flow walk-through,
    class/function reference, patterns used, how to extend.

Run:
    python3 docs/generate_pdfs.py
"""

from __future__ import annotations

import os
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    HRFlowable,
    PageBreak,
    PageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)

# ---------------------------------------------------------------------------
# Colour palette
# ---------------------------------------------------------------------------
NAVY   = colors.HexColor("#1B2A4A")
TEAL   = colors.HexColor("#2A7F8F")
SLATE  = colors.HexColor("#4A5568")
LIGHT  = colors.HexColor("#EDF2F7")
WHITE  = colors.white
GOLD   = colors.HexColor("#D4A843")
MUTED  = colors.HexColor("#718096")
CODE_BG = colors.HexColor("#F7FAFC")
CODE_BORDER = colors.HexColor("#CBD5E0")

OUTPUT_DIR = os.path.dirname(os.path.abspath(__file__))


# ===========================================================================
# Shared page builder
# ===========================================================================

def _make_doc(filename: str, title: str) -> BaseDocTemplate:
    path = os.path.join(OUTPUT_DIR, filename)
    doc = BaseDocTemplate(
        path,
        pagesize=A4,
        rightMargin=2.2 * cm,
        leftMargin=2.2 * cm,
        topMargin=2.5 * cm,
        bottomMargin=2.2 * cm,
        title=title,
        author="Francisco Garces-Valencia",
    )

    def _header_footer(canvas, doc):
        canvas.saveState()
        w, h = A4
        # Header bar
        canvas.setFillColor(NAVY)
        canvas.rect(0, h - 1.2 * cm, w, 1.2 * cm, fill=1, stroke=0)
        canvas.setFillColor(WHITE)
        canvas.setFont("Helvetica-Bold", 8)
        canvas.drawString(2.2 * cm, h - 0.75 * cm, "Research Orchestrator Agent")
        canvas.setFont("Helvetica", 8)
        canvas.drawRightString(w - 2.2 * cm, h - 0.75 * cm, title)
        # Footer
        canvas.setFillColor(MUTED)
        canvas.setFont("Helvetica", 7.5)
        canvas.drawString(2.2 * cm, 0.8 * cm, "Francisco Garces-Valencia  |  AI Engineering Portfolio")
        canvas.drawRightString(w - 2.2 * cm, 0.8 * cm, f"Page {doc.page}")
        canvas.setStrokeColor(LIGHT)
        canvas.setLineWidth(0.5)
        canvas.line(2.2 * cm, 1.1 * cm, w - 2.2 * cm, 1.1 * cm)
        canvas.restoreState()

    frame = Frame(
        doc.leftMargin, doc.bottomMargin + 0.5 * cm,
        doc.width, doc.height - 1.5 * cm,
        id="main",
    )
    doc.addPageTemplates([PageTemplate(id="main", frames=frame, onPage=_header_footer)])
    return doc, path


# ===========================================================================
# Style registry
# ===========================================================================

def _styles():
    base = getSampleStyleSheet()

    def add(name, **kw):
        base.add(ParagraphStyle(name=name, **kw))

    add("CoverTitle",    fontName="Helvetica-Bold", fontSize=30, textColor=WHITE,
        alignment=TA_CENTER, leading=38, spaceAfter=10)
    add("CoverSubtitle", fontName="Helvetica", fontSize=14, textColor=GOLD,
        alignment=TA_CENTER, leading=20, spaceAfter=6)
    add("CoverMeta",     fontName="Helvetica", fontSize=10, textColor=LIGHT,
        alignment=TA_CENTER, leading=14)

    add("MyH1",  fontName="Helvetica-Bold", fontSize=18, textColor=NAVY,
        spaceBefore=22, spaceAfter=6, leading=22)
    add("MyH2",  fontName="Helvetica-Bold", fontSize=13, textColor=TEAL,
        spaceBefore=14, spaceAfter=4, leading=16)
    add("MyH3",  fontName="Helvetica-Bold", fontSize=11, textColor=SLATE,
        spaceBefore=10, spaceAfter=3, leading=14)

    add("MyBody",      fontName="Helvetica", fontSize=10, textColor=SLATE,
        alignment=TA_JUSTIFY, leading=15, spaceAfter=6)
    add("MyBullet",    fontName="Helvetica", fontSize=10, textColor=SLATE,
        leftIndent=14, firstLineIndent=-10, leading=14, spaceAfter=3)
    add("MySubBullet", fontName="Helvetica", fontSize=9.5, textColor=SLATE,
        leftIndent=28, firstLineIndent=-10, leading=13, spaceAfter=2)

    add("MyCode",     fontName="Courier", fontSize=8.5, textColor=NAVY,
        leftIndent=12, leading=12, spaceAfter=2, backColor=CODE_BG)
    add("MyCodeLabel",fontName="Courier-Bold", fontSize=8.5, textColor=TEAL,
        leftIndent=12, leading=12, spaceAfter=0)

    add("MyCaption", fontName="Helvetica-Oblique", fontSize=8.5, textColor=MUTED,
        alignment=TA_CENTER, spaceBefore=2, spaceAfter=8)
    add("MyNote",    fontName="Helvetica-Oblique", fontSize=9, textColor=MUTED,
        leftIndent=14, leading=12, spaceAfter=4)

    add("MyTOCEntry",fontName="Helvetica", fontSize=10, textColor=SLATE,
        leftIndent=0, spaceAfter=4, leading=14)
    add("MyTOCSub",  fontName="Helvetica", fontSize=9.5, textColor=MUTED,
        leftIndent=14, spaceAfter=2, leading=13)

    return base


S = _styles()


# ===========================================================================
# Helper builders
# ===========================================================================

def sp(n: float = 8) -> Spacer:
    return Spacer(1, n)


def hr(color=TEAL, width=0.6) -> HRFlowable:
    return HRFlowable(width="100%", thickness=width, color=color, spaceAfter=4, spaceBefore=4)


def h1(text: str):
    return Paragraph(text, S["MyH1"])


def h2(text: str):
    return Paragraph(text, S["MyH2"])


def h3(text: str):
    return Paragraph(text, S["MyH3"])


def body(text: str):
    return Paragraph(text, S["MyBody"])


def bullet(text: str, sub=False):
    style = "MySubBullet" if sub else "MyBullet"
    return Paragraph(f"&bull; &nbsp; {text}", S[style])


def code(text: str):
    return Paragraph(text.replace(" ", "&nbsp;").replace("<", "&lt;").replace(">", "&gt;"),
                     S["MyCode"])


def note(text: str):
    return Paragraph(f"<i>{text}</i>", S["MyNote"])


def cover_block(doc, title_text: str, subtitle: str, description: str) -> list:
    """Full-page navy cover card."""
    w, h = A4
    from reportlab.platypus import Flowable

    class CoverPage(Flowable):
        def __init__(self):
            Flowable.__init__(self)
            self.width = w
            self.height = h

        def wrap(self, *_):
            return (w - 4.4 * cm, 2 * cm)

        def draw(self):
            c = self.canv
            # Navy background
            c.setFillColor(NAVY)
            c.rect(-2.2 * cm, -26 * cm, w, h + 4 * cm, fill=1, stroke=0)
            # Gold accent bar
            c.setFillColor(GOLD)
            c.rect(-2.2 * cm, 6 * cm, w, 0.35 * cm, fill=1, stroke=0)
            # Title
            c.setFillColor(WHITE)
            c.setFont("Helvetica-Bold", 30)
            c.drawCentredString(w / 2 - 2.2 * cm, 9 * cm, title_text)
            # Subtitle
            c.setFillColor(GOLD)
            c.setFont("Helvetica-Bold", 14)
            c.drawCentredString(w / 2 - 2.2 * cm, 7.8 * cm, subtitle)
            # Description (wrapped manually)
            c.setFillColor(LIGHT)
            c.setFont("Helvetica", 10)
            words = description.split()
            line, lines = [], []
            for w_ in words:
                test = " ".join(line + [w_])
                if c.stringWidth(test, "Helvetica", 10) < 14 * cm:
                    line.append(w_)
                else:
                    lines.append(" ".join(line))
                    line = [w_]
            if line:
                lines.append(" ".join(line))
            y = 6.8 * cm
            for ln in lines:
                c.drawCentredString(w / 2 - 2.2 * cm, y, ln)
                y -= 0.5 * cm
            # Author / date
            c.setFillColor(MUTED)
            c.setFont("Helvetica", 9)
            c.drawCentredString(w / 2 - 2.2 * cm, y - 0.8 * cm, "Francisco Garces-Valencia  |  2026")
            c.drawCentredString(w / 2 - 2.2 * cm, y - 1.4 * cm, "AI Engineering Portfolio")

    return [CoverPage(), PageBreak()]


def section_divider(label: str) -> list:
    return [sp(8), hr(NAVY, 1.2), Paragraph(f"<b>{label}</b>", S["MyH1"]), hr(TEAL, 0.5), sp(4)]


def two_col_table(rows: list[tuple[str, str]], col_widths=(6*cm, 10.5*cm)) -> Table:
    data = [[Paragraph(f"<b>{k}</b>", S["MyH3"]), Paragraph(v, S["MyBody"])] for k, v in rows]
    t = Table(data, colWidths=col_widths)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), LIGHT),
        ("BACKGROUND", (1, 0), (1, -1), WHITE),
        ("VALIGN",     (0, 0), (-1, -1), "TOP"),
        ("GRID",       (0, 0), (-1, -1), 0.4, CODE_BORDER),
        ("LEFTPADDING",(0, 0), (-1, -1), 8),
        ("RIGHTPADDING",(0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING",(0, 0), (-1, -1), 6),
        ("ROWBACKGROUNDS",(0,0),(-1,-1), [LIGHT, WHITE]),
    ]))
    return t


def score_table(rows: list[tuple[str, str, str, str]], headers=("Dimension","Weight","Method","Meaning")) -> Table:
    header_row = [Paragraph(f"<b>{h}</b>", ParagraphStyle("th", fontName="Helvetica-Bold",
                             fontSize=9, textColor=WHITE)) for h in headers]
    data = [header_row]
    for row in rows:
        data.append([Paragraph(str(c), S["MyBody"]) for c in row])
    widths = (3.8*cm, 2.2*cm, 5*cm, 5.5*cm)
    t = Table(data, colWidths=widths)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0,0),(-1,0), NAVY),
        ("ROWBACKGROUNDS",(0,1),(-1,-1), [CODE_BG, WHITE]),
        ("GRID",(0,0),(-1,-1),0.4,CODE_BORDER),
        ("VALIGN",(0,0),(-1,-1),"TOP"),
        ("LEFTPADDING",(0,0),(-1,-1),7),
        ("RIGHTPADDING",(0,0),(-1,-1),7),
        ("TOPPADDING",(0,0),(-1,-1),5),
        ("BOTTOMPADDING",(0,0),(-1,-1),5),
    ]))
    return t


def status_table(rows: list[tuple[str,str,str]]) -> Table:
    header_row = [Paragraph(f"<b>{h}</b>", ParagraphStyle("th2", fontName="Helvetica-Bold",
                             fontSize=9, textColor=WHITE)) for h in ("Status","Threshold","Meaning")]
    data = [header_row] + [[Paragraph(str(c), S["MyBody"]) for c in r] for r in rows]
    widths = (4.5*cm, 3.5*cm, 8.5*cm)
    t = Table(data, colWidths=widths)
    t.setStyle(TableStyle([
        ("BACKGROUND",(0,0),(-1,0),TEAL),
        ("ROWBACKGROUNDS",(0,1),(-1,-1),[CODE_BG,WHITE]),
        ("GRID",(0,0),(-1,-1),0.4,CODE_BORDER),
        ("VALIGN",(0,0),(-1,-1),"TOP"),
        ("LEFTPADDING",(0,0),(-1,-1),7),
        ("RIGHTPADDING",(0,0),(-1,-1),7),
        ("TOPPADDING",(0,0),(-1,-1),5),
        ("BOTTOMPADDING",(0,0),(-1,-1),5),
    ]))
    return t


# ===========================================================================
# PDF 1 — OVERVIEW / TECHNICAL DOCUMENTATION
# ===========================================================================

def build_pdf1():
    doc, path = _make_doc(
        "research_orchestrator_overview.pdf",
        "Technical Overview"
    )
    story = []

    # ---- Cover ----
    story += cover_block(
        doc,
        "Research Orchestrator Agent",
        "Technical Overview",
        "A complete walkthrough of the system: what it does, why it was built, "
        "how each module works, and what comes next. Written for anyone curious "
        "about how reliable AI research systems are engineered."
    )

    # ---- Table of Contents ----
    story += [h1("Contents"), hr()]
    toc = [
        ("1", "Glossary", "Key terms and concepts used throughout the system"),
        ("2", "Architecture", "Five-stage pipeline and component relationships"),
        ("3", "Why This Project Exists", "The problem, the motivation, and the design goals"),
        ("4", "Module Logic", "What each Python file does and why it was written that way"),
        ("5", "Conclusions", "What the system demonstrates and what comes next"),
    ]
    for num, title, desc in toc:
        story.append(Paragraph(f"<b>{num}. {title}</b> &mdash; <i>{desc}</i>", S["MyTOCEntry"]))
        story.append(sp(2))
    story.append(PageBreak())

    # ====================================================================
    # SECTION 1 — GLOSSARY
    # ====================================================================
    story += section_divider("1. Glossary")
    story.append(body(
        "These are the terms you will encounter throughout this document and in the codebase. "
        "Understanding them first makes everything else easier to follow."
    ))
    story.append(sp(6))

    glossary = [
        ("ResearchQuestion",
         "The starting point. A plain-English question the user wants answered, with an optional "
         "domain hint (e.g. 'technical', 'market') that guides which type of evidence to look for."),
        ("ResearchPlan",
         "The structured output of the planning stage. Contains five sub-questions, a list of "
         "assumptions, and a scope note. It is the blueprint that guides the rest of the pipeline."),
        ("SubQuestion",
         "One of the five structured questions inside a ResearchPlan. Each sub-question has a "
         "rationale, a list of required evidence types, and verification criteria that the final "
         "answer must meet."),
        ("Evidence",
         "A single retrieved piece of text from a source. It carries the raw text, a pointer to "
         "its source metadata, and (after scoring) an EvidenceScore. Think of it as one footnote "
         "in an academic paper."),
        ("SourceMetadata",
         "The provenance record for an Evidence item: title, source ID, URL, author, publication "
         "date, evidence type, and domain. It is what lets a reader trace a claim back to its origin."),
        ("EvidenceType",
         "A category that describes what kind of source an Evidence item comes from. Options: "
         "academic_paper, primary_source, technical_documentation, secondary_source, expert_opinion, "
         "news_article, dataset, or unknown. Higher-quality types receive higher credibility scores."),
        ("EvidenceScore",
         "A five-dimensional quality assessment for one Evidence item. The five dimensions are "
         "relevance, credibility, freshness, specificity, and independence. The composite score "
         "is a weighted average used to decide whether evidence is worth including in a report."),
        ("Composite Score",
         "The weighted average of the five EvidenceScore dimensions: relevance x 35%, credibility "
         "x 25%, freshness x 15%, specificity x 15%, independence x 10%. Evidence below 0.30 is "
         "excluded from the report."),
        ("Claim",
         "An atomic factual statement extracted from the synthesized report. A single finding "
         "sentence like 'LLM agents show 18% improvement' is one claim. Claims are the units "
         "that the verification stage checks."),
        ("VerificationStatus",
         "The outcome of checking one Claim against stored evidence. Possible values: SUPPORTED "
         "(strong keyword overlap >= 0.40), PARTIALLY_SUPPORTED (weak overlap >= 0.15), "
         "UNSUPPORTED (no match), or CONTRADICTED (reserved for future semantic contradiction)."),
        ("VerificationResult",
         "The full output of verifying one Claim: its status, the IDs of supporting evidence "
         "items, a confidence score, and a plain-English note explaining the verdict."),
        ("VerificationSummary",
         "The aggregate result of verifying all claims in a report. Contains counts by status "
         "and two derived metrics: support_rate (fraction of claims supported) and "
         "unsupported_rate (fraction that could not be grounded)."),
        ("CitationEntry",
         "A link between a finding and the source that supports it. Stored inside the "
         "ResearchReport so that every claim has a traceable origin."),
        ("ResearchReport",
         "The final output of the pipeline. Contains an executive summary, findings (one per "
         "covered sub-question), limitations, citations, and a list of the evidence items used."),
        ("RAG",
         "Retrieval-Augmented Generation. The pattern of retrieving relevant documents before "
         "generating an answer, so the answer is grounded in real evidence rather than relying "
         "solely on the model's internal knowledge."),
        ("Hallucination",
         "When a language model generates a plausible-sounding but factually incorrect statement "
         "not supported by evidence. The entire pipeline is designed to detect and flag this."),
        ("Keyword Overlap",
         "The scoring method used by both the retriever and the verifier. It counts how many "
         "words two texts share and normalises by set size. Simple, fast, and deterministic."),
        ("Deterministic",
         "Producing the same output every time for the same input, regardless of when or how "
         "many times it runs. All current components are deterministic -- no LLM calls, no "
         "network requests, no randomness."),
    ]

    story.append(two_col_table(glossary))
    story.append(PageBreak())

    # ====================================================================
    # SECTION 2 — ARCHITECTURE
    # ====================================================================
    story += section_divider("2. Architecture")
    story.append(body(
        "The system is organised as a five-stage linear pipeline. Each stage has a single "
        "responsibility and communicates with the next via well-defined data models. "
        "This separation means any stage can be replaced independently -- for example, "
        "swapping the mock retriever for a real vector database -- without touching the others."
    ))
    story.append(sp(8))

    story.append(h2("2.1  Pipeline at a Glance"))
    pipeline_steps = [
        ["Stage", "Component", "Input", "Output"],
        ["1 - Plan",     "ResearchPlanner",    "ResearchQuestion",  "ResearchPlan"],
        ["2 - Retrieve", "MockRetriever",       "Query string",      "list[Evidence]"],
        ["3 - Score",    "EvidenceEvaluator",  "list[Evidence]",    "list[Evidence] (scored)"],
        ["4 - Synthesise","ReportSynthesizer", "Plan + Evidence",   "ResearchReport"],
        ["5 - Verify",   "ClaimVerifier",      "ResearchReport",    "VerificationSummary"],
    ]
    header = [Paragraph(f"<b>{c}</b>", ParagraphStyle("ph", fontName="Helvetica-Bold",
              fontSize=9, textColor=WHITE)) for c in pipeline_steps[0]]
    data = [header] + [[Paragraph(c, S["MyBody"]) for c in row] for row in pipeline_steps[1:]]
    t = Table(data, colWidths=[3.8*cm, 4*cm, 4*cm, 4.2*cm])
    t.setStyle(TableStyle([
        ("BACKGROUND",(0,0),(-1,0),NAVY),
        ("ROWBACKGROUNDS",(0,1),(-1,-1),[CODE_BG,WHITE]),
        ("GRID",(0,0),(-1,-1),0.4,CODE_BORDER),
        ("VALIGN",(0,0),(-1,-1),"MIDDLE"),
        ("LEFTPADDING",(0,0),(-1,-1),7),
        ("TOPPADDING",(0,0),(-1,-1),5),
        ("BOTTOMPADDING",(0,0),(-1,-1),5),
    ]))
    story.append(t)
    story.append(Paragraph("Table 1: Pipeline stages, components, inputs, and outputs.", S["MyCaption"]))
    story.append(sp(10))

    story.append(h2("2.2  Data Flow Diagram"))
    flow_lines = [
        "ResearchQuestion(question, domain?)",
        "         |",
        "         v",
        "  ResearchPlanner.plan()",
        "         |",
        "         v",
        "  ResearchPlan  [5 SubQuestions, assumptions, scope]",
        "         |",
        "         v",
        "  MockRetriever.retrieve(query, top_k)",
        "         |",
        "         v",
        "  list[Evidence]  [text + SourceMetadata, no score yet]",
        "         |",
        "         v",
        "  EvidenceEvaluator.evaluate_batch(evidence, query)",
        "         |",
        "         v",
        "  list[Evidence]  [each with EvidenceScore attached]",
        "         |",
        "         v",
        "  ReportSynthesizer.synthesize(plan, evidence)",
        "         |",
        "         v",
        "  ResearchReport  [summary + findings + citations + limitations]",
        "         |",
        "         v",
        "  ClaimVerifier.verify_report(report)",
        "         |",
        "         v",
        "  VerificationSummary  [support_rate, unsupported_rate, per-claim results]",
    ]
    for line in flow_lines:
        story.append(code(line))
    story.append(Paragraph("Figure 1: End-to-end data flow through the pipeline.", S["MyCaption"]))
    story.append(sp(10))

    story.append(h2("2.3  Component Relationships"))
    story.append(body(
        "Each component depends only on the shared data models in models.py. Components "
        "do not import each other. This makes them independently testable and means "
        "you can use any subset of the pipeline without the others."
    ))
    story.append(sp(4))
    story.append(bullet("models.py defines all data classes. Every other module imports from it."))
    story.append(bullet("planner.py imports from models.py only."))
    story.append(bullet("retrieval.py imports from models.py only."))
    story.append(bullet("evidence.py imports from models.py only."))
    story.append(bullet("synthesis.py imports from models.py only."))
    story.append(bullet("verification.py imports from models.py only."))
    story.append(bullet("__init__.py re-exports everything for a clean public interface."))
    story.append(sp(6))

    story.append(h2("2.4  Extension Points"))
    ext_rows = [
        ("RetrieverBase",     "Swap MockRetriever for a vector database (FAISS, ChromaDB) or a web search API. One method: retrieve(query, top_k)."),
        ("ResearchPlanner",   "Replace rule-based decomposition with a structured-output LLM call. Same interface: plan(question) -> ResearchPlan."),
        ("ReportSynthesizer", "Replace template assembly with an LLM using the evidence set as RAG context. Same interface: synthesize(plan, evidence) -> ResearchReport."),
        ("ClaimVerifier",     "Replace keyword overlap with semantic similarity or an LLM-as-judge prompt. Same interface: verify(claim, evidence) -> VerificationResult."),
        ("EvidenceEvaluator", "Add domain-specific credibility lookup, citation counts, or peer-review flags. Same interface: evaluate_batch(evidence, query)."),
    ]
    story.append(two_col_table(ext_rows))
    story.append(PageBreak())

    # ====================================================================
    # SECTION 3 — WHY THIS PROJECT EXISTS
    # ====================================================================
    story += section_divider("3. Why This Project Exists")

    story.append(h2("3.1  The Problem"))
    story.append(body(
        "Large language models are remarkably capable at producing fluent, confident-sounding text. "
        "The problem is that fluency and accuracy are independent. A model can construct a "
        "well-written paragraph that contains fabricated statistics, cites non-existent papers, "
        "or draws conclusions that no evidence supports. When this happens in a research context "
        "-- a literature review, a due-diligence report, a competitive analysis -- the consequences "
        "can be serious."
    ))
    story.append(sp(4))
    story.append(body(
        "The specific failure modes that motivated this project are:"
    ))
    story.append(bullet("Hallucination: stating facts that are not in any source."))
    story.append(bullet("Weak citation: citing sources that exist but do not actually support the claim."))
    story.append(bullet("Missing counterevidence: presenting one side as settled when the literature disagrees."))
    story.append(bullet("Uncalibrated uncertainty: expressing confidence where evidence is thin or absent."))
    story.append(bullet("Invisible limitations: smoothing over gaps rather than naming them."))
    story.append(sp(6))

    story.append(h2("3.2  The Approach"))
    story.append(body(
        "Instead of asking a single LLM to produce a research answer in one shot, the system "
        "breaks the task into five auditable stages. Evidence is retrieved and stored before "
        "synthesis begins. Every finding is traced to a source. Claims in the final answer are "
        "checked against stored evidence. Gaps are surfaced as limitations rather than filled "
        "with speculation."
    ))
    story.append(sp(4))
    story.append(body(
        "This approach is inspired by how rigorous human researchers work: plan first, collect "
        "evidence second, synthesise third, and review before publishing."
    ))
    story.append(sp(6))

    story.append(h2("3.3  Design Goals"))
    goals = [
        ("Evidence-first",        "No claim enters the report without a corresponding evidence item."),
        ("Deterministic baseline","Every component runs without LLMs or network calls, enabling reproducible tests."),
        ("Swappable components",  "Each stage implements a clear interface. Production backends slot in without pipeline changes."),
        ("Explicit uncertainty",  "Limitations, low-credibility sources, and uncovered sub-questions appear in the report, never hidden."),
        ("Measurable quality",    "Support rate and unsupported-claim rate are computable metrics, not subjective judgements."),
        ("No over-engineering",   "Components solve their specific problem and nothing else. No premature abstractions."),
    ]
    story.append(two_col_table(goals))
    story.append(PageBreak())

    # ====================================================================
    # SECTION 4 — MODULE LOGIC
    # ====================================================================
    story += section_divider("4. Module Logic")
    story.append(body(
        "This section walks through each Python file, explaining what it does, "
        "why it was written that way, and what the key design decisions are."
    ))

    # -- models.py --
    story.append(sp(10))
    story.append(h2("4.1  models.py  --  Core Data Models"))
    story.append(hr(CODE_BORDER, 0.5))
    story.append(body(
        "This file defines every data structure used by the pipeline. No logic lives here -- "
        "only shapes. All other modules import from this file, making it the single source of "
        "truth for what data looks like as it flows through the system."
    ))
    story.append(sp(6))
    story.append(h3("Key classes"))
    models = [
        ("EvidenceType (Enum)",       "Eight categories of source quality, from academic_paper (most credible) to unknown (least). Used as a lookup key in evidence scoring."),
        ("VerificationStatus (Enum)", "Five possible outcomes for a claim check. Drives the verification summary statistics."),
        ("ResearchQuestion",          "Frozen dataclass (immutable). Holds the user's question and optional domain. Frozen because it is a value object -- it should never change."),
        ("SubQuestion",               "Mutable dataclass. Holds one of the five sub-questions plus its required evidence types and verification criteria. Mutable because the planner builds it incrementally."),
        ("ResearchPlan",              "Aggregates a list of SubQuestions, assumptions, and a scope note. This is the blueprint the retriever and synthesiser both read."),
        ("SourceMetadata",            "Frozen dataclass. Provenance data for one evidence item: title, URL, author, date, type, domain. Frozen because source facts should not be altered after retrieval."),
        ("EvidenceScore",             "Five float fields (0-1 each) plus a computed composite property. The composite weights are 35/25/15/15/10 for relevance/credibility/freshness/specificity/independence."),
        ("Evidence",                  "Mutable. Holds the text, source metadata, sub-question index, and an optional EvidenceScore. Mutable because the score is attached in a second pass."),
        ("Claim",                     "Frozen. One atomic factual statement extracted from the report. Marked is_quantitative=True if it contains numbers or percentage language."),
        ("VerificationResult",        "Mutable. The outcome of verifying one Claim: status, supporting evidence IDs, confidence float, and a plain-English note."),
        ("VerificationSummary",       "Aggregate verification statistics. Computed properties support_rate and unsupported_rate turn raw counts into meaningful metrics."),
        ("ResearchReport",            "The final output object. Contains summary, findings, limitations, citations, evidence_used, and an optional VerificationSummary."),
    ]
    story.append(two_col_table(models))
    story.append(sp(8))
    story.append(h3("Why dataclasses and not Pydantic?"))
    story.append(body(
        "Dataclasses are in the Python standard library -- no extra dependency needed. "
        "The models only need structured storage and optional immutability, both of which "
        "dataclasses handle well. The interface is Pydantic-compatible: swapping is a "
        "one-line change per class if runtime validation becomes necessary."
    ))

    # -- planner.py --
    story.append(sp(14))
    story.append(h2("4.2  planner.py  --  Research Planner"))
    story.append(hr(CODE_BORDER, 0.5))
    story.append(body(
        "The planner takes a ResearchQuestion and returns a ResearchPlan with exactly five "
        "sub-questions. Each sub-question maps to a known failure mode of naive LLM research."
    ))
    story.append(sp(6))
    story.append(h3("The five sub-questions"))
    sq = [
        ("#1: Baseline",          "What is the current state of knowledge? Ensures the answer starts from established facts."),
        ("#2: Supporting evidence","What are the strongest arguments in favour? Prevents the system from ignoring pro evidence."),
        ("#3: Counterarguments",   "What are the known limitations or contradictions? Prevents one-sided synthesis."),
        ("#4: Citation coverage",  "Which claims require direct citation? Identifies the highest-stakes assertions."),
        ("#5: Gaps and uncertainty","What remains unknown? Surfaces honest uncertainty instead of filling gaps with speculation."),
    ]
    story.append(two_col_table(sq))
    story.append(sp(6))
    story.append(h3("Domain hints"))
    story.append(body(
        "If the ResearchQuestion includes a domain (e.g. 'technical', 'market', 'policy'), "
        "the planner looks up the appropriate evidence types from a lookup table and includes "
        "them in each sub-question's required_evidence_types list. This guides the retriever "
        "and is used to flag when the wrong type of source was retrieved."
    ))
    story.append(sp(4))
    story.append(h3("Production upgrade path"))
    story.append(body(
        "The rule-based template is deterministic and testable, which is the priority for "
        "a portfolio baseline. In production, ResearchPlanner.plan() would call an LLM with "
        "a structured-output schema matching ResearchPlan. The rest of the pipeline sees "
        "no difference."
    ))

    # -- retrieval.py --
    story.append(sp(14))
    story.append(h2("4.3  retrieval.py  --  Retrieval Layer"))
    story.append(hr(CODE_BORDER, 0.5))
    story.append(body(
        "This file defines the retrieval interface and provides a mock implementation with "
        "eight documents stored in memory. The interface is an abstract base class so any "
        "backend can be plugged in later."
    ))
    story.append(sp(6))
    story.append(h3("RetrieverBase (abstract)"))
    story.append(body(
        "Defines one method: retrieve(query: str, top_k: int) -> list[Evidence]. "
        "Any class that inherits from RetrieverBase and implements retrieve() is a valid "
        "retriever. This is how you would connect to a vector database, Elasticsearch, "
        "or a web search API."
    ))
    story.append(sp(4))
    story.append(h3("MockRetriever"))
    story.append(body(
        "Stores eight documents covering LLM reliability, RAG, hallucination, chain-of-thought, "
        "and AI adoption. Retrieval uses keyword overlap: it splits the query into tokens, "
        "computes the geometric-mean-normalised intersection with each document's keyword list, "
        "and returns the top_k non-zero matches."
    ))
    story.append(sp(4))
    story.append(h3("Scoring formula"))
    story.append(code("overlap = |query_tokens & doc_keywords| / sqrt(|query_tokens| * |doc_keywords|)"))
    story.append(sp(2))
    story.append(body(
        "This normalisation (similar to the Dice coefficient divided by sqrt) rewards documents "
        "whose entire keyword set is matched, not just those with many keywords overall."
    ))
    story.append(sp(4))
    story.append(h3("Important note"))
    story.append(body(
        "The retriever does NOT attach a score to Evidence. That is the responsibility of "
        "EvidenceEvaluator. Keeping retrieval and scoring separate means you can change the "
        "scoring logic without touching the retriever."
    ))

    # -- evidence.py --
    story.append(sp(14))
    story.append(h2("4.4  evidence.py  --  Evidence Evaluator"))
    story.append(hr(CODE_BORDER, 0.5))
    story.append(body(
        "The EvidenceEvaluator assigns a five-dimension EvidenceScore to each retrieved "
        "Evidence item. The weighted composite is then used by the synthesiser to decide "
        "what makes it into the final report."
    ))
    story.append(sp(6))
    story.append(h3("Scoring dimensions"))
    score_rows = [
        ("Relevance",    "35%", "Keyword overlap between evidence text and the query",      "How directly does this evidence answer the question?"),
        ("Credibility",  "25%", "Lookup table by EvidenceType",                             "How trustworthy is the source type? Academic papers score 0.90, news articles 0.55."),
        ("Freshness",    "15%", "Linear decay from pub date over configurable horizon",     "How recent is the evidence? Decays to 0.0 at the horizon (default: 5 years)."),
        ("Specificity",  "15%", "Numeric character density + quantitative language hits",   "Does the evidence contain concrete data (numbers, percentages, ratios)?"),
        ("Independence", "10%", "Source-domain diversity relative to all evidence",         "Is this source from a different domain than most others in the set?"),
    ]
    story.append(score_table(score_rows))
    story.append(Paragraph("Table 2: Five scoring dimensions, their weights, methods, and meaning.", S["MyCaption"]))
    story.append(sp(8))
    story.append(h3("Composite threshold"))
    story.append(body(
        "Evidence with composite < 0.30 is excluded from the report by the synthesiser. "
        "This is a conservative threshold. It removes only items that score poorly on "
        "most dimensions simultaneously, such as an old news article with no numeric data "
        "that barely matches the query."
    ))
    story.append(sp(4))
    story.append(h3("Independence scoring detail"))
    story.append(body(
        "Independence penalises over-represented domains. If four of five evidence items "
        "come from the 'technical' domain, each of those four receives a lower independence "
        "score. This discourages a report grounded entirely in one type of source."
    ))

    # -- synthesis.py --
    story.append(sp(14))
    story.append(h2("4.5  synthesis.py  --  Report Synthesiser"))
    story.append(hr(CODE_BORDER, 0.5))
    story.append(body(
        "The synthesiser reads the ResearchPlan and the scored evidence list and builds a "
        "ResearchReport. It assigns findings per sub-question, deduplicates citations, and "
        "flags limitations."
    ))
    story.append(sp(6))
    story.append(h3("Findings logic"))
    story.append(body(
        "For each sub-question in the plan, the synthesiser finds all evidence items whose "
        "subquestion_index matches. It picks the highest-composite item and formats it as "
        "a finding. If no sub-question attribution is set (all items have index 0), it falls "
        "back to the top three items overall."
    ))
    story.append(sp(4))
    story.append(h3("Citation deduplication"))
    story.append(body(
        "Multiple evidence items from the same source_id produce exactly one CitationEntry. "
        "This mirrors academic citation practice and avoids inflating the apparent source count."
    ))
    story.append(sp(4))
    story.append(h3("Limitations logic"))
    story.append(body(
        "Three automatic limitations are generated: (1) any sub-question not covered by "
        "evidence, (2) evidence items with credibility < 0.65, (3) a breadth warning "
        "if fewer than three items were used. These appear verbatim in the report."
    ))
    story.append(sp(4))
    story.append(h3("Production upgrade path"))
    story.append(body(
        "In production, the synthesiser calls an LLM with the evidence set as a RAG context "
        "window and a structured-output schema for ResearchReport. The LLM is constrained to "
        "cite only sources in evidence_used. The interface is identical."
    ))

    # -- verification.py --
    story.append(sp(14))
    story.append(h2("4.6  verification.py  --  Claim Verifier"))
    story.append(hr(CODE_BORDER, 0.5))
    story.append(body(
        "The verification module extracts atomic claims from the report and checks each one "
        "against the stored evidence. This is the final quality gate before the report is "
        "considered complete."
    ))
    story.append(sp(6))
    story.append(h3("ClaimExtractor"))
    story.append(body(
        "Splits the report text on sentence boundaries (periods) and discards fragments "
        "shorter than 20 characters. Each sentence becomes a Claim. The is_quantitative "
        "flag is set if the sentence contains digits or quantitative language."
    ))
    story.append(sp(4))
    story.append(h3("ClaimVerifier"))
    story.append(body(
        "For each claim, it tokenises the claim text and each evidence text, then computes "
        "the overlap ratio. The ratio is compared to two thresholds to assign a status."
    ))
    story.append(sp(4))
    story.append(status_table([
        ("SUPPORTED",           "overlap >= 0.40", "Strong keyword match. Claim is grounded in evidence."),
        ("PARTIALLY_SUPPORTED", "overlap >= 0.15", "Weak or indirect match. Some shared vocabulary but not a direct source."),
        ("UNSUPPORTED",         "overlap < 0.15",  "No matching evidence found. Claim needs additional sourcing."),
        ("CONTRADICTED",        "(reserved)",      "For future use with semantic contradiction detection."),
    ]))
    story.append(Paragraph("Table 3: Verification thresholds and their meanings.", S["MyCaption"]))
    story.append(sp(6))
    story.append(h3("verify_report()"))
    story.append(body(
        "The convenience method that runs the full verification loop: extract all claims "
        "from the report's executive summary and findings, verify each one, and return a "
        "VerificationSummary with aggregate counts and derived metrics."
    ))
    story.append(PageBreak())

    # ====================================================================
    # SECTION 5 — CONCLUSIONS
    # ====================================================================
    story += section_divider("5. Conclusions")

    story.append(h2("5.1  What the System Demonstrates"))
    story.append(body(
        "The Research Orchestrator Agent is a complete, working implementation of a "
        "principled approach to reliable AI research. Every stage of the pipeline is "
        "grounded in a clear engineering rationale:"
    ))
    story.append(sp(4))
    conclusions = [
        ("Planning separates intent from execution",
         "By fixing the sub-questions before retrieval begins, the system cannot "
         "retroactively adjust what it was looking for. This mirrors rigorous research methodology."),
        ("Evidence is first-class",
         "Evidence is not an afterthought. It is retrieved, stored, and scored before "
         "a single word of the report is written. Every finding traces to an evidence ID."),
        ("Quality is multi-dimensional",
         "A single relevance score would miss sources that are relevant but outdated, "
         "or fresh but not specific. Five dimensions catch failure modes that one cannot."),
        ("Uncertainty is explicit",
         "Limitations are generated automatically. An empty limitations section is only "
         "possible if all sub-questions are covered by high-credibility evidence."),
        ("Verification closes the loop",
         "Checking the final answer against stored evidence is the step most systems skip. "
         "The unsupported_rate metric makes hallucination measurable."),
    ]
    story.append(two_col_table(conclusions))
    story.append(sp(10))

    story.append(h2("5.2  What Comes Next"))
    story.append(body(
        "The current system is a deterministic baseline -- a skeleton that proves the "
        "architecture before adding inference costs. The natural next steps are:"
    ))
    story.append(sp(4))
    next_steps = [
        ("LLM-backed planner",
         "Replace the rule-based template with a structured-output LLM call. "
         "The ResearchPlan schema stays identical so nothing downstream changes."),
        ("Semantic retrieval",
         "Integrate sentence embeddings and a vector store. Keyword overlap "
         "misses paraphrases; semantic search captures meaning."),
        ("LLM synthesis",
         "Use the evidence list as a RAG context window. Constrain citations "
         "to evidence_used to prevent the model from inventing sources."),
        ("LLM-as-judge verification",
         "Replace keyword overlap with an entailment prompt. This catches "
         "semantic contradictions that keyword matching cannot."),
        ("Eval benchmark",
         "A labelled dataset of (question, ground_truth_claims, expected_citations) "
         "for regression testing the pipeline end-to-end as components are upgraded."),
        ("Citation precision / recall",
         "Compute how many cited sources actually support their claims (precision) "
         "and how many major claims are cited at all (recall)."),
    ]
    story.append(two_col_table(next_steps))
    story.append(sp(10))

    story.append(h2("5.3  Portfolio Positioning"))
    story.append(body(
        "This project is designed to demonstrate Staff AI Engineer-level judgment: "
        "knowing which problems to solve at which stage, how to separate concerns, "
        "how to make quality measurable, and how to build a system that can grow into "
        "a production-grade research tool without being rewritten. The deterministic "
        "baseline is not a simplification -- it is a deliberate choice that makes "
        "every stage independently testable and auditable before inference costs are introduced."
    ))

    doc.build(story)
    return path


# ===========================================================================
# PDF 2 — REVERSE ENGINEERING GUIDE
# ===========================================================================

def build_pdf2():
    doc, path = _make_doc(
        "research_orchestrator_reverse_engineering.pdf",
        "Reverse Engineering Guide"
    )
    story = []

    # ---- Cover ----
    story += cover_block(
        doc,
        "Research Orchestrator Agent",
        "Reverse Engineering Guide",
        "A bottom-up walkthrough of the codebase: how to read the project, "
        "trace data through the code, understand each class and function, "
        "and know how everything connects."
    )

    # ---- TOC ----
    story += [h1("Contents"), hr()]
    toc = [
        ("1", "Project Structure",          "Files, folders, and what each one does"),
        ("2", "Entry Points",               "Where to start reading the code"),
        ("3", "Data Shapes in Motion",      "What objects look like at each stage"),
        ("4", "Code Walk-Through",          "Following one query from start to finish"),
        ("5", "Class and Function Reference","Every public class and method explained"),
        ("6", "Key Patterns",               "Design patterns and idioms used in the project"),
        ("7", "How to Extend the System",   "Adding your own retriever, scorer, or verifier"),
    ]
    for num, title, desc in toc:
        story.append(Paragraph(f"<b>{num}. {title}</b> &mdash; <i>{desc}</i>", S["MyTOCEntry"]))
        story.append(sp(2))
    story.append(PageBreak())

    # ====================================================================
    # SECTION 1 — PROJECT STRUCTURE
    # ====================================================================
    story += section_divider("1. Project Structure")
    story.append(body(
        "Here is every file in the repository and what it is responsible for. "
        "Reading this first gives you a map before you dive into individual files."
    ))
    story.append(sp(6))

    tree_lines = [
        "research-orchestrator-agent/",
        "  src/",
        "    research_agent/",
        "      __init__.py          Public API re-exports. Start here for imports.",
        "      models.py            ALL data classes. Every pipeline stage uses this.",
        "      planner.py           ResearchPlanner class.",
        "      retrieval.py         RetrieverBase ABC + MockRetriever implementation.",
        "      evidence.py          EvidenceEvaluator class.",
        "      synthesis.py         ReportSynthesizer class.",
        "      verification.py      ClaimExtractor + ClaimVerifier classes.",
        "  tests/",
        "    test_research_workflow.py  44 deterministic pytest tests.",
        "  docs/",
        "    architecture.md        System design reference.",
        "    implementation_notes.md  Detailed design decisions.",
        "    eval_framework.md      Evaluation metrics and rubric.",
        "    project_description.md  One-paragraph positioning statement.",
        "  pyproject.toml           Project config, dev dependencies, test config.",
        "  README.md                Quick-start, pipeline diagram, roadmap.",
        "  .gitignore",
    ]
    for line in tree_lines:
        story.append(code(line))
    story.append(Paragraph("Figure 2: Full repository tree with role annotations.", S["MyCaption"]))
    story.append(sp(10))

    story.append(h2("1.1  Dependency Direction"))
    story.append(body(
        "The import graph flows in one direction. Nothing imports from tests. "
        "Nothing in the pipeline imports from another pipeline module. "
        "Everything imports from models.py."
    ))
    story.append(sp(4))
    dep_lines = [
        "models.py",
        "    ^      ^      ^      ^      ^      ^",
        "    |      |      |      |      |      |",
        " planner  retrieval  evidence  synthesis  verification  __init__",
    ]
    for line in dep_lines:
        story.append(code(line))
    story.append(Paragraph("Figure 3: Dependency graph -- arrows point to the module being imported.", S["MyCaption"]))
    story.append(PageBreak())

    # ====================================================================
    # SECTION 2 — ENTRY POINTS
    # ====================================================================
    story += section_divider("2. Entry Points")
    story.append(body(
        "There are two natural entry points depending on what you want to do."
    ))
    story.append(sp(6))

    story.append(h2("2.1  Running the Full Pipeline (user entry point)"))
    story.append(body("Import everything from the package and chain the five stages:"))
    story.append(sp(4))
    usage = [
        "from research_agent import (",
        "    ResearchQuestion, ResearchPlanner, MockRetriever,",
        "    EvidenceEvaluator, ReportSynthesizer, ClaimVerifier,",
        ")",
        "",
        "question = ResearchQuestion(",
        "    'How reliable are LLM agents?',",
        "    domain='technical'",
        ")",
        "",
        "plan    = ResearchPlanner().plan(question)",
        "raw     = MockRetriever().retrieve(question.question, top_k=5)",
        "scored  = EvidenceEvaluator().evaluate_batch(raw, question.question)",
        "report  = ReportSynthesizer().synthesize(plan, scored)",
        "summary = ClaimVerifier().verify_report(report)",
        "",
        "print(report.executive_summary)",
        "print(f'Support rate: {summary.support_rate:.0%}')",
        "print(f'Unsupported claims: {summary.unsupported}')",
    ]
    for line in usage:
        story.append(code(line if line else " "))
    story.append(Paragraph("Code 1: Minimal end-to-end usage.", S["MyCaption"]))
    story.append(sp(10))

    story.append(h2("2.2  Reading the Code (developer entry point)"))
    story.append(body("Recommended reading order if you want to understand the codebase:"))
    story.append(sp(4))
    read_order = [
        ("1. models.py",       "Read all data classes first. Every other file makes sense once you know the shapes."),
        ("2. planner.py",      "Simple class, no dependencies. Good warm-up for the pattern the whole project uses."),
        ("3. retrieval.py",    "Read RetrieverBase (3 lines), then MockRetriever. Introduces the ABC pattern."),
        ("4. evidence.py",     "Read the class docstring and the dimension methods. Introduces the scoring logic."),
        ("5. synthesis.py",    "Read synthesize() first, then its helpers. Introduces the report assembly logic."),
        ("6. verification.py", "Read verify_report(), then verify(), then the helpers. Closes the loop."),
        ("7. __init__.py",     "A flat list of re-exports. Confirms what the public API is."),
        ("8. tests/",          "Read TestEndToEndPipeline last -- it shows the whole pipeline in five lines."),
    ]
    story.append(two_col_table(read_order))
    story.append(PageBreak())

    # ====================================================================
    # SECTION 3 — DATA SHAPES IN MOTION
    # ====================================================================
    story += section_divider("3. Data Shapes in Motion")
    story.append(body(
        "This section shows what a real object looks like at each stage of the pipeline. "
        "Reading these examples helps you understand what gets created, passed, and transformed."
    ))
    story.append(sp(8))

    story.append(h2("3.1  After Stage 1: ResearchQuestion -> ResearchPlan"))
    story.append(code("ResearchQuestion("))
    story.append(code("    question='How reliable are LLM agents?',"))
    story.append(code("    domain='technical'"))
    story.append(code(")"))
    story.append(sp(4))
    story.append(body("After ResearchPlanner.plan() is called, you get:"))
    story.append(sp(2))
    story.append(code("ResearchPlan("))
    story.append(code("    question='How reliable are LLM agents?',"))
    story.append(code("    subquestions=["))
    story.append(code("        SubQuestion("))
    story.append(code("            question='What is the current state of knowledge on: ...',"))
    story.append(code("            rationale='Establish the factual baseline...',"))
    story.append(code("            required_evidence_types=[TECHNICAL_DOCUMENTATION, ACADEMIC_PAPER],"))
    story.append(code("            verification_criteria=['At least two independent sources...'],"))
    story.append(code("        ),"))
    story.append(code("        # ... 4 more SubQuestion objects"))
    story.append(code("    ],"))
    story.append(code("    assumptions=['The question is researchable...', ...],"))
    story.append(code("    scope_notes='Research is scoped to answering: ...'"))
    story.append(code(")"))
    story.append(Paragraph("Code 2: ResearchPlan shape after planning stage.", S["MyCaption"]))
    story.append(sp(10))

    story.append(h2("3.2  After Stage 2: Query -> list[Evidence] (unscored)"))
    story.append(code("# MockRetriever returns Evidence objects with score=None"))
    story.append(code("Evidence("))
    story.append(code("    source_id='arxiv-2301-001',"))
    story.append(code("    text='LLM-based agents exhibit high variance in reliability...',"))
    story.append(code("    source=SourceMetadata("))
    story.append(code("        source_id='arxiv-2301-001',"))
    story.append(code("        title='Evaluating Reliability of LLM Agents',"))
    story.append(code("        evidence_type=EvidenceType.ACADEMIC_PAPER,"))
    story.append(code("        published_date=datetime(2023, 1, 15),"))
    story.append(code("        domain='technical',"))
    story.append(code("    ),"))
    story.append(code("    subquestion_index=0,"))
    story.append(code("    score=None    # <-- not yet scored"))
    story.append(code(")"))
    story.append(Paragraph("Code 3: Evidence object immediately after retrieval.", S["MyCaption"]))
    story.append(sp(10))

    story.append(h2("3.3  After Stage 3: Evidence with EvidenceScore attached"))
    story.append(code("# Same Evidence object, now with score filled in"))
    story.append(code("Evidence("))
    story.append(code("    source_id='arxiv-2301-001',"))
    story.append(code("    text='LLM-based agents exhibit high variance...',"))
    story.append(code("    source=SourceMetadata(...),"))
    story.append(code("    score=EvidenceScore("))
    story.append(code("        relevance=0.714,     # 5 of 7 query tokens matched"))
    story.append(code("        credibility=0.900,   # academic_paper lookup"))
    story.append(code("        freshness=0.643,     # published ~2.3 years ago"))
    story.append(code("        specificity=0.420,   # contains '18%'"))
    story.append(code("        independence=0.600,  # 5 of 6 sources from 'technical'"))
    story.append(code("        # composite = 0.714*0.35 + 0.90*0.25 + ... = 0.701"))
    story.append(code("    )"))
    story.append(code(")"))
    story.append(Paragraph("Code 4: Evidence object after EvidenceEvaluator.evaluate().", S["MyCaption"]))
    story.append(sp(10))

    story.append(h2("3.4  After Stage 4: ResearchReport"))
    story.append(code("ResearchReport("))
    story.append(code("    question='How reliable are LLM agents?',"))
    story.append(code("    executive_summary='Research into ... produced 3 finding(s) grounded in 4 source(s)...',"))
    story.append(code("    findings=["))
    story.append(code("        '[What is the current state...] -- Evaluating Reliability...: LLM-based agents...',"))
    story.append(code("        '[What are the strongest arguments...] -- RAG: Retrieval-Augmented...: RAG outperforms...',"))
    story.append(code("        '...',"))
    story.append(code("    ],"))
    story.append(code("    limitations=['No evidence found for 2 subquestion(s): ...'],"))
    story.append(code("    citations=["))
    story.append(code("        CitationEntry(source_id='arxiv-2301-001', source_title='Evaluating Reliability...', ...),"))
    story.append(code("        CitationEntry(source_id='arxiv-2307-002', source_title='RAG: Retrieval-Augmented...', ...),"))
    story.append(code("    ],"))
    story.append(code("    evidence_used=[Evidence(...), Evidence(...), ...]"))
    story.append(code(")"))
    story.append(Paragraph("Code 5: ResearchReport shape after synthesis.", S["MyCaption"]))
    story.append(sp(10))

    story.append(h2("3.5  After Stage 5: VerificationSummary"))
    story.append(code("VerificationSummary("))
    story.append(code("    total_claims=8,"))
    story.append(code("    supported=4,"))
    story.append(code("    partially_supported=2,"))
    story.append(code("    unsupported=2,"))
    story.append(code("    contradicted=0,"))
    story.append(code("    results=[VerificationResult(...), ...],"))
    story.append(code("    # Computed properties:"))
    story.append(code("    # support_rate     = (4 + 2*0.5) / 8 = 0.625"))
    story.append(code("    # unsupported_rate = 2 / 8 = 0.25"))
    story.append(code(")"))
    story.append(Paragraph("Code 6: VerificationSummary shape after verification.", S["MyCaption"]))
    story.append(PageBreak())

    # ====================================================================
    # SECTION 4 — CODE WALK-THROUGH
    # ====================================================================
    story += section_divider("4. Code Walk-Through")
    story.append(body(
        "This section follows a single query through the code, line by line, so you can "
        "see exactly which functions are called and in what order."
    ))
    story.append(sp(6))

    story.append(h2("4.1  Step 1: Creating the Question"))
    story.append(code("question = ResearchQuestion('How reliable are LLM agents?', domain='technical')"))
    story.append(sp(4))
    story.append(body(
        "ResearchQuestion is a frozen dataclass. Calling it creates an immutable object "
        "with two fields. The domain='technical' hint will influence which evidence types "
        "the planner requests."
    ))

    story.append(sp(10))
    story.append(h2("4.2  Step 2: Planning"))
    story.append(code("plan = ResearchPlanner().plan(question)"))
    story.append(sp(4))
    story.append(body("Inside ResearchPlanner.plan():"))
    story.append(sp(2))
    story.append(bullet("_decompose(question) is called. It reads question.domain, looks up 'technical' in _DOMAIN_EVIDENCE_HINTS, and gets [TECHNICAL_DOCUMENTATION, ACADEMIC_PAPER]."))
    story.append(bullet("Five SubQuestion objects are built. Each gets the domain evidence types assigned to required_evidence_types."))
    story.append(bullet("_infer_assumptions() returns three standard assumptions."))
    story.append(bullet("_scope_note() formats a scope sentence including the domain."))
    story.append(bullet("A ResearchPlan is returned with all of the above."))

    story.append(sp(10))
    story.append(h2("4.3  Step 3: Retrieval"))
    story.append(code("raw = MockRetriever().retrieve(question.question, top_k=5)"))
    story.append(sp(4))
    story.append(body("Inside MockRetriever.retrieve():"))
    story.append(sp(2))
    story.append(bullet("_tokenize('How reliable are LLM agents?') returns {'how', 'reliable', 'are', 'llm', 'agents'}."))
    story.append(bullet("For each of the 8 corpus documents, _keyword_overlap() computes the normalised intersection with doc.keywords."))
    story.append(bullet("Documents with score > 0.0 are collected and sorted descending."))
    story.append(bullet("The top 5 are converted to Evidence objects via _to_evidence(). score=None on all of them."))

    story.append(sp(10))
    story.append(h2("4.4  Step 4: Scoring"))
    story.append(code("scored = EvidenceEvaluator().evaluate_batch(raw, question.question)"))
    story.append(sp(4))
    story.append(body("Inside EvidenceEvaluator.evaluate_batch():"))
    story.append(sp(2))
    story.append(bullet("For each Evidence item, evaluate(ev, query, all_evidence) is called."))
    story.append(bullet("_relevance(): tokenises query, counts matches in evidence text, divides by query length."))
    story.append(bullet("_credibility(): looks up ev.source.evidence_type in _TYPE_CREDIBILITY table."))
    story.append(bullet("_freshness(): computes (now - published_date).days / 365.25, applies linear decay."))
    story.append(bullet("_specificity(): counts digits and quantitative keywords in ev.text."))
    story.append(bullet("_independence(): counts how many of all 5 evidence items share the same domain."))
    story.append(bullet("An EvidenceScore is created and assigned to ev.score. The same ev object is returned."))

    story.append(sp(10))
    story.append(h2("4.5  Step 5: Synthesis"))
    story.append(code("report = ReportSynthesizer().synthesize(plan, scored)"))
    story.append(sp(4))
    story.append(body("Inside ReportSynthesizer.synthesize():"))
    story.append(sp(2))
    story.append(bullet("Filters out evidence with composite < 0.30. Result stored as 'usable'."))
    story.append(bullet("_build_findings(): iterates plan.subquestions with index i. Finds all usable items where ev.subquestion_index == i. Picks the max-composite item and formats as a finding string."))
    story.append(bullet("_build_citations(): iterates usable evidence, deduplicates by source_id, creates CitationEntry for each unique source."))
    story.append(bullet("_build_limitations(): checks for uncovered sub-question indices, low-credibility items, and small evidence count."))
    story.append(bullet("_executive_summary(): formats a one-sentence summary with finding count and source count."))
    story.append(bullet("Returns a ResearchReport with all of the above."))

    story.append(sp(10))
    story.append(h2("4.6  Step 6: Verification"))
    story.append(code("summary = ClaimVerifier().verify_report(report)"))
    story.append(sp(4))
    story.append(body("Inside ClaimVerifier.verify_report():"))
    story.append(sp(2))
    story.append(bullet("Creates a ClaimExtractor() and calls extract() on report.executive_summary + findings joined."))
    story.append(bullet("ClaimExtractor.extract() splits text on '.' and filters short fragments. Returns list[Claim]."))
    story.append(bullet("For each Claim, verify(claim, report.evidence_used) is called."))
    story.append(bullet("verify() tokenises the claim and each evidence text. Computes overlap = |A & B| / min(|A|, |B|)."))
    story.append(bullet("_classify() maps the best overlap to SUPPORTED / PARTIALLY_SUPPORTED / UNSUPPORTED."))
    story.append(bullet("Counts are tallied by status, then a VerificationSummary is built and returned."))
    story.append(PageBreak())

    # ====================================================================
    # SECTION 5 — CLASS AND FUNCTION REFERENCE
    # ====================================================================
    story += section_divider("5. Class and Function Reference")
    story.append(body(
        "A quick-reference list of every public class and method, with a one-line description."
    ))
    story.append(sp(6))

    ref_rows = [
        ("models.py", ""),
        ("  ResearchQuestion",          "Frozen dataclass: question string + optional domain."),
        ("  ResearchPlan",              "Mutable dataclass: list of SubQuestions + assumptions + scope."),
        ("  SubQuestion",               "Mutable dataclass: question + rationale + evidence types + criteria."),
        ("  SourceMetadata",            "Frozen dataclass: provenance for one evidence item."),
        ("  EvidenceScore",             "Mutable dataclass: 5 float fields + composite property."),
        ("  Evidence",                  "Mutable dataclass: text + source + optional EvidenceScore."),
        ("  Claim",                     "Frozen dataclass: text + is_quantitative flag."),
        ("  VerificationResult",        "Mutable dataclass: claim + status + supporting IDs + notes."),
        ("  VerificationSummary",       "Mutable dataclass: counts + support_rate + unsupported_rate."),
        ("  CitationEntry",             "Mutable dataclass: claim text + source ID + source title + quote."),
        ("  ResearchReport",            "Mutable dataclass: summary + findings + limitations + citations + evidence."),
        ("", ""),
        ("planner.py", ""),
        ("  ResearchPlanner.plan(q)",   "Main method. Returns ResearchPlan with 5 sub-questions."),
        ("  ._decompose(q)",            "Builds the 5 SubQuestion objects. Private."),
        ("  ._domain_evidence_types(d)","Looks up domain string in hint table. Private."),
        ("  ._infer_assumptions(q)",    "Returns list of 3 standard assumptions. Private."),
        ("  ._scope_note(q)",           "Formats the scope sentence. Private."),
        ("", ""),
        ("retrieval.py", ""),
        ("  RetrieverBase",             "ABC. Defines retrieve(query, top_k) -> list[Evidence]."),
        ("  MockRetriever.retrieve(q)", "Main method. Returns top_k Evidence items by keyword overlap."),
        ("  ._tokenize(text)",          "Splits text into a set of lowercase tokens. Static."),
        ("  ._keyword_overlap(a, b)",   "Computes normalised intersection score. Static."),
        ("  ._to_evidence(doc)",        "Converts _CorpusDoc to Evidence + SourceMetadata. Static."),
        ("", ""),
        ("evidence.py", ""),
        ("  EvidenceEvaluator.evaluate(ev, q, all_ev)",  "Attaches EvidenceScore to one Evidence item (mutates)."),
        ("  .evaluate_batch(evs, q)",                   "Scores all items in a list (enables independence scoring)."),
        ("  ._relevance(ev, q)",                         "Query-text keyword overlap. Static."),
        ("  ._credibility(ev)",                          "Type-lookup table score. Static."),
        ("  ._freshness(ev)",                            "Linear decay from publication date."),
        ("  ._specificity(ev)",                          "Numeric density proxy. Static."),
        ("  ._independence(ev, all_ev)",                 "Domain-diversity penalty. Static."),
        ("", ""),
        ("synthesis.py", ""),
        ("  ReportSynthesizer.synthesize(plan, evs)", "Main method. Returns ResearchReport."),
        ("  ._build_findings(plan, evs)",              "One finding per covered sub-question."),
        ("  ._build_citations(evs)",                   "Deduplicated CitationEntry list. Static."),
        ("  ._build_limitations(plan, evs)",            "Three categories of limitations. Static."),
        ("  ._executive_summary(plan, evs, findings)", "One-sentence grounding summary. Static."),
        ("", ""),
        ("verification.py", ""),
        ("  ClaimExtractor.extract(text)",    "Sentence-splits text into list[Claim]."),
        ("  ._is_quantitative(text)",         "True if text contains digits or quant markers. Static."),
        ("  ClaimVerifier.verify(claim, evs)","Checks one Claim against evidence list."),
        ("  .verify_report(report)",          "Full loop: extract + verify all claims in a report."),
        ("  ._tokenize(text)",                "Lowercase token set. Static."),
        ("  ._overlap(a, b)",                 "Ratio of shared tokens to smaller set. Static."),
        ("  ._classify(overlap, ids)",        "Maps overlap to VerificationStatus."),
        ("  ._notes(status, ids)",            "Plain-English explanation of verdict. Static."),
    ]

    data = []
    for name, desc in ref_rows:
        if desc == "":
            if name == "":
                continue
            # Section header row
            data.append([
                Paragraph(f"<b>{name}</b>", ParagraphStyle("refh", fontName="Helvetica-Bold",
                          fontSize=10, textColor=WHITE)),
                Paragraph("", S["MyBody"]),
            ])
        else:
            data.append([
                Paragraph(name, S["MyCode"]),
                Paragraph(desc, S["MyBody"]),
            ])

    widths = (6.5*cm, 10*cm)
    t = Table(data, colWidths=widths)

    style = [
        ("VALIGN",        (0,0),(-1,-1),"TOP"),
        ("LEFTPADDING",   (0,0),(-1,-1),6),
        ("RIGHTPADDING",  (0,0),(-1,-1),6),
        ("TOPPADDING",    (0,0),(-1,-1),4),
        ("BOTTOMPADDING", (0,0),(-1,-1),4),
        ("GRID",          (0,0),(-1,-1),0.3,CODE_BORDER),
    ]
    # Highlight section header rows
    header_indices = [i for i, (n, d) in enumerate(ref_rows) if n != "" and d == ""]
    for idx in header_indices:
        row_idx = sum(1 for n, d in ref_rows[:idx+1] if not (n == "" and d == "")) - 1
        # Recompute which row in the table this is
    # Simpler: mark every row where name ends in ".py" or is a module name
    trow = 0
    for name, desc in ref_rows:
        if name == "" and desc == "":
            continue
        if desc == "":
            style.append(("BACKGROUND", (0,trow),(1,trow), NAVY))
            style.append(("SPAN", (0,trow),(1,trow)))
        elif trow % 2 == 0:
            style.append(("BACKGROUND", (0,trow),(1,trow), CODE_BG))
        trow += 1

    t.setStyle(TableStyle(style))
    story.append(t)
    story.append(PageBreak())

    # ====================================================================
    # SECTION 6 — KEY PATTERNS
    # ====================================================================
    story += section_divider("6. Key Patterns")
    story.append(body(
        "Understanding the design patterns used in this project helps you read "
        "the code faster and contributes to extending it consistently."
    ))
    story.append(sp(6))

    story.append(h2("6.1  Abstract Base Class (ABC) for Swap Points"))
    story.append(body(
        "RetrieverBase is defined as an ABC with one abstract method: retrieve(). "
        "Any class that subclasses RetrieverBase and implements retrieve() is a valid "
        "retriever. The pipeline calls retrieve() without knowing or caring which "
        "implementation is behind it."
    ))
    story.append(sp(4))
    story.append(code("class RetrieverBase(ABC):"))
    story.append(code("    @abstractmethod"))
    story.append(code("    def retrieve(self, query: str, top_k: int = 5) -> list[Evidence]: ..."))
    story.append(sp(4))
    story.append(body(
        "This pattern is used for the retriever today. The same pattern is intended for "
        "ResearchPlanner, ReportSynthesizer, and ClaimVerifier when LLM backends are added."
    ))
    story.append(sp(8))

    story.append(h2("6.2  Frozen Dataclass for Value Objects"))
    story.append(body(
        "ResearchQuestion and SourceMetadata are frozen dataclasses "
        "(frozen=True). This means their fields cannot be changed after construction. "
        "Using frozen=True makes the intent explicit: these are value objects, not mutable "
        "state containers. They can also be used as dictionary keys or in sets."
    ))
    story.append(sp(4))
    story.append(code("@dataclass(frozen=True)"))
    story.append(code("class ResearchQuestion:"))
    story.append(code("    question: str"))
    story.append(code("    domain: Optional[str] = None"))
    story.append(sp(8))

    story.append(h2("6.3  Mutate-and-Return for Pipeline Objects"))
    story.append(body(
        "EvidenceEvaluator.evaluate() mutates the Evidence object in place (sets ev.score) "
        "and then returns the same object. This allows chaining but avoids the overhead "
        "of copying large evidence objects. The trade-off is that callers must be aware "
        "that the passed object is changed."
    ))
    story.append(sp(4))
    story.append(code("def evaluate(self, evidence: Evidence, ...) -> Evidence:"))
    story.append(code("    evidence.score = EvidenceScore(...)  # mutates in place"))
    story.append(code("    return evidence                       # same object returned"))
    story.append(sp(8))

    story.append(h2("6.4  Lookup Table for Credibility"))
    story.append(body(
        "Instead of encoding credibility logic in an if/elif chain, the credibility "
        "dimension uses a module-level dictionary keyed by EvidenceType. This makes "
        "adding a new source type a one-line change and keeps the scoring method small."
    ))
    story.append(sp(4))
    story.append(code("_TYPE_CREDIBILITY: dict[EvidenceType, float] = {"))
    story.append(code("    EvidenceType.ACADEMIC_PAPER: 0.90,"))
    story.append(code("    EvidenceType.NEWS_ARTICLE:   0.55,"))
    story.append(code("    ..."))
    story.append(code("}"))
    story.append(sp(8))

    story.append(h2("6.5  Composite Property for Derived Metrics"))
    story.append(body(
        "EvidenceScore.composite and VerificationSummary.support_rate are Python "
        "properties that compute their value from stored fields. They are never stored "
        "directly. This means the value is always consistent with the underlying data "
        "and does not need to be updated when the data changes."
    ))
    story.append(sp(4))
    story.append(code("@property"))
    story.append(code("def composite(self) -> float:"))
    story.append(code("    return ("))
    story.append(code("        self.relevance * 0.35 + self.credibility * 0.25"))
    story.append(code("        + self.freshness * 0.15 + self.specificity * 0.15"))
    story.append(code("        + self.independence * 0.10"))
    story.append(code("    )"))
    story.append(sp(8))

    story.append(h2("6.6  Single Responsibility per File"))
    story.append(body(
        "Each file contains exactly one public class (or one ABC plus one implementation). "
        "No file orchestrates the whole pipeline. This keeps files short, independently "
        "testable, and easy to replace. The test file mirrors this: one test class per "
        "module, plus a separate integration class."
    ))
    story.append(PageBreak())

    # ====================================================================
    # SECTION 7 — HOW TO EXTEND
    # ====================================================================
    story += section_divider("7. How to Extend the System")
    story.append(body(
        "This section shows the concrete steps for each type of extension. "
        "In every case, the existing pipeline code does not need to change."
    ))
    story.append(sp(6))

    story.append(h2("7.1  Adding a New Retriever"))
    story.append(body("To add a vector-store or web-search retriever:"))
    story.append(sp(4))
    story.append(code("from research_agent.retrieval import RetrieverBase"))
    story.append(code("from research_agent.models import Evidence"))
    story.append(code(""))
    story.append(code("class MyVectorRetriever(RetrieverBase):"))
    story.append(code("    def __init__(self, index_path: str):"))
    story.append(code("        self._index = load_faiss_index(index_path)"))
    story.append(code(""))
    story.append(code("    def retrieve(self, query: str, top_k: int = 5) -> list[Evidence]:"))
    story.append(code("        # embed query, search index, return Evidence objects"))
    story.append(code("        ..."))
    story.append(sp(4))
    story.append(body(
        "Then replace MockRetriever() with MyVectorRetriever(index_path) in your pipeline call. "
        "Nothing else changes."
    ))
    story.append(sp(10))

    story.append(h2("7.2  Adding a New Evidence Dimension"))
    story.append(body("To add a 'citation_count' dimension to EvidenceScore:"))
    story.append(sp(2))
    story.append(bullet("Add citation_count: float to EvidenceScore in models.py."))
    story.append(bullet("Update the composite property weights to include it."))
    story.append(bullet("Add a _citation_count() method to EvidenceEvaluator in evidence.py."))
    story.append(bullet("Call it inside evaluate()."))
    story.append(bullet("Add tests for the new dimension in test_research_workflow.py."))
    story.append(sp(10))

    story.append(h2("7.3  Replacing the Planner with an LLM"))
    story.append(body("The planner is a plain class, not an ABC. To add an LLM version:"))
    story.append(sp(4))
    story.append(code("from research_agent.models import ResearchPlan, ResearchQuestion"))
    story.append(code(""))
    story.append(code("class LLMResearchPlanner:"))
    story.append(code("    def plan(self, question: ResearchQuestion) -> ResearchPlan:"))
    story.append(code("        prompt = build_planning_prompt(question)"))
    story.append(code("        response = llm_client.structured_output(prompt, schema=ResearchPlan)"))
    story.append(code("        return response"))
    story.append(sp(4))
    story.append(body(
        "Replace ResearchPlanner() with LLMResearchPlanner() in your pipeline. "
        "The ResearchPlan it returns is identical in shape, so stages 2-5 are unchanged."
    ))
    story.append(sp(10))

    story.append(h2("7.4  Running a Specific Stage in Isolation"))
    story.append(body("You do not need to run the full pipeline to use a component:"))
    story.append(sp(4))
    story.append(code("# Score a single piece of evidence against a query"))
    story.append(code("from research_agent import EvidenceEvaluator, Evidence, SourceMetadata, EvidenceType"))
    story.append(code("from datetime import datetime, timezone"))
    story.append(code(""))
    story.append(code("ev = Evidence("))
    story.append(code("    source_id='my-doc',"))
    story.append(code("    text='LLM agents improve accuracy with chain-of-thought prompting.',"))
    story.append(code("    source=SourceMetadata("))
    story.append(code("        source_id='my-doc',"))
    story.append(code("        title='My Paper',"))
    story.append(code("        evidence_type=EvidenceType.ACADEMIC_PAPER,"))
    story.append(code("        published_date=datetime(2024, 1, 1, tzinfo=timezone.utc),"))
    story.append(code("    )"))
    story.append(code(")"))
    story.append(code(""))
    story.append(code("scored = EvidenceEvaluator().evaluate(ev, query='LLM accuracy prompting')"))
    story.append(code("print(scored.score.composite)   # e.g. 0.72"))
    story.append(sp(10))

    story.append(h2("7.5  Writing a New Test"))
    story.append(body(
        "Tests live in tests/test_research_workflow.py. Follow the pattern of the "
        "existing test helpers (_evidence(), _source(), _plan(), _good_score()) "
        "to construct minimal test objects without boilerplate. Always keep tests "
        "deterministic: no LLM calls, no network, no time-dependent behaviour "
        "(use fixed datetime objects instead of datetime.now())."
    ))
    story.append(sp(6))
    story.append(code("def test_my_new_feature():"))
    story.append(code("    ev = _evidence(text='Specific claim with 42% accuracy rate.')"))
    story.append(code("    EvidenceEvaluator().evaluate(ev, query='accuracy rate')"))
    story.append(code("    assert ev.score.specificity > 0.0   # has numeric data"))
    story.append(code("    assert ev.score.composite > 0.30    # above inclusion threshold"))

    doc.build(story)
    return path


# ===========================================================================
# Main
# ===========================================================================

if __name__ == "__main__":
    p1 = build_pdf1()
    print(f"Created: {p1}")
    p2 = build_pdf2()
    print(f"Created: {p2}")
    print("Done.")

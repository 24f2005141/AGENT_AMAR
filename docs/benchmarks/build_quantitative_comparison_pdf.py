from __future__ import annotations

import json
import math
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics
from reportlab.platypus import (
    Flowable,
    KeepTogether,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


ROOT = Path(__file__).resolve().parents[2]
BENCH = ROOT / "docs" / "benchmarks"
OUTPUT = ROOT / "output" / "pdf" / "AGENT_AMAR_QUANTITATIVE_MODEL_ARCHITECTURE_COMPARISON.pdf"

NAVY = colors.HexColor("#14213D")
BLUE = colors.HexColor("#1E5AA8")
CYAN = colors.HexColor("#2A9D8F")
ORANGE = colors.HexColor("#E07A27")
RED = colors.HexColor("#B23A48")
PURPLE = colors.HexColor("#6F4AB6")
INK = colors.HexColor("#202833")
MUTED = colors.HexColor("#5A6673")
PALE_BLUE = colors.HexColor("#EAF1FA")
PALE_GREEN = colors.HexColor("#E8F5F1")
PALE_ORANGE = colors.HexColor("#FFF2E5")
PALE_RED = colors.HexColor("#FBEAEC")
GRID = colors.HexColor("#C9D2DD")
LIGHT = colors.HexColor("#F6F8FA")


def load_json(name: str) -> dict:
    return json.loads((BENCH / name).read_text(encoding="utf-8"))


MODE_DATA = load_json("ai_mode_comparison_2026-09-23.json")
POST_DATA = load_json("post_jev_implementation_2026-09-23.json")
BASELINE = load_json("current_llm_baseline_2026-09-22.json")


def register_fonts() -> tuple[str, str, str]:
    font_root = Path("C:/Windows/Fonts")
    candidates = {
        "AMARSerif": font_root / "times.ttf",
        "AMARSerif-Bold": font_root / "timesbd.ttf",
        "AMARSerif-Italic": font_root / "timesi.ttf",
    }
    if all(path.exists() for path in candidates.values()):
        for name, path in candidates.items():
            pdfmetrics.registerFont(TTFont(name, str(path)))
        return "AMARSerif", "AMARSerif-Bold", "AMARSerif-Italic"
    return "Times-Roman", "Times-Bold", "Times-Italic"


FONT, FONT_BOLD, FONT_ITALIC = register_fonts()


def styles() -> dict[str, ParagraphStyle]:
    base = getSampleStyleSheet()
    return {
        "title": ParagraphStyle(
            "Title",
            parent=base["Title"],
            fontName=FONT_BOLD,
            fontSize=20,
            leading=23,
            textColor=NAVY,
            alignment=TA_CENTER,
            spaceAfter=5 * mm,
        ),
        "subtitle": ParagraphStyle(
            "Subtitle",
            parent=base["Normal"],
            fontName=FONT_ITALIC,
            fontSize=10.5,
            leading=14,
            textColor=MUTED,
            alignment=TA_CENTER,
            spaceAfter=7 * mm,
        ),
        "h1": ParagraphStyle(
            "H1",
            parent=base["Heading1"],
            fontName=FONT_BOLD,
            fontSize=14,
            leading=17,
            textColor=NAVY,
            spaceBefore=4 * mm,
            spaceAfter=2.5 * mm,
            keepWithNext=True,
        ),
        "h2": ParagraphStyle(
            "H2",
            parent=base["Heading2"],
            fontName=FONT_BOLD,
            fontSize=11.5,
            leading=14,
            textColor=BLUE,
            spaceBefore=3 * mm,
            spaceAfter=1.6 * mm,
            keepWithNext=True,
        ),
        "body": ParagraphStyle(
            "Body",
            parent=base["BodyText"],
            fontName=FONT,
            fontSize=9.2,
            leading=12.1,
            textColor=INK,
            alignment=TA_JUSTIFY,
            spaceAfter=2.2 * mm,
        ),
        "small": ParagraphStyle(
            "Small",
            parent=base["BodyText"],
            fontName=FONT,
            fontSize=7.8,
            leading=9.8,
            textColor=INK,
        ),
        "tiny": ParagraphStyle(
            "Tiny",
            parent=base["BodyText"],
            fontName=FONT,
            fontSize=6.9,
            leading=8.3,
            textColor=INK,
        ),
        "caption": ParagraphStyle(
            "Caption",
            parent=base["BodyText"],
            fontName=FONT_ITALIC,
            fontSize=7.7,
            leading=9.5,
            textColor=MUTED,
            alignment=TA_CENTER,
            spaceBefore=1.5 * mm,
            spaceAfter=2.2 * mm,
        ),
        "note": ParagraphStyle(
            "Note",
            parent=base["BodyText"],
            fontName=FONT,
            fontSize=7.8,
            leading=10.1,
            textColor=MUTED,
            leftIndent=3 * mm,
            rightIndent=3 * mm,
            spaceBefore=1.5 * mm,
            spaceAfter=2 * mm,
        ),
        "metric": ParagraphStyle(
            "Metric",
            parent=base["BodyText"],
            fontName=FONT_BOLD,
            fontSize=16,
            leading=18,
            alignment=TA_CENTER,
            textColor=NAVY,
        ),
        "metric_label": ParagraphStyle(
            "MetricLabel",
            parent=base["BodyText"],
            fontName=FONT,
            fontSize=7.2,
            leading=9,
            alignment=TA_CENTER,
            textColor=MUTED,
        ),
        "table_head": ParagraphStyle(
            "TableHead",
            parent=base["BodyText"],
            fontName=FONT_BOLD,
            fontSize=7.2,
            leading=8.5,
            textColor=colors.white,
            alignment=TA_CENTER,
        ),
        "table_cell": ParagraphStyle(
            "TableCell",
            parent=base["BodyText"],
            fontName=FONT,
            fontSize=7.2,
            leading=8.6,
            textColor=INK,
            alignment=TA_LEFT,
        ),
        "table_num": ParagraphStyle(
            "TableNum",
            parent=base["BodyText"],
            fontName=FONT,
            fontSize=7.2,
            leading=8.6,
            textColor=INK,
            alignment=TA_RIGHT,
        ),
        "reference": ParagraphStyle(
            "Reference",
            parent=base["BodyText"],
            fontName=FONT,
            fontSize=7.5,
            leading=9.4,
            textColor=INK,
            leftIndent=5 * mm,
            firstLineIndent=-5 * mm,
            spaceAfter=1.2 * mm,
        ),
    }


S = styles()


def P(text: str, style: str = "body") -> Paragraph:
    return Paragraph(text, S[style])


def table(data, widths, *, header=True, alignments=None, font_size=None) -> Table:
    converted = []
    for r, row in enumerate(data):
        converted_row = []
        for c, value in enumerate(row):
            if isinstance(value, Flowable):
                converted_row.append(value)
            else:
                sty = "table_head" if header and r == 0 else "table_cell"
                if alignments and c < len(alignments) and alignments[c] == "right" and not (header and r == 0):
                    sty = "table_num"
                converted_row.append(P(str(value), sty))
        converted.append(converted_row)
    result = Table(converted, colWidths=widths, repeatRows=1 if header else 0, hAlign="CENTER")
    commands = [
        ("BACKGROUND", (0, 0), (-1, 0), NAVY if header else colors.white),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white if header else INK),
        ("GRID", (0, 0), (-1, -1), 0.45, GRID),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]
    start = 1 if header else 0
    for r in range(start, len(converted)):
        commands.append(("BACKGROUND", (0, r), (-1, r), colors.white if r % 2 else LIGHT))
    if font_size:
        commands.append(("FONTSIZE", (0, 0), (-1, -1), font_size))
    result.setStyle(TableStyle(commands))
    return result


class HorizontalBars(Flowable):
    def __init__(self, items, width=172 * mm, height=48 * mm, log_scale=False, unit=""):
        super().__init__()
        self.items = items
        self.width = width
        self.height = height
        self.log_scale = log_scale
        self.unit = unit

    def draw(self):
        canvas = self.canv
        label_w = 37 * mm
        value_w = 28 * mm
        bar_x = label_w
        bar_w = self.width - label_w - value_w
        row_h = self.height / len(self.items)
        values = [max(float(item[1]), 0.000001) for item in self.items]
        transformed = [math.log10(v) if self.log_scale else v for v in values]
        min_t = min(transformed) if self.log_scale else 0
        max_t = max(transformed)
        span = max(max_t - min_t, 0.000001)
        canvas.setFont(FONT, 7.3)
        for i, (label, value, color, display) in enumerate(self.items):
            y = self.height - (i + 1) * row_h + row_h * 0.22
            canvas.setFillColor(INK)
            canvas.drawRightString(label_w - 4, y + 2.2, label)
            canvas.setFillColor(colors.HexColor("#E5E9EF"))
            canvas.roundRect(bar_x, y, bar_w, row_h * 0.43, 2, fill=1, stroke=0)
            t = math.log10(max(float(value), 0.000001)) if self.log_scale else float(value)
            ratio = (t - min_t) / span if self.log_scale else t / max_t
            visible = max(0.025, ratio)
            canvas.setFillColor(color)
            canvas.roundRect(bar_x, y, bar_w * visible, row_h * 0.43, 2, fill=1, stroke=0)
            canvas.setFillColor(INK)
            canvas.drawRightString(self.width, y + 2.2, f"{display}{self.unit}")


class ArchitectureFlow(Flowable):
    def __init__(self, width=172 * mm, height=41 * mm):
        super().__init__()
        self.width = width
        self.height = height

    def draw_box(self, x, y, w, h, title, body, fill, stroke):
        c = self.canv
        c.setFillColor(fill)
        c.setStrokeColor(stroke)
        c.setLineWidth(0.8)
        c.roundRect(x, y, w, h, 4, fill=1, stroke=1)
        c.setFillColor(stroke)
        c.setFont(FONT_BOLD, 7.2)
        c.drawCentredString(x + w / 2, y + h - 10, title)
        c.setFillColor(INK)
        c.setFont(FONT, 6.1)
        lines = body.split("|")
        for idx, line in enumerate(lines):
            c.drawCentredString(x + w / 2, y + h - 20 - idx * 8, line)

    def draw_arrow(self, x1, y, x2):
        c = self.canv
        c.setStrokeColor(MUTED)
        c.setFillColor(MUTED)
        c.setLineWidth(1)
        c.line(x1, y, x2 - 4, y)
        c.line(x2 - 4, y, x2 - 8, y + 3)
        c.line(x2 - 4, y, x2 - 8, y - 3)

    def draw(self):
        gap = 5 * mm
        w = (self.width - 3 * gap) / 4
        h = 28 * mm
        y = 6 * mm
        boxes = [
            ("INGEST", "OAuth + Gmail|sanitize + normalize", PALE_BLUE, BLUE),
            ("LOCAL FIRST", "rules + TF-IDF/LR|zero provider cost", PALE_GREEN, CYAN),
            ("SELECTED MODE", "Gemini/Groq, Jev|or local Laya", PALE_ORANGE, ORANGE),
            ("ARBITRATE", "validate + persist|monitor + notify", PALE_RED, RED),
        ]
        for i, box in enumerate(boxes):
            x = i * (w + gap)
            self.draw_box(x, y, w, h, *box)
            if i < len(boxes) - 1:
                self.draw_arrow(x + w, y + h / 2, x + w + gap)


def callout(title: str, body: str, fill=PALE_BLUE, stroke=BLUE) -> Table:
    content = [[P(title, "h2")], [P(body, "body")]]
    box = Table(content, colWidths=[168 * mm])
    box.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), fill),
                ("BOX", (0, 0), (-1, -1), 0.8, stroke),
                ("LEFTPADDING", (0, 0), (-1, -1), 7),
                ("RIGHTPADDING", (0, 0), (-1, -1), 7),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    return box


def metric_cards() -> Table:
    rows = [
        [P("418.5 ms", "metric"), P("91.6%", "metric"), P("80%", "metric"), P("$0.000066", "metric")],
        [
            P("Jev shared-decision p50", "metric_label"),
            P("fewer generative decision calls", "metric_label"),
            P("Jev decisions accepted", "metric_label"),
            P("Jev observed cost per shared call", "metric_label"),
        ],
    ]
    t = Table(rows, colWidths=[42 * mm] * 4, rowHeights=[11 * mm, 12 * mm])
    t.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), PALE_BLUE),
                ("BOX", (0, 0), (-1, -1), 0.8, BLUE),
                ("INNERGRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#B8C9DD")),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LEFTPADDING", (0, 0), (-1, -1), 4),
                ("RIGHTPADDING", (0, 0), (-1, -1), 4),
            ]
        )
    )
    return t


def header_footer(canvas, doc):
    canvas.saveState()
    width, height = A4
    if doc.page > 1:
        canvas.setStrokeColor(GRID)
        canvas.setLineWidth(0.5)
        canvas.line(20 * mm, height - 14 * mm, width - 20 * mm, height - 14 * mm)
        canvas.setFont(FONT_ITALIC, 7.5)
        canvas.setFillColor(MUTED)
        canvas.drawString(20 * mm, height - 11 * mm, "AGENT AMAR - Quantitative Model and Architecture Comparison")
    canvas.setStrokeColor(GRID)
    canvas.line(20 * mm, 13 * mm, width - 20 * mm, 13 * mm)
    canvas.setFont(FONT, 7.5)
    canvas.setFillColor(MUTED)
    canvas.drawString(20 * mm, 9 * mm, "Benchmark snapshot: 22-23 September 2026 | Synthetic data only")
    canvas.drawRightString(width - 20 * mm, 9 * mm, f"Page {doc.page}")
    canvas.restoreState()


def build_story():
    live = {row["mode"]: row for row in MODE_DATA["live_common_subset"]}
    conv, jev, laya = live["conventional"], live["jev"], live["laya"]
    census = POST_DATA["routing_census"]
    pre, post, change = census["pre"], census["post"], census["change"]
    providers = BASELINE["providers"]
    gemini = providers["gemini"]["overall"]
    groq = providers["groq"]["overall"]
    price = MODE_DATA["published_price_estimates"]
    jev_cost_call = jev["cost_usd_total"] / jev["successes"]

    story = []
    story += [Spacer(1, 7 * mm), P("AGENT AMAR", "title")]
    story += [
        P("Quantitative Comparison of Decision Models and Selectable Architectures", "title"),
        P(
            "Conventional Gemini + Groq, TypeSafe Jev, local Laya, and the deterministic-first multi-agent cascade",
            "subtitle",
        ),
        metric_cards(),
        Spacer(1, 6 * mm),
        callout(
            "Executive conclusion",
            "<b>Jev is the strongest measured typed-decision option on this CPU-only laptop.</b> It produced the fastest shared decision, the highest raw category accuracy, and four accepted results in the five-message common sample. The conventional Gemini + Groq path remains required for reply drafting and unresolved fields. Laya avoids an external inference fee but was too slow and insufficiently calibrated for production use on this hardware.",
            PALE_GREEN,
            CYAN,
        ),
        Spacer(1, 4 * mm),
        P("Scope", "h1"),
        P(
            "This report combines two repository benchmarks: (1) a live five-email common subset used to compare runtime modes, and (2) a 58-message routing census used to compare the previous per-agent generative architecture with the shared typed-decision architecture. These scopes are intentionally reported separately. The live timings are stage-level, not complete end-to-end inbox latency.",
        ),
        ArchitectureFlow(),
        P("Figure 1. Current deterministic-first pipeline with a runtime-selectable uncertainty-resolution layer.", "caption"),
        P("System under test", "h2"),
        table(
            [
                ["Layer", "Implementation", "Measured role"],
                ["Local fast path", "Rules + TF-IDF / logistic regression", "Avoids remote calls for confident fields"],
                ["Conventional", "Gemini primary, Groq fallback", "Structured generative decisions and prose"],
                ["Jev", "OpenRouter Decisions, typesafe/jev-1.13", "One bounded typed bundle shared by four agents"],
                ["Laya", "convaiinnovations/laya/typed-decisions", "Local typed bundle; CPU inference"],
                ["Common backend", "Validation, arbitration, AES-GCM persistence", "Same safeguards regardless of selected mode"],
            ],
            [31 * mm, 67 * mm, 70 * mm],
        ),
        P(
            "Report date: 24 September 2026. Benchmark environment: Windows 11, Python 3.13.15, 8 logical CPUs, AMD64 Ryzen-class CPU, and no NVIDIA GPU detected.",
            "note",
        ),
        PageBreak(),
    ]

    story += [
        P("1. Live common-subset comparison", "h1"),
        P(
            "Five synthetic emails (dataset rows 3, 10, 19, 37, and 43) were processed in each mode. Conventional timing covers category triage, including deterministic shortcuts. Jev and Laya timing covers one shared typed-decision request proposing category, action, deadline, priority, and review fields. Because the measured stages differ, the latency ratio is diagnostic rather than a full-workflow speedup claim.",
        ),
        table(
            [
                ["Mode / measured stage", "Success", "Raw category accuracy", "Accepted", "p50 ms", "p95 ms", "Observed cost"],
                ["Conventional triage", "5/5", "60%", "n/a", "2,135.4", "3,444.1", "Not captured"],
                ["Jev shared typed decision", "5/5", "100%", "80%", "418.5", "1,269.8", "$0.00033025 / 5"],
                ["Laya shared typed decision (warm)", "5/5", "60%", "0%", "85,216.7", "93,418.3", "$0 external API"],
            ],
            [42 * mm, 16 * mm, 25 * mm, 18 * mm, 19 * mm, 19 * mm, 29 * mm],
            alignments=["left", "right", "right", "right", "right", "right", "right"],
        ),
        P("Table 1. Live stage-level measurements on the same five-email subset.", "caption"),
        P("Median latency on a logarithmic scale", "h2"),
        HorizontalBars(
            [
                ("Deterministic triage", 0.143, CYAN, "0.143"),
                ("Jev shared decision", 418.5, BLUE, "418.5"),
                ("Conventional triage", 2135.4, ORANGE, "2,135.4"),
                ("Laya warm decision", 85216.7, RED, "85,216.7"),
            ],
            height=45 * mm,
            log_scale=True,
            unit=" ms",
        ),
        P("Figure 2. Log-scale p50 latency; deterministic triage is from the provider baseline harness.", "caption"),
        P("Accuracy and acceptance", "h2"),
        table(
            [
                ["Interpretation", "Conventional", "Jev", "Laya"],
                ["Raw category matches", "3/5", "5/5", "3/5"],
                ["Passed AMAR confidence gate", "Not recorded", "4/5", "0/5"],
                ["Operational consequence", "Generative path usable", "One fallback required", "All results require fallback"],
            ],
            [50 * mm, 38 * mm, 38 * mm, 42 * mm],
        ),
        callout(
            "Measured ranking",
            "<b>Fastest practical typed decision: Jev.</b> Its 418.5 ms p50 was approximately 5.1 times lower than conventional category-triage p50 in this small run, but the stages are not identical. Warm Laya was approximately 204 times slower than Jev; its cold first call was 159,142.5 ms.",
            PALE_BLUE,
            BLUE,
        ),
        PageBreak(),
    ]

    story += [
        P("2. Token and direct-cost comparison", "h1"),
        P(
            "Token measurements are provider-specific and cannot be treated as equivalent units across different tokenizers. The conventional same-subset token count was not captured. Therefore, this report compares Jev's live shared-call usage with the saved per-call Gemini and Groq provider baselines, but does not claim an end-to-end token-reduction percentage.",
        ),
        table(
            [
                ["Model / scope", "Successful calls", "Mean input", "Mean output", "Mean total", "Cost / success", "Projected / 1,000*"],
                ["Gemini gemini-3.5-flash-lite", "10/20", "373.0", "29.6", "402.6", f"${price['gemini_per_successful_call_usd']:.8f}", f"${price['gemini_per_successful_call_usd']*1000:.4f}"],
                ["Groq openai/gpt-oss-20b", "11/20", "539.5", "314.6", "854.2", f"${price['groq_per_successful_call_usd']:.8f}", f"${price['groq_per_successful_call_usd']*1000:.4f}"],
                ["Jev typesafe/jev-1.13", "5/5", "1,572.6", "486.2", "2,058.8", f"${jev_cost_call:.8f}", f"${jev_cost_call*1000:.4f}"],
                ["Laya typed-decisions", "5/5", "5,082.2 internal", "0", "Not comparable", "$0 external", "$0 external"],
            ],
            [40 * mm, 19 * mm, 24 * mm, 23 * mm, 22 * mm, 22 * mm, 25 * mm],
            alignments=["left", "right", "right", "right", "right", "right", "right"],
        ),
        P(
            "Table 2. Provider observations. *Projection is simple multiplication of the observed/estimated per-success cost; it excludes retries, fallback, free-tier credits, electricity, hardware, and engineering cost.",
            "caption",
        ),
        P("Direct inference cost per successful call", "h2"),
        HorizontalBars(
            [
                ("Laya external API", 0.0000001, CYAN, "$0"),
                ("Jev shared decision", jev_cost_call, BLUE, f"${jev_cost_call:.8f}"),
                ("Groq provider baseline", price["groq_per_successful_call_usd"], PURPLE, f"${price['groq_per_successful_call_usd']:.8f}"),
                ("Gemini provider baseline", price["gemini_per_successful_call_usd"], ORANGE, f"${price['gemini_per_successful_call_usd']:.8f}"),
            ],
            height=43 * mm,
            log_scale=False,
        ),
        P("Figure 3. Direct API cost; workloads are not semantically identical.", "caption"),
        P("Provider reliability snapshot", "h2"),
        table(
            [
                ["Provider", "Success rate", "p50 success latency", "p95 success latency", "Observed failure pattern"],
                ["Gemini", "50% (10/20)", "33,726.5 ms", "43,074.7 ms", "HTTP 503/504 capacity and deadline errors"],
                ["Groq", "55% (11/20)", "930.7 ms", "8,422.4 ms", "HTTP 400 / schema-validation incompatibilities"],
                ["Jev", "100% (5/5)", "418.5 ms", "1,269.8 ms", "No transport failure in the five-call sample"],
                ["Laya", "100% execution (5/5)", "85,216.7 ms warm", "93,418.3 ms warm", "No crash; zero categories accepted"],
            ],
            [30 * mm, 29 * mm, 31 * mm, 31 * mm, 47 * mm],
        ),
        P(
            "Gemini and Groq baselines used four production prompt types with five measured calls per task after one warm-up. Jev and Laya used the five-email common subset. These sample sizes are too small for statistical significance.",
            "note",
        ),
        PageBreak(),
    ]

    story += [
        P("3. Architecture-level efficiency", "h1"),
        P(
            "The previous uncertain-email path could issue separate generative calls for triage, action, deadline, and priority. The shared typed architecture builds one compact state and one bounded question bundle, caches it by content hash, and reuses the result across all four agents. Unresolved fields alone continue to Gemini and then Groq.",
        ),
        table(
            [
                ["Metric on 58 messages", "Previous per-agent path", "Shared typed path", "Change"],
                ["Generative decision calls", "83", "7", "-91.6%"],
                ["All remote decision calls", "83", "55", "-33.7%"],
                ["Maximum sequential remote calls / email", "4", "2", "2 fewer"],
                ["Messages with zero remote decisions", "10", "10", "No change"],
                ["Serialized request characters", "152,675", "223,442", "+46.4%"],
                ["Local harness p50", "1.408 ms", "3.082 ms", "+1.674 ms"],
                ["Routing category matches", "55/58", "55/58", "No change"],
            ],
            [56 * mm, 38 * mm, 38 * mm, 36 * mm],
            alignments=["left", "right", "right", "right"],
        ),
        P("Table 3. Offline architecture comparison using schema-valid adapters and the same 58-message census.", "caption"),
        P("Remote decision-call volume", "h2"),
        HorizontalBars(
            [
                ("Previous generative", 83, ORANGE, "83"),
                ("Shared typed total remote", 55, BLUE, "55"),
                ("Shared typed generative fallback", 7, CYAN, "7"),
            ],
            height=34 * mm,
            log_scale=False,
            unit=" calls",
        ),
        P("Figure 4. Calls across the 58-message routing census.", "caption"),
        callout(
            "What the architecture proves",
            "The shared bundle eliminates redundant per-agent generative decisions: <b>76 generative calls were avoided</b> and the maximum sequential remote depth fell from four to two. The trade-off is a larger serialized typed schema and approximately 1.7 ms additional local orchestration at p50. That CPU increase is small relative to network-model latency, but an identical end-to-end benchmark is still required to quantify the final user-visible gain.",
            PALE_GREEN,
            CYAN,
        ),
        P("Local deterministic baseline", "h2"),
        table(
            [
                ["Agent stage", "Iterations", "Mean ms", "p50 ms", "p95 ms"],
                ["Triage", "500", "0.163", "0.143", "0.226"],
                ["Action", "500", "0.676", "0.228", "1.337"],
                ["Deadline", "500", "0.472", "0.378", "0.946"],
                ["Priority", "500", "0.195", "0.165", "0.313"],
            ],
            [48 * mm, 30 * mm, 30 * mm, 30 * mm, 30 * mm],
            alignments=["left", "right", "right", "right", "right"],
        ),
        P(
            "The deterministic fast path is orders of magnitude faster than any provider path and should remain the first decision layer. It also provides a zero-token, zero-direct-API-cost route for unambiguous mail.",
            "note",
        ),
        PageBreak(),
    ]

    story += [
        P("4. Decision matrix and recommended deployment", "h1"),
        table(
            [
                ["Criterion", "Conventional Gemini + Groq", "Jev", "Laya"],
                ["Primary role", "Generative fallback and reply drafting", "Bounded shared decisions", "Experimental local bounded decisions"],
                ["Measured speed", "Moderate/variable", "Best practical typed result", "Unsuitable on tested CPU"],
                ["Direct API cost", "Low but recurring", "Lowest measured hosted cost", "Zero external fee"],
                ["Category quality in common sample", "60% raw", "100% raw; 80% accepted", "60% raw; 0% accepted"],
                ["Can generate prose", "Yes", "No", "No"],
                ["Offline operation", "No", "No", "Yes after model download"],
                ["Operational risk", "Provider errors and fallback latency", "Small sample; hosted dependency", "CPU latency, calibration, RAM/storage"],
                ["Recommended status", "Required fallback", "Preferred typed mode", "Experimental only"],
            ],
            [37 * mm, 48 * mm, 40 * mm, 43 * mm],
        ),
        P("Table 4. Evidence-based deployment decision matrix.", "caption"),
        P("Recommended production policy", "h2"),
        table(
            [
                ["Priority", "Policy", "Reason"],
                ["1", "Run deterministic rules and calibrated local ML first", "Fastest, cheapest, and independent of network availability"],
                ["2", "Use Jev for uncertain bounded decision fields", "Best observed typed-decision latency, accuracy, and hosted cost"],
                ["3", "Fall back unresolved fields to Gemini, then Groq", "Preserves general reasoning and prose generation"],
                ["4", "Keep Laya selectable for research and GPU evaluation", "Open source and offline, but not viable on current CPU measurements"],
                ["5", "Retain schema validation, confidence gates, and deterministic arbitration", "Prevents a provider result from bypassing AMAR safety rules"],
            ],
            [18 * mm, 70 * mm, 80 * mm],
        ),
        Spacer(1, 3 * mm),
        callout(
            "Best overall architecture",
            "<b>Deterministic-first + Jev shared typed decisions + Gemini/Groq generative fallback.</b> This arrangement minimizes avoidable calls without removing the generative capabilities needed for reply drafting and difficult edge cases. It also lets the Flutter client switch modes without changing persistence, monitoring, notification, or security behavior.",
            PALE_BLUE,
            BLUE,
        ),
        P("Limitations", "h2"),
        P(
            "The five-email common sample is intentionally small because CPU Laya inference takes roughly one minute or more per call. Conventional and typed timings cover different stages. Network conditions were not controlled, workloads were sequential, and no confidence intervals were computed. The 58-message architecture comparison uses offline schema-valid adapters for call counting; it proves call reduction, not live end-to-end latency. Price estimates are a benchmark-time snapshot and may change. Laya's internal tokenizer counts are not billable provider tokens and are not comparable with hosted-provider usage.",
        ),
        P("Next measurement required", "h2"),
        P(
            "Run all three modes against the same larger labeled corpus with identical end-to-end instrumentation. Record complete orchestrator p50/p95, provider and fallback calls, authoritative input/output tokens, accepted-field accuracy, calibration error, reply-generation time, and cost per fully processed email. Re-evaluate Laya on a CUDA-capable GPU before drawing conclusions about its intended deployment profile.",
        ),
        PageBreak(),
    ]

    story += [
        P("5. Measurement provenance and reproducibility", "h1"),
        P("Primary benchmark artifacts", "h2"),
        P("[1] <b>AI_MODE_COMPARISON_2026-09-23.md/json</b> - five-email live mode comparison, provider usage, observed cost, environment, and per-call observations.", "reference"),
        P("[2] <b>CURRENT_LLM_BASELINE_2026-09-22.md/json</b> - Gemini and Groq task baselines, deterministic fast-path measurements, prompt fingerprints, and provider failures.", "reference"),
        P("[3] <b>POST_JEV_IMPLEMENTATION_2026-09-23.md/json</b> - 58-message architecture census, request sizes, local harness latency, and backend verification.", "reference"),
        P("[4] <b>LAYA_INTEGRATION_RESEARCH_2026-09-23.md</b> - Laya repository audit, checkpoint details, integration scope, and hardware caveats.", "reference"),
        P("Reproduction commands", "h2"),
        table(
            [
                ["Purpose", "Repository command"],
                ["Conventional provider baseline", "python backend/scripts/benchmark_current_llm.py"],
                ["Shared-architecture call census", "python backend/scripts/benchmark_jev_implementation.py"],
                ["Three-mode live comparison", "python backend/scripts/benchmark_ai_modes.py"],
            ],
            [55 * mm, 113 * mm],
        ),
        P("Data handling", "h2"),
        P(
            "All benchmark reports declare synthetic data only. Raw message text, prompts, model responses, API keys, and user credentials were not written to the comparison artifacts. The common-subset JSON stores row indices, labels, timing, confidence, token metadata, and cost only.",
        ),
        P("Definitions", "h2"),
        table(
            [
                ["Term", "Definition"],
                ["Raw accuracy", "Fraction of predicted primary categories matching the labeled category before AMAR confidence gating."],
                ["Accepted", "Provider decision that passed the configured confidence/calibration gate and could be reused by agents."],
                ["p50 / p95", "Median / 95th percentile wall-clock latency within the stated benchmark scope."],
                ["Direct API cost", "Observed or rate-derived provider charge; excludes free credits, retries, electricity, hardware, and labor."],
                ["Generative call", "Remote free-form or structured language-model call used by an individual agent stage."],
                ["Shared typed call", "One bounded state-plus-questions request whose validated result is reused by Triage, Action, Deadline, and Priority."],
            ],
            [38 * mm, 130 * mm],
        ),
        P("Audit note", "h2"),
        P(
            "Values in this PDF are generated from the repository's saved JSON measurements rather than transcribed from screenshots. Derived ratios are rounded for readability: Jev versus conventional p50 is 2,135.4 / 418.5 = 5.1; warm Laya versus Jev p50 is 85,216.7 / 418.5 = 203.6; Jev observed per-call cost is $0.000330246 / 5 = $0.0000660492.",
        ),
        Spacer(1, 5 * mm),
        callout(
            "Final finding",
            "The clearest optimization is architectural, not a single-model substitution: keep AMAR's deterministic fast path, batch uncertain fields into one Jev typed decision, and reserve Gemini/Groq for unresolved fields and prose. On the present laptop, Laya should remain an experimental offline option.",
            PALE_GREEN,
            CYAN,
        ),
    ]
    return story


def main() -> None:
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(
        str(OUTPUT),
        pagesize=A4,
        rightMargin=20 * mm,
        leftMargin=20 * mm,
        topMargin=19 * mm,
        bottomMargin=18 * mm,
        title="AGENT AMAR Quantitative Model and Architecture Comparison",
        author="AGENT AMAR Project Team",
        subject="Measured comparison of Gemini, Groq, Jev, Laya, and shared typed-decision architecture",
        creator="AGENT AMAR benchmark report generator",
    )
    doc.build(build_story(), onFirstPage=header_footer, onLaterPages=header_footer)
    print(OUTPUT)


if __name__ == "__main__":
    main()

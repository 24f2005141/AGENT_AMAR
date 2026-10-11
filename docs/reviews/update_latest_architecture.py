"""Refresh DA1 and DA2 Word reports for the current AGENT AMAR architecture.

The script edits the retained review documents, preserves their section order,
replaces the embedded architecture figures, and normalizes the typography to a
conservative IEEE-style academic report layout.
"""

from __future__ import annotations

import io
import re
from pathlib import Path

from PIL import Image
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Inches, Pt, RGBColor
from docx.text.paragraph import Paragraph


ROOT = Path(__file__).resolve().parent
DA1 = ROOT / "DA1_REVIEW_1_REPORT.docx"
DA2 = ROOT / "DA2_REVIEW_2_REPORT.docx"

ARCHITECTURE_PNG = ROOT / "architecture_diagram.png"
NOVELTY_PNG = ROOT / "model_novelty_diagram.png"
SEQUENCE_PNG = ROOT / "da2_data_flow_sequence.png"

BLACK = RGBColor(0, 0, 0)
LIGHT_GRAY = "F2F2F2"
MID_GRAY = "D9D9D9"


def set_run_font(run, name: str = "Times New Roman", size: float | None = None) -> None:
    run.font.name = name
    run._element.get_or_add_rPr().rFonts.set(qn("w:ascii"), name)
    run._element.get_or_add_rPr().rFonts.set(qn("w:hAnsi"), name)
    run._element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), name)
    run.font.color.rgb = BLACK
    if size is not None:
        run.font.size = Pt(size)


def overwrite_paragraph(paragraph: Paragraph, text: str) -> Paragraph:
    for child in list(paragraph._p):
        if child.tag != qn("w:pPr"):
            paragraph._p.remove(child)
    run = paragraph.add_run(text)
    set_run_font(run, size=10)
    return paragraph


def insert_paragraph_after(
    paragraph: Paragraph,
    text: str,
    *,
    style: str | None = None,
    bold_prefix: str | None = None,
) -> Paragraph:
    new_p = OxmlElement("w:p")
    paragraph._p.addnext(new_p)
    inserted = Paragraph(new_p, paragraph._parent)
    if style:
        try:
            inserted.style = style
        except KeyError:
            pass
    if bold_prefix and text.startswith(bold_prefix):
        lead = inserted.add_run(bold_prefix)
        lead.bold = True
        set_run_font(lead, size=10)
        body = inserted.add_run(text[len(bold_prefix) :])
        set_run_font(body, size=10)
    else:
        run = inserted.add_run(text)
        set_run_font(run, size=10)
    return inserted


def find_paragraph(doc: Document, prefix: str) -> Paragraph:
    for paragraph in doc.paragraphs:
        if paragraph.text.strip().startswith(prefix):
            return paragraph
    raise ValueError(f"Paragraph not found: {prefix}")


def replace_paragraph(doc: Document, prefix: str, text: str) -> Paragraph:
    return overwrite_paragraph(find_paragraph(doc, prefix), text)


def shade_cell(cell, fill: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    for old in tc_pr.findall(qn("w:shd")):
        tc_pr.remove(old)
    tc_pr.append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill}"/>'))


def set_cell_margins(cell, value: int = 80) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_mar = tc_pr.find(qn("w:tcMar"))
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for side in ("top", "left", "bottom", "right"):
        node = tc_mar.find(qn(f"w:{side}"))
        if node is None:
            node = OxmlElement(f"w:{side}")
            tc_mar.append(node)
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")


def set_table_borders(table, color: str = MID_GRAY, size: str = "4") -> None:
    tbl_pr = table._tbl.tblPr
    existing = tbl_pr.find(qn("w:tblBorders"))
    if existing is not None:
        tbl_pr.remove(existing)
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="{size}" w:color="{color}"/>'
        f'<w:left w:val="single" w:sz="{size}" w:color="{color}"/>'
        f'<w:bottom w:val="single" w:sz="{size}" w:color="{color}"/>'
        f'<w:right w:val="single" w:sz="{size}" w:color="{color}"/>'
        f'<w:insideH w:val="single" w:sz="{size}" w:color="{color}"/>'
        f'<w:insideV w:val="single" w:sz="{size}" w:color="{color}"/>'
        "</w:tblBorders>"
    )
    tbl_pr.append(borders)


def set_table_no_borders(table) -> None:
    tbl_pr = table._tbl.tblPr
    existing = tbl_pr.find(qn("w:tblBorders"))
    if existing is not None:
        tbl_pr.remove(existing)
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '<w:top w:val="nil"/><w:left w:val="nil"/>'
        '<w:bottom w:val="nil"/><w:right w:val="nil"/>'
        '<w:insideH w:val="nil"/><w:insideV w:val="nil"/>'
        "</w:tblBorders>"
    )
    tbl_pr.append(borders)


def clear_cell_borders(cell) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    borders = tc_pr.find(qn("w:tcBorders"))
    if borders is not None:
        tc_pr.remove(borders)


def add_table_after(paragraph: Paragraph, headers: list[str], rows: list[list[str]]) -> Paragraph:
    doc = paragraph._parent._parent
    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = True
    table.rows[0]._tr.get_or_add_trPr().append(OxmlElement("w:tblHeader"))
    for idx, heading in enumerate(headers):
        cell = table.rows[0].cells[idx]
        cell.text = heading
        shade_cell(cell, "D9E2F3")
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        set_cell_margins(cell, 85)
        for run in cell.paragraphs[0].runs:
            run.bold = True
            set_run_font(run, size=8)
        cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
    for row_idx, values in enumerate(rows):
        row = table.add_row()
        for col_idx, value in enumerate(values):
            cell = row.cells[col_idx]
            cell.text = value
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            set_cell_margins(cell, 75)
            if row_idx % 2:
                shade_cell(cell, "F8F8F8")
            for p in cell.paragraphs:
                p.paragraph_format.space_after = Pt(0)
                p.paragraph_format.line_spacing = 1.0
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER if col_idx != 0 else WD_ALIGN_PARAGRAPH.LEFT
                for run in p.runs:
                    set_run_font(run, size=7.5)
    set_table_borders(table)
    paragraph._p.addnext(table._tbl)
    tail = insert_paragraph_after(paragraph, "")
    table._tbl.addnext(tail._p)
    return tail


def replace_cell_text(cell, text: str) -> None:
    cell.text = text
    for p in cell.paragraphs:
        for run in p.runs:
            set_run_font(run, size=8.5)


def update_common_table_text(doc: Document) -> None:
    substitutions = {
        "Gemini / Claude / Local LLM": "Gemini -> Groq / Jev / Laya",
        "Gemini / Claude / Local": "Gemini -> Groq / Jev / Laya",
        "structured Large Language Model (LLM) fallback": "selectable typed-decision layer with a generative fallback",
        "Structured LLM fallback": "Selectable decision layer",
        "Layer 2 (LLM Fallback)": "Layer 2 (selected decision mode)",
        "Escalated Cloud LLM": "Selected remote decision provider",
        "Google GenAI SDK (Gemini 2.5 Flash)": "Google GenAI, Groq, OpenRouter Decisions, and Laya",
        "Escalated reasoning for low-confidence edge cases (<25%)": "Gemini-to-Groq generative failover or confidence-gated Jev/Laya typed decisions",
        "Committed Revision: e2d65bf": "Repository Revision Inspected: 6da2870",
    }
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                text = cell.text
                updated = text
                for old, new in substitutions.items():
                    updated = updated.replace(old, new)
                if updated != text:
                    replace_cell_text(cell, updated)


def replace_embedded_images(doc: Document, replacements: list[tuple[float, Path]]) -> None:
    seen: set[int] = set()
    for rel in doc.part.rels.values():
        part = getattr(rel, "target_part", None)
        if part is None or not getattr(part, "content_type", "").startswith("image/"):
            continue
        if id(part) in seen:
            continue
        seen.add(id(part))
        try:
            with Image.open(io.BytesIO(part.blob)) as image:
                ratio = image.width / image.height
        except Exception:
            continue
        target = min(replacements, key=lambda item: abs(item[0] - ratio))
        if abs(target[0] - ratio) <= 0.03:
            part._blob = target[1].read_bytes()


def replace_embedded_image_by_name(doc: Document, target_ref: str, image_path: Path) -> None:
    normalized = target_ref.replace("\\", "/")
    for rel in doc.part.rels.values():
        part = getattr(rel, "target_part", None)
        if part is None or not getattr(part, "content_type", "").startswith("image/"):
            continue
        if rel.target_ref.replace("\\", "/") == normalized:
            part._blob = image_path.read_bytes()
            return
    raise ValueError(f"Embedded image not found: {target_ref}")


def style_ieee(doc: Document, *, report_kind: str) -> None:
    for section in doc.sections:
        section.page_width = Inches(8.5)
        section.page_height = Inches(11)
        section.top_margin = Inches(0.65)
        section.bottom_margin = Inches(0.7)
        section.left_margin = Inches(0.72)
        section.right_margin = Inches(0.72)
        section.header_distance = Inches(0.25)
        section.footer_distance = Inches(0.25)

    styles = doc.styles
    normal = styles["Normal"]
    normal.font.name = "Times New Roman"
    normal._element.rPr.rFonts.set(qn("w:ascii"), "Times New Roman")
    normal._element.rPr.rFonts.set(qn("w:hAnsi"), "Times New Roman")
    normal.font.size = Pt(10)
    normal.font.color.rgb = BLACK
    normal.paragraph_format.space_after = Pt(3)
    normal.paragraph_format.line_spacing = 1.0

    title = styles["Title"]
    title.font.name = "Times New Roman"
    title._element.rPr.rFonts.set(qn("w:ascii"), "Times New Roman")
    title._element.rPr.rFonts.set(qn("w:hAnsi"), "Times New Roman")
    title.font.size = Pt(18)
    title.font.bold = True
    title.font.color.rgb = BLACK
    # Some Word templates attach a colored bottom rule to the Title style.
    # Remove it at the style level so it cannot reappear after reassignment.
    title_ppr = title._element.get_or_add_pPr()
    title_border = title_ppr.find(qn("w:pBdr"))
    if title_border is not None:
        title_ppr.remove(title_border)

    if "Subtitle" in styles:
        subtitle = styles["Subtitle"]
        subtitle.font.name = "Times New Roman"
        subtitle._element.rPr.rFonts.set(qn("w:ascii"), "Times New Roman")
        subtitle._element.rPr.rFonts.set(qn("w:hAnsi"), "Times New Roman")
        subtitle.font.size = Pt(12)
        subtitle.font.bold = True
        subtitle.font.color.rgb = BLACK

    for idx, paragraph in enumerate(doc.paragraphs):
        text = paragraph.text.strip()
        if idx == 0:
            paragraph.style = styles["Title"]
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            paragraph.paragraph_format.space_after = Pt(4)
        elif idx == 1:
            if "Subtitle" in styles:
                paragraph.style = styles["Subtitle"]
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            paragraph.paragraph_format.space_after = Pt(8)
        elif text.startswith("Figure ") or text.startswith("Table "):
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            paragraph.paragraph_format.keep_with_next = True
            paragraph.paragraph_format.space_before = Pt(2)
            paragraph.paragraph_format.space_after = Pt(5)
            for run in paragraph.runs:
                run.italic = True
                set_run_font(run, size=8)
        elif (
            not paragraph.style.name.startswith("List")
            and re.match(r"^(Chapter\s+\d+|\d+(?:\.\d+)*\s)", text)
            and not (":" in text[:90] and len(text) > 140)
        ):
            paragraph.paragraph_format.keep_with_next = True
            paragraph.paragraph_format.space_before = Pt(8 if "." not in text.split()[0] else 5)
            paragraph.paragraph_format.space_after = Pt(2)
            paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
            for run in paragraph.runs:
                run.bold = True
                set_run_font(run, size=11 if text.startswith("Chapter") or re.match(r"^\d+\.\s", text) else 10)
        else:
            paragraph.paragraph_format.line_spacing = 1.0
            paragraph.paragraph_format.space_after = Pt(3)
            if text and not paragraph.style.name.startswith("List"):
                paragraph.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            for run in paragraph.runs:
                set_run_font(run, size=9.5 if paragraph.style.name.startswith("List") else 10)

    for table in doc.tables:
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        one_cell_box = len(table.columns) == 1 and len(table.rows) == 1
        if one_cell_box:
            set_table_no_borders(table)
        else:
            set_table_borders(table)
        for r_idx, row in enumerate(table.rows):
            for cell in row.cells:
                clear_cell_borders(cell)
                cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
                set_cell_margins(cell, 80 if not one_cell_box else 110)
                if one_cell_box:
                    shade_cell(cell, "FFFFFF")
                elif r_idx == 0:
                    shade_cell(cell, "D9E2F3")
                elif r_idx % 2 == 0:
                    shade_cell(cell, "F8F8F8")
                for p in cell.paragraphs:
                    p.paragraph_format.space_before = Pt(0)
                    p.paragraph_format.space_after = Pt(1)
                    p.paragraph_format.line_spacing = 1.0
                    for run in p.runs:
                        set_run_font(run, size=8 if len(table.columns) >= 4 else 8.5)
                        if r_idx == 0 and not one_cell_box:
                            run.bold = True

    for section in doc.sections:
        for paragraph in list(section.header.paragraphs) + list(section.footer.paragraphs):
            for run in paragraph.runs:
                set_run_font(run, size=8)
                run.italic = True
        for table in list(section.header.tables) + list(section.footer.tables):
            for row in table.rows:
                for cell in row.cells:
                    for p in cell.paragraphs:
                        for run in p.runs:
                            set_run_font(run, size=8)

    props = doc.core_properties
    props.title = (
        "AGENT AMAR Review 1 Architecture Report"
        if report_kind == "DA1"
        else "AGENT AMAR Review 2 Project Evaluation"
    )
    props.subject = "Current multi-agent email intelligence architecture"
    props.keywords = "AGENT AMAR, Gemini, Groq, Jev, Laya, Flutter, FastAPI, IEEE"


def remove_paragraph_borders(paragraph: Paragraph) -> None:
    p_pr = paragraph._p.get_or_add_pPr()
    border = p_pr.find(qn("w:pBdr"))
    if border is not None:
        p_pr.remove(border)


def split_bold_prefix(paragraph: Paragraph) -> None:
    text = paragraph.text
    if ":" not in text:
        return
    prefix, body = text.split(":", 1)
    for child in list(paragraph._p):
        if child.tag != qn("w:pPr"):
            paragraph._p.remove(child)
    lead = paragraph.add_run(prefix + ":")
    lead.bold = True
    set_run_font(lead, size=10)
    rest = paragraph.add_run(body)
    rest.bold = False
    set_run_font(rest, size=10)


def repair_final_docs() -> None:
    """Apply layout corrections after the architecture content has been inserted."""
    da1 = Document(DA1)
    replace_embedded_image_by_name(da1, "media/image1.png", ARCHITECTURE_PNG)
    replace_embedded_image_by_name(da1, "media/image2.png", NOVELTY_PNG)
    for paragraph in da1.paragraphs:
        remove_paragraph_borders(paragraph)
        if paragraph.text.startswith(("5.1 Available Compute", "5.2 Dataset Size", "5.3 Measured Decision")):
            split_bold_prefix(paragraph)
        if "Escalate to Layer 2: Structured Cloud LLM" in paragraph.text:
            overwrite_paragraph(
                paragraph,
                paragraph.text.replace(
                    "Escalate to Layer 2: Structured Cloud LLM",
                    "Escalate to Layer 2: selected decision mode",
                ),
            )
    for table in da1.tables:
        for row in table.rows:
            for cell in row.cells:
                clear_cell_borders(cell)
                for paragraph in cell.paragraphs:
                    if "Escalate to Layer 2: Structured Cloud LLM" in paragraph.text:
                        overwrite_paragraph(
                            paragraph,
                            paragraph.text.replace(
                                "Escalate to Layer 2: Structured Cloud LLM",
                                "Escalate to Layer 2: selected decision mode",
                            ),
                        )
                if "Risk 1: Cloud LLM API" in cell.text:
                    replace_cell_text(cell, cell.text.replace("Risk 1: Cloud LLM API", "Risk 1: Decision Provider API"))
        if len(table.rows) == 1 and len(table.columns) == 1:
            set_table_no_borders(table)
            shade_cell(table.cell(0, 0), "FFFFFF")
    style_ieee(da1, report_kind="DA1")
    for paragraph in da1.paragraphs[:2]:
        remove_paragraph_borders(paragraph)
        for run in paragraph.runs:
            run.font.color.rgb = BLACK
    temp = DA1.with_suffix(".repair.docx")
    da1.save(temp)
    temp.replace(DA1)

    da2 = Document(DA2)
    replace_embedded_image_by_name(da2, "media/image1.png", ARCHITECTURE_PNG)
    replace_embedded_image_by_name(da2, "media/image2.png", SEQUENCE_PNG)
    code_tree = (
        "AGENT_AMAR/\n"
        "|-- backend/\n"
        "|   |-- app/agents/\n"
        "|   |   |-- intake_agent.py, triage_agent.py\n"
        "|   |   |-- action_agent.py, deadline_agent.py, priority_agent.py\n"
        "|   |   `-- amar_orchestrator.py\n"
        "|   |-- app/services/\n"
        "|   |   |-- decision_service.py    # Shared Jev/Laya typed bundle\n"
        "|   |   |-- ai_mode_service.py     # Persistent conventional/Jev/Laya mode\n"
        "|   |   |-- llm_service.py         # Gemini primary and Groq fallback\n"
        "|   |   |-- auth_session_service.py # Read-only bearer resolution\n"
        "|   |   |-- gmail_sync_service.py, persistence_service.py, scheduler.py\n"
        "|   |-- app/api/routes_system.py   # GET and PUT /api/v1/system/ai-mode\n"
        "|   |-- run_server.py              # Dual-stack IPv4/IPv6 listener\n"
        "|   `-- scripts/benchmark_ai_modes.py\n"
        "`-- frontend/lib/\n"
        "    |-- screens/profile_screen.dart # AI mode selector\n"
        "    |-- state/inbox_controller.dart\n"
        "    `-- services/api_client.dart"
    )
    for paragraph in da2.paragraphs:
        remove_paragraph_borders(paragraph)
    for table in da2.tables:
        if len(table.rows) == 1 and len(table.columns) == 1:
            cell = table.cell(0, 0)
            if "[CODEBASE REPOSITORY STRUCTURE & MODULE TREES]" in cell.text:
                replace_cell_text(cell, "[CODEBASE REPOSITORY STRUCTURE & MODULE TREES]\n" + code_tree)
            set_table_no_borders(table)
            clear_cell_borders(cell)
            shade_cell(cell, "FFFFFF")
        else:
            for row in table.rows:
                for cell in row.cells:
                    clear_cell_borders(cell)
    style_ieee(da2, report_kind="DA2")
    for paragraph in da2.paragraphs[:2]:
        remove_paragraph_borders(paragraph)
        for run in paragraph.runs:
            run.font.color.rgb = BLACK
    temp = DA2.with_suffix(".repair.docx")
    da2.save(temp)
    temp.replace(DA2)


def update_da1() -> None:
    doc = Document(DA1)
    replace_paragraph(
        doc,
        "AGENT AMAR:",
        "AGENT AMAR: A Selectable Multi-Agent Architecture for Email Triage, Typed Decisions, Action Extraction, and Deadline Escalation",
    )
    replace_paragraph(
        doc,
        "The AGENT AMAR architecture is engineered",
        "The current AGENT AMAR architecture combines deterministic rules, a calibrated local classifier, a shared typed-decision service, generative failover, cryptographic persistence, and a Flutter client. The server preserves one selected processing mode for both foreground requests and background Gmail synchronization, so the same routing policy remains active after a restart.",
    )
    replace_paragraph(
        doc,
        "2. Cascaded Multi-Agent Intelligence",
        "2. Cascaded Multi-Agent Intelligence (Stage 2): Triage, Action, Deadline, and Priority agents execute deterministic and local-ML logic first. For uncertain fields, the orchestrator can request one shared typed bundle containing category, importance, action, deadline-type, priority-adjustment, and human-review decisions. This avoids separate provider calls for each agent and preserves bounded outputs.",
    )
    replace_paragraph(
        doc,
        "3. Deterministic Arbitration",
        "3. Deterministic Arbitration and State Persistence (Stage 3): The orchestrator validates every provider result, applies confidence thresholds, resolves conflicts, and retains hard rules such as institutional sender protection and deadline-based priority floors. Sensitive fields are protected with AES-256-GCM, while non-sensitive audit metadata is linked through a SHA-256 tamper-evident chain.",
    )
    p = replace_paragraph(
        doc,
        "4. Monitoring, Escalation",
        "4. Monitoring, Escalation, and Delivery (Stage 4): The scheduler performs incremental Gmail synchronization, deadline checks, reminder firing, and FCM dispatch. The authenticated Flutter client reads the same backend state, exposes the AI mode selector on the Profile screen, and supports same-network laptop deployment through a build-time API base URL and a dual-stack IPv4/IPv6 server listener.",
    )

    inserted = insert_paragraph_after(p, "4.2 Selectable Decision Routing")
    inserted = insert_paragraph_after(
        inserted,
        "The selected backend mode changes only the uncertain-decision layer. Deterministic rules, local ML, validation, arbitration, persistence, notifications, and reply approval remain common to all modes.",
    )
    inserted = insert_paragraph_after(
        inserted,
        "Conventional mode: Gemini is the primary structured JSON provider and Groq is the automatic fallback. This path also remains responsible for reply drafting because the typed-decision models do not generate prose.",
        style="List Bullet",
        bold_prefix="Conventional mode:",
    )
    inserted = insert_paragraph_after(
        inserted,
        "Jev mode: TypeSafe Jev is called through OpenRouter's native Decisions endpoint with model typesafe/jev-1.13. One compact state and a set of bounded choice or noul questions are cached by content hash and reused across agents.",
        style="List Bullet",
        bold_prefix="Jev mode:",
    )
    inserted = insert_paragraph_after(
        inserted,
        "Laya mode: The Apache-2.0 Laya typed-decisions checkpoint runs locally through a process-wide lazy-loaded model and inference lock. It has no external inference fee, but its measured CPU latency and calibration on the 15-category task make it experimental on the current laptop.",
        style="List Bullet",
        bold_prefix="Laya mode:",
    )
    insert_paragraph_after(
        inserted,
        "Fallback rule: A missing, invalid, or low-confidence typed answer does not bypass safeguards; the unresolved field continues to Gemini and then Groq, or falls back to the deterministic result if providers are unavailable.",
        style="List Bullet",
        bold_prefix="Fallback rule:",
    )
    replace_paragraph(doc, "4.2 Detailed Model", "4.3 Detailed Model Architecture and Novelty Specifications")
    replace_paragraph(doc, "4.3 Design Choice", "4.4 Design Choice Justifications")
    replace_paragraph(doc, "4.4 Planned Experimental", "4.5 Experimental Plan and Current Measurements")
    replace_paragraph(
        doc,
        "5.1 Available Compute",
        "5.1 Available Compute and Infrastructure: Deterministic rules and the TF-IDF plus Logistic Regression classifier run on commodity CPU hardware. Jev is a lightweight hosted typed-decision option; Gemini and Groq require network access; and the local Laya typed checkpoint is approximately 843 MB and was substantially slower on the tested CPU-only laptop. The architecture therefore treats Laya as an experimental mode rather than a zero-cost production default.",
    )
    replace_paragraph(
        doc,
        "5.3 Estimated Training",
        "5.3 Measured Decision-Mode Performance: On the same five synthetic emails, conventional triage completed 5/5 runs with 2,135.4 ms p50 latency; Jev completed 5/5 shared typed-decision calls with 418.5 ms p50 latency and four accepted categories; warm Laya completed 5/5 calls with 85,216.7 ms p50 latency but no category exceeded AMAR's acceptance threshold. These measurements cover different decision stages and do not establish an end-to-end speed or token reduction claim.",
    )
    refs = find_paragraph(doc, "16. M. Alshammari")
    refs = insert_paragraph_after(
        refs,
        "17. TypeSafe, 'Jev 1.13 Model and Decisions API,' OpenRouter model documentation, accessed Sep. 2026.",
    )
    refs = insert_paragraph_after(
        refs,
        "18. N. Kishor M., 'Laya: Typed Decisions for Language Models,' Apache-2.0 open-source repository, version 0.3.5, 2026.",
    )
    insert_paragraph_after(
        refs,
        "19. Google and Groq, 'Gemini API and Groq Model API Documentation,' accessed Sep. 2026.",
    )

    update_common_table_text(doc)
    replace_embedded_images(
        doc,
        [(1400 / 900, ARCHITECTURE_PNG), (1400 / 950, NOVELTY_PNG)],
    )
    style_ieee(doc, report_kind="DA1")
    temp = DA1.with_suffix(".updated.docx")
    doc.save(temp)
    temp.replace(DA1)


def update_da2() -> None:
    doc = Document(DA2)
    replace_paragraph(
        doc,
        "AGENT AMAR:",
        "AGENT AMAR: Selectable Generative and Typed-Decision Routing for Multi-Agent Email Intelligence",
    )
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                if "[EXECUTIVE ABSTRACT & INDEX TERMS]" in cell.text:
                    replace_cell_text(
                        cell,
                        "Abstract - AGENT AMAR is a multi-user email intelligence system that combines deterministic rules, a calibrated local TF-IDF and Logistic Regression classifier, specialized Action, Deadline, and Priority agents, and a deterministic orchestrator. The current architecture adds a shared typed-decision service and three runtime-selectable modes: conventional Gemini with Groq failover, TypeSafe Jev through OpenRouter's Decisions API, and the local open-source Laya typed-decisions checkpoint. One bounded provider response can be reused across category, action, deadline, priority, and human-review decisions; unresolved fields remain subject to generative fallback and deterministic precedence. Google OAuth 2.0, incremental Gmail History synchronization, per-user sessions, AES-256-GCM field encryption, a SHA-256 audit chain, background monitoring, Firebase Cloud Messaging, and a Flutter client complete the end-to-end system. The established 58-email benchmark reports 93.1% classification accuracy and 77.6% local offload. A separate five-email stage-level comparison measured p50 latencies of 2,135.4 ms for conventional triage, 418.5 ms for Jev shared decisions, and 85,216.7 ms for warm CPU Laya inference; these stage-level measurements are not an end-to-end model ranking.\n\nIndex Terms - Multi-Agent Systems, Email Intelligence, Typed Decisions, Gemini, Groq, Jev, Laya, Deterministic Arbitration, Flutter, FastAPI.",
                    )

    replace_paragraph(
        doc,
        "The proposed AGENT AMAR system is organized",
        "AGENT AMAR is implemented as a decoupled client-server pipeline. Deterministic and local components remain the default path, while an operator-selected decision mode handles uncertain fields without changing persistence, monitoring, security, or user-interface behavior. The end-to-end flow spans four coordinated subsystems.",
    )
    replace_paragraph(
        doc,
        "3. Cascaded Triage Agent",
        "3. Deterministic-First Agent Pipeline: Triage runs rules and calibrated local ML before escalation. Action, Deadline, and Priority agents compute their local candidates independently. The orchestrator then decides whether uncertainty warrants the selected remote or local typed-decision mode.",
    )
    anchor = find_paragraph(doc, "3. Deterministic-First Agent Pipeline")
    new_p = insert_paragraph_after(
        anchor,
        "4. Shared Typed Decision Service: decision_service.py builds one compact email state and bounded choice or noul questions for category, importance, actions, deadline types, priority adjustment, and human review. A validated Jev or Laya bundle is reused by all agents and cached by content hash.",
        style="List Bullet",
    )
    replacements = [
        ("4. Action Agent", "5. Action Agent"),
        ("5. Deadline Agent", "6. Deadline Agent"),
        ("6. Priority Agent", "7. Priority Agent"),
        ("7. AMAR Orchestrator", "8. AMAR Orchestrator"),
        ("8. Cryptographic Persistence", "9. Cryptographic Persistence"),
        ("9. Proximity Monitor", "10. Proximity Monitor"),
        ("10. Delivery & Interface", "11. Delivery and Interface"),
    ]
    for old, new in replacements:
        paragraph = find_paragraph(doc, old)
        overwrite_paragraph(paragraph, paragraph.text.replace(old, new, 1))

    delivery = find_paragraph(doc, "11. Delivery and Interface")
    inserted = insert_paragraph_after(delivery, "3.2 Runtime AI Modes")
    inserted = insert_paragraph_after(
        inserted,
        "The authenticated Profile screen reads and updates a server-side mode store through GET and PUT /api/v1/system/ai-mode. The choice is global to this personal backend so API requests and the background Gmail scheduler use the same policy after a restart.",
    )
    inserted = insert_paragraph_after(
        inserted,
        "Conventional mode uses Gemini as the primary structured JSON provider and Groq as automatic failover. Jev mode uses typesafe/jev-1.13 at the OpenRouter Decisions endpoint. Laya mode loads convaiinnovations/laya/typed-decisions locally. Reply drafting remains on Gemini and Groq in every mode.",
    )
    insert_paragraph_after(
        inserted,
        "Each provider result is schema-validated and confidence-gated. Failure, timeout, or insufficient confidence returns control to the generative fallback or the deterministic candidate instead of failing the email-processing request.",
    )
    replace_paragraph(doc, "3.2 End-to-End", "3.3 End-to-End Multi-Agent Data Flow Sequence")
    replace_paragraph(doc, "3.3 Mathematical", "3.4 Mathematical Formulation and Gating Equations")
    replace_paragraph(doc, "3.4 Technologies", "3.5 Technologies Frameworks Hardware and Software Stack")

    replace_paragraph(
        doc,
        "The complete AGENT AMAR system has been implemented",
        "AGENT AMAR is implemented as a functional FastAPI and Flutter client-server prototype. The backend contains the agent pipeline, provider abstractions, authentication, encrypted persistence, scheduler, Gmail synchronization, and notification delivery. The Flutter application supplies authenticated inbox, deadline, reminder, review, and AI-mode controls for Android, iOS, and desktop targets.",
    )
    replace_paragraph(
        doc,
        "2. Cascaded Triage Agent",
        "2. Cascaded Triage Agent (app/agents/triage_agent.py): Applies deterministic rules and calibrated local ML first. An accepted shared typed category can resolve uncertainty; otherwise the agent requests structured Gemini output with Groq failover and finally preserves its deterministic result if providers fail.",
    )
    module_anchor = find_paragraph(doc, "2. Cascaded Triage Agent")
    insert_paragraph_after(
        module_anchor,
        "3. Decision and Mode Services (app/services/decision_service.py, ai_mode_service.py): Construct and cache one typed bundle for Jev or Laya, validate confidence thresholds, persist the selected conventional, Jev, or Laya mode, and expose mode status to the Flutter Profile screen.",
        style="List Bullet",
    )
    module_replacements = [
        ("3. Action & Deadline Agents", "4. Action and Deadline Agents"),
        ("4. Priority Agent & Proximity Engine", "5. Priority Agent and Proximity Engine"),
        ("5. Deterministic Orchestrator", "6. Deterministic Orchestrator"),
        ("6. Cryptographic Persistence & Push Delivery", "7. Cryptographic Persistence and Push Delivery"),
    ]
    for old, new in module_replacements:
        paragraph = find_paragraph(doc, old)
        overwrite_paragraph(paragraph, paragraph.text.replace(old, new, 1))

    replace_paragraph(
        doc,
        "Benchmarking was conducted",
        "The original local-classifier benchmark was conducted on commodity CPU hardware without GPU acceleration. The later selectable-mode benchmark used the current CPU-only laptop and the same five synthetic emails for each mode. The measurements below retain their original scope and are not combined into an unsupported end-to-end estimate.",
    )
    conclusion_anchor = find_paragraph(doc, "2. Cryptographic Integrity")
    heading = insert_paragraph_after(conclusion_anchor, "6.6 Runtime AI Mode Benchmark")
    scope = insert_paragraph_after(
        heading,
        "The live mode comparison measures conventional category triage and the Jev or Laya shared typed-decision stage. Provider fallback, Gmail network I/O, reply drafting, and complete orchestrator latency are excluded. The sample size is five emails.",
    )
    tail = add_table_after(
        scope,
        ["Mode and measured stage", "Success", "Category accuracy", "Accepted", "p50 ms", "p95 ms", "Observed API cost"],
        [
            ["Gemini -> Groq conventional triage", "5/5", "60%", "n/a", "2,135.4", "3,444.1", "Not captured"],
            ["Jev shared typed decision", "5/5", "100%", "80%", "418.5", "1,269.8", "$0.00033025 total"],
            ["Laya shared typed decision warm", "5/5", "60%", "0%", "85,216.7", "93,418.3", "$0 external API"],
        ],
    )
    insert_paragraph_after(
        tail,
        "Jev was the practical typed-decision candidate on this laptop in this small sample. Laya avoided an external inference charge but required approximately 85 seconds at p50 after warm-up, and its category outputs did not clear AMAR's threshold. Jev reported 7,863 input and 2,431 output tokens across five calls; the conventional same-subset token count was not captured, so no token-reduction percentage is claimed.",
    )
    replace_paragraph(
        doc,
        "AGENT AMAR successfully demonstrates",
        "AGENT AMAR now supports one deterministic multi-agent pipeline with three interchangeable uncertainty-resolution modes. The established 58-email evaluation reports 93.1% classification accuracy, 77.6% local offload, and complete recall for the reported critical academic classes. The newer stage-level benchmark indicates that Jev can return a shared typed bundle faster than the measured conventional triage path on the sampled emails, while CPU Laya remains experimental. Deterministic validation, Gemini-to-Groq failover, encrypted per-user state, background monitoring, and Flutter delivery remain active regardless of mode.",
    )
    replace_paragraph(
        doc,
        "Future work will expand",
        "Future work should rerun all three modes on a larger labeled corpus using identical end-to-end instrumentation, capture conventional token usage on the same samples, calibrate the 15-way Laya category probabilities, and evaluate GPU-backed Laya inference before any production default is changed.",
    )
    replace_paragraph(
        doc,
        "The complete, end-to-end source code",
        "The complete source code, datasets, benchmark scripts, authentication and database migrations, and Flutter client are available at https://github.com/24f2005141/AGENT_AMAR. Repository revision inspected: 6da2870; the architecture report also reflects the current working-tree updates.",
    )

    update_common_table_text(doc)
    for table in doc.tables:
        if table.rows and table.rows[0].cells and table.rows[0].cells[0].text.strip() == "Layer / Component":
            row = table.add_row()
            row.cells[0].text = "Selectable Decision Layer"
            row.cells[1].text = "OpenRouter Jev 1.13; Laya 0.3.5 typed checkpoint"
            row.cells[2].text = "One shared typed bundle with confidence gates and cache reuse"
            row = table.add_row()
            row.cells[0].text = "Generative Providers"
            row.cells[1].text = "Google Gemini primary; Groq gpt-oss-20b fallback"
            row.cells[2].text = "Structured fallback and reply drafting"
        for row in table.rows:
            for cell in row.cells:
                if "app/agents/triage_agent.py" in cell.text and "decision_service.py" not in cell.text:
                    updated = cell.text.replace(
                        "|   |   |-- services/          # Core backend infrastructure services",
                        "|   |   |-- services/          # Core backend infrastructure services\n"
                        "|   |   |   |-- decision_service.py    # Shared Jev/Laya typed decisions\n"
                        "|   |   |   |-- ai_mode_service.py     # Persistent runtime mode selection\n"
                        "|   |   |   |-- auth_session_service.py # Read-only bearer resolution\n"
                        "|   |   |-- api/routes_system.py       # GET/PUT AI mode endpoints",
                    )
                    replace_cell_text(cell, updated)

    replace_embedded_images(
        doc,
        [(1400 / 900, ARCHITECTURE_PNG), (1400 / 950, SEQUENCE_PNG)],
    )
    style_ieee(doc, report_kind="DA2")
    temp = DA2.with_suffix(".updated.docx")
    doc.save(temp)
    temp.replace(DA2)


if __name__ == "__main__":
    update_da1()
    update_da2()
    print(f"Updated {DA1.name} and {DA2.name}")

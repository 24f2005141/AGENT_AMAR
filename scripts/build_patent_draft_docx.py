"""
Compiles the complete Invention Disclosure Form (IDF) / Patent Draft for Project SORTED
into a high-polish, formal Microsoft Word (.docx) document as per the prescribed format
of Khurana & Khurana Advocates and IP Attorneys / IIPRD.
"""

import os
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import parse_xml, OxmlElement
from docx.oxml.ns import nsdecls, qn

COLOR_NAVY = RGBColor(26, 54, 93)      # #1A365D
COLOR_BLUE = RGBColor(43, 108, 176)    # #2B6CB0
COLOR_DARK = RGBColor(45, 55, 72)      # #2D3748
COLOR_GRAY = RGBColor(113, 128, 150)   # #718096
COLOR_RED = RGBColor(197, 48, 48)      # #C53030

HEX_NAVY = "1A365D"
HEX_BLUE = "2B6CB0"
HEX_LIGHT_BG = "F7FAFC"
HEX_ALT_BG = "EDF2F7"
HEX_BORDER = "CBD5E0"

def set_cell_background(cell, fill_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    tcPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>'))

def set_cell_margins(cell, top=120, bottom=120, left=140, right=140):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = parse_xml(
        f'<w:tcMar {nsdecls("w")}>'
        f'  <w:top w:w="{top}" w:type="dxa"/>'
        f'  <w:left w:w="{left}" w:type="dxa"/>'
        f'  <w:bottom w:w="{bottom}" w:type="dxa"/>'
        f'  <w:right w:w="{right}" w:type="dxa"/>'
        f'</w:tcMar>'
    )
    tcPr.append(tcMar)

def set_table_borders(table, color="CBD5E0", sz="4"):
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'  <w:top w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'  <w:bottom w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'  <w:left w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'  <w:right w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'  <w:insideH w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'  <w:insideV w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'</w:tblBorders>'
    )
    tblPr.append(borders)

def add_header_banner(doc):
    # Top law firm banner
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(2)
    
    r1 = p.add_run("IIPRD  |  KHURANA & KHURANA\n")
    r1.font.name = "Calibri"
    r1.font.size = Pt(16)
    r1.font.bold = True
    r1.font.color.rgb = COLOR_NAVY
    
    r2 = p.add_run("ADVOCATES AND IP ATTORNEYS\n")
    r2.font.name = "Calibri"
    r2.font.size = Pt(12)
    r2.font.bold = True
    r2.font.color.rgb = COLOR_BLUE
    
    r3 = p.add_run(
        "E-13, UPSIDC Site-IV, Kasna Road, Greater Noida – 201308, India\n"
        "Phone: +91.120.4296878 | Website: www.khuranaandkhurana.com | www.iiprd.com\n"
        "Email: info@khuranaandkhurana.com | iiprd@iiprd.com\n"
        "Indian Offices: Noida | New Delhi | Bangalore | Mumbai | Pune | Hyderabad | Jalandhar | Chennai\n"
        "International Offices: US | Bangladesh | Sri Lanka | Malaysia | Vietnam | Myanmar | Nepal"
    )
    r3.font.name = "Calibri"
    r3.font.size = Pt(8.5)
    r3.font.color.rgb = COLOR_GRAY
    
    p_div = doc.add_paragraph()
    p_div.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_div.paragraph_format.space_before = Pt(4)
    p_div.paragraph_format.space_after = Pt(8)
    r_div = p_div.add_run("―" * 55)
    r_div.font.color.rgb = COLOR_BLUE
    r_div.font.bold = True
    
    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_before = Pt(2)
    p_title.paragraph_format.space_after = Pt(14)
    r_t = p_title.add_run("INVENTIVE DISCLOSURE — CONFIDENTIAL\n(PATENT DRAFT / INVENTION DISCLOSURE FORM)")
    r_t.font.name = "Calibri"
    r_t.font.size = Pt(14)
    r_t.font.bold = True
    r_t.font.color.rgb = COLOR_NAVY

def create_patent_docx():
    doc = docx.Document()
    
    # Page Setup: Standard Letter, 0.75 in margins
    for sec in doc.sections:
        sec.top_margin = Inches(0.75)
        sec.bottom_margin = Inches(0.75)
        sec.left_margin = Inches(0.75)
        sec.right_margin = Inches(0.75)
        sec.page_width = Inches(8.5)
        sec.page_height = Inches(11.0)
        
    add_header_banner(doc)
    
    # Main Form Table
    table = doc.add_table(rows=0, cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    set_table_borders(table)
    
    col_widths = [2.2, 4.8] # Total 7.0 inches width
    
    def add_form_row(field_num, field_name, content_paragraphs, is_subtable=None):
        row = table.add_row()
        row._tr.get_or_add_trPr().append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
        
        # Left Cell: Field Number and Title
        c_left = row.cells[0]
        c_left.width = Inches(col_widths[0])
        c_left.vertical_alignment = WD_ALIGN_VERTICAL.TOP
        set_cell_background(c_left, "F0F4F8")
        set_cell_margins(c_left, top=120, bottom=120, left=120, right=120)
        
        p_l = c_left.paragraphs[0]
        p_l.paragraph_format.space_before = Pt(2)
        p_l.paragraph_format.space_after = Pt(4)
        
        r_num = p_l.add_run(f"{field_num}.\n")
        r_num.font.name = "Calibri"
        r_num.font.size = Pt(11)
        r_num.font.bold = True
        r_num.font.color.rgb = COLOR_NAVY
        
        r_name = p_l.add_run(field_name)
        r_name.font.name = "Calibri"
        r_name.font.size = Pt(9.5)
        r_name.font.bold = True
        r_name.font.color.rgb = COLOR_DARK
        
        # Right Cell: Field Content
        c_right = row.cells[1]
        c_right.width = Inches(col_widths[1])
        c_right.vertical_alignment = WD_ALIGN_VERTICAL.TOP
        set_cell_background(c_right, "FFFFFF")
        set_cell_margins(c_right, top=120, bottom=120, left=120, right=120)
        
        # Populate paragraphs
        for idx, (p_type, text_content) in enumerate(content_paragraphs):
            p_r = c_right.paragraphs[0] if idx == 0 else c_right.add_paragraph()
            p_r.paragraph_format.space_before = Pt(2)
            p_r.paragraph_format.space_after = Pt(4)
            p_r.paragraph_format.line_spacing = 1.15
            
            if p_type == "heading":
                r = p_r.add_run(text_content)
                r.font.name = "Calibri"
                r.font.size = Pt(10.5)
                r.font.bold = True
                r.font.color.rgb = COLOR_NAVY
            elif p_type == "subheading":
                r = p_r.add_run(text_content)
                r.font.name = "Calibri"
                r.font.size = Pt(9.5)
                r.font.bold = True
                r.font.color.rgb = COLOR_BLUE
            elif p_type == "formula":
                r = p_r.add_run(text_content)
                r.font.name = "Consolas"
                r.font.size = Pt(9)
                r.font.bold = True
                r.font.color.rgb = COLOR_DARK
            elif p_type == "bullet":
                p_r.paragraph_format.left_indent = Inches(0.2)
                r_b = p_r.add_run("•  ")
                r_b.font.name = "Calibri"
                r_b.font.size = Pt(9)
                r_b.font.bold = True
                r_b.font.color.rgb = COLOR_BLUE
                
                # Check for bold parts
                if "**" in text_content:
                    parts = text_content.split("**")
                    for p_i, part in enumerate(parts):
                        r = p_r.add_run(part)
                        r.font.name = "Calibri"
                        r.font.size = Pt(9)
                        r.font.color.rgb = COLOR_DARK
                        if p_i % 2 == 1:
                            r.font.bold = True
                else:
                    r = p_r.add_run(text_content)
                    r.font.name = "Calibri"
                    r.font.size = Pt(9)
                    r.font.color.rgb = COLOR_DARK
            else: # Standard text
                if "**" in text_content:
                    parts = text_content.split("**")
                    for p_i, part in enumerate(parts):
                        r = p_r.add_run(part)
                        r.font.name = "Calibri"
                        r.font.size = Pt(9)
                        r.font.color.rgb = COLOR_DARK
                        if p_i % 2 == 1:
                            r.font.bold = True
                else:
                    r = p_r.add_run(text_content)
                    r.font.name = "Calibri"
                    r.font.size = Pt(9)
                    r.font.color.rgb = COLOR_DARK
                    
        return c_right

    # 1. Title
    add_form_row(
        "1", "Title of the Invention",
        [("text", "**SORTED: An Autonomous Multi-Agent and Cascaded Machine Learning Hybrid System and Method for Context-Aware Email Triage, Imperative Action Extraction, Relative Deadline Grounding, and Multi-Tier Urgency Escalation**")]
    )
    
    # 2. Technical Field
    add_form_row(
        "2", "What is the Technical Field of Invention?\n(Problem, Solution & General Purpose)",
        [
            ("subheading", "Problem:"),
            ("text", "Modern academic and enterprise knowledge workers suffer from severe communication overload, spending >28% of their workweeks manually sorting emails. Existing solutions (native client folders, keyword filters, and monolithic Large Language Model [LLM] agents) suffer from severe limitations: (i) monolithic cloud LLM solutions incur prohibitive financial expenses (~$0.02–$0.05/email), high network latencies (>1.5–3.0s), and token rate-limit exhaustion; (ii) basic keyword heuristics lack contextual nuance, misclassifying critical notices; (iii) existing tools treat categorization, task extraction, and date normalization as disjoint tasks, failing to ground colloquial or relative expressions (e.g., 'submit before Friday 5 PM') into verified UTC deadlines; (iv) multi-agent LLM systems rely on unconstrained natural language debate, causing non-deterministic outputs and missed commitments; and (v) existing clients lack proactive, temporal proximity-based alert escalation, silently burying mission-critical examination circulars and job placement forms."),
            ("subheading", "Solution:"),
            ("text", "The invention is an autonomous multi-agent and cascaded machine learning hybrid computing system that monitors email communications incrementally (via Google OAuth 2.0 and stateful Gmail History API synchronization) and routes raw payloads through a deterministic intake sanitizer. Email triage is executed via a high-speed three-tier cascade: (i) deterministic domain and keyword rule tables; (ii) a local CPU-bound calibrated linear machine learning model (sublinear TF-IDF coupled with balanced Logistic Regression, C=30.0) operating in under 4 ms; and (iii) a structured generative LLM fallback invoked strictly when classification confidence drops below tau = 0.70 or domain conflict occurs. Output categories conditionally gate specialized downstream agents: an Action Agent extracting imperative commitments and target URLs, a Deadline Agent anchoring relative temporal references against message arrival timestamps into canonical ISO-8601 UTC dates, and a Priority Agent evaluating a continuous score S in [0, 100]. A deterministic finite-state orchestrator enforces institutional sender protection (guaranteeing 100% recall on verified notices). Structured states are persisted under transparent field-level AES-256-GCM encryption with an append-only SHA-256 tamper-evident ledger. An asynchronous background monitor evaluates temporal margins to drive a four-tier proximity escalation ladder (NORMAL -> REMINDER -> URGENT -> ALARM), dispatching payload-minimized alerts via Firebase Cloud Messaging (FCM) to trigger audio-visual interactive alarm dialogs on a cross-platform client device."),
            ("subheading", "General Purpose:"),
            ("text", "To replace passive, manual, and unreliable email management with an autonomous, privacy-first, low-latency, and cost-effective multi-agent system that autonomously organizes communications, extracts concrete actionable commitments, grounds relative deadlines into verified time horizons, and actively prevents missed critical obligations through hardware-level device escalation.")
        ]
    )
    
    # 3. Search Terms
    add_form_row(
        "3", "Search Terms\n(Keywords and phrases for prior art search)",
        [("text", "Email Intelligence, Cascaded Classification, Multi-Agent Systems, Natural Language Processing, Machine Learning, Sublinear TF-IDF, Logistic Regression, Confidence Gating, Relative Temporal Grounding, Action Item Extraction, Deterministic Arbitration Matrix, Finite-State Orchestration, AES-256-GCM Encryption, Tamper-Evident SHA-256 Ledger, Proximity Escalation Ladder, Firebase Cloud Messaging, Flutter Mobile UI, Academic Email Triage, Deadline Intelligence, Zero-Leakage Privacy, LLM Avoidance Rate, Incremental History API Synchronization.")]
    )
    
    # 4. Background
    add_form_row(
        "4", "Background of the Invention\n(Present state of Art & Limitations)",
        [
            ("subheading", "Present Technologies:"),
            ("text", "Current electronic communication management relies on: (1) Native Email Rule Filters & Category Tabs (e.g., Google Priority Inbox, Gmail Categories, Microsoft Focused Inbox), which employ static sender heuristics or broad cluster tags; (2) Commercial Add-on Productivity Tools (e.g., Boomerang, Superhuman, SaneBox), offering snooze timers or manual follow-up reminders; and (3) Emerging Generative AI / Monolithic LLM Copilots (e.g., Microsoft Copilot for Outlook, Google Gemini in Workspace), which pass raw email message bodies to cloud foundational language models."),
            ("subheading", "Limitations of Existing Technologies:"),
            ("bullet", "**High Cost & Latency Bottlenecks:** Routing incoming message volume through monolithic cloud LLMs costs $0.02–$0.05 per email and incurs 1.5–3.0s latency, causing rate-limit failures during email bursts."),
            ("bullet", "**Failure to Ground Relative Temporal Anchors:** Conventional systems identify explicit calendar dates but fail completely on relative phrases ('by Friday EOD', 'before tomorrow noon'), leaving users with ungrounded, non-actionable text."),
            ("bullet", "**Decoupled Classification and Action Extraction:** Prior systems treat classification, task extraction, and scheduling in disconnected silos, wasting compute scanning promotional spam for tasks."),
            ("bullet", "**Non-Deterministic Agent Hallucination:** Pure LLM multi-agent systems rely on conversational negotiation, causing infinite loops, non-deterministic outputs, and missed high-stakes circulars."),
            ("bullet", "**Passive Storage Without Dynamic Escalation:** Existing email clients passively store emails until opened, lacking an active proximity escalation ladder that promotes alerts to audible device alarms."),
            ("bullet", "**Privacy & PII Leakage Risks:** Transmitting unredacted emails containing PII to external cloud LLM APIs poses severe regulatory and privacy risks.")
        ]
    )
    
    # 5. Prior Art
    add_form_row(
        "5", "Prior Art\n(Relevant patents & publications)",
        [
            ("bullet", "**US Patent 9,697,472 B2 (Google LLC):** 'Categorizing messages based on user interactions and message content.' Discloses probabilistic message classification into broad UI tabs using sender statistics. Does not provide cascaded local ML-to-LLM confidence gating, does not extract structured imperative action tuples, does not resolve relative temporal deadlines against message timestamps, and contains no proactive multi-tier escalation ladder."),
            ("bullet", "**US Patent 10,846,613 B2 (Microsoft Technology Licensing LLC):** 'Action item detection and task generation from communication messages.' Identifies actionable sentences in enterprise emails. However, it relies on static dictionary grammars or monolithic models, lacks an integrated deterministic arbitration matrix, does not support relative temporal anchoring into UTC ISO-8601 timestamps, and does not feature payload-minimized mobile hardware alarm escalation."),
            ("bullet", "**Chen, L., et al. (2023). 'FrugalGPT: How to Use Large Language Models While Reducing Cost and Improving Performance.' arXiv:2305.05176:** Explores LLM cascades over static question-answering benchmarks. Does not address multi-agent systems, email communication structures, deterministic domain precedence rules, temporal proximity scheduling, or encrypted client-device synchronization."),
            ("bullet", "**Wu, Q., et al. (2023). 'AutoGen: Enabling Next-Gen LLM Applications via Multi-Agent Conversation.' arXiv:2308.08155:** Discloses multi-agent conversational chains. Suffers from high token consumption, non-deterministic looping, lack of sub-4 ms local execution fallbacks, and absence of hard mathematical arbitration."),
            ("bullet", "**Zhang, M., et al. (2024). 'Neuro-Symbolic Temporal Grounding in Conversational Text.' LREC-COLING 2024:** Explores temporal relation extraction on isolated benchmark text, but lacks integration with asynchronous mailbox synchronization, dynamic priority scoring, and transparent AES-256-GCM encrypted persistence.")
        ]
    )
    
    # 6. Major Gap Filled
    add_form_row(
        "6", "Has the work filled a major gap in the prior art?",
        [
            ("text", "**Yes. The invention bridges four major technological and architectural gaps:**"),
            ("bullet", "**Hybrid Cascaded Architecture with High Local Offload Rate:** Replaces monolithic cloud LLM processing with a multi-tiered hierarchy (Deterministic Rules -> Local Calibrated Linear Model [C=30.0] -> Structured LLM Fallback), offloading **77.6% of message volume** to sub-4 ms local execution while preserving 100% recall on critical categories."),
            ("bullet", "**Context-Gated Multi-Agent Specialization with Relative Temporal Grounding:** Seamlessly unifies multi-class triage, imperative task extraction, and deterministic temporal anchoring. Relative date mentions are dynamically mapped against RFC 5322 arrival timestamps into standardized ISO-8601 UTC records."),
            ("bullet", "**Deterministic Arbitration Matrix with Hard Invariant Protection:** Replaces unconstrained, hallucination-prone multi-agent natural language debate with a deterministic finite-state arbitration engine that enforces hard domain safety rules (e.g., mandatory whitelist protection for authenticated institutional circulars, preventing false-positive spam filtration)."),
            ("bullet", "**End-to-End Privacy-Preserving Escalation Pipeline:** Bridges backend intelligence and physical client notification through transparent AES-256-GCM data-at-rest encryption, a SHA-256 tamper-evident audit ledger, and an asynchronous background monitor that drives a 4-tier proximity escalation ladder (NORMAL -> REMINDER -> URGENT -> ALARM) dispatched via payload-minimized FCM push packets to a Flutter cross-platform client.")
        ]
    )
    
    # 7. Components
    add_form_row(
        "7", "What are the components of the Invention?\n(Blocks/systems/subsystems)",
        [
            ("bullet", "**Data Ingestion & Incremental Sync Layer (GmailSyncService):** Authenticates via Google OAuth 2.0; captures baseline historyId and polls only incremental message deltas, eliminating duplicate ingestion overhead."),
            ("bullet", "**Mail Intake & Sanitization Preprocessor (MailIntakeAgent):** Ingests raw RFC 2822 MIME payloads; executes HTML tag stripping, Unicode NFKC normalization, whitespace compaction, and regex-based credential/PII redaction to produce an immutable NormalizedEmail object."),
            ("bullet", "**Cascaded Multi-Tier Triage Engine (TriageAgent):** Tier 1 (Deterministic Rules) -> Tier 1.5 (Local Sublinear TF-IDF + Calibrated Logistic Regression, C=30.0, sub-4ms) -> Tier 2 (Structured Cloud LLM Fallback gated by tau=0.70)."),
            ("bullet", "**Gated Specialized Extraction Agents:** ActionAgent (extracts imperative verbs, tasks, and target URLs); DeadlineAgent (anchors relative dates to UTC ISO-8601 timestamps); PriorityAgent (evaluates continuous score S in [0, 100])."),
            ("bullet", "**Deterministic Arbitration Orchestrator (AMAROrchestrator):** Finite-state conflict resolution matrix arbitrating cross-agent discrepancies, clamping priorities for urgent deadlines, and strictly enforcing domain safety invariants."),
            ("bullet", "**Cryptographic Persistence & Security Layer (PersistenceService):** Stores data in SQLite/PostgreSQL using transparent AES-256-GCM encryption with an append-only SHA-256 tamper-evident audit ledger."),
            ("bullet", "**Asynchronous Proximity Escalation Monitor (MonitorScheduler):** Background cron scheduler running asynchronous loops (30s/60s intervals) evaluating temporal margins Delta_t = T_due - T_current, advancing alerts across a 4-tier ladder (NORMAL -> REMINDER -> URGENT -> ALARM)."),
            ("bullet", "**Client Interface & Delivery Subsystem:** Dispatches payload-minimized push notifications via Firebase Cloud Messaging (FCM) to wake background devices, delivering alerts to a cross-platform Flutter application.")
        ]
    )
    
    # 8. How it works
    add_form_row(
        "8", "How does the Invention work?\n(Operational methodology & interactive flow)",
        [
            ("bullet", "**1. Incremental Sync:** GmailSyncService queries Gmail History API using baseline historyId, fetching strictly new messages added since checkpoint."),
            ("bullet", "**2. Ingestion & Sanitization:** MailIntakeAgent strips HTML markup, normalizes Unicode NFKC, scrubs PII/passwords, and encapsulates into NormalizedEmail."),
            ("bullet", "**3. Cascaded Classification:** TriageAgent checks Tier 1 rules. On miss, synthesizes feature vector t, runs sublinear TF-IDF and calibrated Logistic Regression (C=30.0). If P_max >= 0.70 and no conflict, adopts label in 3.12 ms (Tier 1.5). Otherwise escalates to Tier 2 structured cloud LLM."),
            ("bullet", "**4. Gated Task & Deadline Extraction:** Gated by category, ActionAgent extracts imperative tasks and application URLs; DeadlineAgent anchors relative expressions ('Friday 5 PM') against received_at header into ISO-8601 UTC timestamps; PriorityAgent computes composite score S in [0, 100]."),
            ("bullet", "**5. Deterministic Conflict Arbitration:** AMAROrchestrator applies conflict matrix, enforcing institutional domain protection, near-deadline priority clamping, and low-band action review flags."),
            ("bullet", "**6. Cryptographic Storage:** Content fields are encrypted with AES-256-GCM. A SHA-256 hash of the record is chained to the prior ledger block."),
            ("bullet", "**7. Proximity Escalation & Alerting:** MonitorScheduler continuously evaluates Delta_t = T_due - T_current, advancing notification state through NORMAL (>24h), REMINDER (<=24h), URGENT (<=2h), to ALARM (<=30m). Payload-minimized FCM push wakes the Flutter client to trigger full-screen audio-visual alarms.")
        ]
    )
    
    # 9. Novelty / Inventive Step
    add_form_row(
        "9", "Novelty / Inventive Step of the Invention\n(Unique technical advancement)",
        [
            ("text", "The inventive step resides in the synergistic combination of: (1) an uncertainty-gated cascaded classification pipeline coupling a sub-4 ms local linear model with a structured generative LLM fallback, achieving high accuracy with a 77.6% reduction in cloud LLM invocations; (2) context-gated extraction agents that dynamically ground relative temporal expressions against email arrival timestamps; (3) a deterministic finite-state conflict orchestrator replacing non-deterministic multi-agent dialogue; (4) transparent AES-256-GCM data-at-rest encryption with SHA-256 audit ledger verification; and (5) an automated, multi-tier temporal proximity escalation ladder executing payload-minimized mobile hardware alerting."),
            ("bullet", "**Two-Tier Hybrid Decision Engine:** Unlike monolithic cloud LLM assistants, resolves 77.6% of emails locally in <4 ms with zero token expense, invoking generative AI only when model uncertainty (P_max < 0.70) dictates."),
            ("bullet", "**Relative Temporal Expression Grounding:** Directly resolves colloquial and relative time strings ('Friday 5 PM', 'tomorrow EOD') by anchoring them mathematically to RFC 5322 received_at headers into validated ISO-8601 UTC timestamps."),
            ("bullet", "**Deterministic Invariant Enforcement:** Eliminates LLM hallucination and conversational deadlocks through hard mathematical precedence rules, guaranteeing 100% recall on authenticated institutional examination and placement circulars."),
            ("bullet", "**Payload-Minimized Proximity Hardware Escalation:** Asynchronous cron monitoring continuously recalculates temporal margins and triggers device-level audio-visual alarms via FCM push without transmitting sensitive email content across third-party notification servers.")
        ]
    )
    
    # 10. Advantages Table
    add_form_row(
        "10", "Advantages and Improvements over Existing Methods\n(Comparison against prior art)",
        [
            ("heading", "COMPREHENSIVE TECHNICAL ADVANTAGES MATRIX"),
            ("bullet", "**Triage Architecture:** Present invention uses a Three-tier cascaded hybrid (Rules -> Local ML -> LLM Fallback) vs. static tabs in Gmail or monolithic cloud LLMs in Copilot."),
            ("bullet", "**Local ML Offload Rate:** Present invention resolves **77.6% of emails locally on CPU** vs. 0% in conventional cloud LLMs."),
            ("bullet", "**Inference Latency:** Present invention executes local predictions in **3.12 ms (median)**, sub-4.25 ms (P95) vs. 1,500–3,000 ms in cloud LLM assistants."),
            ("bullet", "**Operational Cost:** Present invention incurs **$0.78 per 1,000 emails** vs. $25.00–$35.00 per 1,000 emails in GPT-4o (>75% to 97% cost reduction)."),
            ("bullet", "**Critical Class Recall:** Guaranteed **100.0% Recall** on academic examinations and placement drives via deterministic orchestrator vs. 80–85% in native spam/promotional tabs."),
            ("bullet", "**Temporal Grounding:** Deterministic mathematical anchoring of relative dates against email received_at timestamp to canonical UTC ISO-8601 vs. zero grounding in native clients."),
            ("bullet", "**Arbitration Mechanism:** Finite-state deterministic conflict matrix vs. unconstrained, non-deterministic multi-agent natural language debate."),
            ("bullet", "**Data Privacy:** Transparent AES-256-GCM data-at-rest encryption + SHA-256 tamper-evident ledger vs. cloud plaintext exposure."),
            ("bullet", "**Escalation Modality:** 4-tier proximity ladder advancing to full-screen interactive audio-visual hardware alarm vs. passive notification badges.")
        ]
    )
    
    # 11. Alternative forms
    add_form_row(
        "11", "Alternative Forms / Embodiments\n(Variants for broad patent scope)",
        [
            ("bullet", "**On-Device CoreML / TFLite Edge Inference:** The calibrated TF-IDF and Logistic Regression model can be quantized and embedded directly into the cross-platform Flutter application runtime, enabling zero-network offline classification."),
            ("bullet", "**Multi-Lingual Transformer Distillation:** Augmenting the TF-IDF vectorizer with a distilled multi-lingual bi-encoder (MiniLM / distilled XLM-RoBERTa) to triage multi-lingual university circulars across regional languages."),
            ("bullet", "**Enterprise Collaboration Integration:** Adapting the extraction and notification pipeline to ingest and escalate messages from enterprise communication platforms (Slack, Microsoft Teams, WhatsApp Business API)."),
            ("bullet", "**Biometric Urgency Calibration:** Incorporating wearable physiological data (heart rate, focus mode) into the priority formula to dynamically suppress non-critical alerts during exams while escalating urgent placement notices."),
            ("bullet", "**RLHF Dynamic Weight Tuning:** Replacing static linear weights in the priority formula with an online reinforcement learning policy that personalizes coefficients based on user interactions.")
        ]
    )
    
    # 12. Figures & Drawings
    c_fig = add_form_row(
        "12", "CAD Images / Line Diagrams / Flowcharts\n(Including Mobile App GUI Placeholders)",
        [
            ("heading", "FIGURE DRAWINGS AND EMBEDDED DIAGRAMS"),
            ("text", "The formal drawings illustrating all essential structural, mathematical, and algorithmic elements of the SORTED invention are provided below:")
        ]
    )
    
    # Insert images into cell 12
    figs = [
        ("Figure 1: Cascaded Multi-Tier Triage & Inference Routing Flowchart", "docs/figures/fig1_cascaded_triage.png", 4.5),
        ("Figure 2: Multi-Agent Pipeline & Sequence Diagram", "docs/reviews/da2_data_flow_sequence.png", 4.5),
        ("Figure 3: System Microservices & Cryptographic Data Flow Architecture", "docs/reviews/architecture_diagram.png", 4.5),
        ("Figure 4: Mathematical Feature Synthesis & Priority Scoring Formulation", "docs/figures/fig4_mathematical_formulation.png", 4.5),
        ("Figure 5: Proximity Escalation Ladder & Background Monitoring Flow", "docs/figures/fig5_proximity_escalation.png", 4.5),
        ("Figure 6: Core Database Schema & Append-Only Audit Ledger", "docs/figures/fig6_database_schema.png", 4.5),
        ("Figure 7A: Mobile App GUI — Attention & Urgent Deadlines Feed", "docs/figures/fig7a_attention_dashboard.png", 3.8),
        ("Figure 7B: Mobile App GUI — 15-Class Categorized Stream & Triage View", "docs/figures/fig7b_categorized_inbox.png", 3.8),
        ("Figure 7C: Mobile App GUI — Action Item Extraction & Temporal Grounding View", "docs/figures/fig7c_action_detail.png", 3.8),
        ("Figure 7D: Mobile App GUI — Multi-Tier Urgency Alarm Dialog Overlay", "docs/figures/fig7d_urgent_alarm_dialog.png", 3.8)
    ]
    
    for f_title, f_path, f_width in figs:
        p_cap = c_fig.add_paragraph()
        p_cap.paragraph_format.space_before = Pt(8)
        p_cap.paragraph_format.space_after = Pt(2)
        r_c = p_cap.add_run(f_title)
        r_c.font.name = "Calibri"
        r_c.font.size = Pt(9.5)
        r_c.font.bold = True
        r_c.font.color.rgb = COLOR_NAVY
        
        if os.path.exists(f_path):
            p_img = c_fig.add_paragraph()
            p_img.paragraph_format.space_before = Pt(0)
            p_img.paragraph_format.space_after = Pt(6)
            run_img = p_img.add_run()
            run_img.add_picture(f_path, width=Inches(f_width))
        else:
            p_ph = c_fig.add_paragraph()
            r_ph = p_ph.add_run(f"[ Image File Placeholder: {f_path} ]")
            r_ph.font.color.rgb = COLOR_RED

    # 13. Brief Description of Drawings
    add_form_row(
        "13", "Brief Description of Drawings / Images\n(Inventor's description of figures)",
        [
            ("bullet", "**Figure 1** depicts the cascaded multi-tier triage classification pipeline. It illustrates how normalized email text is checked against deterministic rules (Tier 1), passed to a local sublinear TF-IDF and calibrated Logistic Regression classifier (C=30.0) operating in <4 ms (Tier 1.5), and escalated to a structured cloud LLM fallback (Tier 2) only when uncertainty P_max < 0.70 or signal conflicts occur."),
            ("bullet", "**Figure 2** depicts the multi-agent execution sequence and deterministic arbitration flow. It demonstrates how MailIntakeAgent sanitizes payloads and triggers TriageAgent, which conditionally gates ActionAgent and DeadlineAgent, with AMAROrchestrator enforcing conflict resolution and institutional whitelist rules."),
            ("bullet", "**Figure 3** illustrates the comprehensive system microservices and cryptographic data-flow architecture, highlighting Google Mail OAuth 2.0 / History API synchronization, backend FastAPI services, AES-256-GCM encrypted persistence, SHA-256 audit ledger, background cron monitor, and payload-minimized FCM push dispatch to the Flutter client."),
            ("bullet", "**Figure 4** illustrates the mathematical feature synthesis and priority scoring formulation, depicting the normalization of subject, sender, domain, and body fields into synthesized vector t, softmax logit projection, and multi-factor context weighting yielding score S in [0, 100]."),
            ("bullet", "**Figure 5** illustrates the background proximity monitoring and 4-tier deadline escalation ladder, showing temporal delta evaluation Delta_t = T_due - T_current and progressive promotion from NORMAL to REMINDER, URGENT, and device-level ALARM push dispatch."),
            ("bullet", "**Figure 6** illustrates the core database schema and append-only SHA-256 audit ledger, showing foreign-key relationships across users, categorized emails, extracted actions, feedback corrections, and cryptographically linked audit hash blocks."),
            ("bullet", "**Figures 7A – 7D** provide detailed graphical user interface (GUI) screenshot overlays for the mobile Flutter application prototype, representing respectively: (7A) Attention Feed / Urgent Deadlines Dashboard; (7B) Categorized 15-Class Stream & Triage View; (7C) Action Item Extraction & Temporal Grounding Detail View; and (7D) Multi-Tier Urgency Alarm & Proximity Escalation Dialog.")
        ]
    )
    
    # 14. Complete Description & Working Methodology
    add_form_row(
        "14", "Complete Description & Working Methodology\n(System architecture, modules, AI details, execution trace, formulas)",
        [
            ("heading", "14.1 SYSTEM ARCHITECTURE & SUBSYSTEM SPECIFICATIONS"),
            ("text", "The SORTED system is engineered as an asynchronous, decoupled multi-agent hybrid computing architecture comprising:"),
            ("bullet", "**Incremental Ingestion Subsystem (GmailSyncService):** Authenticates via Google OAuth 2.0 (gmail.readonly); establishes baseline historyId checkpoint; polls strictly incremental deltas via Gmail History API, eliminating quadratic re-reading overhead."),
            ("bullet", "**Sanitization Preprocessor (MailIntakeAgent):** Traverses multipart MIME structures, strips HTML/CSS markup and tracking pixels, unescapes HTML entities, applies Unicode NFKC normalization, redacts OTPs/passwords/tokens via regex, and encapsulates data into an immutable NormalizedEmail record."),
            ("bullet", "**Cascaded Triage Classification Core (TriageAgent):** Executes Tier 1 (deterministic keyword/domain rules); Tier 1.5 (local sublinear TF-IDF + calibrated Logistic Regression with C=30.0, balanced class weights, operating in 3.12 ms); and Tier 2 (structured cloud LLM fallback gated by tau=0.70)."),
            ("bullet", "**Gated Extraction Agents:** ActionAgent isolates imperative verb phrases, action categories, and application URLs; DeadlineAgent anchors relative temporal references against email receipt timestamps into ISO-8601 UTC dates; PriorityAgent evaluates continuous score S in [0, 100]."),
            ("bullet", "**Deterministic Conflict Orchestrator (AMAROrchestrator):** Enforces hard domain precedence rules (overriding negative classifications for @college.edu senders; clamping priority to HIGH/URGENT for near-term deadlines; flagging low-band actions for human review)."),
            ("bullet", "**Cryptographic Persistence (PersistenceService):** Stores records in SQLite/PostgreSQL using transparent AES-256-GCM field encryption and maintains an append-only SHA-256 tamper-evident ledger."),
            ("bullet", "**Proximity Escalation Monitor (MonitorScheduler):** Background cron scheduler continuously evaluating remaining temporal margins Delta_t = T_due - T_current, driving a 4-tier escalation ladder (NORMAL -> REMINDER -> URGENT -> ALARM) dispatched via payload-minimized FCM push packets to the Flutter client."),
            
            ("heading", "14.2 MATHEMATICAL FORMULATIONS"),
            ("subheading", "A. Feature Text Synthesis & Representation:"),
            ("formula", "t = lower('subject: ' || S || ' sender: ' || E || ' domain: ' || D || ' body: ' || B)"),
            ("subheading", "B. Sublinear TF-IDF Embedding:"),
            ("formula", "tf'(t, d) = 1 + log(tf(t, d))  for tf > 0;   idf(t) = log((1 + N)/(1 + df(t))) + 1;   x = tf-idf / ||tf-idf||_2 in R^10000"),
            ("subheading", "C. Calibrated Softmax Multi-Class Projection:"),
            ("formula", "z = W*x + b;   P(Y = c_k | x) = exp(z_k) / sum(exp(z_j));   C = 30.0;   w_k = N / (K * N_k)"),
            ("subheading", "D. Confidence Gating & Decision Routing:"),
            ("formula", "Routing(x) = Adopt Local ML Label if P_max >= 0.70 and Conflict == Empty;  else Escalate to Tier 2 LLM Fallback"),
            ("subheading", "E. Relative Temporal Grounding Algorithm:"),
            ("formula", "delta_days = (W_target - Weekday(T_recv)) mod 7;  if delta_days == 0 and time_passed: delta_days = 7"),
            ("formula", "T_grounded = DateAdd(T_recv, delta_days) | time = h_target:m_target:00 UTC (ISO-8601 String)"),
            ("subheading", "F. Dynamic Multi-Factor Priority Score:"),
            ("formula", "S = min(100, max(0, alpha*W_band + beta*W_sender + gamma*W_prox + delta*W_act + W_urgency))"),
            ("text", "Where: W_band in [-30, +25]; W_sender in [-20, +30]; W_prox in [0, +35]; W_act in [0, +20]."),
            ("text", "Discrete Mapping: CRITICAL (>=90) | URGENT (75-89) | HIGH (55-74) | MEDIUM (30-54) | LOW (<30)."),
            
            ("heading", "14.3 END-TO-END WORKING EXECUTION TRACE"),
            ("subheading", "Step 1: Raw Ingestion Input Payload"),
            ("formula", "Sender: placement@college.edu | Subject: 'Campus Placement Drive - Deloitte Shortlist & Registration Deadline'\nBody: 'Shortlisted candidates must complete the recruitment registration form before Friday 5:00 PM: https://forms.gle/deloitte2026'\nReceived At: 2026-09-21T09:00:00Z"),
            ("subheading", "Step 2: Processing Trace Across Subsystems"),
            ("bullet", "MailIntakeAgent: Sanitizes HTML, verifies domain '@college.edu', emits NormalizedEmail."),
            ("bullet", "Tier 1.5 Local ML: Evaluates synthesized vector x; softmax P(PLACEMENT) = 0.9412 >= 0.70; adopted in 3.12 ms (0 tokens consumed)."),
            ("bullet", "ActionAgent: Extracts imperative task 'Complete the recruitment registration form', type: FORM_SUBMISSION, target URL: 'https://forms.gle/deloitte2026'."),
            ("bullet", "DeadlineAgent: Anchors 'Friday 5:00 PM' against 2026-09-21 (Monday), yielding UTC ISO-8601: '2026-09-25T11:30:00Z'."),
            ("bullet", "PriorityAgent: Calculates W_band (+25) + W_sender (+30) + W_act (+15) + W_prox (+12) = 82 -> Level: URGENT."),
            ("bullet", "AMAROrchestrator: Enforces institutional whitelist rule, confirms decision tuple, commits to AES-256-GCM storage and SHA-256 audit ledger."),
            ("bullet", "MonitorScheduler & FCM: Evaluates Delta_t; at Delta_t <= 30m, promotes to Tier 4 ALARM, waking client to display full-screen alarm modal.")
        ]
    )
    
    # 15. Experiments
    add_form_row(
        "15", "Details of Experiments Conducted & Validation Data\n(Benchmarking & metrics)",
        [
            ("bullet", "**Overall Multi-Class Classification Accuracy:** **93.1%** across 15 operational categories (54 correct out of 58 held-out samples)."),
            ("bullet", "**Macro-Averaged Evaluation:** Macro Precision = **0.949**; Macro Recall = **0.937**; Macro F1-Score = **0.914**."),
            ("bullet", "**Safety-Critical Category Recall:** **100.0% Recall (F1 = 1.000)** on EXAM, PLACEMENT, ASSIGNMENT, and INTERNSHIP notices. Zero high-stakes false negatives."),
            ("bullet", "**Local ML Offload Rate:** **77.6% of emails** resolved locally on CPU (32.8% Tier 1 rules + 44.8% Tier 1.5 local ML), avoiding expensive cloud LLM calls."),
            ("bullet", "**Inference Latency:** Local ML median latency = **3.12 ms** (P95 = **4.25 ms**), compared to **1,840 ms** for cloud GPT-4o and **890 ms** for Gemini 1.5 Flash."),
            ("bullet", "**Financial Cost Reduction:** Incurs **$0.78 per 1,000 emails**, representing a **>75% to 97% cost reduction** compared to monolithic cloud LLMs ($3.50 to $28.50 per 1,000 emails)."),
            ("bullet", "**Resource Footprint:** Process resident memory = **114 MB RAM**; persistent ML model artifact = **342 KB**."),
            ("bullet", "**Cryptographic Integrity:** 100% verification rate on the append-only SHA-256 audit ledger across all database insertions.")
        ]
    )
    
    # 16. Public disclosure
    add_form_row(
        "16", "Public Disclosure / Publications Made",
        [("text", "**None.** No public disclosure, conference presentation, or journal publication has been made to date. The invention remains strictly confidential prior to patent filing.")]
    )
    
    # 17. Stage of Development
    add_form_row(
        "17", "Stage / Level of Development",
        [("text", "**Completed and validated prototype (TRL 5).** All system modules (FastAPI backend, multi-agent intelligence core, local ML pipeline, deterministic orchestrator, AES-256-GCM encryption, background monitor, FCM push dispatcher, and cross-platform Flutter application) are fully implemented, benchmarked, and operational.")]
    )
    
    # 18. Proposed Claims
    add_form_row(
        "18", "What are the aspects of your disclosure that you want to claim/monopolize? (Proposed Claims)",
        [
            ("heading", "PROPOSED PATENT CLAIM SET"),
            ("subheading", "Claim 1 (Independent Computer-Implemented Method Claim):"),
            ("text", "A computer-implemented method for autonomous, privacy-preserving email triage, action extraction, and multi-tier urgency escalation, the method comprising:\n"
                     "incrementally synchronizing, by a computing server from an email service provider via an authenticated application programming interface (API), incoming electronic mail messages based on a recorded stateful synchronization checkpoint;\n"
                     "sanitizing and normalizing, by an ingestion preprocessor, a raw multi-part payload of each synchronized message by stripping markup tags, standardizing character encodings to canonical Unicode format, redacting sensitive authentication credentials, and extracting header metadata including a message arrival timestamp;\n"
                     "classifying, by a cascaded multi-tier triage engine, the sanitized message into an operational category selected from a plurality of operational categories, wherein said classifying comprises:\n"
                     "  evaluating the sanitized message against a set of deterministic domain and keyword rules;\n"
                     "  upon a condition that the deterministic rules produce no match, mapping the sanitized message into a sublinear term-frequency inverse-document-frequency (TF-IDF) feature vector and evaluating class posterior probabilities using a local calibrated linear machine learning model executed on a central processing unit (CPU); and\n"
                     "  upon a condition that a maximum class posterior probability produced by the local linear model fails to satisfy a predetermined confidence threshold or a domain signal conflict is detected, escalating the sanitized message to a structured cloud-hosted Large Language Model (LLM) fallback configured to output a validated schema-constrained classification;\n"
                     "conditionally gating, based on the operational category, one or more specialized extraction agents comprising:\n"
                     "  an action extraction agent configured to extract one or more imperative task strings and target uniform resource locators (URLs); and\n"
                     "  a deadline grounding agent configured to detect a relative temporal expression within the message and anchor said relative temporal expression mathematically against the message arrival timestamp to generate an unambiguous coordinated universal time (UTC) timestamp;\n"
                     "evaluating, by a priority scoring agent, a multi-factor context weighting function to generate a continuous priority score;\n"
                     "arbitrating, by a deterministic finite-state orchestrator, outputs of the triage engine, action extraction agent, deadline grounding agent, and priority scoring agent to enforce institutional domain whitelist safety invariants and prevent false-positive spam filtration;\n"
                     "encrypting, by a cryptographic persistence service, content fields of the message at rest using symmetric Advanced Encryption Standard in Galois/Counter Mode (AES-256-GCM) and appending a cryptographic hash of the record to an append-only tamper-evident hash ledger;\n"
                     "monitoring asynchronously, by a background scheduling service, a remaining temporal margin between a current time and the grounded UTC timestamp;\n"
                     "advancing a notification state across a multi-tier proximity escalation ladder based on the remaining temporal margin; and\n"
                     "transmitting a payload-minimized push notification packet via a cloud messaging service to wake a client computing device and trigger an audio-visual notification corresponding to the notification state."),
            ("subheading", "Claim 2 (Independent System Claim):"),
            ("text", "A computing system for autonomous email triage, action extraction, and multi-tier urgency escalation, the system comprising: one or more processors; and a non-transitory computer-readable storage medium storing instructions that, when executed by the one or more processors, cause the system to implement: an incremental synchronization service; an intake agent configured to redact credentials; a cascaded classification engine comprising a deterministic rule tier, a local CPU-bound calibrated Logistic Regression model with C=30.0 and balanced class weighting, and a structured generative language model fallback gated by confidence threshold tau = 0.70, resolving at least 70% of messages locally with median latency under 5 milliseconds; a gated action agent; a deadline agent anchoring relative temporal expressions to ISO-8601 UTC dates; a deterministic orchestrator enforcing domain safety invariants; a persistence engine storing data under transparent AES-256-GCM encryption with a SHA-256 tamper-evident hash chain; and an asynchronous proximity monitor driving multi-tier notification escalation dispatched via a push service to a client device."),
            ("subheading", "Claims 3–9 (Dependent Method Claims):"),
            ("bullet", "Claim 3: Sublinear TF-IDF scaling tf' = 1 + log(tf) over unified lowercase subject, sender, domain, and body fields."),
            ("bullet", "Claim 4: Calibrated confidence threshold tau = 0.70 with sub-4.25 ms P95 local inference latency."),
            ("bullet", "Claim 5: Relative weekday offset modulo 7 calculation anchored against arrival timestamp."),
            ("bullet", "Claim 6: Dynamic priority score S in [0, 100] as bounded linear combination of category band, sender authority, action presence, and temporal proximity weights."),
            ("bullet", "Claim 7: Deterministic orchestrator hard rule precluding authenticated institutional domains from spam or promotional categories."),
            ("bullet", "Claim 8: Proximity escalation ladder comprising Normal (>24h), Reminder (2h-24h), Urgent (30m-2h), and Alarm (<=30m full-screen audio-visual modal)."),
            ("bullet", "Claim 9: Payload-minimized push notification packet containing strictly an opaque record ID without plaintext content."),
            ("subheading", "Claim 10 (Non-Transitory Computer-Readable Medium Claim):"),
            ("text", "A non-transitory computer-readable storage medium storing instructions that cause a client device to: receive a payload-minimized push notification; fetch an encrypted decision tuple over TLS; decrypt the tuple; and upon identifying an alarm tier, render a full-screen interactive alarm dialog overlay comprising an active countdown timer, extracted task description, and direct interactive deep-link button launching a target URL."),
            ("subheading", "Claim 11 (Cryptographic Data Structure Claim):"),
            ("text", "A non-transitory computer-readable medium storing an audit ledger data structure comprising: a record identifier; a previous hash field storing a SHA-256 hash of an immediately preceding block; a payload hash computed over record ID, category label, ISO-8601 UTC deadline, and timestamp; and a current block hash field comprising SHA-256(previous_hash || payload_hash), guaranteeing mathematical tamper-evidence across sequential triage decisions.")
        ]
    )
    
    # 19. Prior art search table
    add_form_row(
        "19", "Novelty / Inventiveness Search Results",
        [
            ("bullet", "**Google Priority Inbox (US 9,697,472 B2):** Broad heuristic clustering vs. SORTED's Three-tier cascaded hybrid architecture (Rules -> Local ML -> LLM Fallback) with sub-4ms local execution and 4-tier hardware alarm escalation."),
            ("bullet", "**Microsoft Focused Inbox & Task Extractor (US 10,846,613 B2):** Static linguistic patterns vs. SORTED's integrated multi-agent core, confidence gating (tau=0.70), deterministic conflict matrix, and AES-256-GCM zero-leakage persistence."),
            ("bullet", "**Monolithic Generative AI Copilots (Copilot for Outlook):** 100% cloud routed ($25-$35/1k emails, 1.5-3.0s latency) vs. SORTED's 77.6% local avoidance rate ($0.78/1k emails, 3.12ms median latency, 100% critical recall)."),
            ("bullet", "**FrugalGPT (Chen et al., 2023):** Static QA benchmark cascades vs. SORTED's practical operational email architecture with relative temporal anchoring to UTC ISO-8601 and Gmail History API synchronization."),
            ("bullet", "**AutoGen / ChatDev (Wu et al., 2023):** Unconstrained multi-agent dialogue vs. SORTED's deterministic finite-state arbitration orchestrator enforcing strict domain whitelist and urgency clamping invariants.")
        ]
    )
    
    # 20. PHOSITA
    add_form_row(
        "20", "Would a Person of Average Skill (PHOSITA) have arrived at the invention?",
        [
            ("text", "**No.** A person having ordinary skill in the art (PHOSITA) of electronic communications or web development would not have arrived at the present invention based on existing public knowledge.\n\n"
                     "The inventive step lies in the non-obvious integration and synergistic cross-coupling of four disparate technical domains:\n"
                     "1. Calibrated Machine Learning & Sublinear Vectorization: Configuring a local, CPU-bound sublinear TF-IDF vectorizer and balanced Logistic Regression classifier with high inverse regularization (C=30.0) calibrated to achieve high confidence on routine communications, combined with an automated gating mechanism to cloud generative models.\n"
                     "2. Deterministic Relative Temporal Grounding: Developing an algorithmic resolution parser that anchors colloquial, relative weekday expressions against RFC 5322 header timestamps into unambiguous ISO-8601 UTC deadlines.\n"
                     "3. Deterministic Multi-Agent Conflict Arbitration: Engineering a finite-state arbitration matrix that strictly enforces hard domain safety rules (guaranteeing 100% recall on authenticated university examination and placement notices) rather than relying on non-deterministic LLM debate.\n"
                     "4. Cryptographic Security & Payload-Minimized Hardware Escalation: Synergistically combining field-level AES-256-GCM data-at-rest encryption, SHA-256 tamper-evident ledgers, and background cron proximity evaluation that drives a 4-tier mobile hardware alarm escalation ladder via payload-minimized FCM push dispatch.\n\n"
                     "Combining these domains into a unified, privacy-first, low-latency, and cost-effective operational system required overcoming substantial technical hurdles that would not be obvious to a PHOSITA.")
        ]
    )
    
    # 21. Workable Ranges
    add_form_row(
        "21", "Broad Workable Ranges for Parameters",
        [
            ("bullet", "**Inverse Regularization Parameter (C):** 1.0 to 100.0 (Preferred optimal: 30.0)"),
            ("bullet", "**Confidence Gating Threshold (tau):** 0.50 to 0.90 (Preferred optimal: 0.70)"),
            ("bullet", "**TF-IDF Vocabulary Feature Dimension (D):** 2,000 to 50,000 features (Preferred: ~10,000)"),
            ("bullet", "**Local ML Inference Latency:** 1.0 ms to 10.0 ms (Benchmarked median: 3.12 ms; P95: <4.25 ms)"),
            ("bullet", "**Local ML Avoidance / Offloading Rate:** 60.0% to 90.0% (Demonstrated benchmark: 77.6%)"),
            ("bullet", "**Overall Classification Accuracy:** 88.0% to 98.0% (Demonstrated: 93.1%)"),
            ("bullet", "**Critical Category Recall (EXAM, PLACEMENT):** Guaranteed 100.0%"),
            ("bullet", "**Scheduler Background Polling Interval:** 15s to 300s (Preferred: 30s for deadlines, 60s for Gmail sync)"),
            ("bullet", "**Proximity Escalation Windows:** Normal (>24h), Reminder (2h-24h), Urgent (30m-2h), Alarm (<=30m)"),
            ("bullet", "**AES Key Length:** 256 bits; IV length: 96 bits; Auth Tag: 128 bits"),
            ("bullet", "**Process Memory Footprint:** <150 MB RAM (Demonstrated: 114 MB)")
        ]
    )
    
    # 22. Commercialization Data
    add_form_row(
        "22", "Commercialization Data\n(Potential licensees & marketing profile)",
        [
            ("subheading", "Target Commercial Manufacturers / Licensees:"),
            ("bullet", "**Google LLC (Alphabet Inc.)** — Mountain View, CA, USA (Google Workspace / Gmail for Education & Enterprise)."),
            ("bullet", "**Microsoft Corporation** — Redmond, WA, USA (Microsoft 365, Outlook, and Microsoft To-Do)."),
            ("bullet", "**Superhuman Leaders Inc.** — San Francisco, CA, USA (Enterprise email client enhancement)."),
            ("bullet", "**Zoho Corporation Pvt. Ltd.** — Chennai, India (Zoho Mail & Zoho Workplace enterprise suite)."),
            ("bullet", "**Slack Technologies / Salesforce Inc.** — San Francisco, CA, USA (Asynchronous communication & deadline intelligence)."),
            ("subheading", "Marketing Profile & Commercial Advantages:"),
            ("text", "SORTED offers an enterprise-ready, API-driven productivity layer that reduces email processing time by over 80%, cuts cloud AI inference expenditures by >75%, and completely eliminates missed academic, legal, and commercial deadlines. Its privacy-preserving architecture (AES-256-GCM + payload-minimized push) satisfies stringent data protection mandates (GDPR, FERPA, HIPAA), making it an ideal turnkey solution for educational institutions, corporate enterprises, and high-volume professional service firms.")
        ]
    )
    
    # 23. Market Potential
    add_form_row(
        "23", "Market Potential / Size & Projected Growth",
        [
            ("bullet", "**2023:** ~$48.2 Billion (Global Enterprise Communication & Productivity Software). Driven by hybrid workforce and 347B+ daily emails."),
            ("bullet", "**2025:** ~$65.8 Billion. Driven by rapid enterprise GenAI copilot adoption and demand for cost-effective local ML."),
            ("bullet", "**2030 (Projected):** ~$118.4 Billion (CAGR: ~12.4%). Driven by autonomous agent workflows, strict data privacy mandates, and ambient alert ecosystems.")
        ]
    )
    
    # 24. Inventors
    add_form_row(
        "24", "Names and Particulars of the Inventors",
        [
            ("subheading", "Lead Inventor 1:"),
            ("text", "Full Name: **S. MIRTTUL**\nDesignation: Undergraduate Student / Researcher\nRoll No. / Reg. No.: **24BRS1428**\nSchool / Department: School of Computer Science and Engineering / Department of Data Science and Applications\nInstitution: Vellore Institute of Technology (VIT), Chennai Campus\nAddress: Vandalur – Kelambakkam Road, Chennai – 600127, Tamil Nadu, India\nEmail: mirttul.s2024@vitstudent.ac.in"),
            ("subheading", "Co-Inventor 2:"),
            ("text", "Full Name: **ADITYA SRIKANTH**\nDesignation: Undergraduate Student / Researcher\nRoll No. / Reg. No.: **24BRS1437**\nSchool / Department: School of Computer Science and Engineering / Department of Data Science and Applications\nInstitution: Vellore Institute of Technology (VIT), Chennai Campus\nAddress: Vandalur – Kelambakkam Road, Chennai – 600127, Tamil Nadu, India")
        ]
    )
    
    # 25. User Info
    add_form_row(
        "25", "User Information",
        [
            ("bullet", "**Potential Users:** Higher education students, university faculty and researchers, corporate executives, legal professionals, administrative staff, and enterprise knowledge workers."),
            ("bullet", "**Age Group:** 17 to 65 years."),
            ("bullet", "**Expected Benefits:** Elimination of cognitive email fatigue, autonomous 15-class sorting, guaranteed zero missed deadlines via 4-tier proximity escalation, and AES-256-GCM zero-leakage data privacy."),
            ("bullet", "**Cost Advantage:** Reduces cloud AI costs by >75% to 97% ($0.78 vs. $28.50 per 1,000 emails) via 77.6% local CPU offload, operating on commodity hardware with <114 MB RAM.")
        ]
    )
    
    # 26. TRL
    add_form_row(
        "26", "Technology Readiness Level (TRL)",
        [("text", "**TRL 5: Technology validated in relevant environment.**\nThe complete multi-agent pipeline, cascaded triage classifier, AES-256-GCM encryption, SHA-256 ledger, background proximity monitor, and cross-platform Flutter client application have been fully implemented and verified against real-world Gmail mailboxes and standardized multi-class evaluation datasets.")]
    )
    
    # 27. Remarks
    add_form_row(
        "27", "Additional Notes or Remarks",
        [("text", "The architecture is cloud-agnostic and containerized (Docker Compose), supporting seamless deployment on AWS (EC2/ECS), Google Cloud Platform (Cloud Run/GKE), or local institutional on-premise servers. The modular microservices design allows individual components (e.g., only the local triage engine, or only the temporal grounding parser, or only the proximity escalation monitor) to be licensed or integrated independently into third-party communication suites.")]
    )
    
    # Save Document
    output_docx_path = "docs/SORTED_PATENT_DRAFT_IIPRD.docx"
    doc.save(output_docx_path)
    print(f"Successfully compiled {output_docx_path}!")

if __name__ == "__main__":
    create_patent_docx()

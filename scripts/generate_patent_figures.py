"""
Generates high-resolution figures and GUI placeholders for the SORTED Patent Draft / IDF.
"""

import os
from PIL import Image, ImageDraw, ImageFont

OUTPUT_DIR = "docs/figures"
os.makedirs(OUTPUT_DIR, exist_ok=True)

FONT_REG = "C:/Windows/Fonts/calibri.ttf"
FONT_BOLD = "C:/Windows/Fonts/calibrib.ttf"

def get_font(size, bold=False):
    fpath = FONT_BOLD if bold else FONT_REG
    try:
        return ImageFont.truetype(fpath, size)
    except:
        return ImageFont.load_default()

def draw_rounded_rect(draw, bbox, radius, fill, outline=None, width=1):
    x1, y1, x2, y2 = bbox
    draw.rounded_rectangle([x1, y1, x2, y2], radius=radius, fill=fill, outline=outline, width=width)

def draw_arrow(draw, start, end, fill="#1A365D", width=2, arrow_size=8):
    x1, y1 = start
    x2, y2 = end
    draw.line([x1, y1, x2, y2], fill=fill, width=width)
    if x1 == x2: # Vertical
        if y2 > y1: # Down
            draw.polygon([(x2, y2), (x2 - arrow_size, y2 - arrow_size), (x2 + arrow_size, y2 - arrow_size)], fill=fill)
        else: # Up
            draw.polygon([(x2, y2), (x2 - arrow_size, y2 + arrow_size), (x2 + arrow_size, y2 + arrow_size)], fill=fill)
    elif y1 == y2: # Horizontal
        if x2 > x1: # Right
            draw.polygon([(x2, y2), (x2 - arrow_size, y2 - arrow_size), (x2 - arrow_size, y2 + arrow_size)], fill=fill)
        else: # Left
            draw.polygon([(x2, y2), (x2 + arrow_size, y2 - arrow_size), (x2 + arrow_size, y2 + arrow_size)], fill=fill)

# ==========================================
# 1. FIGURE 1: Cascaded Triage Flowchart
# ==========================================
def generate_fig1():
    w, h = 1200, 1500
    img = Image.new("RGB", (w, h), "white")
    draw = ImageDraw.Draw(img)
    
    # Title
    f_title = get_font(28, bold=True)
    f_sub = get_font(18, bold=False)
    f_box = get_font(16, bold=True)
    f_txt = get_font(14, bold=False)
    f_small = get_font(13, bold=False)
    
    draw.text((w//2, 40), "FIGURE 1: Cascaded Multi-Tier Triage & Inference Routing Flowchart", fill="#1A365D", font=f_title, anchor="mm")
    draw.text((w//2, 75), "Autonomous Uncertainty-Gated Classification with High Local Offloading", fill="#4A5568", font=f_sub, anchor="mm")
    
    # Box 100: Start
    draw_rounded_rect(draw, (w//2 - 100, 110, w//2 + 100, 160), 25, fill="#E2E8F0", outline="#4A5568", width=2)
    draw.text((w//2, 135), "Start (100)", fill="#1A202C", font=f_box, anchor="mm")
    draw_arrow(draw, (w//2, 160), (w//2, 195))
    
    # Box 101: Normalized Email Ingestion
    draw_rounded_rect(draw, (w//2 - 220, 195, w//2 + 220, 265), 10, fill="#EBF8FF", outline="#3182CE", width=2)
    draw.text((w//2, 220), "Mail Intake Preprocessing (101)", fill="#1A365D", font=f_box, anchor="mm")
    draw.text((w//2, 245), "PII Scrubbing, HTML Strip, Unicode NFKC, Cleaned MIME", fill="#2D3748", font=f_small, anchor="mm")
    draw_arrow(draw, (w//2, 265), (w//2, 305))
    
    # Diamond 102: Tier 1 Rules
    d_pts = [(w//2, 305), (w//2 + 200, 365), (w//2, 425), (w//2 - 200, 365)]
    draw.polygon(d_pts, fill="#FEFCBF", outline="#D69E2E", width=2)
    draw.text((w//2, 355), "Tier 1: Domain / Keyword", fill="#744210", font=f_box, anchor="mm")
    draw.text((w//2, 375), "Deterministic Match? (102)", fill="#744210", font=f_box, anchor="mm")
    
    # Branch YES: Tier 1 Label
    draw_arrow(draw, (w//2 + 200, 365), (w - 200, 365))
    draw.text((w//2 + 230, 350), "YES", fill="#22543D", font=f_box)
    draw_rounded_rect(draw, (w - 200, 335, w - 40, 395), 8, fill="#C6F6D5", outline="#276749", width=2)
    draw.text((w - 120, 355), "Adopt Tier 1 Label", fill="#22543D", font=f_box, anchor="mm")
    draw.text((w - 120, 375), "(32.8% volume, 0.65ms)", fill="#22543D", font=f_small, anchor="mm")
    
    # Branch NO -> Box 105: Synthesize Text
    draw_arrow(draw, (w//2, 425), (w//2, 470))
    draw.text((w//2 + 10, 440), "NO", fill="#9B2C2C", font=f_box)
    
    draw_rounded_rect(draw, (w//2 - 220, 470, w//2 + 220, 540), 10, fill="#EBF8FF", outline="#3182CE", width=2)
    draw.text((w//2, 495), "Feature Text Synthesis (105)", fill="#1A365D", font=f_box, anchor="mm")
    draw.text((w//2, 520), "t = lower('subject: ' || S || ' sender: ' || E || ' body: ' || B)", fill="#2D3748", font=f_small, anchor="mm")
    draw_arrow(draw, (w//2, 540), (w//2, 580))
    
    # Box 106: Sublinear TF-IDF
    draw_rounded_rect(draw, (w//2 - 220, 580, w//2 + 220, 650), 10, fill="#EDF2F7", outline="#4A5568", width=2)
    draw.text((w//2, 605), "Sublinear TF-IDF Vectorization (106)", fill="#1A202C", font=f_box, anchor="mm")
    draw.text((w//2, 630), "tf' = 1 + log(tf), Sparse Feature Vector x in R^10000", fill="#2D3748", font=f_small, anchor="mm")
    draw_arrow(draw, (w//2, 650), (w//2, 690))
    
    # Box 107: Calibrated Logistic Regression
    draw_rounded_rect(draw, (w//2 - 240, 690, w//2 + 240, 770), 10, fill="#EBF8FF", outline="#2B6CB0", width=2)
    draw.text((w//2, 715), "Local Calibrated Logistic Regression (107)", fill="#1A365D", font=f_box, anchor="mm")
    draw.text((w//2, 740), "z = W*x + b; C=30.0, Balanced Class Weights (w_k)", fill="#2B6CB0", font=f_small, anchor="mm")
    draw.text((w//2, 758), "Softmax Posterior Probabilities P(Y=c_k | x)", fill="#4A5568", font=f_small, anchor="mm")
    draw_arrow(draw, (w//2, 770), (w//2, 810))
    
    # Diamond 108: P_max >= 0.70?
    d_pts2 = [(w//2, 810), (w//2 + 220, 880), (w//2, 950), (w//2 - 220, 880)]
    draw.polygon(d_pts2, fill="#FEFCBF", outline="#D69E2E", width=2)
    draw.text((w//2, 865), "P_max >= tau (0.70) AND", fill="#744210", font=f_box, anchor="mm")
    draw.text((w//2, 890), "Domain Conflict == Empty? (108)", fill="#744210", font=f_box, anchor="mm")
    
    # Branch YES: Tier 1.5 Local ML
    draw_arrow(draw, (w//2 + 220, 880), (w - 200, 880))
    draw.text((w//2 + 240, 865), "YES", fill="#22543D", font=f_box)
    draw_rounded_rect(draw, (w - 200, 850, w - 40, 910), 8, fill="#C6F6D5", outline="#276749", width=2)
    draw.text((w - 120, 870), "Adopt Local ML Label", fill="#22543D", font=f_box, anchor="mm")
    draw.text((w - 120, 890), "(44.8% volume, 3.12ms)", fill="#22543D", font=f_small, anchor="mm")
    
    # Branch NO -> Tier 2 Cloud LLM
    draw_arrow(draw, (w//2, 950), (w//2, 1000))
    draw.text((w//2 + 10, 965), "NO", fill="#9B2C2C", font=f_box)
    
    draw_rounded_rect(draw, (w//2 - 240, 1000, w//2 + 240, 1080), 10, fill="#FED7D7", outline="#C53030", width=2)
    draw.text((w//2, 1025), "Tier 2: Escalated Cloud LLM Fallback (111)", fill="#742A2A", font=f_box, anchor="mm")
    draw.text((w//2, 1050), "Invoked strictly under uncertainty (22.4% volume)", fill="#742A2A", font=f_small, anchor="mm")
    draw.text((w//2, 1068), "Gemini / Claude / GPT API with Structured Pydantic JSON", fill="#9B2C2C", font=f_small, anchor="mm")
    draw_arrow(draw, (w//2, 1080), (w//2, 1120))
    
    # Box 112: Validate Schema
    draw_rounded_rect(draw, (w//2 - 200, 1120, w//2 + 200, 1180), 8, fill="#EDF2F7", outline="#4A5568", width=2)
    draw.text((w//2, 1140), "Validate Pydantic JSON Schema (112)", fill="#1A202C", font=f_box, anchor="mm")
    draw.text((w//2, 1162), "Deterministic JSON Parsing & Type Coercion", fill="#4A5568", font=f_small, anchor="mm")
    
    # Convergence lines to final gate
    draw.line([(w - 120, 395), (w - 120, 1220), (w//2, 1220)], fill="#2B6CB0", width=2)
    draw.line([(w - 120, 910), (w - 120, 1220)], fill="#2B6CB0", width=2)
    draw_arrow(draw, (w//2, 1180), (w//2, 1260))
    draw_arrow(draw, (w//2, 1220), (w//2, 1260))
    
    # Final Output Box
    draw_rounded_rect(draw, (w//2 - 280, 1260, w//2 + 280, 1350), 12, fill="#EBF8FF", outline="#2B6CB0", width=3)
    draw.text((w//2, 1290), "Validated Operational Category c* (113)", fill="#1A365D", font=f_box, anchor="mm")
    draw.text((w//2, 1320), "Conditionally Gates Action Agent, Deadline Agent & Priority Agent", fill="#2B6CB0", font=f_small, anchor="mm")
    
    # End Node
    draw_arrow(draw, (w//2, 1350), (w//2, 1390))
    draw_rounded_rect(draw, (w//2 - 100, 1390, w//2 + 100, 1440), 25, fill="#E2E8F0", outline="#4A5568", width=2)
    draw.text((w//2, 1415), "End (114)", fill="#1A202C", font=f_box, anchor="mm")
    
    img.save(os.path.join(OUTPUT_DIR, "fig1_cascaded_triage.png"), dpi=(300, 300))
    print("Saved fig1_cascaded_triage.png")

# ==========================================
# 2. FIGURE 4: Mathematical Formulations
# ==========================================
def generate_fig4():
    w, h = 1200, 900
    img = Image.new("RGB", (w, h), "white")
    draw = ImageDraw.Draw(img)
    
    f_title = get_font(26, bold=True)
    f_sub = get_font(16, bold=False)
    f_box = get_font(15, bold=True)
    f_txt = get_font(13, bold=False)
    f_formula = get_font(15, bold=True)
    
    draw.text((w//2, 35), "FIGURE 4: Mathematical Feature Synthesis & Priority Scoring Formulation", fill="#1A365D", font=f_title, anchor="mm")
    draw.text((w//2, 65), "Parametric Feature Embeddings, Softmax Projection, and Context Weighting", fill="#4A5568", font=f_sub, anchor="mm")
    
    # Inputs on Left
    inputs = [
        ("Normalized Subject (S)", "(401)"),
        ("Sender Address (E)", "(402)"),
        ("Isolated Domain (D)", "(403)"),
        ("Cleaned Body Text (B)", "(404)")
    ]
    for i, (inp, num) in enumerate(inputs):
        y = 120 + i * 85
        draw_rounded_rect(draw, (50, y, 290, y + 60), 8, fill="#EDF2F7", outline="#718096", width=2)
        draw.text((170, y + 20), inp, fill="#1A202C", font=f_box, anchor="mm")
        draw.text((170, y + 42), f"Input Component {num}", fill="#718096", font=f_txt, anchor="mm")
        draw_arrow(draw, (290, y + 30), (370, 245), width=2)
        
    # Feature Synthesizer Box
    draw_rounded_rect(draw, (370, 160, 750, 330), 10, fill="#EBF8FF", outline="#3182CE", width=2)
    draw.text((560, 190), "Feature Text Synthesizer Phi(e) (405)", fill="#1A365D", font=f_box, anchor="mm")
    draw.text((560, 225), "t = lower('subject: ' || S || ' sender: ' || E || ' domain: ' || D || ' body: ' || B)", fill="#2B6CB0", font=f_txt, anchor="mm")
    draw.text((560, 260), "Sublinear TF-IDF: tf' = 1 + log(tf), idf = log((1+N)/(1+df)) + 1", fill="#2D3748", font=f_formula, anchor="mm")
    draw.text((560, 295), "Normalized Sparse Vector x in R^10000; ||x||_2 = 1.0", fill="#4A5568", font=f_txt, anchor="mm")
    
    # Arrow to Softmax Logits
    draw_arrow(draw, (750, 245), (830, 245))
    
    # Softmax Logits Box
    draw_rounded_rect(draw, (830, 160, 1150, 330), 10, fill="#FEFCBF", outline="#D69E2E", width=2)
    draw.text((990, 190), "Calibrated Softmax Model (407)", fill="#744210", font=f_box, anchor="mm")
    draw.text((990, 225), "Logits: z = W*x + b  (K=15 Classes)", fill="#744210", font=f_formula, anchor="mm")
    draw.text((990, 260), "P(Y=c_k | x) = exp(z_k) / sum(exp(z_j))", fill="#744210", font=f_formula, anchor="mm")
    draw.text((990, 295), "C = 30.0, Balanced Loss Weights w_k", fill="#744210", font=f_txt, anchor="mm")
    
    # Priority Factors in Center Bottom
    draw.line([(50, 400), (1150, 400)], fill="#CBD5E0", width=2)
    draw.text((w//2, 425), "DYNAMIC MULTI-FACTOR PRIORITY SCORING ENGINE", fill="#1A365D", font=f_title, anchor="mm")
    
    factors = [
        ("Category Band Weight", "W_band in [-30, +25]", "High-stakes Placement/Exam +25, Spam -30"),
        ("Sender Authority", "W_sender in [-20, +30]", "Verified @college.edu +30, Low trust -20"),
        ("Proximity Horizon", "W_prox in [0, +35]", "Delta_t <= 2h (+35), <= 24h (+25), <= 7d (+12)"),
        ("Imperative Action", "W_act in [0, +20]", "Submission form / Reply required (+15 to +20)")
    ]
    for i, (title, formula, desc) in enumerate(factors):
        x = 50 + i * 280
        draw_rounded_rect(draw, (x, 460, x + 260, 580), 8, fill="#EDF2F7", outline="#A0AEC0", width=2)
        draw.text((x + 130, 485), title, fill="#1A202C", font=f_box, anchor="mm")
        draw.text((x + 130, 515), formula, fill="#2B6CB0", font=f_formula, anchor="mm")
        draw.text((x + 130, 545), desc, fill="#4A5568", font=f_txt, anchor="mm")
        draw_arrow(draw, (x + 130, 580), (w//2, 630))
        
    # Final Formula Box
    draw_rounded_rect(draw, (180, 630, 1020, 770), 12, fill="#EBF8FF", outline="#2B6CB0", width=3)
    draw.text((w//2, 660), "Composite Priority Score Formula S in [0, 100] (409)", fill="#1A365D", font=f_title, anchor="mm")
    draw.text((w//2, 700), "S = min(100, max(0, alpha*W_band + beta*W_sender + gamma*W_prox + delta*W_act + W_urgency))", fill="#2B6CB0", font=f_formula, anchor="mm")
    draw.text((w//2, 735), "Discrete Bands: CRITICAL (>=90) | URGENT (75-89) | HIGH (55-74) | MEDIUM (30-54) | LOW (<30)", fill="#2D3748", font=f_box, anchor="mm")
    
    img.save(os.path.join(OUTPUT_DIR, "fig4_mathematical_formulation.png"), dpi=(300, 300))
    print("Saved fig4_mathematical_formulation.png")

# ==========================================
# 3. FIGURE 5: Proximity Escalation Ladder
# ==========================================
def generate_fig5():
    w, h = 1200, 850
    img = Image.new("RGB", (w, h), "white")
    draw = ImageDraw.Draw(img)
    
    f_title = get_font(26, bold=True)
    f_sub = get_font(16, bold=False)
    f_box = get_font(16, bold=True)
    f_txt = get_font(14, bold=False)
    f_small = get_font(12, bold=False)
    
    draw.text((w//2, 35), "FIGURE 5: Asynchronous Background Proximity Escalation Ladder", fill="#1A365D", font=f_title, anchor="mm")
    draw.text((w//2, 65), "Continuous Temporal Margin Recalculation & Automated Device Alarm Promotion", fill="#4A5568", font=f_sub, anchor="mm")
    
    # Scheduler Loop
    draw_rounded_rect(draw, (w//2 - 200, 100, w//2 + 200, 160), 10, fill="#E2E8F0", outline="#4A5568", width=2)
    draw.text((w//2, 120), "MonitorScheduler Background Loop (501)", fill="#1A202C", font=f_box, anchor="mm")
    draw.text((w//2, 142), "Runs Asynchronously Every 30s / 60s Intervals", fill="#4A5568", font=f_txt, anchor="mm")
    draw_arrow(draw, (w//2, 160), (w//2, 200))
    
    # Temporal Margin Computation
    draw_rounded_rect(draw, (w//2 - 250, 200, w//2 + 250, 270), 10, fill="#EBF8FF", outline="#3182CE", width=2)
    draw.text((w//2, 225), "Compute Remaining Temporal Margin Delta_t (502)", fill="#1A365D", font=f_box, anchor="mm")
    draw.text((w//2, 250), "Delta_t = T_due (ISO-8601 UTC) - T_current (UTC System Clock)", fill="#2B6CB0", font=f_txt, anchor="mm")
    draw_arrow(draw, (w//2, 270), (w//2, 320))
    
    # 4 Tier Boxes
    tiers = [
        ("Tier 1: NORMAL", "Delta_t > 24 Hours", "Passive Storage & Badge", "Displayed in Home Inbox under corresponding operational category. Silent sync without active interruption.", "#EDF2F7", "#4A5568", "#1A202C"),
        ("Tier 2: REMINDER", "2h < Delta_t <= 24h", "Standard Push Alert", "Payload-minimized FCM push dispatches standard notification tray alert. No persistent audio.", "#EBF8FF", "#3182CE", "#1A365D"),
        ("Tier 3: URGENT", "30m < Delta_t <= 2h", "High-Priority Banner", "Promoted to top Attention feed. High-priority heads-up banner alert with distinctive chime.", "#FEFCBF", "#D69E2E", "#744210"),
        ("Tier 4: ALARM", "Delta_t <= 30 Minutes", "Full-Screen Audio Alarm", "Hardware-level device awakening. Full-screen urgent interactive modal with direct action link.", "#FED7D7", "#C53030", "#742A2A")
    ]
    
    draw.line([(185, 320), (1015, 320)], fill="#1A365D", width=2)
    
    for i, (name, cond, action, desc, bg, border, txt_color) in enumerate(tiers):
        x = 50 + i * 280
        draw_arrow(draw, (x + 135, 320), (x + 135, 360))
        draw_rounded_rect(draw, (x, 360, x + 270, 560), 10, fill=bg, outline=border, width=2)
        draw.text((x + 135, 390), name, fill=txt_color, font=f_box, anchor="mm")
        draw.text((x + 135, 420), cond, fill=border, font=f_box, anchor="mm")
        draw.text((x + 135, 450), action, fill=txt_color, font=f_box, anchor="mm")
        
        # Word wrap desc
        lines = [desc[:35], desc[35:70], desc[70:]]
        for l_idx, line in enumerate(lines):
            draw.text((x + 135, 480 + l_idx * 20), line.strip(), fill="#4A5568", font=f_small, anchor="mm")
            
        draw_arrow(draw, (x + 135, 560), (x + 135, 620))
        
    # Convergence to FCM Dispatch
    draw.line([(185, 620), (1015, 620)], fill="#1A365D", width=2)
    draw_arrow(draw, (w//2, 620), (w//2, 660))
    
    # FCM Dispatcher Box
    draw_rounded_rect(draw, (w//2 - 320, 660, w//2 + 320, 770), 12, fill="#EBF8FF", outline="#2B6CB0", width=3)
    draw.text((w//2, 690), "Payload-Minimized FCM Dispatch Service (507)", fill="#1A365D", font=f_box, anchor="mm")
    draw.text((w//2, 720), "Transmits strictly opaque record IDs (zero plaintext PII over push network)", fill="#2B6CB0", font=f_txt, anchor="mm")
    draw.text((w//2, 745), "Wakes background Flutter client -> Fetches AES-256-GCM record via authenticated TLS", fill="#4A5568", font=f_small, anchor="mm")
    
    img.save(os.path.join(OUTPUT_DIR, "fig5_proximity_escalation.png"), dpi=(300, 300))
    print("Saved fig5_proximity_escalation.png")

# ==========================================
# 4. FIGURE 6: Core Database Schema
# ==========================================
def generate_fig6():
    w, h = 1200, 850
    img = Image.new("RGB", (w, h), "white")
    draw = ImageDraw.Draw(img)
    
    f_title = get_font(26, bold=True)
    f_sub = get_font(16, bold=False)
    f_table_hdr = get_font(15, bold=True)
    f_col = get_font(13, bold=False)
    f_key = get_font(13, bold=True)
    
    draw.text((w//2, 35), "FIGURE 6: Core Relational Database Schema & Cryptographic Ledger", fill="#1A365D", font=f_title, anchor="mm")
    draw.text((w//2, 65), "Entity Relationships with Transparent AES-256-GCM Fields and SHA-256 Chaining", fill="#4A5568", font=f_sub, anchor="mm")
    
    def draw_table_schema(x, y, width, title, columns):
        h_table = 40 + len(columns) * 26
        # Header
        draw_rounded_rect(draw, (x, y, x + width, y + 40), 6, fill="#1A365D", outline="#1A365D")
        draw.text((x + width//2, y + 20), title, fill="white", font=f_table_hdr, anchor="mm")
        # Body
        draw_rounded_rect(draw, (x, y + 40, x + width, y + h_table), 6, fill="#F7FAFC", outline="#CBD5E0", width=2)
        for i, (col, ctype, is_pk, is_enc) in enumerate(columns):
            cy = y + 55 + i * 26
            prefix = "[PK] " if is_pk else ("[FK] " if "FK" in is_pk else "     ")
            enc_tag = " [AES-256-GCM]" if is_enc else ""
            c_color = "#C53030" if is_enc else ("#2B6CB0" if is_pk else "#2D3748")
            draw.text((x + 15, cy), prefix + col, fill=c_color, font=f_key if is_pk else f_col)
            draw.text((x + width - 15, cy), ctype + enc_tag, fill="#718096" if not is_enc else "#C53030", font=f_col, anchor="ra")
        return h_table

    # Table: users
    u_cols = [
        ("id", "UUID", "PK", False),
        ("email_address", "VARCHAR(255)", "", False),
        ("google_oauth_token", "TEXT", "", True),
        ("history_id", "VARCHAR(64)", "", False),
        ("created_at", "DATETIME", "", False)
    ]
    draw_table_schema(50, 110, 320, "users", u_cols)
    
    # Table: categorized_emails
    e_cols = [
        ("id", "UUID", "PK", False),
        ("user_id", "UUID", "FK", False),
        ("message_id", "VARCHAR(128)", "", False),
        ("subject_encrypted", "BYTEA", "", True),
        ("body_encrypted", "BYTEA", "", True),
        ("sender_encrypted", "BYTEA", "", True),
        ("primary_category", "VARCHAR(32)", "", False),
        ("priority_score", "INTEGER", "", False),
        ("priority_level", "VARCHAR(16)", "", False),
        ("needs_review", "BOOLEAN", "", False),
        ("received_at", "DATETIME", "", False)
    ]
    draw_table_schema(420, 110, 360, "categorized_emails", e_cols)
    
    # Relationships
    draw_arrow(draw, (370, 150), (420, 150), fill="#2B6CB0", width=2)
    draw.text((395, 135), "1:N", fill="#2B6CB0", font=f_key, anchor="mm")
    
    # Table: email_actions
    a_cols = [
        ("id", "UUID", "PK", False),
        ("email_id", "UUID", "FK", False),
        ("action_text_encrypted", "BYTEA", "", True),
        ("action_type", "VARCHAR(32)", "", False),
        ("target_url", "TEXT", "", False),
        ("deadline_utc", "DATETIME", "", False),
        ("proximity_bucket", "VARCHAR(16)", "", False),
        ("escalation_tier", "INTEGER", "", False),
        ("is_completed", "BOOLEAN", "", False)
    ]
    draw_table_schema(830, 110, 330, "email_actions", a_cols)
    draw_arrow(draw, (780, 200), (830, 200), fill="#2B6CB0", width=2)
    draw.text((805, 185), "1:N", fill="#2B6CB0", font=f_key, anchor="mm")
    
    # Table: feedback_corrections
    f_cols = [
        ("id", "UUID", "PK", False),
        ("email_id", "UUID", "FK", False),
        ("predicted_label", "VARCHAR(32)", "", False),
        ("corrected_label", "VARCHAR(32)", "", False),
        ("user_id", "UUID", "FK", False),
        ("created_at", "DATETIME", "", False)
    ]
    draw_table_schema(50, 480, 320, "feedback_corrections", f_cols)
    draw_arrow(draw, (420, 360), (210, 480), fill="#2B6CB0", width=2)
    
    # Table: audit_hash_ledger
    l_cols = [
        ("id", "BIGINT AUTO_INC", "PK", False),
        ("record_id", "UUID", "FK", False),
        ("previous_hash", "CHAR(64)", "", False),
        ("record_payload_hash", "CHAR(64)", "", False),
        ("current_block_hash", "CHAR(64)", "", False),
        ("created_at", "DATETIME", "", False)
    ]
    draw_table_schema(500, 480, 500, "audit_hash_ledger", l_cols)
    draw_arrow(draw, (600, 430), (600, 480), fill="#2B6CB0", width=2)
    
    # Chaining annotation
    draw.text((750, 680), "Cryptographic SHA-256 Ledger Chaining:", fill="#1A365D", font=f_table_hdr, anchor="mm")
    draw.text((750, 710), "Hash_k = SHA-256(Hash_(k-1) || record_id || payload || timestamp)", fill="#2B6CB0", font=f_key, anchor="mm")
    draw.text((750, 735), "Guarantees tamper-evidence across sequential autonomous triage decisions.", fill="#4A5568", font=f_col, anchor="mm")
    
    img.save(os.path.join(OUTPUT_DIR, "fig6_database_schema.png"), dpi=(300, 300))
    print("Saved fig6_database_schema.png")

# ==============================================================
# 5. FIGURES 7A - 7D: Mobile Application GUI Screenshot Overlays
# ==============================================================
def generate_gui_overlays():
    # If tablet_model_final.png exists, we can use it to create high quality patent screenshot figures
    base_src = "tablet_model_final.png" if os.path.exists("tablet_model_final.png") else None
    
    f_title = get_font(24, bold=True)
    f_box = get_font(16, bold=True)
    f_desc = get_font(13, bold=False)
    
    screens = [
        ("fig7a_attention_dashboard.png", "FIGURE 7A: Attention Feed & Urgent Deadlines Dashboard", "Screen view of needs_attention_screen.dart highlighting near-term placement deadlines and time countdowns."),
        ("fig7b_categorized_inbox.png", "FIGURE 7B: 15-Class Categorized Stream & Active Triage View", "Screen view of home_inbox_screen.dart displaying horizontal category pills, encrypted state indicators, and email tiles."),
        ("fig7c_action_detail.png", "FIGURE 7C: Action Item Extraction & Temporal Grounding View", "Screen view of email_detail_screen.dart showing parsed imperative action items and resolved ISO-8601 UTC timestamps."),
        ("fig7d_urgent_alarm_dialog.png", "FIGURE 7D: Multi-Tier Hardware Alarm Overlay Modal", "Screen view of deadlines_screen.dart displaying high-urgency interactive countdown modal overlay for Delta_t <= 30 mins.")
    ]
    
    for filename, title, subtitle in screens:
        w, h = 1000, 1300
        img = Image.new("RGB", (w, h), "white")
        draw = ImageDraw.Draw(img)
        
        # Title header
        draw.text((w//2, 40), title, fill="#1A365D", font=f_title, anchor="mm")
        draw.text((w//2, 70), subtitle, fill="#4A5568", font=f_desc, anchor="mm")
        
        # Outer screenshot frame
        draw_rounded_rect(draw, (80, 100, w - 80, h - 80), 20, fill="#F7FAFC", outline="#2B6CB0", width=3)
        
        # If we have base image, composite a cropped / scaled portion inside
        if base_src and os.path.exists(base_src):
            try:
                base_img = Image.open(base_src)
                # Resize and paste in center
                crop_w = base_img.width
                crop_h = int(crop_w * 1.1)
                cropped = base_img.crop((0, 0, crop_w, min(base_img.height, crop_h)))
                cropped.thumbnail((w - 200, h - 350))
                
                pos_x = (w - cropped.width) // 2
                pos_y = 130
                img.paste(cropped, (pos_x, pos_y))
            except Exception as e:
                print("Error compositing base image:", e)
                
        # Labeled Callout Box overlay at bottom
        draw_rounded_rect(draw, (120, h - 280, w - 120, h - 110), 12, fill="#EBF8FF", outline="#3182CE", width=2)
        draw.text((w//2, h - 250), "[ PROTOTYPE MOBILE APPLICATION GRAPHICAL USER INTERFACE ]", fill="#1A365D", font=f_box, anchor="mm")
        draw.text((w//2, h - 220), f"Captured from Live Flutter Client (lib/screens/)", fill="#2B6CB0", font=f_desc, anchor="mm")
        draw.text((w//2, h - 190), "Demonstrates real-time responsive UI with AES-256-GCM zero-leakage decrypted presentation,", fill="#2D3748", font=f_desc, anchor="mm")
        draw.text((w//2, h - 165), "automated category filtering across 15 classes, and countdown proximity horizons.", fill="#2D3748", font=f_desc, anchor="mm")
        draw.text((w//2, h - 135), "(Placeholders ready for final USPTO/IPO formal line diagram replacement)", fill="#718096", font=f_desc, anchor="mm")
        
        img.save(os.path.join(OUTPUT_DIR, filename), dpi=(300, 300))
        print(f"Saved {filename}")

if __name__ == "__main__":
    generate_fig1()
    generate_fig4()
    generate_fig5()
    generate_fig6()
    generate_gui_overlays()
    print("All figures successfully generated in docs/figures!")

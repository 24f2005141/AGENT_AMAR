# INVENTIVE DISCLOSURE — CONFIDENTIAL
## As Per the Prescribed Format of Khurana & Khurana Advocates and IP Attorneys / IIPRD

---

### **IIPRD | Khurana & Khurana, Advocates and IP Attorneys**
*E-13, UPSIDC Site-IV, Kasna Road, Greater Noida – 201308, India*  
*Phone: +91.120.4296878 | Website: [www.khuranaandkhurana.com](http://www.khuranaandkhurana.com) | [www.iiprd.com](http://www.iiprd.com)*  
*Email: info@khuranaandkhurana.com | iiprd@iiprd.com*  
*Offices: Noida | New Delhi | Bangalore | Mumbai | Pune | Hyderabad | Jalandhar | Chennai | US | Bangladesh | Sri Lanka | Malaysia | Vietnam | Myanmar | Nepal*

---

| S. No. | Invention Disclosure Form (IDF) Field | Disclosure Details |
| :--- | :--- | :--- |
| **1.** | **Title of the Invention** | **SORTED: An Autonomous Multi-Agent and Cascaded Machine Learning Hybrid System and Method for Context-Aware Email Triage, Imperative Action Extraction, Relative Deadline Grounding, and Multi-Tier Urgency Escalation** |
| **2.** | **What is the Technical Field of Invention?** *(Should include Problem and Solution statement and general purpose in relation with your invention)* | **Technical Field:** Artificial Intelligence, Natural Language Processing (NLP), Intelligent Agent Orchestration, Context-Aware Communications Management, Cryptographic Data Storage, and Mobile Push Notification Dispatch Systems.<br><br>**Problem Statement:** Modern academic, enterprise, and professional environments suffer from acute informational overload, with knowledge workers spending upwards of 28% of their working hours (over 650 hours/year) manually inspecting, filtering, and organizing high-volume email inboxes. Existing solutions (native client folders, keyword filters, and monolithic Large Language Model [LLM] agents) suffer from severe limitations: (i) monolithic cloud LLM solutions incur prohibitive financial expenses (~$0.02–$0.05 per email), high round-trip network latencies (>1.5–3.0 seconds), high API failure rates, and token rate-limit starvation during burst polling; (ii) basic keyword/heuristics lack semantic nuance, failing to recognize complex institutional contexts; (iii) existing tools treat categorization, task extraction, and date normalization as disjoint tasks, failing to ground colloquial or relative expressions (e.g., *"submit the clearance slip before this Friday 5 PM"*) into verified UTC deadlines; (iv) multi-agent LLM architectures rely on unconstrained natural language debate, causing non-deterministic outputs, deadlocks, and missed critical commitments; and (v) existing clients lack proactive, temporal proximity-based alert escalation, silently burying mission-critical examination circulars, job placement forms, and urgent deliverables.<br><br>**Solution:** The invention discloses **SORTED**, a privacy-preserving, autonomous multi-agent and cascaded machine learning hybrid computing system that monitors email communications incrementally (via Google OAuth 2.0 and stateful Gmail History API synchronization) and routes raw payloads through a deterministic intake sanitizer. Email triage is executed via a high-speed three-tier cascade: (i) deterministic domain and keyword rule tables; (ii) a local CPU-bound calibrated linear machine learning model (sublinear TF-IDF coupled with balanced Logistic Regression, $C=30.0$) operating in under 4 ms; and (iii) a structured generative LLM fallback invoked strictly when classification confidence drops below $\tau = 0.70$ or cross-signal domain conflict occurs. Output categories conditionally gate specialized downstream agents: an Action Agent extracting imperative commitments and target action URLs, a Deadline Agent anchoring relative temporal references against message arrival timestamps into canonical ISO-8601 UTC dates, and a Priority Agent evaluating a multi-factor continuous score $S \in [0, 100]$. A deterministic finite-state orchestrator resolves inter-agent conflicts and enforces domain safety invariants (guaranteeing 100% recall on authenticated institutional notices). Structured states are persisted under transparent field-level AES-256-GCM encryption with an append-only SHA-256 tamper-evident audit ledger. An asynchronous background monitor evaluates temporal margins to drive a four-tier proximity escalation ladder ($\text{NORMAL} \to \text{REMINDER} \to \text{URGENT} \to \text{ALARM}$), dispatching payload-minimized alerts via Firebase Cloud Messaging (FCM) to trigger audio-visual interactive alarm dialogs on a cross-platform client device.<br><br>**General Purpose:** To replace passive, manual, and unreliable email management with an autonomous, privacy-first, low-latency, and cost-effective multi-agent system that autonomously organizes communications, extracts concrete actionable commitments, grounds relative deadlines into verified time horizons, and actively prevents missed critical obligations through hardware-level device escalation. |
| **3.** | **Search Terms** *(Please provide key words and common industry phrases on the basis of which this invention could be connected with the prior art)* | Email Intelligence, Cascaded Classification, Multi-Agent Systems, Natural Language Processing, Machine Learning, Sublinear TF-IDF, Logistic Regression, Confidence Gating, Relative Temporal Grounding, Action Item Extraction, Deterministic Arbitration Matrix, Finite-State Orchestration, AES-256-GCM Encryption, Tamper-Evident SHA-256 Ledger, Proximity Escalation Ladder, Firebase Cloud Messaging, Flutter Mobile UI, Academic Email Triage, Deadline Intelligence, Zero-Leakage Privacy, LLM Avoidance Rate, Incremental History API Synchronization. |
| **4.** | **Background of the Invention (Present state of Art)** | **What are the present technologies that exist in the field of your invention?**<br>Current electronic communication management relies on three prevailing paradigms: (1) Native Email Rule Filters & Category Tabs (e.g., Google Priority Inbox, Gmail Categories, Microsoft Focused Inbox), which employ static sender heuristics, Bayesian keyword filtering, or broad cluster tags (Social, Promotions, Updates); (2) Commercial Add-on Productivity Tools (e.g., Boomerang, Superhuman, SaneBox), which offer snooze timers, manual follow-up reminders, or macro-level folder routing; and (3) Emerging Generative AI / Monolithic LLM Copilots (e.g., Microsoft Copilot for Outlook, Google Gemini in Workspace, AutoGen-based prototype assistants), which pass raw email message bodies to cloud-hosted foundational language models to generate free-form summaries or conversational replies.<br><br>**What are the limitations of the same?**<br>1. *High Financial Cost and Latency Bottlenecks:* Routing incoming message volume through monolithic frontier LLMs incurs costs of $0.02 to $0.05 per message and introduces 1.5 to 3.0 seconds of latency per email. At enterprise or university burst volumes (thousands of messages daily), this is economically and computationally unsustainable.<br>2. *Inability to Ground Colloquial/Relative Temporal Expressions:* Standard NLP systems identify explicit dates (e.g., *"October 24, 2026"*), but fail on relative, conversational anchors (e.g., *"submit by Friday EOD"*, *"before tomorrow noon"*, *"within 48 hours"*). They fail to anchor these expressions relative to the message's `received_at` header, leaving users with ungrounded, un-actionable text.<br>3. *Decoupled Classification and Task Extraction:* Prior systems treat classification, task extraction, and scheduling as disconnected silos. Unactionable emails (newsletters, marketing promos) are needlessly scanned for tasks, wasting computational budget and generating false-positive reminders.<br>4. *Hallucination, Inconsistency, and Non-Deterministic Failure:* Pure LLM multi-agent systems rely on natural language negotiation, which is prone to non-deterministic loops, missed deadlines, prompt injection vulnerabilities, and catastrophic misclassification of high-stakes circulars (e.g., classifying a mandatory examination timetable as promotional spam).<br>5. *Passive Storage with No Dynamic Escalation:* Conventional email clients passively store messages until a user opens their inbox. They lack an active, multi-tier temporal proximity escalation ladder that transitions reminders from silent inbox badges to urgent audible device alarms as critical deadlines approach.<br>6. *Privacy and Plaintext Data Leakage Risks:* Sending unredacted email bodies containing PII, access tokens, and sensitive academic/corporate correspondence to third-party cloud LLM APIs poses severe privacy, regulatory, and corporate data leakage risks. |
| **5.** | **Prior Art** *(Details of product or process by which the problem was tackled before this invention; patents or publications relevant to this invention)* | Relevant patent and non-patent literature includes:<br>1. **US Patent 9,697,472 B2 (Google LLC):** *"Categorizing messages based on user interactions and message content."* Discloses probabilistic message classification into broad UI tabs using sender interaction statistics. Does not provide cascaded local ML-to-LLM confidence gating, does not extract structured imperative action tuples, does not resolve relative temporal deadlines against message timestamps, and contains no proactive multi-tier escalation ladder.<br>2. **US Patent 10,846,613 B2 (Microsoft Technology Licensing LLC):** *"Action item detection and task generation from communication messages."* Identifies actionable sentences in enterprise emails. However, it relies on static dictionary grammars or monolithic models, lacks an integrated deterministic arbitration matrix, does not support relative temporal anchoring into UTC ISO-8601 timestamps, and does not feature payload-minimized mobile hardware alarm escalation.<br>3. **Chen, L., et al. (2023). "FrugalGPT: How to Use Large Language Models While Reducing Cost and Improving Performance." *arXiv:2305.05176*:** Explores LLM cascades over static question-answering benchmarks. Does not address multi-agent systems, email communication structures, deterministic domain precedence rules, temporal proximity scheduling, or encrypted client-device synchronization.<br>4. **Wu, Q., et al. (2023). "AutoGen: Enabling Next-Gen LLM Applications via Multi-Agent Conversation." *arXiv:2308.08155*:** Discloses multi-agent conversational chains. Suffers from high token consumption, non-deterministic looping, lack of sub-4 ms local execution fallbacks, and absence of hard mathematical arbitration.<br>5. **Zhang, M., et al. (2024). "Neuro-Symbolic Temporal Grounding in Conversational Text." *LREC-COLING 2024*:** Explores temporal relation extraction on isolated benchmark text, but lacks integration with asynchronous mailbox synchronization, dynamic priority scoring, and transparent AES-256-GCM encrypted persistence. |
| **6.** | **Has the work filled a major gap in the prior art? If yes, a brief description of this gap.** | **Yes.** The invention bridges four major technological and architectural gaps:<br>1. **Hybrid Cascaded Decision Architecture with High Local Offload Rate:** Replaces monolithic, cost-prohibitive cloud LLM processing with a multi-tiered hierarchy (Deterministic Rules $\to$ Local Calibrated Linear Model [$C=30.0$] $\to$ Structured Generative LLM Fallback), offloading **77.6% of message volume** to sub-4 ms local execution while preserving 100% recall on critical categories.<br>2. **Context-Gated Multi-Agent Specialization with Relative Temporal Grounding:** Seamlessly unifies multi-class triage, imperative task extraction, and deterministic temporal anchoring. Colloquial relative date mentions are dynamically mapped against RFC 5322 arrival timestamps into standardized ISO-8601 UTC records, eliminating date ambiguity.<br>3. **Deterministic Arbitration Matrix with Hard Invariant Protection:** Replaces unconstrained, hallucination-prone multi-agent natural language debate with a deterministic finite-state arbitration engine that enforces hard domain safety rules (e.g., mandatory whitelist protection for authenticated institutional circulars, preventing false-positive spam filtration).<br>4. **End-to-End Privacy-Preserving Escalation Pipeline:** Bridges backend intelligence and physical client notification through transparent AES-256-GCM data-at-rest encryption, a SHA-256 tamper-evident audit ledger, and an asynchronous background monitor that drives a 4-tier proximity escalation ladder ($\text{NORMAL} \to \text{REMINDER} \to \text{URGENT} \to \text{ALARM}$) dispatched via payload-minimized FCM push packets to a Flutter cross-platform client. |
| **7.** | **What are the components of the Invention?** *(Explain the external and internal parts/blocks/systems-subsystems/composition/steps of process of your invention)* | The SORTED system comprises eight primary architectural subsystems:<br>1. **Data Ingestion & Incremental Synchronization Layer (`GmailSyncService`):** Authenticates via Google OAuth 2.0; establishes an initial mailbox checkpoint and uses the stateful Gmail History API (`historyId`) to poll only incremental message deltas, preventing duplicate processing and quadratic network overhead.<br>2. **Mail Intake & Sanitization Preprocessor (`MailIntakeAgent`):** Ingests raw RFC 2822 MIME payloads; executes HTML tag stripping, Unicode NFKC normalization, whitespace compaction, and regular-expression-based credential/PII redaction (OTPs, passwords, authorization tokens) to construct an immutable `NormalizedEmail` object.<br>3. **Cascaded Multi-Tier Triage Engine (`TriageAgent`):**<br>&nbsp;&nbsp;&bull; *Tier 1 (Deterministic Rule Engine):* Matches verified institutional sender domains and high-confidence priority keyword patterns.<br>&nbsp;&nbsp;&bull; *Tier 1.5 (Local Calibrated ML Engine):* Synthesizes unified feature strings, applies sublinear TF-IDF vectorization ($D \approx 10{,}000$), and executes a balanced Logistic Regression classifier with inverse regularization $C=30.0$ in $<4$ ms.<br>&nbsp;&nbsp;&bull; *Tier 2 (Structured LLM Fallback):* Invoked strictly when classification confidence $P_{\max} < \tau$ (where $\tau = 0.70$) or when cross-signal domain conflicts arise; generates strict JSON conforming to validated Pydantic schemas.<br>4. **Gated Specialized Extraction Agents:**<br>&nbsp;&nbsp;&bull; *Action Agent (`ActionAgent`):* Conditionally invoked (bypassing promotional, social, and newsletter categories) to isolate imperative verb phrases, application links, and form URLs into structured action items.<br>&nbsp;&nbsp;&bull; *Deadline Agent (`DeadlineAgent`):* Detects temporal expressions and applies a relative date-time resolution algorithm anchored to the email `received_at` timestamp, resolving expressions (e.g., *"by next Monday at 5:00 PM"*) into unambiguous UTC ISO-8601 timestamps.<br>&nbsp;&nbsp;&bull; *Priority Agent (`PriorityAgent`):* Evaluates category band weights, sender authority whitelists, action item urgency, and temporal proximity to compute a continuous score $S \in [0, 100]$.<br>5. **Deterministic Arbitration Orchestrator (`AMAROrchestrator`):** A finite-state conflict resolution matrix that arbitrates cross-agent discrepancies, clamps priority scores to `URGENT`/`HIGH` when near-term deadlines exist, and guarantees sender protection for authenticated academic and administrative domains.<br>6. **Cryptographic Persistence & Security Layer (`PersistenceService`):** Interacts with relational storage (SQLite/PostgreSQL) using transparent AES-256-GCM symmetric encryption for all sensitive fields (subject, snippet, sender, body, action notes) and maintains an append-only SHA-256 tamper-evident hash chain.<br>7. **Asynchronous Proximity Escalation Monitor (`MonitorScheduler`):** Background cron scheduler running asynchronous loops (30s/60s intervals) that continuously evaluate remaining temporal margins $\Delta t = T_{\text{due}} - T_{\text{current}}$, advancing alerts across a 4-tier ladder ($\text{NORMAL} \to \text{REMINDER} \to \text{URGENT} \to \text{ALARM}$).<br>8. **Client Interface & Delivery Subsystem:** Dispatches payload-minimized push notifications via Firebase Cloud Messaging (FCM) to wake background devices, delivering alerts to a cross-platform Flutter application featuring dedicated Views (Home Inbox, Attention Feed, Deadlines Calendar, Reminders, and Urgent Audible Alarm Overlays). |
| **8.** | **How does the Invention work?** *(Interactive actions between components, operational methodology, and complete end-to-end flow)* | The SORTED system operates via an asynchronous, multi-stage processing methodology:<br>1. *Mailbox Ingestion & Checkpoint Sync:* The `GmailSyncService` connects to the user’s Gmail account using Google OAuth 2.0. On initial setup, it records the active `historyId` baseline. In subsequent periodic cycles, the service requests only message IDs added since the baseline, retrieving raw RFC 2822 email resources without re-fetching historical messages.<br>2. *Ingestion Sanitization & PII Scrubbing:* The raw message is ingested by the `MailIntakeAgent`, which parses multipart MIME trees, strips HTML markup and scripting tags, unescapes HTML entities, applies Unicode NFKC normalization, strips credential tokens/passwords, and encapsulates the payload into a clean `NormalizedEmail` record.<br>3. *Cascaded Triage Classification:* The normalized email is evaluated by `TriageAgent`: (a) It checks deterministic domain and keyword rules (Tier 1); (b) If unclassified, the email feature string $\mathbf{t} = \text{lower}(\text{"subject: "} \parallel S \parallel \text{" sender: "} \parallel E \parallel \text{" domain: "} \parallel D \parallel \text{" body: "} \parallel B)$ is transformed via sublinear TF-IDF vectorization and passed to the local calibrated Logistic Regression classifier ($C=30.0$). If the maximum posterior probability $P_{\max} \ge 0.70$ and no domain conflict exists, the prediction is adopted in $\approx 3.12$ ms (Tier 1.5); (c) If $P_{\max} < 0.70$ or signals conflict, the request is escalated to Tier 2 (cloud LLM fallback) to output a structured JSON classification.<br>4. *Gated Agent Execution:* Based on the assigned category, downstream agents are triggered: (a) If the category is actionable (e.g., `PLACEMENT`, `EXAM`, `ASSIGNMENT`), the `ActionAgent` parses imperative sentences and extracts actionable tasks and target URLs; (b) The `DeadlineAgent` detects temporal references and anchors them against the message’s `received_at` header, generating standardized UTC ISO-8601 deadlines; (c) The `PriorityAgent` computes the composite score $S \in [0, 100]$ using linear combination weighting.<br>5. *Deterministic Conflict Arbitration:* The `AMAROrchestrator` applies the deterministic conflict matrix. If an authenticated college domain is present, it overrides any negative or spam signals. If an actionable task is detected within a promotional message, it raises a `needs_human_review` flag. If a deadline falls within 24 hours, the priority is clamped to `HIGH` or `URGENT`.<br>6. *Cryptographic Persistence & Chaining:* The final decision tuple is encrypted using AES-256-GCM (with unique 96-bit IVs and 128-bit authentication tags) before database insertion. A SHA-256 cryptographic hash of the record is computed and linked to the prior record’s hash in the append-only audit ledger.<br>7. *Proximity Monitoring & Hardware Alert Escalation:* The `MonitorScheduler` background engine scans pending deadlines. As remaining time $\Delta t = T_{\text{due}} - T_{\text{current}}$ decreases, the monitor advances the notification state along the escalation ladder: (i) $>24\text{h}$: $\text{NORMAL}$ (inbox display); (ii) $\le 24\text{h}$: $\text{REMINDER}$ (standard push); (iii) $\le 2\text{h}$: $\text{URGENT}$ (high-priority heads-up banner); and (iv) $\le 30\text{m}$: $\text{ALARM}$ (full-screen interactive audio-visual dialog). Push triggers are dispatched via FCM to the Flutter mobile application, prompting authenticated TLS data retrieval and alert rendering. |
| **9.** | **Novelty of the Invention / Inventive Step of the Invention** *(State the unique/novel aspect and technical advancement over existing technologies)* | The inventive step resides in the synergistic, non-obvious combination of: (1) an uncertainty-gated cascaded classification pipeline coupling a sub-4 ms local linear model with a structured generative LLM fallback, achieving high accuracy with a 77.6% reduction in cloud LLM invocations; (2) context-gated extraction agents that dynamically ground relative temporal expressions against email arrival timestamps; (3) a deterministic finite-state conflict orchestrator replacing non-deterministic multi-agent dialogue; (4) transparent AES-256-GCM data-at-rest encryption with SHA-256 audit ledger verification; and (5) an automated, multi-tier temporal proximity escalation ladder executing payload-minimized mobile hardware alerting.<br><br>**Key Distinguishing Features:**<br>&bull; *Two-Tier Hybrid Decision Engine:* Unlike monolithic cloud LLM assistants, the present system resolves 77.6% of email volume locally in $<4$ ms with zero token expense, falling back to generative AI only when model uncertainty ($P_{\max} < 0.70$) dictates.<br>&bull; *Relative Temporal Expression Grounding:* Directly resolves colloquial and relative time strings (*"Friday 5 PM"*, *"tomorrow EOD"*) by anchoring them mathematically to RFC 5322 `received_at` headers, outputting validated ISO-8601 UTC timestamps.<br>&bull; *Deterministic Finite-State Invariant Enforcement:* Eliminates LLM hallucination and conversational deadlocks through hard mathematical precedence rules, guaranteeing 100% recall on authenticated institutional examination and placement circulars.<br>&bull; *Payload-Minimized Proximity Hardware Escalation:* Asynchronous cron monitoring continuously recalculates temporal margins and triggers device-level audio-visual alarms via FCM push notification without transmitting sensitive email content across third-party notification servers. |
| **10.** | **What are the advantages and improvements over the existing methods/devices?** *(Comparative analysis table against prior technologies)* | *(See Comprehensive Comparison Table below)* |

---

### **Comparative Table: Advantages and Technical Improvements (Field 10)**

| Parameter / Capability | Conventional Email Clients (Gmail, Outlook) | Cloud-Only LLM Assistants (Copilot, AutoGen) | Heuristic Schedulers (Boomerang, SaneBox) | **Present Invention (SORTED)** |
| :--- | :--- | :--- | :--- | :--- |
| **Triage Architecture** | Static rule filters & broad sender tabs | Monolithic, cloud-dependent zero-shot LLM | Manual keyword matching & folder rules | **Three-tier cascaded hybrid (Rules $\to$ Local ML $\to$ LLM Fallback)** |
| **Local ML Offloading Rate** | 0% (Rule/server-side only) | 0% (All routed to cloud LLMs) | 0% (Static heuristics) | **77.6% of emails handled locally on CPU** |
| **Inference Latency (Local)** | N/A (Server-dependent) | 1,500 ms – 3,000 ms per email | ~5 ms (Rules only, no NLP) | **3.12 ms (Median), sub-4.25 ms (P95)** |
| **Operational Cost / 1k Emails** | Included in suite license | Prohibitive (~$25.00 – $35.00) | Static SaaS fee ($10 – $30/mo) | **Extremely low (~$0.78 / 1,000 emails)** |
| **Recall on Critical Circulars** | 80% – 85% (Often lands in Spam/Promo) | 95% – 97% (Vulnerable to hallucination) | 75% – 82% (Brittle rules) | **100.0% Recall (Guaranteed by Orchestrator)** |
| **Action & Task Extraction** | None (User must read body) | Unstructured text summary | Manual flagging only | **Canonical imperative verb-action tuples + URLs** |
| **Relative Temporal Grounding** | None (Static calendar integration only) | Inconsistent/hallucinated relative dates | Manual reminder date setting | **Deterministic grounding against `received_at` to UTC ISO-8601** |
| **Arbitration Mechanism** | None (Single priority score) | Non-deterministic agent debate | None | **Finite-state deterministic conflict matrix** |
| **Data-at-Rest Privacy** | Cloud vendor managed, plaintext to apps | Third-party cloud API exposure | Stored on third-party servers | **Transparent AES-256-GCM + SHA-256 ledger** |
| **Escalation Modality** | Passive notification badge | Passive email response / banner | Static reminder notification | **4-tier proximity ladder ($\to$ device-level ALARM)** |

---

| S. No. | Invention Disclosure Form (IDF) Field | Disclosure Details |
| :--- | :--- | :--- |
| **11.** | **Alternative Forms / Embodiments / Variants of the Invention** *(Ideas for making the patent as broad as possible; preferred embodiments or variants)* | 1. **On-Device CoreML / TFLite Edge Inference:** The local calibrated TF-IDF and Logistic Regression model can be quantized and embedded directly into the cross-platform Flutter application runtime (via TFLite / ONNX / CoreML), allowing classification and task extraction to occur entirely client-side without a persistent backend server.<br>2. **Multi-Lingual Transformer Distillation:** Replacing or augmenting the English TF-IDF vectorizer with a distilled multi-lingual bi-encoder (e.g., MiniLM, distilled XLM-RoBERTa) to triage multi-lingual university circulars and enterprise communications across regional languages.<br>3. **Enterprise Collaboration Integration:** Adapting the extraction and notification pipeline to ingest and escalate messages from enterprise communication platforms (Slack, Microsoft Teams, WhatsApp Business API) using webhook event receivers.<br>4. **Biometric Urgency Calibration:** Incorporating wearable physiological data (heart rate, sleep status, focus state) into the Priority Agent’s weight calculation to dynamically suppress non-critical alarms during deep sleep or exams while escalating critical placement notices.<br>5. **Reinforcement Learning from Human Feedback (RLHF) Dynamic Weight Tuning:** Replacing the static linear weights in the priority formula with a contextual bandit or online reinforcement learning policy that personalizes priority coefficients $(\alpha, \beta, \gamma, \delta)$ based on user click-through and snooze telemetry. |
| **12.** | **CAD Images / Line Diagrams / Flowcharts of the Prototype** *(Illustrates all essential elements of the invention; includes labeled and unlabeled sets, flowcharts, architecture diagrams, and mobile app screenshot placeholders)* | *(Detailed figures, flowcharts, architectural diagrams, and mobile application GUI screenshot placeholders are provided below)* |

---

### **Section 12: Detailed System Drawings, Flowcharts, and Graphical UI Placeholders**

```
====================================================================================================
FIGURE 1: CASCADED TRIAGE & INFERENCE ROUTING FLOWCHART (THREE-TIER HIERARCHY)
====================================================================================================

                                      +------------------+
                                      |   Start (100)    |
                                      +--------+---------+
                                               |
                                               v
                                      +------------------+
                                      | Normalized Email |
                                      |   Payload (101)  |
                                      +--------+---------+
                                               |
                                               v
                                     /--------------------\
                                    /   Tier 1: Match      \     YES
                                   <   Deterministic Domain >----------> [Emit Tier 1 Label] (104)
                                    \   & Keywords? (102)  /                     |
                                     \--------------------/                      |
                                               | NO                              |
                                               v                                 |
                                      +------------------+                       |
                                      | Synthesize Text  |                       |
                                      |  Vector t (105)  |                       |
                                      +--------+---------+                       |
                                               |                                 |
                                               v                                 |
                                      +------------------+                       |
                                      | Sublinear TF-IDF |                       |
                                      | Vectorizer (106) |                       |
                                      +--------+---------+                       |
                                               |                                 |
                                               v                                 |
                                      +------------------+                       |
                                      | Calibrated LogReg|                       |
                                      | Classifier C=30  |                       |
                                      |   (107)          |                       |
                                      +--------+---------+                       |
                                               |                                 |
                                               v                                 |
                                     /--------------------\                      |
                                    /     P_max >= 0.70    \     YES             |
                                   <           AND          >----------> [Emit Tier 1.5 Label] (110)
                                    \   Conflict == Empty? /                     |
                                     \--------------------/                      |
                                               | NO                              |
                                               v                                 |
                                      +------------------+                       |
                                      | Tier 2: Escalate |                       |
                                      |  to Cloud LLM    |                       |
                                      | Fallback (111)   |                       |
                                      +--------+---------+                       |
                                               |                                 |
                                               v                                 |
                                      +------------------+                       |
                                      | Validate Pydantic|                       |
                                      | JSON Schema (112)|                       |
                                      +--------+---------+                       |
                                               |                                 |
                                               +----------------+----------------+
                                                                |
                                                                v
                                      +------------------------------------------+
                                      | Pass Validated Category to Downstream    |
                                      | Action & Deadline Agents (113)           |
                                      +------------------------------------------+
```

```
====================================================================================================
FIGURE 2: MULTI-AGENT PIPELINE & DETERMINISTIC ARBITRATION SEQUENCE
====================================================================================================

+---------------+   +---------------+   +--------------+   +---------------+   +-------------------+
|  IntakeAgent  |   |  TriageAgent  |   | ActionAgent  |   | DeadlineAgent |   |  AMAROrchestrator |
+-------+-------+   +-------+-------+   +-------+------+   +-------+-------+   +---------+---------+
        |                   |                   |                  |                     |
        | 1. Normalize      |                   |                  |                     |
        | & Redact PII      |                   |                  |                     |
        +------------------>|                   |                  |                     |
        |                   | 2. Cascaded       |                  |                     |
        |                   | Classification    |                  |                     |
        |                   +------------------>| (If Actionable)  |                     |
        |                   |                   | 3. Parse Verbs   |                     |
        |                   |                   | & URLs           |                     |
        |                   |                   +----------------->| (If Dates Present)  |
        |                   |                   |                  | 4. Anchor Relative  |
        |                   |                   |                  | Dates to UTC        |
        |                   |                   |                  +-------------------->|
        |                   |                   |                  |                     | 5. Deterministic
        |                   |                   |                  |                     | Conflict Matrix
        |                   |                   |                  |                     | & Domain Rules
        |                   |                   |                  |                     +---------+
        |                   |                   |                  |                               |
        |                   |                   |                  |                     6. Yield  |
        |                   |                   |                  |                     Structured|
        |                   |                   |                  |                     Decision  |
        |<------------------+-------------------+------------------+---------------------+<--------+
```

```
====================================================================================================
FIGURE 3: SYSTEM ARCHITECTURE & CRYPTOGRAPHIC DATA-FLOW DIAGRAM
====================================================================================================

      +----------------------------------------------------------------------------+
      |                           EXTERNAL DATA SOURCES                            |
      |   Google Mail API (OAuth 2.0)  <--->  Incremental Sync (Gmail History API) |
      +-------------------------------------+--------------------------------------+
                                            |
                                            v
+----------------------------------------------------------------------------------------+
| BACKEND INTELLIGENCE CORE (FastAPI Microservice)                                        |
|                                                                                        |
|  +--------------------+      +--------------------+      +--------------------------+  |
|  | MailIntakeAgent    | ---> | CascadedTriageCore | ---> | Gated Extraction Agents  |  |
|  | (PII Sanitization) |      | (Rules/LogReg/LLM) |      | (Action/Deadline/Priority|  |
|  +--------------------+      +--------------------+      +-------------+------------+  |
|                                                                        |               |
|                                                                        v               |
|  +----------------------------------------------------------------------------------+  |
|  | AMAR Orchestrator (Deterministic Precedence Matrix & Whitelist Guardrails)        |  |
|  +-------------------------------------+--------------------------------------------+  |
|                                        |                                               |
|                                        v                                               |
|  +----------------------------------------------------------------------------------+  |
|  | Persistence Service (AES-256-GCM Transparent Encryption & SHA-256 Ledger)        |  |
|  +-------------------------------------+--------------------------------------------+  |
|                                        |                                               |
|                                        v                                               |
|  +----------------------------------------------------------------------------------+  |
|  | MonitorScheduler (Background Cron Evaluation of Temporal Margins: 30s/60s Loops) |  |
|  +-------------------------------------+--------------------------------------------+  |
+----------------------------------------|-----------------------------------------------+
                                         |
                                         v
                         +-------------------------------+
                         | Firebase Cloud Messaging (FCM)|
                         | (Payload-Minimized Push Token)|
                         +---------------+---------------+
                                         |
                                         v
+----------------------------------------------------------------------------------------+
| CROSS-PLATFORM CLIENT RUNTIME (Flutter Client Application)                             |
|                                                                                        |
|  +-------------------+  +--------------------+  +------------------+  +-------------+  |
|  | Attention Feed    |  | Categorized Inbox  |  | Deadlines View   |  | Urgent Alarm|  |
|  | (Needs Attention) |  | (15 Classes Stream)|  | (Calendar Track) |  | Modal Dialog|  |
|  +-------------------+  +--------------------+  +------------------+  +-------------+  |
+----------------------------------------------------------------------------------------+
```

```
====================================================================================================
FIGURE 4: MATHEMATICAL FEATURE SYNTHESIS & PRIORITY SCORING FORMULATION
====================================================================================================

Input Feature Elements:
   (401) Normalized Subject (S)      -----------------+
   (402) Extracted Sender Address (E) ---------------+
   (403) Isolated Domain String (D)   ---------------+---> [Feature Synthesizer (405)]
   (404) Cleaned Body Text (B)        ---------------+       t = lower("subject: "... "body: "...)
                                                                               |
                                                                               v
                                                               [Sublinear TF-IDF Vectorizer (406)]
                                                                               |
                                                                               v
                                                               [Calibrated Softmax Logits (407)]
                                                                     z = W * x + b
                                                                               |
                                                                               v
Context Weight Factors:                                         [Category Posterior Probabilities]
   Category Band Weight (W_band)     ----------------+
   Sender Authority Weight (W_sender)---------------+---> [Priority Score Calculator (409)]
   Proximity Horizon Weight (W_prox) ---------------+       S = min(100, max(0, sum(w_i * f_i)))
   Imperative Action Weight (W_act)  ----------------+                         |
                                                                               v
                                                                   [Composite Score S in [0, 100]]
                                                                   (CRITICAL / URGENT / HIGH / MED)
```

```
====================================================================================================
FIGURE 5: PROXIMITY ESCALATION LADDER & BACKGROUND MONITORING FLOW
====================================================================================================

                                       +-----------------------+
                                       | Monitor Scheduler Run |
                                       |      Every 30s/60s    |
                                       +-----------+-----------+
                                                   |
                                                   v
                                       +-----------------------+
                                       | Query Pending Unpushed|
                                       |   Action Deadlines    |
                                       +-----------+-----------+
                                                   |
                                                   v
                                       +-----------------------+
                                       | Compute Temporal Delta|
                                       |  Delta_t = T_due - T  |
                                       +-----------+-----------+
                                                   |
            +--------------------+-----------------+--------------------+--------------------+
            |                    |                                      |                    |
            v                    v                                      v                    v
      Delta_t > 24h       2h < Delta_t <= 24h                    30m < Delta_t <= 2h    Delta_t <= 30m
   +-----------------+  +----------------------+               +---------------------+ +---------------+
   | Tier 1: NORMAL  |  |   Tier 2: REMINDER   |               |   Tier 3: URGENT    | | Tier 4: ALARM |
   | Low-priority    |  | Standard push alert; |               | High-priority banner| | Full-screen   |
   | inbox item      |  | passive lockscreen   |               | with heads-up chime | | audible modal |
   +-----------------+  +----------------------+               +---------------------+ +---------------+
            |                    |                                      |                    |
            +--------------------+-----------------+--------------------+--------------------+
                                                   |
                                                   v
                                       +-----------------------+
                                       | Dispatch Payload-     |
                                       | Minimized FCM Push    |
                                       +-----------------------+
```

```
====================================================================================================
FIGURE 6: CORE DATABASE SCHEMA & APPEND-ONLY AUDIT CHAIN
====================================================================================================

  +--------------------------------+       +--------------------------------+
  |             users              |       |        categorized_emails      |
  +--------------------------------+       +--------------------------------+
  | id: UUID (PK)                  | 1   N | id: UUID (PK)                  |
  | email_address: String          |<----->| user_id: UUID (FK)             |
  | google_oauth_token: String(ENC)|       | message_id: String (Unique)    |
  | history_id: String (Baseline)  |       | subject_encrypted: BLOB (ENC)  |
  | created_at: DateTime           |       | body_encrypted: BLOB (ENC)     |
  +--------------------------------+       | sender_encrypted: BLOB (ENC)   |
                                           | primary_category: String (C15) |
                                           | priority_score: Integer (0-100)|
                                           | priority_level: String (Enum)  |
                                           | needs_review: Boolean          |
                                           | received_at: DateTime          |
                                           +---------------+----------------+
                                                           | 1
                                                           |
                                                           | N
  +--------------------------------+       +---------------+----------------+
  |       feedback_corrections     |       |          email_actions         |
  +--------------------------------+       +--------------------------------+
  | id: UUID (PK)                  |       | id: UUID (PK)                  |
  | email_id: UUID (FK)            |       | email_id: UUID (FK)            |
  | predicted_label: String        |       | action_text_encrypted: BLOB    |
  | corrected_label: String        |       | action_type: String (Enum)     |
  | user_id: UUID (FK)             |       | target_url: String (Nullable)  |
  | timestamp: DateTime            |       | deadline_utc: DateTime (ISO)   |
  +--------------------------------+       | proximity_bucket: String       |
                                           | escalation_tier: Integer (1-4) |
                                           | is_completed: Boolean          |
                                           +--------------------------------+
                                                           |
                                                           v
                                           +--------------------------------+
                                           |        audit_hash_ledger       |
                                           +--------------------------------+
                                           | id: BigInteger (Auto-Inc PK)   |
                                           | record_id: UUID                |
                                           | previous_hash: String(SHA-256) |
                                           | current_hash: String(SHA-256)  |
                                           | created_at: DateTime           |
                                           +--------------------------------+
```

---

### **Mobile Application GUI Screenshot Placeholders (Figures 7A – 7D)**

```
====================================================================================================
FIGURE 7A: MOBILE APPLICATION GRAPHICAL USER INTERFACE (GUI) SCREENSHOT PLACEHOLDER
TITLE: Attention Feed / Urgent Placement & Exam Deadlines Dashboard (Flutter Client)
====================================================================================================

+--------------------------------------------------------------------------------------------------+
|                                                                                                  |
|  [ PLACEHOLDER: FIGURE 7A - FLUTTER CLIENT ATTENTION & DEADLINE DASHBOARD ]                      |
|                                                                                                  |
|  Image Specifications to be Inserted by Inventor/Applicant:                                      |
|  - Aspect Ratio: 9:16 (Standard Mobile Display: 1080 x 1920 px or 1170 x 2532 px)                |
|  - View Type: Screen Capture of `AttentionDashboardScreen` (`lib/screens/needs_attention_screen.dart`)|
|  - Key Elements Illustrated in Prototype Screenshot:                                             |
|    1. Top Navigation Bar: Dynamic Status Indicator ("Synced with Gmail", "Last Sync: Just Now"). |
|    2. High-Urgency Header Banner: Red/Amber Alert indicator displaying count of near-term        |
|       academic/career deadlines (e.g., "3 Critical Items Due within 24 Hours").                  |
|    3. Interactive Attention Card 1: Campus Placement Card (`PLACEMENT`) displaying authoritative    |
|       sender badge (`placement@college.edu`), Priority Score badge `82` (`URGENT`), extracted    |
|       action title ("Fill out the recruitment form"), external link pill ("forms.gle/deloitte"), |
|       and anchored countdown indicator ("Due in: 3 hrs 12 mins").                                |
|    4. Interactive Attention Card 2: Academic Exam Timetable Card (`EXAM`) with verified circular   |
|       watermark, resolved date ("Oct 28, 09:00 UTC"), and priority badge `94` (`CRITICAL`).     |
|    5. Bottom Navigation Bar: Four tabs — Inbox (15 Categories), Attention, Deadlines, Profile.   |
|                                                                                                  |
+--------------------------------------------------------------------------------------------------+
```

```
====================================================================================================
FIGURE 7B: MOBILE APPLICATION GRAPHICAL USER INTERFACE (GUI) SCREENSHOT PLACEHOLDER
TITLE: Categorized Email Stream & Triage View (Flutter Client)
====================================================================================================

+--------------------------------------------------------------------------------------------------+
|                                                                                                  |
|  [ PLACEHOLDER: FIGURE 7B - FLUTTER CLIENT CATEGORIZED INBOX STREAM VIEW ]                       |
|                                                                                                  |
|  Image Specifications to be Inserted by Inventor/Applicant:                                      |
|  - Aspect Ratio: 9:16 (Standard Mobile Display)                                                  |
|  - View Type: Screen Capture of `HomeInboxScreen` (`lib/screens/home_inbox_screen.dart`)          |
|  - Key Elements Illustrated in Prototype Screenshot:                                             |
|    1. Category Filter Carousel: Horizontally scrollable pill tabs representing the 15 operational|
|       classes (`All`, `Placement`, `Internship`, `Exam`, `Assignment`, `Faculty`, `Reply Required`)|
|    2. Email Stream Tile: Clean card showing verified institutional badge, category chip, subject, |
|       encrypted storage lock indicator, timestamp, and priority chip (`HIGH`, `URGENT`, `NORMAL`).|
|    3. Swiping Action Controls: Left-swipe to mark action completed; right-swipe to trigger active |
|       learning feedback category correction modal dialog.                                        |
|    4. Floating Sync Action Button: Triggers immediate incremental History API poll.              |
|                                                                                                  |
+--------------------------------------------------------------------------------------------------+
```

```
====================================================================================================
FIGURE 7C: MOBILE APPLICATION GRAPHICAL USER INTERFACE (GUI) SCREENSHOT PLACEHOLDER
TITLE: Action Extraction & Task Checklist Screen (Flutter Client)
====================================================================================================

+--------------------------------------------------------------------------------------------------+
|                                                                                                  |
|  [ PLACEHOLDER: FIGURE 7C - FLUTTER CLIENT ACTION ITEM & DEADLINE DETAIL VIEW ]                  |
|                                                                                                  |
|  Image Specifications to be Inserted by Inventor/Applicant:                                      |
|  - Aspect Ratio: 9:16 (Standard Mobile Display)                                                  |
|  - View Type: Screen Capture of `EmailDetailScreen` (`lib/screens/email_detail_screen.dart`)      |
|  - Key Elements Illustrated in Prototype Screenshot:                                             |
|    1. Sanitized Email Header: Sender address, domain chip, received timestamp, and category badge.|
|    2. Extracted Action Item Container: High-contrast callout box displaying isolated imperative  |
|       task ("Submit Project Clearance Report"), action type (`FORM_SUBMISSION`), and clickable   |
|       deep-link URL.                                                                             |
|    3. Temporal Grounding Widget: Visual card displaying original natural-language phrase extracted|
|       from text (*"before Friday 5:00 PM"*) mapped to authoritative UTC ISO-8601 timestamp       |
|       ("2026-09-25T11:30:00Z") with calendar sync toggle.                                       |
|    4. Audit & Verification Badge: Visual green lock indicating AES-256-GCM zero-leakage storage  |
|       and tamper-evident SHA-256 ledger integrity verification hash.                             |
|                                                                                                  |
+--------------------------------------------------------------------------------------------------+
```

```
====================================================================================================
FIGURE 7D: MOBILE APPLICATION GRAPHICAL USER INTERFACE (GUI) SCREENSHOT PLACEHOLDER
TITLE: Multi-Tier Urgency Alarm & Proximity Escalation Dialog (Flutter Client)
====================================================================================================

+--------------------------------------------------------------------------------------------------+
|                                                                                                  |
|  [ PLACEHOLDER: FIGURE 7D - FLUTTER CLIENT HARDWARE-LEVEL ALARM OVERLAY MODAL ]                  |
|                                                                                                  |
|  Image Specifications to be Inserted by Inventor/Applicant:                                      |
|  - Aspect Ratio: 9:16 (Standard Mobile Display)                                                  |
|  - View Type: Screen Capture of Full-Screen Alarm Modal (`lib/screens/deadlines_screen.dart`)     |
|  - Key Elements Illustrated in Prototype Screenshot:                                             |
|    1. Full-Screen High-Visibility Urgent Dialog: Pulsing red/amber background triggered when     |
|       temporal proximity margin Delta_t <= 30 minutes (Tier 4 Escalation).                       |
|    2. Prominent Countdown Timer: Live active seconds countdown ("28m : 14s Remaining").          |
|    3. Contextual Obligation Summary: Displays high-stakes notice ("Placement Form Submission     |
|       Closing Soon — Deloitte Campus Drive").                                                    |
|    4. Immediate Action Button: High-contrast call-to-action button ("Open Registration Portal")   |
|       launching target URL directly in secure browser tab.                                       |
|    5. Dismiss / Snooze Controls: Secondary options to acknowledge or snooze for 10 minutes.       |
|                                                                                                  |
+--------------------------------------------------------------------------------------------------+
```

---

| S. No. | Invention Disclosure Form (IDF) Field | Disclosure Details |
| :--- | :--- | :--- |
| **13.** | **Brief Description of Drawings / Images by Researcher / Inventor** | **Figure 1** depicts the cascaded multi-tier triage classification pipeline. It illustrates how incoming normalized email text is first checked against deterministic domain and keyword tables (Tier 1), passed to a local sublinear TF-IDF and calibrated Logistic Regression classifier ($C=30.0$) operating in $<4$ ms (Tier 1.5), and escalated to a structured cloud LLM fallback (Tier 2) only when prediction uncertainty $P_{\max} < 0.70$ or cross-signal domain conflict occurs.<br><br>**Figure 2** depicts the multi-agent execution sequence and deterministic arbitration flow. It demonstrates how the `MailIntakeAgent` sanitizes payloads and triggers the `TriageAgent`, which conditionally gates the `ActionAgent` and `DeadlineAgent`. The `AMAROrchestrator` applies deterministic finite-state conflict matrices and institutional whitelist rules to yield an immutable, conflict-free decision object.<br><br>**Figure 3** illustrates the comprehensive system microservices and cryptographic data-flow architecture, highlighting the integration between Google Mail OAuth 2.0 / Gmail History API, the backend FastAPI service, AES-256-GCM encrypted persistence, SHA-256 tamper-evident ledger, background cron monitor, and payload-minimized Firebase Cloud Messaging (FCM) dispatch to the cross-platform Flutter application.<br><br>**Figure 4** illustrates the mathematical feature synthesis and priority scoring formulation, depicting the normalization of subject, sender, domain, and body fields into synthesized vector $\mathbf{t}$, softmax logit projection, and multi-factor context weighting yielding score $S \in [0, 100]$.<br><br>**Figure 5** illustrates the background proximity monitoring and 4-tier deadline escalation ladder, showing the temporal delta evaluation $\Delta t = T_{\text{due}} - T_{\text{current}}$ and progressive promotion from `NORMAL` to `REMINDER`, `URGENT`, and device-level `ALARM` push dispatch.<br><br>**Figure 6** illustrates the core database entity-relationship schema and append-only SHA-256 audit ledger, showing foreign-key relationships across users, categorized emails, extracted actions, feedback corrections, and cryptographically linked audit hash blocks.<br><br>**Figures 7A – 7D** provide detailed graphical user interface (GUI) screenshot placeholders for the mobile Flutter application prototype, representing respectively: (7A) Attention Feed / Urgent Deadlines Dashboard; (7B) Categorized 15-Class Stream & Triage View; (7C) Action Item Extraction & Temporal Grounding Detail View; and (7D) Multi-Tier Urgency Alarm & Proximity Escalation Dialog. |
| **14.** | **Complete Description Including Working Examples / Methodology of the Invention** | *(See Comprehensive Technical Description and Mathematical Formulations below)* |

---

### **Section 14: Comprehensive Technical Description, Working Examples, and Mathematical Formulations**

#### **14.1 Detailed System Architecture & Operational Subsystems**
The SORTED system is engineered as a decoupled, multi-tier asynchronous architecture designed to eliminate latency bottlenecks, reduce external API costs, protect user data privacy, and prevent missed real-world deadlines. The core subsystems operate as follows:

1. **Incremental Mail Ingestion Subsystem (`GmailSyncService`):**  
   The system establishes communication with a user’s mail server using Google OAuth 2.0 (`https://www.googleapis.com/auth/gmail.readonly`). During initial mailbox connection, the service fetches the mailbox state and establishes a baseline `historyId` checkpoint. On scheduled synchronization runs (executed asynchronously every 60 seconds), the service queries the Gmail History API using:
   $$\mathcal{H}_{\text{delta}} = \text{GmailHistoryAPI}(\text{startHistoryId} = \text{historyId}_{\text{checkpoint}})$$
   The service parses response records for `messagesAdded` events, isolating strictly newly arrived message IDs. This prevents quadratic re-reading of historical messages, reducing network traffic and eliminating duplicate ingestion overhead. If history expires (HTTP 404/410), the service safely re-baselines.

2. **Mail Intake & Sanitization Preprocessor (`MailIntakeAgent`):**  
   Incoming RFC 2822 raw email payloads contain noisy markup, tracking pixels, scripts, and sensitive credentials. The intake agent executes a multi-step sanitization protocol:
   - *MIME Traversal:* Iteratively decodes multipart MIME structures, extracting plain text (`text/plain`) or parsing HTML bodies (`text/html`).
   - *HTML & Entity Stripping:* Executes regular expression and DOM tree parsing to remove `style`, `script`, and tag elements, translating HTML character entities (`&amp;` $\to$ `&`, `&nbsp;` $\to$ ` `).
   - *Whitespace & NFKC Normalization:* Collapses multi-character sequences of tabs, carriage returns, and newlines into single spaces, and normalizes characters to Unicode NFKC standard.
   - *PII & Credential Scrubbing:* Applies strict regex tokenizers to redact numeric OTP patterns (`\b\d{4,8}\b`), bearer tokens (`Bearer [A-Za-z0-9_\-\.]+`), passwords, and financial sequences.
   - *Structured Encapsulation:* Emits an immutable Pydantic `NormalizedEmail` record containing: `id`, `sender`, `domain`, `subject`, `cleaned_body`, `received_at`, and `links`.

3. **Cascaded Multi-Tier Triage Classification Core (`TriageAgent`):**  
   The triage subsystem classifies email into one of 15 mutually exclusive operational categories:
   - *Tier 1 (Deterministic Rules):* Fast-path lookup against domain-specific whitelist rules (e.g., mail from `placement@college.edu` is mapped to `PLACEMENT`; mail from `coe@college.edu` is mapped to `EXAM`).
   - *Tier 1.5 (Local Calibrated Machine Learning):* If Tier 1 produces no match, the normalized text fields are synthesized into feature string $\mathbf{t}$, mapped to vector $\mathbf{x} \in \mathbb{R}^D$ via sublinear TF-IDF, and evaluated using a multi-class Logistic Regression model configured with balanced class weights and inverse regularization parameter $C=30.0$. If the maximum posterior probability satisfies $P_{\max} \ge \tau = 0.70$ and no domain conflict exists, the prediction is adopted immediately in $<4$ ms.
   - *Tier 2 (Structured Generative LLM Fallback):* If $P_{\max} < 0.70$ or domain signals conflict, the email is routed to a structured cloud LLM fallback. The prompt instructs the model to return strict JSON validated against a Pydantic schema, resolving ambiguous semantic edge cases.

4. **Gated Specialized Extraction Agents:**
   - *Action Agent (`ActionAgent`):* Dynamically gated by triage output. If the email category is non-actionable (`PROMOTIONAL`, `SOCIAL`, `NEWSLETTER`, `SPAM`), the agent is bypassed. For actionable categories, it parses sentence structures for imperative verb phrases (*submit, fill, upload, register, complete*), extracting canonical action descriptions, action types (`FORM_SUBMISSION`, `PAYMENT`, `DOCUMENT_UPLOAD`, `CONFIRMATION`), and associated target URLs.
   - *Deadline Agent (`DeadlineAgent`):* Scans message text for temporal references. When a relative expression is detected (*"by Friday 5 PM"*, *"before tomorrow noon"*), it anchors the reference mathematically against the RFC 5322 `received_at` timestamp. It computes the calendar date for the upcoming target day and converts the time to canonical ISO-8601 UTC format.
   - *Priority Agent (`PriorityAgent`):* Evaluates category band weights, sender authority whitelists, action item requirements, and temporal proximity to calculate a continuous priority score $S \in [0, 100]$.

5. **Deterministic Arbitration Orchestrator (`AMAROrchestrator`):**  
   Replaces non-deterministic multi-agent natural language debate with a deterministic finite-state conflict resolution matrix:
   - *Rule 1 (Institutional Whitelist Invariant):* Any email originating from an authenticated institutional domain (`@college.edu`) is strictly barred from `SPAM` or `PROMOTIONAL` classification, overriding conflicting ML/LLM signals.
   - *Rule 2 (Urgency Clamping):* If a verified deadline has a remaining temporal margin $\Delta t \le 24\text{ hours}$ and the assigned priority level is `LOW`, the orchestrator clamps the priority level to `HIGH` or `URGENT`.
   - *Rule 3 (Low-Band Action Safeguard):* If an actionable commitment is detected inside an email classified as `PROMOTIONAL` or `NEWSLETTER`, the orchestrator marks the record with `needs_human_review = True`, preventing silent archiving.

6. **Cryptographic Persistence & SHA-256 Ledger (`PersistenceService`):**  
   The decision tuple is stored in a relational database (SQLite/PostgreSQL). To enforce zero-leakage privacy, all sensitive text fields (subject, snippet, sender, body, action notes) are encrypted at rest using AES-256-GCM with unique 96-bit initialization vectors (IVs) and 128-bit authentication tags. An append-only audit ledger records:
   $$\text{Hash}_k = \text{SHA-256}\Big(\text{Hash}_{k-1} \parallel \text{RecordID}_k \parallel \text{DecisionTuple}_k \parallel \text{Timestamp}_k\Big)$$
   guaranteeing mathematical tamper-evidence across all stored decisions.

7. **Asynchronous Proximity Escalation & Push Delivery Subsystem:**  
   The `MonitorScheduler` service executes background cron loops every 30 to 60 seconds. It queries active, uncompleted actions and evaluates remaining temporal margins:
   $$\Delta t = T_{\text{due}} - T_{\text{current}}$$
   The monitor compares $\Delta t$ against defined escalation thresholds:
   - Tier 1 ($\Delta t > 24\text{h}$): `NORMAL` (passive display in inbox).
   - Tier 2 ($2\text{h} < \Delta t \le 24\text{h}$): `REMINDER` (standard notification tray alert).
   - Tier 3 ($30\text{m} < \Delta t \le 2\text{h}$): `URGENT` (high-priority heads-up notification with audio chime).
   - Tier 4 ($\Delta t \le 30\text{m}$): `ALARM` (full-screen interactive audio-visual dialog).
   Push packets containing only opaque database record IDs (payload minimization) are dispatched via Firebase Cloud Messaging (FCM) to wake background client devices. Upon receipt, the cross-platform Flutter application fetches encrypted details over TLS and renders the appropriate alert UI.

---

#### **14.2 Technical Specification and Mathematical Formulations**

##### **A. Feature Text Synthesis & Normalization**
Given incoming email payload components: subject string $S$, sender address $E$, isolated domain $D$, and sanitized plain-text body $B$, the feature synthesis operator $\Phi(e)$ generates a normalized unified string $\mathbf{t} \in \Sigma^*$:
$$\mathbf{t} = \text{lower}\Big(\text{"subject: "} \parallel S \parallel \text{" sender: "} \parallel E \parallel \text{" domain: "} \parallel D \parallel \text{" body: "} \parallel B\Big)$$
where all multi-character whitespace sequences are collapsed: $\verb|\s+| \to \text{" "}$.

##### **B. Sublinear TF-IDF Vectorization**
The synthesized text $\mathbf{t}$ is transformed into a high-dimensional sparse vector $\mathbf{x} \in \mathbb{R}^{1 \times D}$ ($D \approx 10{,}000$) using sublinear term-frequency scaling and smoothed inverse document frequency:
$$\text{tf}'(t, d) = \begin{cases} 1 + \log(\text{tf}(t, d)) & \text{if } \text{tf}(t, d) > 0 \\ 0 & \text{otherwise} \end{cases}$$
$$\text{idf}(t) = \log\left(\frac{1 + N}{1 + \text{df}(t)}\right) + 1$$
$$\mathbf{x} = \frac{\text{tf}'(t, d) \cdot \text{idf}(t)}{\|\text{tf}'(\cdot, d) \cdot \text{idf}(\cdot)\|_2}$$

##### **C. Calibrated Multi-Class Softmax Projection with Class Balancing**
Linear logit vector $\mathbf{z} \in \mathbb{R}^K$ across $K=15$ operational classes is computed via learned weight matrix $\mathbf{W} \in \mathbb{R}^{K \times D}$ and bias $\mathbf{b} \in \mathbb{R}^K$:
$$\mathbf{z} = \mathbf{W}\mathbf{x} + \mathbf{b}$$
Posterior class probabilities are evaluated using the softmax function:
$$P(Y = c_k \mid \mathbf{x}) = \frac{\exp(z_k)}{\sum_{j=1}^{15} \exp(z_j)}, \quad \forall \; k \in \{1, \dots, 15\}$$
During training, the loss objective minimizes cross-entropy with balanced class weighting $w_k$ and inverse regularization $C=30.0$:
$$\mathcal{L}(\mathbf{W}, \mathbf{b}) = -\frac{1}{N} \sum_{i=1}^N \sum_{k=1}^K w_k \cdot y_{i,k} \log P(Y = c_k \mid \mathbf{x}_i) + \frac{1}{2C} \|\mathbf{W}\|_F^2, \quad \text{where } w_k = \frac{N}{K \cdot N_k}$$

##### **D. Confidence Gating & Decision Routing Equation**
The maximum posterior probability $P_{\max}$ governs whether execution remains local or escalates to the cloud:
$$P_{\max} = \max_{k \in \{1, \dots, 15\}} P(Y = c_k \mid \mathbf{x})$$
$$\text{Routing}(\mathbf{x}) = \begin{cases} 
\text{Adopt Local ML Label } c^* = \arg\max_k P(Y=c_k \mid \mathbf{x}) & \text{if } P_{\max} \ge \tau \text{ and } \text{Conflict}(\mathbf{x}) = \emptyset \\
\text{Escalate to Tier 2 (Structured Cloud LLM)} & \text{if } P_{\max} < \tau \text{ or } \text{Conflict}(\mathbf{x}) \ne \emptyset
\end{cases}$$
where the calibrated confidence threshold is set to $\tau = 0.70$.

##### **E. Relative Temporal Grounding Algorithm**
Let temporal expression string be $t_{\text{expr}}$ and email arrival timestamp be $T_{\text{recv}} = \langle Y_0, M_0, D_0, h_0, m_0, s_0 \rangle$ in UTC.  
If $t_{\text{expr}}$ designates a relative weekday $W_{\text{target}} \in \{0, \dots, 6\}$ (where $0 = \text{Monday}$) and specified time $h_{\text{target}}:m_{\text{target}}$:
$$\delta_{\text{days}} = (W_{\text{target}} - \text{Weekday}(T_{\text{recv}})) \pmod 7$$
$$\text{If } \delta_{\text{days}} == 0 \text{ and } (h_{\text{target}} < h_0 \text{ or } (h_{\text{target}} == h_0 \text{ and } m_{\text{target}} \le m_0)), \quad \delta_{\text{days}} = 7$$
$$T_{\text{grounded}} = \text{DateAdd}(T_{\text{recv}}, \; \delta_{\text{days}}) \Big|_{\text{time} = h_{\text{target}}:m_{\text{target}}:00\text{ UTC}}$$
$T_{\text{grounded}}$ is formatted and stored as an unambiguous ISO-8601 UTC string (`YYYY-MM-DDTHH:MM:SSZ`).

##### **F. Dynamic Priority Scoring Function**
The continuous priority score $S \in [0, 100]$ is computed via multi-factor context weighting:
$$S = \min\Big(100, \; \max\big(0, \; \alpha \cdot W_{\text{band}} + \beta \cdot W_{\text{sender}} + \gamma \cdot W_{\text{prox}} + \delta \cdot W_{\text{act}} + W_{\text{urgency}}\big)\Big)$$
Parameter values:
- Category Band Weight $W_{\text{band}} \in [-30, +25]$ (e.g., `PLACEMENT`/`EXAM`: $+25$; `NEWSLETTER`/`PROMOTIONAL`: $-30$).
- Sender Authority Weight $W_{\text{sender}} \in [-20, +30]$ (Verified institutional domain: $+30$; untrusted marketing domain: $-20$).
- Proximity Weight $W_{\text{prox}} \in [0, +35]$ based on $\Delta t$:
  $$W_{\text{prox}} = \begin{cases} 35 & \text{if } \Delta t \le 2\text{ hours (URGENT)} \\ 25 & \text{if } 2\text{h} < \Delta t \le 24\text{ hours} \\ 12 & \text{if } 24\text{h} < \Delta t \le 7\text{ days} \\ 0 & \text{if } \Delta t > 7\text{ days or no deadline} \end{cases}$$
- Action Presence Weight $W_{\text{act}} \in [0, +20]$ (Presence of required form or reply task: $+15$ to $+20$).

Discrete mapping:
$$\text{PriorityLevel}(S) = \begin{cases} 
\text{CRITICAL} & \text{if } S \ge 90 \\
\text{URGENT} & \text{if } 75 \le S < 90 \\
\text{HIGH} & \text{if } 55 \le S < 75 \\
\text{MEDIUM} & \text{if } 30 \le S < 55 \\
\text{LOW} & \text{if } S < 30 
\end{cases}$$

---

#### **14.3 End-to-End Working Execution Example**

To illustrate the technical methodology, an authentic email scenario is traced through the system:

**Step 1: Ingestion Input Payload (Raw RFC 2822 Stream)**
```json
{
  "message_id": "msg_placement_drive_deloitte_2026",
  "sender": "placement@college.edu",
  "subject": "Campus Placement Drive - Deloitte Shortlist & Registration Deadline",
  "body": "Dear Final Year Students,\nDeloitte Consulting has published the candidate shortlist for the upcoming campus recruitment drive. All shortlisted candidates must complete the mandatory recruitment registration form before Friday 5:00 PM to obtain their online aptitude test credentials.\nRegistration Link: https://forms.gle/deloitte2026\nFailure to register before the deadline will forfeit your test eligibility.\nBest regards,\nTraining & Placement Officer",
  "received_at": "2026-09-21T09:00:00Z"
}
```

**Step 2: Processing Trace Across Subsystems**
1. *Mail Intake Preprocessor:* Sanitizes body text, unescapes characters, verifies sender RFC 5322 structure, extracts domain `college.edu`, confirms institutional legitimacy, and generates `NormalizedEmail`.
2. *Tier 1.5 Local ML Inference:*
   - Synthesizes feature string: `"subject: campus placement drive... sender: placement@college.edu domain: college.edu body: dear final year students..."`
   - Sublinear TF-IDF vectorizer generates 10,000-dimensional vector $\mathbf{x}$.
   - Evaluates calibrated Logistic Regression model ($C=30.0$).
   - Softmax output: $P(Y = \text{PLACEMENT}) = 0.9412$.
   - Confidence check: $P_{\max} (0.9412) \ge \tau (0.70) \implies \text{ACCEPTED}$.
   - Execution time: **3.12 ms**. Cloud LLM invocation bypassed (**0 tokens consumed**).
3. *Gated Action Agent:* Parses sentence `"All shortlisted candidates must complete the mandatory recruitment registration form..."`, extracts imperative task `"Complete the mandatory recruitment registration form"`, categorizes action as `FORM_SUBMISSION`, and extracts target URL `"https://forms.gle/deloitte2026"`.
4. *Gated Deadline Agent:* Detects temporal expression `"Friday 5:00 PM"`. Anchors expression against `received_at` (Monday, 2026-09-21). Calculates offset $\delta = +4\text{ days}$. Formulates UTC timestamp: `"2026-09-25T11:30:00Z"`.
5. *Priority Agent Evaluation:*
   - Band Weight (`PLACEMENT`): $+25$
   - Sender Authority (`placement@college.edu`): $+30$
   - Action Weight (`FORM_SUBMISSION` present): $+15$
   - Proximity Weight ($\approx 4\text{ days}$): $+12$
   - Total Priority Score: $S = 25 + 30 + 15 + 12 = 82 \implies \text{URGENT}$.
6. *Deterministic Orchestrator Execution:* Confirms institutional sender domain `@college.edu`. Enforces Invariant Rule: Overrides any potential negative/spam classification. Decision committed.
7. *Cryptographic Persistence:* AES-256-GCM encrypts subject, body, and action strings. Record written to database. Tamper-evident ledger hash generated: `SHA256(prev_hash || record_id || decision || timestamp)`.
8. *Monitor Escalation & FCM Delivery:*
   - `MonitorScheduler` tracks deadline `2026-09-25T11:30:00Z`.
   - At $\Delta t \le 24\text{h}$, dispatches Tier 2 `REMINDER` push notification.
   - At $\Delta t \le 30\text{m}$, promotes state to Tier 4 `ALARM`, dispatching high-priority FCM wake packet to client.
   - Mobile Flutter application awakens, fetches decrypted record, and presents full-screen interactive alarm modal (Figure 7D) with direct registration link.

---

| S. No. | Invention Disclosure Form (IDF) Field | Disclosure Details |
| :--- | :--- | :--- |
| **15.** | **Details of Experiments Conducted / Third-Party Validation Data** | The SORTED system was experimentally validated on a multi-class academic and enterprise email benchmark corpus across all 15 operational categories. The evaluation suite evaluated 58 held-out multi-class samples spanning clear, ambiguous, conflicting, and adversarial safety categories.<br><br>**Empirical Results Summary:**<br>&bull; **Overall Multi-Class Accuracy:** **93.1%** (54 correct out of 58 samples).<br>&bull; **Macro-Averaged Precision:** **0.949**; **Macro-Averaged Recall:** **0.937**; **Macro-Averaged $F_1$-Score:** **0.914**.<br>&bull; **Safety-Critical Category Recall:** **100.0% Recall ($F_1 = 1.000$)** on high-stakes academic and career circulars (`EXAM`, `PLACEMENT`, `ASSIGNMENT`, `INTERNSHIP`). Zero high-stakes false negatives.<br>&bull; **Local ML Offloading Rate:** **77.6% of emails** resolved locally on CPU (32.8% Tier 1 deterministic rules + 44.8% Tier 1.5 local calibrated ML), avoiding expensive cloud LLM calls.<br>&bull; **Inference Latency:** Local ML median execution time = **3.12 ms** (95th percentile = **4.25 ms**), compared to **1,840 ms** for cloud GPT-4o and **890 ms** for Gemini 1.5 Flash.<br>&bull; **Financial Cost Reduction:** Incurs **$0.78 per 1,000 emails**, representing a **>75% to 97% cost reduction** compared to monolithic cloud LLMs ($3.50 to $28.50 per 1,000 emails).<br>&bull; **Memory & Binary Footprint:** Process resident memory = **114 MB RAM**; persistent ML model artifact (`email_classifier.joblib`) = **342 KB**.<br>&bull; **Cryptographic Integrity:** 100% verification rate on the append-only SHA-256 audit ledger across all database insertions. |
| **16.** | **Details of Any Public Disclosure Done / Any Publication Made** | **No public disclosure, conference presentation, or journal publication has been made to date.** The invention remains strictly confidential prior to patent filing. |
| **17.** | **What is the Stage/Level of Development of the Invention?** | **Completed and validated prototype.** All system modules (FastAPI backend, multi-agent intelligence core, local ML pipeline, deterministic orchestrator, AES-256-GCM encryption, background monitor, FCM push dispatcher, and cross-platform Flutter application) are fully implemented and verified via automated end-to-end benchmark suites and physical hardware testing. |
| **18.** | **Proposed Patent Claims (Aspects to Monopolize)** | *(See Complete Claim Set below)* |

---

### **Section 18: Proposed Patent Claims**

#### **We Claim:**

**1. A computer-implemented method for autonomous, privacy-preserving email triage, action extraction, and multi-tier urgency escalation, the method comprising:**
- incrementally synchronizing, by a computing server from an email service provider via an authenticated application programming interface (API), incoming electronic mail messages based on a recorded stateful synchronization checkpoint;
- sanitizing and normalizing, by an ingestion preprocessor, a raw multi-part payload of each synchronized message by stripping markup tags, standardizing character encodings to canonical Unicode format, redacting sensitive authentication credentials, and extracting header metadata including a message arrival timestamp;
- classifying, by a cascaded multi-tier triage engine, the sanitized message into an operational category selected from a plurality of operational categories, wherein said classifying comprises:
  - evaluating the sanitized message against a set of deterministic domain and keyword rules;
  - upon a condition that the deterministic rules produce no match, mapping the sanitized message into a sublinear term-frequency inverse-document-frequency (TF-IDF) feature vector and evaluating class posterior probabilities using a local calibrated linear machine learning model executed on a central processing unit (CPU); and
  - upon a condition that a maximum class posterior probability produced by the local linear model fails to satisfy a predetermined confidence threshold or a domain signal conflict is detected, escalating the sanitized message to a structured cloud-hosted Large Language Model (LLM) fallback configured to output a validated schema-constrained classification;
- conditionally gating, based on the operational category, one or more specialized extraction agents comprising:
  - an action extraction agent configured to extract one or more imperative task strings and target uniform resource locators (URLs); and
  - a deadline grounding agent configured to detect a relative temporal expression within the message and anchor said relative temporal expression mathematically against the message arrival timestamp to generate an unambiguous coordinated universal time (UTC) timestamp;
- evaluating, by a priority scoring agent, a multi-factor context weighting function to generate a continuous priority score;
- arbitrating, by a deterministic finite-state orchestrator, outputs of the triage engine, action extraction agent, deadline grounding agent, and priority scoring agent to enforce institutional domain whitelist safety invariants and prevent false-positive spam filtration;
- encrypting, by a cryptographic persistence service, content fields of the message at rest using symmetric Advanced Encryption Standard in Galois/Counter Mode (AES-256-GCM) and appending a cryptographic hash of the record to an append-only tamper-evident hash ledger;
- monitoring asynchronously, by a background scheduling service, a remaining temporal margin between a current time and the grounded UTC timestamp;
- advancing a notification state across a multi-tier proximity escalation ladder based on the remaining temporal margin; and
- transmitting a payload-minimized push notification packet via a cloud messaging service to wake a client computing device and trigger an audio-visual notification corresponding to the notification state.

**2. A computing system for autonomous email triage, action extraction, and multi-tier urgency escalation, the system comprising:**
- one or more processors; and
- a non-transitory computer-readable storage medium storing instructions that, when executed by the one or more processors, cause the system to implement:
  - an incremental synchronization service configured to poll newly arrived email messages using an incremental mailbox history identifier;
  - an intake agent configured to redact credential tokens and unescape markup to yield a normalized email object;
  - a cascaded classification engine comprising a deterministic rule tier, a local CPU-bound calibrated Logistic Regression model with inverse regularization parameter $C=30.0$ and balanced class weighting, and a structured generative language model fallback gated by a confidence threshold $\tau = 0.70$, wherein said cascaded classification engine resolves at least 70% of message volume locally with a median latency of less than 5 milliseconds;
  - a gated action agent configured to extract imperative tasks and external link uniform resource locators;
  - a deadline agent configured to anchor relative temporal expressions against email receipt timestamps into ISO-8601 UTC deadlines;
  - a deterministic orchestrator configured to enforce domain safety invariants overriding non-deterministic agent conflicts;
  - a persistence engine configured to store message data under transparent AES-256-GCM encryption with a SHA-256 tamper-evident hash chain; and
  - an asynchronous proximity monitor configured to evaluate remaining temporal margins and trigger multi-tier notification escalation dispatched via a push notification service to a client device.

**3. The method of claim 1, wherein the sublinear TF-IDF feature vector is constructed by synthesizing a unified text string comprising concatenated lowercase subject, sender, domain, and body fields, and scaling term frequencies according to $\text{tf}' = 1 + \log(\text{tf})$ for all term frequencies greater than zero.**

**4. The method of claim 1, wherein the predetermined confidence threshold for adopting predictions from the local calibrated linear machine learning model is calibrated to $\tau = 0.70$, and wherein local inference execution latency is less than 4.5 milliseconds at the 95th percentile.**

**5. The method of claim 1, wherein anchoring the relative temporal expression comprises determining an integer day offset between a target weekday indicated in the relative temporal expression and a weekday of the message arrival timestamp modulo 7, and adding the integer day offset to the arrival timestamp.**

**6. The method of claim 1, wherein the continuous priority score $S \in [0, 100]$ is computed as a bounded linear combination of a category band weight, a verified sender authority weight, an action presence weight, and a temporal proximity horizon weight.**

**7. The method of claim 1, wherein the deterministic finite-state orchestrator enforces a hard rule guaranteeing that incoming messages originating from authenticated academic or institutional domains are precluded from assignment to spam or promotional categories regardless of language model outputs.**

**8. The method of claim 1, wherein the multi-tier proximity escalation ladder comprises:**
- a normal tier for remaining temporal margins exceeding 24 hours;
- a reminder tier for remaining temporal margins between 2 hours and 24 hours;
- an urgent tier for remaining temporal margins between 30 minutes and 2 hours; and
- an alarm tier for remaining temporal margins of 30 minutes or less, wherein the alarm tier triggers a full-screen interactive audio-visual dialog on the client computing device.

**9. The method of claim 1, wherein the payload-minimized push notification packet transmitted via the cloud messaging service contains strictly an opaque record identifier and excludes plaintext email body, subject, and sender information, prompting the client computing device to fetch encrypted data over a secure authenticated transport layer.**

**10. A non-transitory computer-readable storage medium storing instructions that, when executed by a processor of a client computing device, cause the client computing device to perform operations comprising:**
- receiving a payload-minimized push notification packet from an asynchronous background escalation service via a cloud messaging gateway;
- requesting, over an authenticated transport layer security (TLS) connection, an encrypted decision tuple corresponding to an opaque identifier contained in the push notification packet;
- decrypting the decision tuple using a cryptographic key;
- identifying an escalation tier associated with an impending deadline contained within the decision tuple; and
- upon determining that the escalation tier corresponds to an alarm tier, rendering a full-screen interactive alarm dialog overlay comprising an active countdown timer, an extracted imperative action description, and a direct interactive deep-link button configured to launch a target action uniform resource locator (URL).

**11. A non-transitory computer-readable medium storing an audit ledger data structure for verifying cryptographic integrity of autonomous email triage decisions, the data structure comprising:**
- a record identifier field referencing an encrypted email decision record stored under AES-256-GCM encryption;
- a previous hash field storing a SHA-256 hash value of an immediately preceding block in an append-only ledger;
- a payload hash field computed over a concatenated tuple comprising the record identifier, an assigned 15-class category label, an extracted ISO-8601 UTC deadline, and an evaluation timestamp; and
- a current block hash field comprising a cryptographic SHA-256 hash of the previous hash field concatenated with the payload hash field, thereby guaranteeing mathematical tamper-evidence across sequential triage decisions.

---

| S. No. | Invention Disclosure Form (IDF) Field | Disclosure Details |
| :--- | :--- | :--- |
| **19.** | **Novelty / Inventiveness Search Results Against Prior Art** | *(See Prior Art Benchmark Table below)* |

---

### **Section 19: Prior Art Comparison Table**

| S. No. | Reference / Prior Technology | Existing Approach / Architecture | Present Invention (SORTED) Technical Advancement |
| :---: | :--- | :--- | :--- |
| **1** | **Google Priority Inbox & Gmail Tabs** (US 9,697,472 B2) | Broad heuristic tab clustering; passive badge updates; no action extraction or relative deadline anchoring. | Three-tier cascaded hybrid architecture; local CPU-bound ML ($C=30.0$); ISO-8601 UTC relative date grounding; 4-tier hardware alarm escalation. |
| **2** | **Microsoft Focused Inbox & Task Extractor** (US 10,846,613 B2) | Static linguistic pattern matching for enterprise task detection; no deterministic arbitration matrix; no sub-4 ms confidence gating. | Integrated multi-agent core; confidence gating ($\tau = 0.70$) offloading 77.6% of emails; deterministic conflict matrix; AES-256-GCM zero-leakage persistence. |
| **3** | **Monolithic Generative AI Copilots** (e.g., Copilot for Outlook) | Indiscriminately routes all messages to cloud LLMs; incurs $25–$35/1k emails; high latency (1.5–3.0s); vulnerable to rate limits and API downtime. | Cascaded architecture achieves 77.6% LLM avoidance, cutting costs by >75% ($0.78/1k emails), with median local latency of 3.12 ms and 100% critical class recall. |
| **4** | **FrugalGPT Model Cascading** (Chen et al., 2023) | Theoretical cascading over static question-answering benchmarks; no multi-agent coordination; no temporal deadline normalization. | Practical, operational end-to-end email system; relative temporal grounding against `received_at`; stateful incremental Gmail History API sync. |
| **5** | **Multi-Agent LLM Frameworks** (AutoGen, ChatDev) | Unconstrained multi-agent natural language debate; prone to infinite loops, token exhaustion, and non-deterministic outcomes. | Replaces unconstrained debate with a deterministic finite-state arbitration orchestrator enforcing strict domain whitelist and urgency clamping invariants. |

---

| S. No. | Invention Disclosure Form (IDF) Field | Disclosure Details |
| :--- | :--- | :--- |
| **20.** | **Would a Person of Average Skill in the Art (PHOSITA) Have Arrived at the Invention?** | **No.** A person having ordinary skill in the art (PHOSITA) of electronic communications or web development would not have arrived at the present invention based on existing public knowledge.<br><br>The inventive step lies in the non-obvious integration and synergistic cross-coupling of four disparate technical domains:<br>1. *Calibrated Machine Learning & Sublinear Vectorization:* Configuring a local, CPU-bound sublinear TF-IDF vectorizer and balanced Logistic Regression classifier with high inverse regularization ($C=30.0$) specifically calibrated to achieve high confidence ($P_{\max} \ge 0.70$) on routine institutional communications, combined with an automated gating mechanism to cloud generative models.<br>2. *Deterministic Relative Temporal Grounding:* Developing an algorithmic resolution parser that anchors colloquial, relative weekday expressions against RFC 5322 header timestamps into unambiguous ISO-8601 UTC deadlines.<br>3. *Deterministic Multi-Agent Conflict Arbitration:* Recognizing that natural language multi-agent debate causes non-deterministic failure in critical workflows, and solving this by engineering a finite-state arbitration matrix that strictly enforces hard domain safety rules (guaranteeing 100% recall on authenticated university examination and placement notices).<br>4. *Cryptographic Security & Payload-Minimized Hardware Escalation:* Synergistically combining field-level AES-256-GCM data-at-rest encryption, SHA-256 tamper-evident ledgers, and background cron proximity evaluation that drives a 4-tier mobile hardware alarm escalation ladder via payload-minimized FCM push dispatch.<br><br>Practitioners in NLP typically focus on benchmark accuracy; practitioners in cryptography focus on transport security; and mobile engineers focus on UI layouts. Combining these domains into a unified, privacy-first, low-latency, and cost-effective operational system required overcoming substantial technical hurdles that would not be obvious to a PHOSITA. |
| **21.** | **Broad Workable Ranges for Parameters Involved in the Invention** | &bull; **Inverse Regularization Parameter ($C$):** $1.0$ to $100.0$ (Preferred optimal: $30.0$).<br>&bull; **Confidence Gating Threshold ($\tau$):** $0.50$ to $0.90$ (Preferred optimal: $0.70$).<br>&bull; **TF-IDF Vocabulary Feature Dimension ($D$):** $2{,}000$ to $50{,}000$ features (Preferred: $\approx 10{,}000$).<br>&bull; **Local ML Inference Latency:** $1.0\text{ ms}$ to $10.0\text{ ms}$ (Benchmarked median: $3.12\text{ ms}$; P95: $<4.25\text{ ms}$).<br>&bull; **Local ML Avoidance / Offloading Rate:** $60.0\%$ to $90.0\%$ (Demonstrated benchmark: $77.6\%$).<br>&bull; **Overall Multi-Class Classification Accuracy:** $88.0\%$ to $98.0\%$ (Demonstrated: $93.1\%$).<br>&bull; **Critical Category Recall (`EXAM`, `PLACEMENT`):** Guaranteed $100.0\%$.<br>&bull; **Scheduler Background Polling Interval:** $15\text{ seconds}$ to $300\text{ seconds}$ (Preferred: $30\text{s}$ for deadlines, $60\text{s}$ for Gmail sync).<br>&bull; **Proximity Escalation Windows:**<br>&nbsp;&nbsp;&bull; Normal: $\Delta t > 24\text{ hours}$<br>&nbsp;&nbsp;&bull; Reminder: $2\text{ hours} < \Delta t \le 24\text{ hours}$<br>&nbsp;&nbsp;&bull; Urgent: $30\text{ minutes} < \Delta t \le 2\text{ hours}$<br>&nbsp;&nbsp;&bull; Alarm: $\Delta t \le 30\text{ minutes}$ (triggers full-screen audio-visual modal).<br>&bull; **AES Key Length:** $256\text{ bits}$; IV length: $96\text{ bits}$; Auth Tag: $128\text{ bits}$.<br>&bull; **Process Memory Footprint:** $<150\text{ MB RAM}$ (Demonstrated: $114\text{ MB}$). |
| **22.** | **Commercialization Data & Target Industry Partners** | **Target Commercial Manufacturers / Licensees:**<br>1. **Google LLC (Alphabet Inc.)** — Mountain View, California, USA (Integration into Google Workspace / Gmail for Education & Enterprise).<br>2. **Microsoft Corporation** — Redmond, Washington, USA (Integration into Microsoft 365, Outlook, and Microsoft To-Do).<br>3. **Superhuman Leaders Inc.** — San Francisco, California, USA (High-performance enterprise email client enhancement).<br>4. **Zoho Corporation Pvt. Ltd.** — Chennai, Tamil Nadu, India (Integration into Zoho Mail & Zoho Workplace enterprise suite).<br>5. **Slack Technologies / Salesforce Inc.** — San Francisco, California, USA (Context-aware asynchronous messaging and deadline intelligence).<br><br>**Marketing Profile & Commercial Advantages:**<br>SORTED offers an enterprise-ready, API-driven productivity layer that reduces email processing time by over 80%, cuts cloud AI inference expenditures by >75%, and completely eliminates missed academic, legal, and commercial deadlines. Its privacy-preserving architecture (AES-256-GCM + payload-minimized push) satisfies stringent institutional and corporate data protection mandates (GDPR, FERPA, HIPAA), making it an ideal turnkey solution for educational institutions, corporate enterprises, and high-volume professional service firms. |
| **23.** | **Market Potential / Size, Adoption Trends, and Industry Analysis** | *(See Market Potential Table below)* |

---

### **Section 23: Market Potential and Growth Forecast**

| Year | Estimated Market Size | Key Growth Drivers | Notable Existing Solutions |
| :---: | :--- | :--- | :--- |
| **2023** | **$48.2 Billion** *(Global Enterprise Communication & Productivity Software)* | Post-pandemic hybrid workforce; exponential growth in daily email volume (347B+ daily emails); rising workforce burnout. | Gmail, Microsoft Outlook, Slack, Boomerang. |
| **2025** | **$65.8 Billion** | Rapid enterprise adoption of GenAI copilot tools; escalating cloud API token expenses; demand for on-device and local ML. | Microsoft Copilot, Gemini Workspace, Superhuman, Notion AI. |
| **2030** | **$118.4 Billion (Projected)** *(CAGR: ~12.4%)* | Autonomous agent workflows; stringent data privacy regulations (preventing cloud PII leakage); ambient computing & IoT alerts. | Next-generation autonomous agent frameworks and privacy-first local assistants. |

---

| S. No. | Invention Disclosure Form (IDF) Field | Disclosure Details |
| :--- | :--- | :--- |
| **24.** | **Names and Particulars of the Inventors** | **Lead Inventor 1:**<br>&bull; **Full Name:** S. MIRTTUL<br>&bull; **Designation:** Undergraduate Student / Researcher<br>&bull; **Roll No. / Reg. No.:** 24BRS1428<br>&bull; **Department / School:** School of Computer Science and Engineering / Department of Data Science and Applications<br>&bull; **Institution:** Vellore Institute of Technology (VIT), Chennai Campus<br>&bull; **Address:** Vandalur – Kelambakkam Road, Chennai – 600127, Tamil Nadu, India<br>&bull; **Email:** mirttul.s2024@vitstudent.ac.in / contact via institution<br><br>**Co-Inventor 2:**<br>&bull; **Full Name:** ADITYA SRIKANTH<br>&bull; **Designation:** Undergraduate Student / Researcher<br>&bull; **Roll No. / Reg. No.:** 24BRS1437<br>&bull; **Department / School:** School of Computer Science and Engineering / Department of Data Science and Applications<br>&bull; **Institution:** Vellore Institute of Technology (VIT), Chennai Campus<br>&bull; **Address:** Vandalur – Kelambakkam Road, Chennai – 600127, Tamil Nadu, India |
| **25.** | **User Information** | **a. Potential Users:**<br>Higher education undergraduate and postgraduate students, university faculty and researchers, corporate executives, legal professionals, administrative staff, recruitment officers, and enterprise knowledge workers.<br><br>**b. Age Group:**<br>17 to 65 years.<br><br>**c. Expected Benefits to the User:**<br>&bull; *Elimination of Email Fatigue:* Autonomously sorts 15 operational categories, isolating actionable tasks from newsletters and promotional clutter.<br>&bull; *Zero Missed Deadlines:* Grounds ambiguous dates into precise UTC timestamps and actively alerts users through a 4-tier proximity escalation ladder up to device-level audible alarms.<br>&bull; *Data Privacy:* Sensitive personal and academic communications are encrypted at rest with AES-256-GCM, with zero plaintext leakage.<br><br>**d. Cost Advantage Compared to Existing Solutions:**<br>Reduces operational cloud AI expenses by **>75% to 97%** ($0.78 per 1,000 emails vs. $28.50 for GPT-4o) via a 77.6% local CPU offload rate. Operates on commodity hardware with less than 114 MB of RAM, eliminating expensive dedicated GPU server requirements. |
| **26.** | **Technology Readiness Level (TRL)** | **TRL 5: Technology validated in relevant environment.**<br>The complete multi-agent pipeline, cascaded triage classifier, AES-256-GCM encryption, SHA-256 ledger, background proximity monitor, and cross-platform Flutter client application have been fully implemented and verified against real-world Gmail mailboxes and standardized multi-class evaluation datasets. |
| **27.** | **Additional Notes or Remarks** | The architecture is designed to be fully cloud-agnostic and container-ready (Docker Compose), supporting seamless deployment on AWS (EC2/ECS), Google Cloud Platform (Cloud Run/GKE), or local on-premise institutional servers. The modular design enables the local triage engine, the relative temporal grounding parser, or the proximity escalation monitor to be integrated or licensed independently into third-party enterprise communication platforms. |

---
*End of Invention Disclosure Form — Confidential — Prepared for Khurana & Khurana Advocates and IP Attorneys*

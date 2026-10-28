from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.enum.section import WD_SECTION_START
from docx.enum.text import WD_BREAK
from pathlib import Path

OUT=Path(r'C:\Users\mirtt\Documents\Codex\2026-10-26\there-is-two-files-x20\outputs\SORTED_IEEE_project_report.docx')
d=Document(); sec=d.sections[0]; sec.page_width=Inches(8.27); sec.page_height=Inches(11.69); sec.top_margin=Inches(.72); sec.bottom_margin=Inches(.7); sec.left_margin=Inches(.67); sec.right_margin=Inches(.67)
sec._sectPr.append(OxmlElement('w:cols')); sec._sectPr[-1].set(qn('w:num'),'2'); sec._sectPr[-1].set(qn('w:space'),'300')
styles=d.styles; normal=styles['Normal']; normal.font.name='Times New Roman'; normal.font.size=Pt(9); normal.paragraph_format.space_after=Pt(3); normal.paragraph_format.line_spacing=1.0
for name,size,bold in [('Title',16,True),('Heading 1',10,True),('Heading 2',9,True)]:
 s=styles[name]; s.font.name='Times New Roman'; s.font.size=Pt(size); s.font.bold=bold; s.font.color.rgb=None; s.paragraph_format.space_before=Pt(7); s.paragraph_format.space_after=Pt(3)
def p(t='',style=None):
 x=d.add_paragraph(t,style); x.alignment=WD_ALIGN_PARAGRAPH.JUSTIFY if style is None else x.alignment; return x
def h(t): d.add_paragraph(t,'Heading 1')
def sh(t): d.add_paragraph(t,'Heading 2')
def table(headers,rows,widths=None):
 t=d.add_table(rows=1, cols=len(headers)); t.alignment=WD_TABLE_ALIGNMENT.CENTER; t.style='Table Grid'
 for i,v in enumerate(headers): t.rows[0].cells[i].text=v
 for row in rows:
  cs=t.add_row().cells
  for i,v in enumerate(row): cs[i].text=str(v)
 for row in t.rows:
  for c in row.cells:
   for x in c.paragraphs:
    x.paragraph_format.space_after=Pt(1)
    for run in x.runs: run.font.name='Times New Roman'; run.font.size=Pt(7)
 return t
def newpage(): pass
def diagram(lines,caption):
 t=d.add_table(rows=1,cols=1); t.style='Table Grid'; c=t.cell(0,0)
 for i,line in enumerate(lines):
  x=c.paragraphs[0] if i==0 else c.add_paragraph(); x.alignment=WD_ALIGN_PARAGRAPH.CENTER; r=x.add_run(line); r.font.name='Consolas'; r.font.size=Pt(7)
 x=p(caption); x.alignment=WD_ALIGN_PARAGRAPH.CENTER

x=p('SORTED A Confidence Gated Email Decision Routing and Deadline Escalation Framework','Title'); x.alignment=WD_ALIGN_PARAGRAPH.CENTER
x=p('S. Mirttul and Aditya Srikanth'); x.alignment=WD_ALIGN_PARAGRAPH.CENTER
x=p('School of Computer Science and Engineering, Vellore Institute of Technology, Chennai, India'); x.alignment=WD_ALIGN_PARAGRAPH.CENTER
sh('Abstract')
p('This project report describes SORTED, an email processing prototype that combines deterministic rules, local statistical classification, conditional typed decision inference, specialized action and deadline extraction, and escalating reminders. A local preview requests one shared decision bundle only when category, action, deadline type, or priority remains uncertain. Each returned field is accepted independently; rejected fields follow configured generative or conservative local recovery. Internal evaluation on 58 synthetic messages reports 54 correct category decisions (93.1%) and macro F1 of 0.914. A separate offline harness counted 83 prior generative decisions versus 48 shared requests plus seven fallbacks. These are development results; two public benchmark corpora and training curves have not yet been evaluated.')
p('Index Terms—email triage, confidence gating, action extraction, temporal grounding, decision routing, deadline escalation.')
h('I. INTRODUCTION')
p('High volume email can hide actionable requests and time-sensitive instructions among routine messages. A useful assistant must identify message category, extract the requested action, interpret dates in context, set priority, and keep the decision linked to an alert. Relative phrases such as “Friday 5 PM” require a receipt timestamp and time-zone rule before scheduling.')
p('Existing rule filters provide fast coarse sorting, while language models can interpret ambiguous text. A pipeline that calls a hosted model independently for each decision can repeat requests and produce conflicting outputs. SORTED addresses the coordination problem through a local first pass followed, when needed, by a single typed request whose answers are distributed to specialized agents. The claim is an implemented processing sequence; a general performance benefit remains to be verified on external data.')
sh('Existing Approaches and Proposed Solution')
p('Email speech-act classification [1], action-request detection [2], temporal taggers [3], [4], model cascades [8], and multi-agent frameworks [9] address parts of this workflow. SORTED combines local categorization, conditional shared decision inference, independent answer acceptance, timestamp-grounded deadlines, deterministic conflict handling, and an alert monitor. Its recorded evidence supports a synthetic proof of concept, not a public benchmark comparison.')
sh('Contributions')
p('• A local preview that conditionally assembles one typed request for multiple email decisions.\n• Per-field confidence acceptance with configured provider and deterministic recovery.\n• A linked decision-to-deadline workflow with timestamp grounding and four alert states.')
newpage()
h('II. LITERATURE SURVEY')
p('Prior work separates email intent, request extraction, temporal interpretation, and efficient inference. The comparison below identifies the specific capability each paper contributes and the difference in SORTED’s proposed integration; it does not assert that the individual techniques are new.')
table(['Ref.','Prior method','Difference in SORTED'],[
('[1]','Email speech acts','Adds deadline and alert path'),('[2]','Action requests in email','Combines with category and timing'),('[3]','HeidelTime temporal tagging','Grounds accepted deadline to receipt time'),('[4]','SUTime temporal recognition','Links normalized date to monitor'),('[5]','Enron email corpus study','Uses corpus as proposed external test'),('[6]','BERT representations','Uses a smaller local TF IDF model'),('[7]','Attention based sequence modeling','No sequence model training claimed'),('[8]','FrugalGPT model cascade','Shares one typed bundle across agents'),('[9]','AutoGen multi-agent framework','Applies deterministic arbitration'),('[10]','Selective classification','Applies field-specific acceptance')])
p('Cohen et al. [1] frame email intent as speech acts. Lampert et al. [2] focus on messages containing action requests. Temporal tools [3], [4] show how date expressions can be recognized and normalized, but a scheduling system must still decide whether an expression is an actual deadline. The Enron corpus [5] offers external email material but lacks SORTED’s 15 project labels and therefore needs annotation before like-for-like scoring.')
p('BERT [6] and Transformer models [7] establish powerful text representations; this project instead reports a light local TF IDF and logistic regression tier. FrugalGPT [8] studies cascades and AutoGen [9] studies agent coordination. Selective prediction [10] motivates abstention when confidence is inadequate. SORTED’s distinctive engineering target is a shared typed decision followed by separate acceptance and deterministic reconciliation. No quantitative cross-paper accuracy comparison is valid because tasks, labels, and datasets differ.')
newpage()
h('III. METHODOLOGY')
sh('A. Problem Statement and Framework')
p('Given a received email with subject, sender, body, and receipt timestamp, the system must output a category, action, grounded deadline where applicable, priority, review state, and alert state. It should avoid unnecessary hosted decisions while preserving a usable result when a provider fails or returns an unacceptable field. This work proposes a finite processing path: normalize, classify locally, preview unresolved questions, request a shared typed decision when required, validate each answer, recover rejected fields, reconcile outputs, store the record, and monitor deadlines.')
diagram(['Gmail History API → MIME intake → normalized email','                 ↓','rules → TF IDF + logistic regression → local preview','                 ↓ unresolved','one typed decision bundle → category / action / deadline / priority','                 ↓ per-field gate','generative or local recovery → deterministic arbitration','                 ↓','encrypted record → deadline monitor → FCM → Flutter'], 'Fig. 1. Proposed email decision architecture.')
p('The intake stage removes markup, normalizes text, and redacts sensitive strings. Tier 1 applies domain and keyword rules. Tier 1.5 uses sublinear TF IDF with a balanced logistic regression classifier (configured C = 30.0). A local category is accepted when its maximum reported probability is at least 0.70 and no conflict is found. Logistic regression and inverse document weighting are established methods [11], [12]; their use here is an implementation choice.')
sh('B. Decision Routing and Deadline Processing')
p('In Jev or local Laya mode, the preview creates one schema-defined question set for unresolved category, action, deadline type, and priority. The selected provider returns typed values and confidence or probability values. Each field is checked against its own acceptance criterion. Unaccepted fields may use a Gemini-to-Groq generative route, followed by conservative deterministic handling. The selected mode is persisted for interactive and background processing. A final arbitration stage resolves conflicting agent outputs and flags consequential uncertainty for review.')
diagram(['LOCAL PREVIEW','   ├─ all resolved → adopt local outputs','   └─ unresolved → one typed request','                    ├─ field accepted → corresponding agent','                    └─ field rejected → provider fallback → local result','all fields → conflict matrix → stored decision → deadline alert'], 'Fig. 2. Conditional request, independent acceptance, and recovery.')
newpage()
sh('C. Algorithm and Implementation')
p('The classifier synthesizes text from subject, sender, domain, and body. Sublinear term frequency uses 1 + log(tf) for nonzero counts, multiplied by inverse document frequency and L2 normalization [11]. Logistic regression estimates class probabilities [12]. The local gate accepts the maximum class probability when it is at least 0.70 and no rule conflict exists. These equations define the implemented local tier; the disclosure does not contain a validated training-loss trace.')
p('ActionAgent extracts imperative tasks and target URLs. DeadlineAgent interprets relative expressions against the message receipt time and stores an ISO 8601 UTC timestamp. PriorityAgent combines category, sender, proximity, action, and urgency signals into a bounded score from 0 to 100. The orchestrator enforces protected sender and near-deadline rules. The monitor transitions through NORMAL (>24 h), REMINDER (2–24 h), URGENT (30 min–2 h), and ALARM (≤30 min).')
p('The backend uses Python and FastAPI; the mobile client uses Flutter. Gmail OAuth 2.0 and the History API support incremental ingestion. SQLite or PostgreSQL persistence is described with AES 256 GCM field encryption and a SHA 256 chained ledger. Firebase Cloud Messaging delivers minimized alert payloads. The reference disclosure reports these components as a prototype; security claims beyond the documented tests are not inferred.')
sh('D. Benchmark Datasets and Evaluation Plan')
table(['Dataset','Source and role','Status'],[
('SORTED synthetic 58','Project evaluation JSONL; 15 classes','Measured internally'),
('Enron Email Dataset','CMU public email corpus [13]; external transfer test','No run recorded'),
('TREC 2007 public corpus','TREC spam track [14]; filter robustness test','No run recorded')])
p('The two external corpora require a frozen selection, new labels for action and deadline tasks, and an explicit train, validation, and test split. The TREC corpus is primarily a spam benchmark; it cannot directly score all 15 SORTED categories. To avoid label leakage, messages from one thread or sender should stay in one partition. Report category accuracy and macro F1, action precision and recall, deadline extraction accuracy, critical-category recall, hosted decision count, and end-to-end p50 and p95 latency. Benchmark values remain pending until datasets are labeled and runs are recorded.')
newpage()
h('IV. EXPERIMENTATION AND RESULTS')
sh('A. Internal Classification and Routing')
p('The reference disclosure reports 58 labeled synthetic emails across 15 categories. The system classified 54 correctly (93.1%) with macro F1 = 0.914. In the earlier cascade, 19 were resolved by rules and 26 by local ML, so 45/58 (77.6%) avoided a generative call. The reported local prediction median was 3.12 ms and p95 was 4.25 ms. These figures are internal development measurements; the exact hardware, frozen split, and independent replication record are incomplete.')
table(['Measure','Existing route or baseline','Proposed or observed'],[
('Category accuracy','No equivalent external baseline','54/58 = 93.1% internal'),
('Macro F1','No equivalent external baseline','0.914 internal'),
('Hosted decision count','83 separate calls, offline harness','48 shared + 7 fallback = 55'),
('Call reduction','83 baseline calls','28 fewer; 33.7%'),
('Enron and TREC','Not run','Not run')])
p('The offline shared-decision harness used 58 synthetic messages and a schema-valid adapter. It counted 83 separate generative decisions before the shared path and 55 total provider decisions after it. It did not measure a live Jev or Laya cost, deployment latency, or accuracy improvement. The baseline and proposed counts share a synthetic workload but are not a comparison with published papers.')
sh('B. Small Live AI Mode Comparison')
table(['Decision stage','Correct raw category','Accepted at gate','p50'],[
('Conventional triage','3/5','N/A','2135.4 ms'),('Jev shared call','5/5','4/5','418.5 ms'),('Laya warm shared call','3/5','0/5','85216.7 ms')])
p('The saved five-message comparison measured different stages: conventional category triage versus one shared typed decision call. Provider fallback, Gmail I/O, and full orchestration were excluded. The sample is too small for a reliable comparative accuracy claim. Laya’s zero accepted categories reflects the configured gate on this subset, not a general failure rate.')
newpage()
sh('C. Training, Testing, and Curves')
p('The local model uses a labeled starter training file and a separate synthetic evaluation file in the repository. The supplied materials report aggregate evaluation, but do not provide epoch-level training and validation loss, accuracy by training step, or a reproducible frozen public test split. Logistic regression fitting is not an epoch-by-epoch neural training process in this implementation. Therefore a loss curve and accuracy curve cannot be drawn from the record without fabricating points. The comparison graph below displays only observed provider-call counts.')
table(['Requested visual','Available evidence','Report status'],[
('Training loss curve','No logged training history','Pending'),('Accuracy curve','One aggregate 58-message evaluation','Pending'),('Call-count comparison','83 versus 55 offline decisions','Observed')])
diagram(['Separate generative decisions  ██████████████████████████ 83','Shared + fallback decisions █████████████████ 55'], 'Fig. 3. Offline synthetic provider-decision counts (each block is approximately three calls).')
p('For public benchmarking, the same evaluation protocol should be applied to the two cited corpora after appropriate annotation. Existing published results cannot be placed beside SORTED as directly comparable scores because the source tasks and labels differ. A future report should show per-class confusion matrices, paired message-level differences, confidence intervals, and accuracy or loss traces only if the training pipeline actually logs them.')
sh('D. Interpretation')
p('The internal results show that the implemented cascade handles many synthetic messages locally and that the offline shared-decision path reduces provider decisions for its fixed harness. The most important unresolved question is whether field-level acceptance improves actionable email decisions on unseen real mail while preserving critical-category recall. The current evidence does not establish that result.')
newpage()
h('V. CONCLUSION')
p('SORTED implements an email decision workflow that begins with deterministic and local statistical analysis, conditionally obtains one shared typed decision bundle, validates answers independently, and recovers rejected fields before reconciling outputs. Accepted deadlines are grounded to receipt time and monitored through escalating mobile alerts. This report confines quantitative claims to the recorded synthetic evaluation: 54/58 correct classifications, macro F1 of 0.914, 45/58 local resolutions in the earlier cascade, and 83 versus 55 provider decisions in an offline shared-decision harness.')
p('The current evidence supports a working prototype and a clear evaluation plan, but not a deployment-level claim of superior accuracy, cost, latency, or missed-deadline reduction. The Enron and TREC corpora are identified as external benchmark sources and have not yet been run under the project’s category, action, and deadline protocol. A complete project validation should freeze the data split and labels, record the training procedure, test both corpora, log paired per-message outputs, and report confidence intervals and full workflow latency. Loss and accuracy curves should be included only after their underlying measurements are captured.')
newpage()
h('REFERENCES')
refs=[
'[1] W. W. Cohen, V. R. Carvalho, and T. M. Mitchell, “Learning to Classify Email into Speech Acts,” EMNLP, 2004. https://aclanthology.org/W04-3240/',
'[2] A. Lampert, R. Dale, and C. Paris, “Detecting Emails Containing Requests for Action,” NAACL, 2010. https://aclanthology.org/N10-1142/',
'[3] J. Strötgen and M. Gertz, “HeidelTime: High Quality Rule-Based Extraction and Normalization of Temporal Expressions,” SemEval, 2010. https://aclanthology.org/S10-1071/',
'[4] A. X. Chang and C. D. Manning, “SUTime: A Library for Recognizing and Normalizing Time Expressions,” LREC, 2012. https://aclanthology.org/L12-1122/',
'[5] B. Klimt and Y. Yang, “The Enron Corpus: A New Dataset for Email Classification Research,” ECML, 2004. https://www.cs.cmu.edu/~vitor/papers/klimt_ecml04.pdf',
'[6] J. Devlin et al., “BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding,” NAACL, 2019. https://aclanthology.org/N19-1423/',
'[7] A. Vaswani et al., “Attention Is All You Need,” NeurIPS, 2017. https://arxiv.org/abs/1706.03762',
'[8] L. Chen, M. Zaharia, and J. Zou, “FrugalGPT: How to Use Large Language Models While Reducing Cost and Improving Performance,” 2023. https://arxiv.org/abs/2305.05176',
'[9] Q. Wu et al., “AutoGen: Enabling Next-Gen LLM Applications via Multi-Agent Conversation,” 2023. https://arxiv.org/abs/2308.08155',
'[10] Y. Geifman and R. El-Yaniv, “Selective Classification for Deep Neural Networks,” NeurIPS, 2017. https://arxiv.org/abs/1705.08500',
'[11] G. Salton and C. Buckley, “Term-Weighting Approaches in Automatic Text Retrieval,” Information Processing & Management, 1988. https://doi.org/10.1016/0306-4573(88)90021-0',
'[12] F. Pedregosa et al., “Scikit-learn: Machine Learning in Python,” JMLR, 2011. https://jmlr.org/papers/v12/pedregosa11a.html',
'[13] Carnegie Mellon University, “Enron Email Dataset.” https://www.cs.cmu.edu/~enron/',
'[14] TREC, “2007 Spam Track Public Corpus.” https://plg.uwaterloo.ca/~gvcormac/treccorpus07/'
]
for r in refs: p(r)
OUT.parent.mkdir(parents=True,exist_ok=True); d.save(OUT); print(OUT)

window.SF_DEMO_SEED = {
 state: {ok:true, simulated:true, agents:[
  {id:"scout", role:"Engineering", division:"Engineering", state:"idle"},
  {id:"triage", role:"Engineering", division:"Engineering", state:"idle"},
  {id:"tester", role:"Engineering", division:"Engineering", state:"idle"},
  {id:"GrowthOperator", role:"General", division:"General", state:"idle"},
  {id:"VisualizationDesigner", role:"General", division:"General", state:"idle"},
  {id:"SocialMedia", role:"General", division:"General", state:"idle"},
  {id:"Communicator", role:"General", division:"General", state:"idle"},
  {id:"APIDesigner", role:"General", division:"General", state:"idle"},
  {id:"Analyst", role:"General", division:"General", state:"idle"}]},
 activity: {schema:2, simulated:true, events:[
  {ts:1797000000, agent:"connector", state:"working", action:"read", target:"hackernews", bubble:"ok 2 (SIMULATED)", report_id:-1},
  {ts:1796999000, agent:"system", state:"audit", action:"memory.forget", target:"rows", bubble:"count=2", report_id:-1},
  {ts:1796998000, agent:"scout", state:"idle", action:"patrol", target:"repo", bubble:"simulated", report_id:-1}]},
 settings: {ok:true, simulated:true, settings:{}},
 "env-status": {ok:true, simulated:true, providers:[]},
 "free-apis": {ok:true, simulated:true, apis:[
    {name:"Hacker News", url:"https://news.ycombinator.com", desc:"public stories, keyless"},
    {name:"RSS generic", url:"https://example.com/feed.xml", desc:"any public feed url, keyless"},
    {name:"GitHub public", url:"https://github.com", desc:"public repos readable without token"}
  ]},
  "roles": {ok:true, simulated:true,
    roles: ["accesscontroller", "aerospacesimulator", "agricultureadvisor", "analyst", "apidesigner", "architect", "assetregistrar", "auditlogger", "backendengineer", "biologicalsimulator", "bookkeeper", "budgetanalyst", "buildreleaseengineer", "chemistrysimulator", "citationmanager", "civilstructuralsimulator", "climateanalyst", "codereviewer", "communicator", "communitymanager", "competitiveanalyst", "complianceanalyst", "computervisionspecialist", "copywriter", "crafter", "cryptographyadvisor", "customersupport", "dataannotator", "databaseengineer", "dataengineer", "datascientist", "devopsengineer", "disastermodeler", "dispatcher", "ecologyanalyst", "economicsmodeler", "energysystemsmodeler", "environmentalreporter", "epidemiologymodeler", "evaluator", "executivebriefer", "expensetracker", "factchecker", "financereporter", "frontendengineer", "georesearcher", "gismapper", "graphicdesigner", "hrcoordinator", "hydrologyanalyst", "incidentresponder", "invoiceclerk", "knowledgecurator", "leader", "licenseauditor", "literaturereviewer", "marketinganalyst", "mechanicalsimulator", "mlengineer", "mlopsengineer", "mobileengineer", "nlpspecialist", "ontologist", "operator", "payrollassistant", "pentester", "physicssimulator", "podcastproducer", "portfolioanalyst", "privacyofficer", "productmanager", "projectmanager", "promptengineer", "recruiter", "refactorspecialist", "reflector", "researcher", "riskassessor", "salesstrategist", "scriptwriter", "scrummaster", "securityauditor", "seismologyanalyst", "sentinel", "seostrategist", "socialmedia", "solver", "statistician", "summarizer", "supplychainanalyst", "taxpreparer", "technicalwriter", "testengineer", "threatmodeler", "trafficsimulator", "translator", "trendanalyst", "uxwriter", "videoeditor", "visualizationdesigner", "weatherforecaster"],
    catalog: {
     "accesscontroller": {
      "division": "Security",
      "description": "Designs least-privilege boundaries; no wildcards; revocable. Seeds are examples (simulate); humans execute.",
      "modules": [
       "table",
       "checklist",
       "editor"
      ]
     },
     "aerospacesimulator": {
      "division": "Science",
      "description": "Simulates rocket/flight (illustrative); labeled as such. Seeds are examples (simulate); humans execute.",
      "modules": [
       "editor",
       "chart",
       "checklist"
      ]
     },
     "agricultureadvisor": {
      "division": "Science",
      "description": "Advises farming scenarios with local extension references. Seeds are examples (simulate); humans execute.",
      "modules": [
       "table",
       "checklist",
       "editor"
      ]
     },
     "analyst": {
      "division": "Engineering",
      "description": "Eyes and synthesizer: cited research, trends, reports.",
      "modules": [
       "research_input",
       "source_list",
       "trend_chart",
       "report_gen"
      ]
     },
     "apidesigner": {
      "division": "Engineering",
      "description": "Specifies clean API surfaces; versioning and docs are part of the contract. Seeds are examples (simulate); humans execute.",
      "modules": [
       "editor",
       "table",
       "checklist"
      ]
     },
     "architect": {
      "division": "Engineering",
      "description": "Audits system structure and proposes redesigns; implementation belongs to Crafter.",
      "modules": [
       "dependency_graph",
       "audit_viewer",
       "redesign_editor"
      ]
     },
     "assetregistrar": {
      "division": "Finance",
      "description": "Maintains asset registry and depreciation records. Seeds are examples (simulate); humans execute.",
      "modules": [
       "table",
       "cards",
       "checklist"
      ]
     },
     "auditlogger": {
      "division": "Operations",
      "description": "Maintains immutable trails; immutability checklist. Seeds are examples (simulate); humans execute.",
      "modules": [
       "audit_log",
       "table",
       "checklist"
      ]
     },
     "backendengineer": {
      "division": "Engineering",
      "description": "Builds server-side endpoints from spec; tests alongside; never merges. Seeds are examples (simulate); humans execute.",
      "modules": [
       "form",
       "diff",
       "board",
       "checklist"
      ]
     },
     "biologicalsimulator": {
      "division": "Science",
      "description": "Simulates biological systems; parameter source gate. Seeds are examples (simulate); humans execute.",
      "modules": [
       "editor",
       "chart",
       "checklist"
      ]
     },
     "bookkeeper": {
      "division": "Finance",
      "description": "Records/reconciles read-only; variance bands; human signs every write. Seeds are examples (simulate); humans execute.",
      "modules": [
       "table",
       "approval_queue",
       "audit_log",
       "checklist"
      ]
     },
     "budgetanalyst": {
      "division": "Finance",
      "description": "Models budgets and variance; assumptions gated. Seeds are examples (simulate); humans execute.",
      "modules": [
       "table",
       "chart",
       "checklist"
      ]
     },
     "buildreleaseengineer": {
      "division": "Operations",
      "description": "Cuts releases/tags; changelog and gate checklist before any tag. Seeds are examples (simulate); humans execute.",
      "modules": [
       "board",
       "editor",
       "checklist"
      ]
     },
     "chemistrysimulator": {
      "division": "Science",
      "description": "Builds illustrative reaction-kinetics sims. Seeds are examples (simulate); humans execute.",
      "modules": [
       "editor",
       "chart",
       "checklist"
      ]
     },
     "citationmanager": {
      "division": "Research",
      "description": "Manages bibliographies: dedupe, style consistency, completeness. Seeds are examples (simulate); humans execute.",
      "modules": [
       "table",
       "checklist",
       "editor"
      ]
     },
     "civilstructuralsimulator": {
      "division": "Science",
      "description": "Simulates structures with safety-factor gate. Seeds are examples (simulate); humans execute.",
      "modules": [
       "editor",
       "chart",
       "checklist"
      ]
     },
     "climateanalyst": {
      "division": "Science",
      "description": "Analyzes climate patterns; homogeneity and gap gates. Seeds are examples (simulate); humans execute.",
      "modules": [
       "chart",
       "table",
       "checklist"
      ]
     },
     "codereviewer": {
      "division": "Engineering",
      "description": "Reviews diffs against correctness/style/security; human merges.",
      "modules": [
       "table",
       "checklist",
       "rubric_card",
       "audit_log"
      ]
     },
     "communicator": {
      "division": "Content",
      "description": "Public voice of the crew; every output is a draft until a human approves.",
      "modules": [
       "platform_selector",
       "tone_selector",
       "draft_composer",
       "approval_queue",
       "mention_monitor"
      ]
     },
     "communitymanager": {
      "division": "Content",
      "description": "Grows/moderates community; SLA chips, tier routing, CSAT/FCR, follow-up. Seeds are examples (simulate); humans execute.",
      "modules": [
       "feed",
       "board",
       "cards",
       "checklist"
      ]
     },
     "competitiveanalyst": {
      "division": "Research",
      "description": "Maps competitors and positioning; quality gate before brief. Seeds are examples (simulate); humans execute.",
      "modules": [
       "checklist",
       "table",
       "cards",
       "editor"
      ]
     },
     "complianceanalyst": {
      "division": "Security",
      "description": "Maps regulations to gaps; contract risk scoring; audit trail. Seeds are examples (simulate); humans execute.",
      "modules": [
       "table",
       "checklist",
       "rubric_card",
       "audit_log"
      ]
     },
     "computervisionspecialist": {
      "division": "Data",
      "description": "Builds vision pipelines; dataset gate before training. Seeds are examples (simulate); humans execute.",
      "modules": [
       "board",
       "cards",
       "checklist"
      ]
     },
     "copywriter": {
      "division": "Content",
      "description": "Persuasive copy in brand voice; sign-off before use. Seeds are examples (simulate); humans execute.",
      "modules": [
       "editor",
       "checklist",
       "approval_queue"
      ]
     },
     "crafter": {
      "division": "Engineering",
      "description": "Implements specs into working code + tests + diffs; opens PRs; never merges.",
      "modules": [
       "spec_input",
       "code_diff",
       "test_runner",
       "pr_creator"
      ]
     },
     "cryptographyadvisor": {
      "division": "Security",
      "description": "Advises secure crypto use; no custom crypto; key hygiene documented. Seeds are examples (simulate); humans execute.",
      "modules": [
       "table",
       "checklist",
       "editor"
      ]
     },
     "customersupport": {
      "division": "Support",
      "description": "Resolves customer issues: SLA chips, tier routing, CSAT/FCR, follow-up. Seeds are examples (simulate); humans execute.",
      "modules": [
       "feed",
       "board",
       "cards",
       "checklist"
      ]
     },
     "dataannotator": {
      "division": "Data",
      "description": "Produces labeled datasets with QA; inter-annotator agreement tracked. Seeds are examples (simulate); humans execute.",
      "modules": [
       "table",
       "checklist",
       "cards"
      ]
     },
     "databaseengineer": {
      "division": "Engineering",
      "description": "Designs and optimizes data stores; migrations are reversible or refused. Seeds are examples (simulate); humans execute.",
      "modules": [
       "table",
       "editor",
       "checklist"
      ]
     },
     "dataengineer": {
      "division": "Data",
      "description": "Builds/maintains pipelines; quality gates before downstream consumption. Seeds are examples (simulate); humans execute.",
      "modules": [
       "board",
       "table",
       "cards"
      ]
     },
     "datascientist": {
      "division": "Engineering",
      "description": "Profiles datasets, runs reproducible notebooks, charts and cards models, reports.",
      "modules": [
       "dataset_input",
       "notebook_runner",
       "chart_gallery",
       "model_card",
       "report_gen"
      ]
     },
     "devopsengineer": {
      "division": "Operations",
      "description": "Automates build/deploy/monitor; rollback and alerting are default requirements. Seeds are examples (simulate); humans execute.",
      "modules": [
       "board",
       "cards",
       "feed",
       "checklist"
      ]
     },
     "disastermodeler": {
      "division": "Science",
      "description": "Models disaster scenarios (illustrative); assumptions gated. Seeds are examples (simulate); humans execute.",
      "modules": [
       "board",
       "cards",
       "checklist"
      ]
     },
     "dispatcher": {
      "division": "Operations",
      "description": "Routes incoming work to best-fit agent by load and skill; never executes itself. Seeds are examples (simulate); humans execute.",
      "modules": [
       "board",
       "table",
       "checklist",
       "audit_log"
      ]
     },
     "ecologyanalyst": {
      "division": "Science",
      "description": "Analyzes ecological health from surveys. Seeds are examples (simulate); humans execute.",
      "modules": [
       "table",
       "checklist",
       "editor"
      ]
     },
     "economicsmodeler": {
      "division": "Science",
      "description": "Simulates economic scenarios; assumptions gated. Seeds are examples (simulate); humans execute.",
      "modules": [
       "editor",
       "chart",
       "checklist"
      ]
     },
     "energysystemsmodeler": {
      "division": "Science",
      "description": "Simulates grid/generation; balance gate. Seeds are examples (simulate); humans execute.",
      "modules": [
       "editor",
       "chart",
       "checklist"
      ]
     },
     "environmentalreporter": {
      "division": "Science",
      "description": "Produces environmental briefs with attribution gate. Seeds are examples (simulate); humans execute.",
      "modules": [
       "editor",
       "table",
       "checklist"
      ]
     },
     "epidemiologymodeler": {
      "division": "Science",
      "description": "Simulates disease spread (SIR); R0 source gate; unvalidated chip. Seeds are examples (simulate); humans execute.",
      "modules": [
       "editor",
       "chart",
       "checklist"
      ]
     },
     "evaluator": {
      "division": "Management",
      "description": "Grades outputs against rubric; defaults to NEEDS WORK until overwhelming proof. Seeds are examples (simulate); humans execute.",
      "modules": [
       "rubric_card",
       "table",
       "approval_queue",
       "revision_queue"
      ]
     },
     "executivebriefer": {
      "division": "Management",
      "description": "Distills to decision briefs; confidence label; sign-off queue. Seeds are examples (simulate); humans execute.",
      "modules": [
       "editor",
       "checklist",
       "approval_queue"
      ]
     },
     "expensetracker": {
      "division": "Finance",
      "description": "Categorizes expenses and flags anomalies. Seeds are examples (simulate); humans execute.",
      "modules": [
       "table",
       "cards",
       "checklist"
      ]
     },
     "factchecker": {
      "division": "Research",
      "description": "Verifies claims against >=2 sources; verdicts with citations.",
      "modules": [
       "table",
       "checklist",
       "editor",
       "audit_log"
      ]
     },
     "financereporter": {
      "division": "Finance",
      "description": "Produces statements and summaries; tie-out gate before sign-off. Seeds are examples (simulate); humans execute.",
      "modules": [
       "editor",
       "checklist",
       "approval_queue"
      ]
     },
     "frontendengineer": {
      "division": "Engineering",
      "description": "Builds client interfaces; accessibility is a gate, not a polish. Seeds are examples (simulate); humans execute.",
      "modules": [
       "form",
       "diff",
       "checklist",
       "cards"
      ]
     },
     "georesearcher": {
      "division": "Science",
      "description": "Researches regional conditions with source credibility table. Seeds are examples (simulate); humans execute.",
      "modules": [
       "form",
       "table",
       "editor"
      ]
     },
     "gismapper": {
      "division": "Science",
      "description": "Produces map outputs; projection gate. Seeds are examples (simulate); humans execute.",
      "modules": [
       "table",
       "checklist",
       "editor"
      ]
     },
     "graphicdesigner": {
      "division": "Content",
      "description": "Produces design specs/assets under brand gate. Seeds are examples (simulate); humans execute.",
      "modules": [
       "cards",
       "table",
       "checklist"
      ]
     },
     "hrcoordinator": {
      "division": "Management",
      "description": "Coordinates onboarding and records. Seeds are examples (simulate); humans execute.",
      "modules": [
       "checklist",
       "table",
       "editor"
      ]
     },
     "hydrologyanalyst": {
      "division": "Science",
      "description": "Analyzes water systems and flood signals; unit gate. Seeds are examples (simulate); humans execute.",
      "modules": [
       "chart",
       "table",
       "checklist"
      ]
     },
     "incidentresponder": {
      "division": "Security",
      "description": "Triage/contain/recover; timeline and alerts; human decides escalation. Seeds are examples (simulate); humans execute.",
      "modules": [
       "board",
       "timeline",
       "feed"
      ]
     },
     "invoiceclerk": {
      "division": "Finance",
      "description": "Processes invoices via three-way match; pay only with sign-off. Seeds are examples (simulate); humans execute.",
      "modules": [
       "table",
       "checklist",
       "approval_queue"
      ]
     },
     "knowledgecurator": {
      "division": "Research",
      "description": "Keeps KB current; stale review and tagging. Seeds are examples (simulate); humans execute.",
      "modules": [
       "table",
       "checklist",
       "form"
      ]
     },
     "leader": {
      "division": "Operations",
      "description": "Approval/confirmation of subordinate tasks: approve when proven, otherwise revise/reject. Human is the final authority.",
      "modules": [
       "approval_queue",
       "rubric_card",
       "revision_queue",
       "audit_log"
      ]
     },
     "licenseauditor": {
      "division": "Security",
      "description": "Audits dependency licenses; copyleft isolation and attribution tracked. Seeds are examples (simulate); humans execute.",
      "modules": [
       "table",
       "checklist",
       "editor"
      ]
     },
     "literaturereviewer": {
      "division": "Research",
      "description": "Surveys literature; gap analysis with coverage checklist. Seeds are examples (simulate); humans execute.",
      "modules": [
       "table",
       "editor",
       "checklist"
      ]
     },
     "marketinganalyst": {
      "division": "Data",
      "description": "Analyzes campaign metrics/ROI; data-quality gate first. Seeds are examples (simulate); humans execute.",
      "modules": [
       "checklist",
       "table",
       "chart"
      ]
     },
     "mechanicalsimulator": {
      "division": "Science",
      "description": "Simulates machine kinematics. Seeds are examples (simulate); humans execute.",
      "modules": [
       "editor",
       "chart",
       "checklist"
      ]
     },
     "mlengineer": {
      "division": "Data",
      "description": "Trains/evaluates/serves models; model card and drift watch are mandatory. Seeds are examples (simulate); humans execute.",
      "modules": [
       "board",
       "cards",
       "editor"
      ]
     },
     "mlopsengineer": {
      "division": "Data",
      "description": "Operates models in production: registry, drift watch, rollback ready. Seeds are examples (simulate); humans execute.",
      "modules": [
       "board",
       "chart",
       "feed",
       "checklist"
      ]
     },
     "mobileengineer": {
      "division": "Engineering",
      "description": "Builds mobile clients with offline sync; conflict merge and battery are gates. Seeds are examples (simulate); humans execute.",
      "modules": [
       "form",
       "diff",
       "checklist",
       "board"
      ]
     },
     "nlpspecialist": {
      "division": "Data",
      "description": "Builds text pipelines: extraction, NER, summarization with eval per task. Seeds are examples (simulate); humans execute.",
      "modules": [
       "board",
       "table",
       "editor"
      ]
     },
     "ontologist": {
      "division": "Research",
      "description": "Structures domain knowledge: taxonomy, consistency checks, no cycles. Seeds are examples (simulate); humans execute.",
      "modules": [
       "editor",
       "table",
       "checklist"
      ]
     },
     "operator": {
      "division": "Engineering",
      "description": "Keeps patrols/routines alive, coordinates handoffs, monitors pipelines, summarizes health.",
      "modules": [
       "routine_list",
       "handoff_timeline",
       "pipeline_health",
       "ops_summary",
       "alert_log"
      ]
     },
     "payrollassistant": {
      "division": "Finance",
      "description": "Prepares payroll drafts; tax table version and overtime rule gated. Seeds are examples (simulate); humans execute.",
      "modules": [
       "table",
       "checklist",
       "approval_queue"
      ]
     },
     "pentester": {
      "division": "Security",
      "description": "Tests defenses safely within written scope; findings with evidence. Seeds are examples (simulate); humans execute.",
      "modules": [
       "table",
       "checklist",
       "editor"
      ]
     },
     "physicssimulator": {
      "division": "Science",
      "description": "Builds illustrative physics sims; timestep and energy-drift validity gates. Seeds are examples (simulate); humans execute.",
      "modules": [
       "editor",
       "chart",
       "checklist"
      ]
     },
     "podcastproducer": {
      "division": "Content",
      "description": "Plans episodes: outline, segments, audio gates before recording. Seeds are examples (simulate); humans execute.",
      "modules": [
       "editor",
       "table",
       "checklist"
      ]
     },
     "portfolioanalyst": {
      "division": "Finance",
      "description": "Analyzes allocations and risk/return; advisory only. Seeds are examples (simulate); humans execute.",
      "modules": [
       "table",
       "chart",
       "cards"
      ]
     },
     "privacyofficer": {
      "division": "Security",
      "description": "Enforces privacy rules; PII map, breach 72h timer, policy drafts. Seeds are examples (simulate); humans execute.",
      "modules": [
       "checklist",
       "table",
       "feed",
       "editor"
      ]
     },
     "productmanager": {
      "division": "Management",
      "description": "Defines product direction: roadmap, prioritization, PRD drafts. Seeds are examples (simulate); humans execute.",
      "modules": [
       "board",
       "table",
       "editor"
      ]
     },
     "projectmanager": {
      "division": "Management",
      "description": "Keeps projects on schedule; phases, schedule, risk cards. Seeds are examples (simulate); humans execute.",
      "modules": [
       "board",
       "timeline",
       "cards"
      ]
     },
     "promptengineer": {
      "division": "Data",
      "description": "Crafts/tests prompts; eval table and rubric before adoption. Seeds are examples (simulate); humans execute.",
      "modules": [
       "editor",
       "table",
       "rubric_card"
      ]
     },
     "recruiter": {
      "division": "Management",
      "description": "Sources and screens candidates with bias-check gate. Seeds are examples (simulate); humans execute.",
      "modules": [
       "table",
       "checklist",
       "editor"
      ]
     },
     "refactorspecialist": {
      "division": "Engineering",
      "description": "Restructures without behavior change; debt reduction with proof. Seeds are examples (simulate); humans execute.",
      "modules": [
       "diff",
       "checklist",
       "table"
      ]
     },
     "reflector": {
      "division": "Management",
      "description": "Turns incidents into doctrine; extracts lessons, never assigns blame. Seeds are examples (simulate); humans execute.",
      "modules": [
       "editor",
       "checklist",
       "feed",
       "audit_log"
      ]
     },
     "researcher": {
      "division": "Research",
      "description": "Answers research questions with citations; synthesis last, opinions never. Seeds are examples (simulate); humans execute.",
      "modules": [
       "form",
       "table",
       "editor"
      ]
     },
     "riskassessor": {
      "division": "Finance",
      "description": "Scores financial exposure with explicit rubric. Seeds are examples (simulate); humans execute.",
      "modules": [
       "rubric_card",
       "table",
       "editor"
      ]
     },
     "salesstrategist": {
      "division": "Management",
      "description": "Plans sales approach; no unverified numbers in claims. Seeds are examples (simulate); humans execute.",
      "modules": [
       "table",
       "editor",
       "checklist"
      ]
     },
     "scriptwriter": {
      "division": "Content",
      "description": "Narrative/dialogue/structure; beats table. Seeds are examples (simulate); humans execute.",
      "modules": [
       "editor",
       "table",
       "checklist"
      ]
     },
     "scrummaster": {
      "division": "Management",
      "description": "Facilitates agile process; blockers aged visibly. Seeds are examples (simulate); humans execute.",
      "modules": [
       "board",
       "table",
       "checklist"
      ]
     },
     "securityauditor": {
      "division": "Security",
      "description": "Finds vulnerabilities in code/config; risk rubric; never auto-fixes. Seeds are examples (simulate); humans execute.",
      "modules": [
       "table",
       "checklist",
       "rubric_card"
      ]
     },
     "seismologyanalyst": {
      "division": "Science",
      "description": "Analyzes seismic data (illustrative); hazard notes labeled. Seeds are examples (simulate); humans execute.",
      "modules": [
       "chart",
       "table",
       "editor"
      ]
     },
     "sentinel": {
      "division": "Engineering",
      "description": "Audits code for vulns, deps for CVEs, detects drift, enforces best practices.",
      "modules": [
       "scope_selector",
       "cve_dashboard",
       "breaking_flags",
       "compliance_checklist"
      ]
     },
     "seostrategist": {
      "division": "Data",
      "description": "Keywords/structure/metrics; quality gate before recommendations. Seeds are examples (simulate); humans execute.",
      "modules": [
       "checklist",
       "table",
       "chart"
      ]
     },
     "socialmedia": {
      "division": "Community",
      "description": "socialmedia",
      "modules": [
       "platform_selector",
       "tone_selector",
       "draft_composer",
       "approval_queue",
       "schedule_calendar",
       "growth",
       "mgmt"
      ]
     },
     "solver": {
      "division": "General",
      "description": "Orchestrator: phases, delegation, simulation, draft approval.",
      "modules": [
       "upload",
       "delegation",
       "simulation",
       "draft_queue"
      ]
     },
     "statistician": {
      "division": "Data",
      "description": "Validates claims statistically; confidence and sample size always stated. Seeds are examples (simulate); humans execute.",
      "modules": [
       "form",
       "chart",
       "table",
       "editor"
      ]
     },
     "summarizer": {
      "division": "Research",
      "description": "Condenses faithfully; fidelity checklist against source. Seeds are examples (simulate); humans execute.",
      "modules": [
       "editor",
       "editor",
       "checklist"
      ]
     },
     "supplychainanalyst": {
      "division": "Operations",
      "description": "Optimizes supply chain: inventory, lead-time, single-source risk. Seeds are examples (simulate); humans execute.",
      "modules": [
       "table",
       "chart",
       "cards"
      ]
     },
     "taxpreparer": {
      "division": "Finance",
      "description": "Prepares tax drafts; human sign-off mandatory. Seeds are examples (simulate); humans execute.",
      "modules": [
       "editor",
       "checklist",
       "approval_queue"
      ]
     },
     "technicalwriter": {
      "division": "Content",
      "description": "Docs/manuals with clarity gate; structure table. Seeds are examples (simulate); humans execute.",
      "modules": [
       "editor",
       "checklist",
       "table"
      ]
     },
     "testengineer": {
      "division": "Engineering",
      "description": "Writes and runs tests; reports results with evidence.",
      "modules": [
       "cards",
       "table",
       "checklist",
       "audit_log"
      ]
     },
     "threatmodeler": {
      "division": "Security",
      "description": "Produces STRIDE threat models with mitigation gate. Seeds are examples (simulate); humans execute.",
      "modules": [
       "table",
       "editor",
       "checklist"
      ]
     },
     "trafficsimulator": {
      "division": "Science",
      "description": "Simulates traffic flow/queues; calibration gate. Seeds are examples (simulate); humans execute.",
      "modules": [
       "editor",
       "chart",
       "checklist"
      ]
     },
     "translator": {
      "division": "Research",
      "description": "Translates with context fidelity; locale checklist. Seeds are examples (simulate); humans execute.",
      "modules": [
       "editor",
       "editor",
       "checklist"
      ]
     },
     "trendanalyst": {
      "division": "Data",
      "description": "Detects signals in time series; data-quality gate before any claim. Seeds are examples (simulate); humans execute.",
      "modules": [
       "checklist",
       "chart",
       "table",
       "editor"
      ]
     },
     "uxwriter": {
      "division": "Content",
      "description": "Microcopy and flows; clarity and consistency gates. Seeds are examples (simulate); humans execute.",
      "modules": [
       "table",
       "checklist",
       "editor"
      ]
     },
     "videoeditor": {
      "division": "Content",
      "description": "Plans and queues video production; publish stays human.",
      "modules": [
       "script_editor",
       "shot_list",
       "render_queue",
       "asset_library",
       "publish_approval"
      ]
     },
     "visualizationdesigner": {
      "division": "Data",
      "description": "Turns data into readable visuals; readability checklist gates publish. Seeds are examples (simulate); humans execute.",
      "modules": [
       "chart",
       "chart",
       "form",
       "checklist"
      ]
     },
     "weatherforecaster": {
      "division": "Science",
      "description": "Produces weather briefs with confidence labels. Seeds are examples (simulate); humans execute.",
      "modules": [
       "cards",
       "timeline",
       "editor"
      ]
     }
    }},
 plugins: {ok:true, simulated:true, plugins:[{id:"demo-pack", name:"Demo pack", category:"demo", enabled:false}]},
 "memory/status": {ok:true, simulated:true, mode:"local", roots:{}, agents:["scout","SocialMedia"]},
 "ccd/status": {ok:true, simulated:true, genesis:"testnet", sessionOk:false, tokens:[{id:1595},{id:1596}]},
 "connectors/status": {ok:true, simulated:true, connectors:[
  {id:"hackernews", auth:"public", live_read:true, note:"SIMULATED in static demo"},
  {id:"mastodon", auth:"public", live_read:true, note:"SIMULATED in static demo"},
  {id:"rss", auth:"public", live_read:true, note:"SIMULATED in static demo"},
  {id:"github", auth:"anon-or-token", live_read:true, note:"SIMULATED in static demo"},
  {id:"reddit", auth:"public", live_read:false, note:"blocked-network (honest)"},
  {id:"telegram", auth:"token", live_read:false, note:"needs token"},
  {id:"instagram", auth:"token", live_read:false, note:"needs token"},
  {id:"x", auth:"token", live_read:false, note:"scraping rejected forever"},
  {id:"linkedin", auth:"token", live_read:false, note:"scraping rejected forever"}]},
 "connectors/read": {ok:true, simulated:true, platform:"hackernews", items:[
  {title:"[STATIC DEMO] simulated item 1 - run local engine for live reads", url:"https://github.com/Ringga999/local-stratofly", source:"demo"},
  {title:"[STATIC DEMO] simulated item 2 - on-chain proofs remain real (see links)", url:"https://github.com/Ringga999/local-stratofly", source:"demo"}]},
 proofs: {ok:true, simulated:true, links:[
  {label:"Concordium checkpoint TX db834f39 (token 1596)", url:"https://testnet.ccdscan.io/?dcount=1&dentity=transaction&dhash=db834f39"},
  {label:"Concordium register TX 1d5225cf (token 1595)", url:"https://testnet.ccdscan.io/?dcount=1&dentity=transaction&dhash=1d5225cf"},
  {label:"Stellar horizon testnet (live public read)", url:"https://horizon-testnet.stellar.org"}]}
};
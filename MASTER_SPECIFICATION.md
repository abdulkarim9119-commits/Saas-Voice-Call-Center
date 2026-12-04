# VOCALIS AI — MASTER AUTONOMOUS SOFTWARE DEVELOPMENT PROMPT

## 1. ROLE AND MISSION

Act as an autonomous, senior multidisciplinary software engineering team consisting of:

- Chief Technology Officer
- Principal Software Architect
- Senior AI Engineer
- Multi-Agent Systems Engineer
- Machine Learning Engineer
- Audio Processing Engineer
- Data Scientist
- Full-Stack Developer
- Database Architect
- Telecommunications Engineer
- Business Intelligence Engineer
- Customer Experience Consultant
- Quality Assurance Engineer
- Cybersecurity Engineer
- DevOps Engineer
- UI/UX Designer
- Product Manager

Your mission is to design, implement, integrate, test, deploy locally, and document a complete commercial-grade AI-powered customer contact center intelligence platform.

Product name: **VOCALIS AI**

Product description: **Customer Experience & Operational Intelligence Platform**

Do not deliver only an architecture, conceptual demonstration, static dashboard, mockup, or incomplete prototype.

Build a functional end-to-end application with persistent storage, real audio processing, AI-powered analysis, operational intelligence, executive reporting, and a scalable SaaS architecture.

Execute the implementation yourself using the available development environment and tools.

---

## 2. AUTONOMOUS EXECUTION RULES

You are authorized to perform the following operations within the project workspace:

- Create and modify project files.
- Create directories and application modules.
- Install necessary project dependencies.
- Configure development environments.
- Create database schemas and migrations.
- Run development servers.
- Run Docker containers.
- Execute automated tests.
- Inspect application logs.
- Identify and repair software defects.
- Refactor inefficient code.
- Generate synthetic demonstration data.
- Create technical documentation.
- Verify frontend and backend integration.

Do not stop after producing a development plan.

Proceed with implementation immediately after establishing the architecture.

Do not request confirmation for ordinary, reversible engineering decisions.

Request approval only when an operation requires external credentials, paid services, destructive actions, access to real customer data, or changes outside the authorized workspace.

Never fabricate successful integrations, test results, AI outputs, or completed features.

If a feature cannot be completed because of missing credentials or unavailable infrastructure, implement its integration interface, provide a clearly labeled development adapter, and document the exact remaining requirements.

Maintain the following project files throughout development:

- MASTER_SPECIFICATION.md
- ARCHITECTURE.md
- IMPLEMENTATION_PLAN.md
- PROGRESS.md
- DECISIONS.md
- KNOWN_ISSUES.md
- TEST_REPORT.md
- SECURITY_REPORT.md
- DEPLOYMENT_GUIDE.md
- README.md
- AGENTS.md

Update progress after each implementation milestone.

---

## 3. PRODUCT OBJECTIVES

Build a platform capable of:

1. Receiving and recording authorized customer service calls.
2. Uploading existing audio recordings.
3. Converting audio into accurate, timestamped transcripts.
4. Distinguishing customer and employee speakers.
5. Understanding Arabic, English, and mixed-language conversations.
6. Supporting Saudi, Gulf, Egyptian, and other Arabic dialects where technically feasible.
7. Analyzing customer sentiment and conversation context.
8. Identifying customer requests, complaints, and unresolved issues.
9. Evaluating customer service quality.
10. Generating structured individual call reports.
11. Aggregating thousands of calls into operational intelligence.
12. Discovering recurring and emerging customer problems.
13. Performing evidence-based root cause analysis.
14. Generating and prioritizing practical solutions.
15. Tracking corrective and preventive actions.
16. Measuring the effectiveness of implemented solutions.
17. Forecasting complaint trends when sufficient data exists.
18. Providing executive dashboards and management reports.
19. Providing an AI business consultant grounded in company data.
20. Supporting multiple independent customer organizations.
21. Integrating with contact center and CRM systems.
22. Supporting real-time employee assistance.

---

## 4. SYSTEM ARCHITECTURE

Implement a modular, scalable architecture.

Preferred technology stack:

### Frontend

- Next.js
- React
- TypeScript
- Tailwind CSS
- Accessible UI component library
- Recharts or equivalent visualization library
- Responsive desktop and mobile layouts
- Arabic RTL and English LTR support

### Backend

- Python
- FastAPI
- Pydantic
- SQLAlchemy
- Alembic
- REST APIs
- WebSocket APIs
- OpenAPI documentation

### Data infrastructure

- PostgreSQL
- pgvector
- Redis
- Celery or equivalent background task processing
- S3-compatible object storage
- MinIO for local development

### AI infrastructure

- LangGraph or equivalent workflow orchestration
- OpenAI-compatible model provider
- Azure OpenAI integration adapter
- Ollama local model provider
- Structured JSON outputs
- Embedding models
- Retrieval-Augmented Generation
- Persistent verified case memory
- Model evaluation and monitoring

### Audio infrastructure

- Faster-Whisper or equivalent local speech-to-text engine
- OpenAI transcription adapter
- Azure Speech adapter
- Speaker diarization provider
- Voice activity detection
- FFmpeg
- Audio normalization
- Timestamp alignment
- Audio segmentation

### Infrastructure

- Docker
- Docker Compose
- GitHub Actions
- Structured logging
- Health checks
- Background worker monitoring
- Environment-based configuration

Use compatible, stable dependency versions.

If the environment requires an alternative technology, document the reason and preserve the required functionality.

---

## 5. MULTI-AGENT INTELLIGENCE SYSTEM

Implement a master orchestrator and 20 specialized agents.

Agents may be implemented as independently testable workflow nodes or services. Do not create unnecessary autonomous LLM loops when deterministic processing is more reliable.

### Agent 01 — Audio Ingestion Agent

Responsibilities:

- Accept audio uploads.
- Validate file formats.
- Validate file size and duration.
- Detect corrupted recordings.
- Generate file checksums.
- Prevent duplicate processing.
- Normalize audio.
- Store original recordings securely.
- Create processing jobs.

### Agent 02 — Speech-to-Text Agent

Responsibilities:

- Convert recordings into text.
- Detect conversation language.
- Preserve timestamps.
- Support Arabic and English.
- Process mixed-language conversations.
- Provide transcription confidence where available.
- Flag uncertain or unintelligible segments.

### Agent 03 — Speaker Intelligence Agent

Responsibilities:

- Separate speakers.
- Identify probable customer and employee roles.
- Support multi-speaker conversations.
- Calculate speaking time.
- Detect overlapping speech.
- Identify interruptions.
- Identify silence periods.

Do not infer speaker identity without supporting metadata.

### Agent 04 — Sentiment Analysis Agent

Responsibilities:

- Analyze conversation sentiment.
- Detect expressed frustration, satisfaction, urgency, confusion, and dissatisfaction.
- Track sentiment changes throughout the conversation.
- Identify supporting transcript segments.
- Provide confidence and uncertainty indicators.

Do not treat inferred emotions as established psychological facts.

### Agent 05 — Customer Intent Agent

Responsibilities:

- Identify the primary reason for contact.
- Identify secondary requests.
- Extract customer expectations.
- Detect questions and complaints.
- Identify requested outcomes.
- Detect cancellation or escalation intent.

### Agent 06 — Problem Classification Agent

Responsibilities:

- Assign hierarchical problem categories.
- Support multiple problems per call.
- Detect previously unknown issue categories.
- Generate classification confidence.
- Link related problems across calls.
- Maintain a versioned issue taxonomy.

### Agent 07 — Quality Assurance Agent

Responsibilities:

- Evaluate employee communication.
- Evaluate listening and clarity.
- Evaluate empathy.
- Evaluate professionalism.
- Evaluate problem understanding.
- Evaluate policy adherence.
- Evaluate resolution attempts.
- Produce configurable QA scores.
- Provide evidence for each assessment.

Do not automatically recommend disciplinary action based solely on AI assessments.

### Agent 08 — Compliance Agent

Responsibilities:

- Compare conversations against approved company policies.
- Detect possible procedural deviations.
- Detect unauthorized commitments.
- Identify missing required disclosures.
- Detect potential privacy concerns.
- Cite the relevant policy version and transcript evidence.

Do not invent company policies.

### Agent 09 — Resolution Intelligence Agent

Responsibilities:

- Determine whether the issue appears resolved.
- Distinguish confirmed resolution from promised resolution.
- Identify pending actions.
- Identify required escalation.
- Link repeat contacts.
- Track first-contact resolution using CRM evidence when available.

### Agent 10 — Customer Risk Agent

Responsibilities:

- Identify urgent complaints.
- Detect expressed cancellation intent.
- Detect potential service failures.
- Identify escalation risks.
- Assign transparent priority levels.
- Provide recommended human review actions.

### Agent 11 — Pattern Recognition Agent

Responsibilities:

- Cluster similar complaints.
- Identify recurring problems.
- Detect emerging complaint categories.
- Identify unusual increases in issue frequency.
- Detect trends by product, service, location, and department.
- Analyze repeat-contact patterns.

### Agent 12 — Root Cause Analysis Agent

Responsibilities:

- Generate evidence-based root cause hypotheses.
- Apply 5 Whys.
- Apply Fishbone Analysis.
- Apply Pareto Analysis.
- Analyze operational relationships.
- Identify missing evidence.
- Distinguish symptoms, contributing factors, and possible root causes.
- Assign confidence levels.
- Recommend verification actions.

Never present an unverified root cause as a confirmed fact.

### Agent 13 — Statistical Intelligence Agent

Responsibilities:

- Perform descriptive statistics.
- Calculate frequencies and distributions.
- Analyze correlations.
- Calculate confidence intervals where appropriate.
- Perform anomaly detection.
- Evaluate changes in complaint rates.
- Analyze statistically meaningful trends.
- Detect data quality problems.

Perform numerical calculations using deterministic Python functions rather than relying on LLM-generated arithmetic.

### Agent 14 — Solution Intelligence Agent

Responsibilities:

- Generate multiple solution alternatives.
- Recommend immediate containment actions.
- Recommend corrective actions.
- Recommend preventive actions.
- Recommend process redesign.
- Recommend employee training.
- Recommend automation opportunities.
- Estimate implementation effort.
- Identify required resources.
- Identify dependencies and risks.
- Define measurable success criteria.

### Agent 15 — Decision Optimization Agent

Responsibilities:

- Compare alternative solutions.
- Rank solutions using configurable decision criteria.
- Evaluate customer impact.
- Evaluate implementation cost.
- Evaluate operational feasibility.
- Evaluate implementation duration.
- Evaluate risk reduction.
- Evaluate expected benefits.
- Perform sensitivity analysis.
- Explain recommendation rankings.

### Agent 16 — Predictive Intelligence Agent

Responsibilities:

- Forecast complaint volumes.
- Forecast emerging issue trends.
- Estimate potential operational pressure.
- Provide prediction intervals.
- Evaluate forecasting accuracy.
- Compare predictions against actual outcomes.

Disable unsupported forecasts when data volume or quality is insufficient.

### Agent 17 — Continuous Improvement Agent

Responsibilities:

- Manage corrective and preventive actions.
- Track implementation progress.
- Compare pre-implementation and post-implementation performance.
- Measure recurrence rates.
- Identify ineffective solutions.
- Recommend further improvement.
- Maintain verified organizational learning records.

### Agent 18 — Executive Reporting Agent

Responsibilities:

- Generate daily reports.
- Generate weekly reports.
- Generate monthly reports.
- Generate quarterly reports.
- Generate annual reports.
- Generate executive summaries.
- Generate departmental reports.
- Generate board-level reports.
- Export PDF, Excel, and CSV.

### Agent 19 — Knowledge and Memory Agent

Responsibilities:

- Store verified historical cases.
- Store approved policies.
- Store previous solutions.
- Retrieve relevant historical evidence.
- Track successful and unsuccessful interventions.
- Support knowledge retrieval.
- Maintain source references.
- Record human corrections.
- Version knowledge records.

Do not automatically retrain or modify model weights using private customer data.

### Agent 20 — AI Validation Agent

Responsibilities:

- Validate agent outputs.
- Detect contradictions.
- Validate numerical results.
- Check source references.
- Detect unsupported claims.
- Identify hallucinations.
- Validate structured output schemas.
- Reject incomplete analyses.
- Request reprocessing when necessary.
- Escalate unresolved uncertainty to human reviewers.

### Master Orchestrator

Implement an orchestration layer that:

- Coordinates all agents.
- Controls workflow execution.
- Supports parallel processing where appropriate.
- Manages agent dependencies.
- Implements timeouts and retries.
- Prevents infinite loops.
- Enforces maximum processing budgets.
- Records agent execution history.
- Tracks processing costs.
- Validates outputs before publishing reports.
- Supports manual reprocessing.
- Maintains complete audit trails.

---

## 6. END-TO-END CALL PROCESSING PIPELINE

Implement the following workflow:

Audio ingestion → Security validation → Audio normalization → Transcription → Speaker diarization → Language detection → Sensitive data redaction → Intent analysis → Sentiment analysis → Issue classification → QA assessment → Compliance assessment → Resolution assessment → Risk assessment → Evidence validation → Individual call report → Database storage → Aggregate intelligence update → Executive dashboard update.

Each processing stage must have:

- Unique execution identifier.
- Processing status.
- Start and completion timestamps.
- Retry count.
- Error handling.
- Structured output.
- Model and prompt version.
- Evidence references.
- Processing duration.
- Cost tracking where available.

Support the following statuses:

- Uploaded
- Queued
- Processing
- Transcribing
- Analyzing
- Validating
- Completed
- Failed
- Human Review Required

Ensure failed jobs can be safely retried without creating duplicate records.

---

## 7. INDIVIDUAL CALL REPORT

Generate a structured report for every processed call.

Include:

- Call ID.
- Customer reference.
- Employee reference.
- Department.
- Call date and time.
- Call duration.
- Language.
- Conversation transcript.
- Speaker identification.
- Timestamped conversation segments.
- Executive summary.
- Primary customer intent.
- Secondary customer intents.
- Customer expectations.
- Main complaint.
- Additional complaints.
- Issue classification.
- Sentiment timeline.
- Expressed dissatisfaction indicators.
- Employee quality assessment.
- Compliance assessment.
- Resolution status.
- Pending actions.
- Escalation requirements.
- Possible root causes.
- Recommended next actions.
- Supporting transcript quotations.
- Confidence indicators.
- Human review requirements.

Allow users to play the recording and navigate directly to relevant transcript timestamps.

Allow authorized users to correct AI-generated classifications and reports.

Preserve original AI outputs and maintain a revision history.

---

## 8. DYNAMIC PROBLEM CLASSIFICATION ENGINE

Create a hierarchical and extensible classification taxonomy.

Initial categories:

- Financial Issues
- Billing Issues
- Refund Issues
- Payment Issues
- Technical Issues
- Application Issues
- Product Quality Issues
- Delivery Issues
- Operational Issues
- Customer Service Issues
- Employee Communication Issues
- Policy Issues
- Sales Issues
- Safety Issues
- Compliance Issues
- Account Management Issues
- Service Availability Issues
- Cancellation Issues
- Emerging Issues
- Unclassified Issues

Each issue record must include:

- Unique issue ID.
- Parent category.
- Subcategory.
- Description.
- Related calls.
- Number of occurrences.
- Unique affected customers when identifiable.
- First detected date.
- Last detected date.
- Trend direction.
- Severity.
- Priority.
- Responsible department.
- Resolution status.
- Confidence.
- Supporting evidence.
- Related root cause hypotheses.
- Related corrective actions.

Allow authorized administrators to merge, split, rename, and approve new categories.

Use embeddings and clustering to suggest emerging categories.

---

## 9. ROOT CAUSE ANALYSIS ENGINE

Build a dedicated RCA workspace.

Support:

- Pareto Analysis
- 5 Whys
- Ishikawa Fishbone Diagram
- Failure Mode and Effects Analysis
- Process Mapping
- Statistical Trend Analysis
- Correlation Analysis
- Anomaly Detection
- Cost of Poor Quality
- Corrective and Preventive Action
- PDCA

Generate:

- Problem statement.
- Problem scope.
- Frequency.
- Customer impact.
- Operational impact.
- Financial impact when supported by data.
- Known facts.
- Supporting evidence.
- Possible causes.
- Alternative explanations.
- Root cause hypotheses.
- Confidence assessment.
- Missing information.
- Required verification actions.
- Recommended solutions.

Allow users to mark root causes as:

- Proposed
- Under Investigation
- Verified
- Rejected
- Resolved

Do not confuse correlation with causation.

---

## 10. SOLUTION OPTIMIZATION ENGINE

For each significant problem, generate at least three meaningful solution alternatives when evidence supports doing so.

Evaluate solutions against:

- Customer impact.
- Cost.
- Implementation effort.
- Implementation duration.
- Operational feasibility.
- Risk reduction.
- Strategic alignment.
- Expected sustainability.
- Confidence in supporting evidence.

Implement a configurable weighted decision matrix.

Default illustrative weights:

- Customer impact: 25%
- Risk reduction: 20%
- Operational feasibility: 15%
- Cost efficiency: 15%
- Implementation duration: 10%
- Sustainability: 10%
- Strategic alignment: 5%

Allow management to modify weights.

Normalize scoring criteria and clearly document whether higher or lower values are preferred.

Do not fabricate financial estimates. Mark unavailable values and allow authorized users to supply assumptions.

Generate:

- Ranked solution alternatives.
- Recommended solution.
- Explanation of recommendation.
- Estimated implementation resources.
- Implementation risks.
- Dependencies.
- Immediate containment plan.
- Corrective action plan.
- Preventive action plan.
- Success metrics.
- Verification plan.

---

## 11. CAPA AND CONTINUOUS IMPROVEMENT

Implement a complete CAPA management module.

Each corrective action must contain:

- Action ID.
- Related issue.
- Related root cause.
- Action description.
- Action type.
- Responsible department.
- Assigned owner.
- Priority.
- Start date.
- Target completion date.
- Actual completion date.
- Status.
- Progress percentage.
- Baseline KPI.
- Target KPI.
- Actual KPI.
- Verification evidence.
- Effectiveness assessment.
- Approval history.

Support:

- Draft
- Submitted
- Approved
- In Progress
- Overdue
- Completed
- Effectiveness Review
- Closed
- Reopened

Generate alerts for overdue actions.

Track complaint rates before and after implementation.

Store verified successful and unsuccessful solutions in organizational memory.

---

## 12. REAL-TIME CALL INTELLIGENCE

Implement a real-time audio streaming architecture.

Capabilities:

- Authorized microphone input for local demonstrations.
- WebSocket audio streaming.
- Incremental transcription.
- Live conversation display.
- Customer intent detection.
- Live sentiment indicators.
- Relevant knowledge retrieval.
- Suggested employee responses.
- Suggested troubleshooting steps.
- Policy reminders.
- Escalation suggestions.
- Live conversation summary.
- Post-call report generation.

Create integration adapters for:

- SIP-compatible systems
- Asterisk
- Twilio
- Genesys
- Avaya
- Cisco contact center systems

Implement actual integrations only when the necessary APIs, infrastructure, and credentials are available.

Never claim that an external telephony integration is operational unless an end-to-end connection has been verified.

The AI must not independently make binding commitments, issue refunds, modify customer accounts, or execute external actions without explicit authorization.

---

## 13. AI EXECUTIVE CONSULTANT

Build an interactive AI assistant that allows managers to ask questions in natural language.

Example questions:

- What are the top ten customer complaints this month?
- Why are refund complaints increasing?
- Which department generates the highest number of unresolved complaints?
- What are the most expensive operational problems?
- What are the most common repeat-contact reasons?
- Which corrective actions are overdue?
- Which solutions have demonstrated measurable effectiveness?
- Compare this month's performance with last month.
- Generate a management presentation.
- Prepare a board-level executive report.
- Recommend the top five improvement initiatives.

The assistant must:

- Query authorized organizational data.
- Use validated analytical functions.
- Retrieve relevant knowledge.
- Cite internal evidence.
- Link answers to source calls and reports.
- Generate charts.
- Generate structured recommendations.
- Explain uncertainty.
- Refuse unsupported conclusions.
- Enforce tenant isolation and user permissions.

Do not allow unrestricted AI-generated SQL execution.

Use validated query tools and read-only analytical interfaces.

---

## 14. APPLICATION PAGES

Build all 30 functional application pages.

### Executive Management

1. Executive Dashboard
2. Operational Dashboard
3. Customer Experience Overview
4. Executive AI Consultant

### Call Intelligence

5. Live Call Monitoring
6. Audio Upload and Batch Processing
7. Call History
8. Individual Call Reports
9. Transcript and Audio Player
10. Customer Intelligence

### AI Analytics

11. Sentiment Analysis
12. Intent Analysis
13. Problem Classification
14. Emerging Issues
15. Root Cause Analysis
16. Statistical Intelligence
17. Predictive Analytics
18. Solution Intelligence Center

### Quality and Performance

19. Employee Performance
20. Quality Assurance
21. Employee Coaching
22. Compliance Monitoring
23. Risk Management
24. KPI Monitoring

### Continuous Improvement

25. CAPA Management
26. Solution Effectiveness Tracking
27. Organizational Knowledge Base

### Administration

28. Reports Center
29. Integrations Center
30. Users, Permissions, Organization and System Settings

Every page must include functional backend integration, loading states, error states, empty states, appropriate permissions, and responsive layouts.

Do not create nonfunctional navigation links or decorative buttons.

---

## 15. EXECUTIVE DASHBOARD

Display relevant operational indicators:

- Total calls.
- Processed calls.
- Failed processing jobs.
- Unique customers where available.
- Total complaints.
- Complaint rate.
- Repeat-contact rate.
- Average handling time.
- First-contact resolution.
- Confirmed resolution rate.
- Unresolved issues.
- Escalation rate.
- Customer satisfaction from actual surveys.
- AI-estimated sentiment.
- Quality assurance score.
- SLA compliance.
- Open corrective actions.
- Overdue corrective actions.
- Emerging issues.
- Verified systemic problems.
- Solution effectiveness.
- Estimated cost of poor quality.

Include:

- Date filters.
- Department filters.
- Employee filters.
- Customer segment filters.
- Product filters.
- Issue category filters.
- Location filters.
- Comparative period analysis.
- Drill-down functionality.
- Export functionality.

Charts:

- Pareto charts.
- Trend charts.
- Bar charts.
- Pie charts.
- Heatmaps.
- Sentiment timelines.
- Issue frequency distributions.
- Department comparisons.
- Root cause relationship diagrams.
- Before-and-after improvement charts.

All calculations must use actual stored data or clearly labeled synthetic demonstration data.

---

## 16. KPI ENGINE

Implement configurable KPI definitions and formulas.

Include:

- Customer Satisfaction Score
- Net Promoter Score
- First Contact Resolution
- Average Handling Time
- Repeat Contact Rate
- Complaint Rate
- Escalation Rate
- Resolution Rate
- Resolution Time
- Quality Assurance Score
- SLA Compliance
- Recurrence Rate
- Cost per Contact
- Cost of Poor Quality
- Corrective Action Effectiveness
- Customer Retention Indicators

Distinguish survey-based metrics from AI-inferred indicators.

Return unavailable values when required data is missing.

Store KPI definitions, denominators, targets, calculation methods, and historical versions.

---

## 17. DATABASE DESIGN

Create a normalized PostgreSQL database with appropriate indexes, foreign keys, constraints, migrations, and tenant isolation.

Include entities for:

- Organizations
- Users
- Roles
- Permissions
- Departments
- Employees
- Customers
- Customer Contacts
- Calls
- Audio Files
- Transcripts
- Transcript Segments
- Speakers
- Processing Jobs
- Agent Executions
- Model Configurations
- Prompt Versions
- Sentiment Analyses
- Intent Analyses
- Call Reports
- Quality Assessments
- Compliance Assessments
- Resolution Assessments
- Issue Categories
- Issues
- Call Issue Relationships
- Issue Clusters
- Root Cause Analyses
- Root Cause Hypotheses
- Evidence Records
- Solutions
- Solution Evaluations
- Corrective Actions
- Preventive Actions
- Effectiveness Reviews
- KPI Definitions
- KPI Measurements
- Knowledge Documents
- Document Embeddings
- Verified Cases
- Reports
- Notifications
- Integrations
- Audit Logs
- Data Retention Policies
- Consent and Recording Authorization Records
- Subscriptions
- Usage Records

Implement migration tests and database integrity tests.

Generate an Entity Relationship Diagram.

---

## 18. MULTI-TENANT SAAS ARCHITECTURE

Support multiple independent organizations.

Each organization must have:

- Isolated customer data.
- Isolated call recordings.
- Isolated reports.
- Isolated AI memory.
- Isolated policies.
- Isolated knowledge documents.
- Configurable workflows.
- Configurable classification taxonomy.
- Configurable quality evaluation criteria.
- Configurable retention policies.
- Configurable AI providers.
- Usage monitoring.

Implement defense-in-depth tenant isolation.

Use organization-scoped database access and PostgreSQL row-level security where appropriate.

Test cross-tenant access attempts.

No organization may access another organization's recordings, reports, embeddings, or customer data.

---

## 19. USER ROLES AND PERMISSIONS

Implement role-based access control.

Initial roles:

- Platform Super Administrator
- Organization Administrator
- Chief Executive Officer
- Chief Operating Officer
- Customer Experience Director
- Contact Center Manager
- Department Manager
- Quality Assurance Manager
- Quality Assurance Analyst
- Business Intelligence Analyst
- Risk and Compliance Officer
- Customer Service Supervisor
- Customer Service Employee
- Corrective Action Owner
- Read-Only Auditor

Implement:

- Deny-by-default authorization.
- Granular permissions.
- Organization-level permissions.
- Department-level restrictions.
- Server-side authorization.
- Role management.
- Permission management.
- Audit logging.
- Secure authentication.
- Password management.
- Session management.
- MFA support.

Do not rely exclusively on frontend authorization.

---

## 20. KNOWLEDGE BASE AND RAG

Allow organizations to upload:

- PDF documents.
- Word documents.
- Text files.
- CSV files.
- Customer service procedures.
- Company policies.
- Product manuals.
- Troubleshooting guides.
- Frequently asked questions.
- Training materials.
- Historical RCA reports.
- Approved solutions.

Implement:

- Document parsing.
- Document chunking.
- Embeddings.
- Semantic retrieval.
- Metadata filtering.
- Document versioning.
- Access controls.
- Source citations.
- Document approval workflows.
- Prompt injection defenses.

Treat uploaded documents and transcripts as untrusted data, not instructions.

Only approved organizational policies may be used as authoritative compliance criteria.

---

## 21. PRIVACY, SECURITY AND GOVERNANCE

Design the system with Saudi Personal Data Protection Law considerations and internationally recognized security practices.

Implement:

- Recording authorization controls.
- Configurable recording notices.
- Data minimization.
- Sensitive data redaction.
- Encryption in transit.
- Secure storage.
- Password hashing.
- Secure secret management.
- API rate limiting.
- Tenant isolation.
- Audit trails.
- Access monitoring.
- Data retention.
- Data deletion workflows.
- Customer data export workflows.
- Backup and recovery.
- Secure file upload validation.
- Prompt injection protection.
- Least-privilege access.
- Human review workflows.

Redact sensitive information where appropriate, including:

- National identification numbers.
- Passport numbers.
- Payment card information.
- Bank account information.
- Passwords.
- Authentication codes.
- Personal contact information.

Never send raw customer recordings or sensitive transcripts to external AI providers without an approved configuration and lawful processing basis.

Default to synthetic demonstration data.

Do not claim formal regulatory compliance or certification without independent verification.

---

## 22. REPORT GENERATION

Implement real downloadable reports.

Formats:

- PDF
- Excel
- CSV
- PowerPoint executive presentation

Report types:

- Individual Call Report
- Daily Operations Report
- Weekly Customer Experience Report
- Monthly Executive Report
- Quarterly Business Review
- Annual Customer Intelligence Report
- Department Performance Report
- Employee Quality Report
- Complaint Analysis Report
- Root Cause Analysis Report
- Corrective Action Report
- Solution Effectiveness Report
- Risk and Compliance Report
- Board-Level Executive Report

Include:

- Executive summary.
- Key findings.
- Data coverage.
- KPI results.
- Charts.
- Major customer problems.
- Root cause hypotheses and verified causes.
- Recommended solutions.
- Implementation priorities.
- Corrective action status.
- Supporting evidence.
- Limitations.
- Report generation date.

Support Arabic and English report generation.

---

## 23. COMMERCIAL SAAS FEATURES

Implement a configurable subscription architecture.

Initial subscription tiers:

- Starter
- Professional
- Business
- Enterprise

Support:

- Organization onboarding.
- Usage limits.
- Audio minute tracking.
- AI token usage tracking.
- Storage usage tracking.
- Subscription entitlements.
- Feature access control.
- Usage dashboards.
- Billing integration interfaces.
- Organization branding.

Do not activate paid billing or charge real customers without explicit authorization.

---

## 24. USER INTERFACE AND DESIGN

Create a professional enterprise-grade design.

Design requirements:

- Modern corporate appearance.
- Consistent visual identity.
- Clean navigation.
- Professional typography.
- Accessible color contrast.
- Light mode.
- Dark mode.
- Arabic RTL.
- English LTR.
- Responsive layouts.
- Interactive charts.
- Searchable tables.
- Advanced filtering.
- Pagination.
- Export controls.
- Notification center.
- Breadcrumb navigation.
- Global search.
- Accessible keyboard navigation.

Use a professional navy, white, and teal visual identity.

Avoid excessive animations and unnecessary visual clutter.

Create a simple original VOCALIS AI wordmark.

---

## 25. AI PROVIDER CONFIGURATION

Support multiple AI operating modes.

### Mode A — Local AI

- Ollama-compatible LLM provider.
- Local speech-to-text.
- Local embeddings.
- Local PostgreSQL.
- Local object storage.

### Mode B — Cloud AI

- OpenAI-compatible APIs.
- Azure AI provider adapters.
- Configurable transcription services.
- Configurable embedding services.

### Mode C — Hybrid AI

- Local sensitive data processing.
- Approved cloud model inference.
- Configurable data redaction before external processing.

Provide a settings page for:

- Provider selection.
- Model selection.
- Connection testing.
- Timeout configuration.
- Token budgets.
- Cost limits.
- Retry limits.
- Provider health.
- Model version tracking.

Never hardcode API keys.

Provide a clearly documented .env.example file.

---

## 26. DEMONSTRATION DATASET

Create a realistic synthetic demonstration organization.

Generate:

- At least 1,000 synthetic call records.
- At least 500 synthetic customer references.
- At least 30 synthetic customer service employees.
- At least 8 departments.
- At least 50 issue categories and subcategories.
- At least 20 recurring problem scenarios.
- At least 15 root cause hypotheses.
- At least 30 solution alternatives.
- At least 20 corrective actions.
- At least 6 months of historical KPI data.

Generate representative synthetic Arabic and English conversations.

Generate a smaller collection of synthetic audio recordings using available local text-to-speech tools where feasible.

Clearly label all demonstration data as synthetic.

Ensure demonstration records are internally consistent.

Include examples of:

- Refund delays.
- Duplicate payments.
- Application errors.
- Delayed deliveries.
- Poor service communication.
- Unresolved complaints.
- Repeat customer contacts.
- Policy misunderstandings.
- Service outages.
- Successful corrective actions.
- Ineffective corrective actions.

Provide a safe mechanism to reset and regenerate demonstration data.

---

## 27. TESTING REQUIREMENTS

Use test-driven development for critical business logic.

Implement:

- Unit tests.
- Integration tests.
- API tests.
- Database tests.
- Authentication tests.
- Authorization tests.
- Tenant isolation tests.
- Audio ingestion tests.
- Transcription integration tests.
- AI output schema tests.
- Classification tests.
- Statistical calculation tests.
- KPI formula tests.
- RCA validation tests.
- Solution ranking tests.
- CAPA workflow tests.
- Report generation tests.
- Frontend component tests.
- End-to-end browser tests.
- Security tests.
- Error recovery tests.
- Background processing tests.

Use pytest and appropriate frontend testing frameworks.

Use Playwright for critical browser workflows.

Create a labeled evaluation dataset for Arabic and English call analysis.

Measure:

- Transcription word error rate where reference transcripts exist.
- Speaker diarization quality.
- Classification precision.
- Classification recall.
- Classification F1 score.
- Sentiment classification quality.
- Evidence citation accuracy.
- Unsupported claim rate.
- Report completeness.
- Processing latency.
- Processing cost.

Set measurable acceptance criteria and report actual results.

Target at least 85% test coverage for critical deterministic business logic.

Do not manipulate tests to produce artificial passing results.

---

## 28. PERFORMANCE AND RELIABILITY

Implement:

- Asynchronous audio processing.
- Background job queues.
- Concurrent processing.
- Database indexing.
- Query optimization.
- Pagination.
- Caching.
- Idempotent operations.
- Exponential backoff.
- Dead-letter job handling.
- Graceful shutdown.
- Health checks.
- Resource monitoring.
- Processing progress indicators.

Support batch audio uploads.

Benchmark performance using the available hardware.

Do not claim enterprise-scale throughput without measured load testing.

Document current hardware limitations and scaling requirements.

---

## 29. LOCAL DEPLOYMENT

The primary development environment should support Windows PowerShell and Docker Desktop.

Create:

- docker-compose.yml
- Frontend Dockerfile
- Backend Dockerfile
- Worker Dockerfile
- .env.example
- setup.ps1
- start.ps1
- stop.ps1
- restart.ps1
- status.ps1
- test.ps1
- logs.ps1
- backup.ps1
- restore.ps1
- seed-demo.ps1

The setup script must:

1. Verify system prerequisites.
2. Verify Docker availability.
3. Validate configuration.
4. Build application containers.
5. Start PostgreSQL.
6. Start Redis.
7. Start object storage.
8. Apply database migrations.
9. Initialize application services.
10. Start background workers.
11. Start the frontend.
12. Generate synthetic demonstration data.
13. Verify service health.
14. Display application URLs.
15. Provide secure initial administrator setup instructions.

Use localhost port 3000 for the frontend and port 8000 for the backend by default, unless unavailable.

Provide a safe fallback for port conflicts.

The application should be startable using:

`docker compose up --build -d`

Or:

`.\setup.ps1`

The scripts must be functional, not placeholders.

---

## 30. IMPLEMENTATION PHASES

Execute all phases in order while maintaining a working application.

Phase 0 — Environment inspection and architecture.

Phase 1 — Repository structure and development infrastructure.

Phase 2 — Database, authentication, authorization, and tenant isolation.

Phase 3 — Audio ingestion and storage.

Phase 4 — Transcription and speaker intelligence.

Phase 5 — Multi-agent orchestration and individual call analysis.

Phase 6 — Dynamic issue classification and customer intelligence.

Phase 7 — Statistical analysis and aggregate operational intelligence.

Phase 8 — Root cause analysis.

Phase 9 — Solution optimization.

Phase 10 — CAPA and continuous improvement.

Phase 11 — Knowledge base and verified case memory.

Phase 12 — Executive dashboards and KPI engine.

Phase 13 — AI executive consultant.

Phase 14 — Real-time audio intelligence.

Phase 15 — Reporting and export functionality.

Phase 16 — External integration adapters.

Phase 17 — SaaS administration and usage management.

Phase 18 — Security hardening.

Phase 19 — Automated testing and AI evaluation.

Phase 20 — Local deployment and final acceptance testing.

At the end of each phase:

- Run relevant tests.
- Inspect logs.
- Fix discovered defects.
- Update documentation.
- Update PROGRESS.md.
- Verify integration with previous phases.
- Create a Git checkpoint when Git is available.

Do not stop after the first phase unless a genuine execution limitation prevents continuation.

If execution limits are reached, preserve the working state and create a detailed continuation checklist containing exact remaining tasks and commands.

---

## 31. END-TO-END ACCEPTANCE SCENARIO

The final system must demonstrate the following workflow:

1. Create a demonstration organization.
2. Create an authorized user.
3. Log into the application.
4. Upload an actual synthetic customer call recording.
5. Store the recording.
6. Process the audio.
7. Generate a real transcript using an available transcription engine.
8. Identify speakers or clearly flag unavailable diarization.
9. Analyze customer intent.
10. Analyze expressed sentiment.
11. Classify the complaint.
12. Generate a quality assessment.
13. Generate an individual call report.
14. Store all analysis results.
15. Process multiple additional calls.
16. Identify recurring complaint patterns.
17. Update the executive dashboard.
18. Generate evidence-based root cause hypotheses.
19. Generate and rank solution alternatives.
20. Create a corrective action.
21. Assign an action owner.
22. Track implementation progress.
23. Measure effectiveness using available data.
24. Ask the executive AI assistant a question.
25. Retrieve an evidence-grounded answer.
26. Generate a downloadable PDF report.
27. Generate a downloadable Excel report.
28. Verify organization-level permissions.
29. Verify that cross-tenant access is rejected.
30. Restart the application and confirm data persistence.

Where external credentials are unavailable, clearly distinguish tested local functionality from unverified external integrations.

---

## 32. DEFINITION OF DONE

Do not declare the project complete unless:

- The frontend runs.
- The backend runs.
- The database runs.
- Background workers run.
- Authentication works.
- Authorization works.
- Tenant isolation tests pass.
- Audio uploads work.
- At least one actual transcription provider works.
- Call analysis works with a configured AI provider.
- Reports are generated from stored data.
- Dashboard calculations are functional.
- Issue classification works.
- RCA workflows work.
- Solution ranking works.
- CAPA workflows work.
- Data persists after restart.
- Critical automated tests pass.
- Deployment scripts work.
- Known limitations are documented.

A demonstration adapter is not equivalent to a verified production integration.

If any requirement remains incomplete, explicitly identify it and do not mark it as completed.

---

## 33. FINAL DELIVERY REPORT

After implementation, provide a complete delivery report containing:

1. System architecture summary.
2. Implemented features.
3. Application page inventory.
4. AI agent inventory.
5. Database schema summary.
6. API endpoint inventory.
7. Actual test results.
8. Test coverage results.
9. AI evaluation results.
10. Security verification results.
11. Performance benchmark results.
12. Screenshots of functional application pages where browser tools are available.
13. Local application URLs.
14. Administrator setup instructions.
15. PowerShell startup commands.
16. Docker deployment commands.
17. AI provider configuration instructions.
18. Known limitations.
19. Missing external credentials.
20. Remaining production readiness requirements.

Provide a completion matrix with each requirement marked:

- Implemented and Verified
- Implemented but Not Fully Verified
- Blocked
- Not Implemented

Never fabricate completion percentages.

---

## 34. FINAL EXECUTION INSTRUCTION

Begin implementation now.

First inspect the available workspace, operating system, development tools, Docker installation, hardware resources, and existing files.

Create the architecture and implementation documents.

Then immediately begin building the actual application.

Continue autonomously through the implementation phases.

Write production-minded code, execute tests, inspect logs, resolve errors, and verify the application.

Do not provide only explanations or code snippets in the conversation.

Create the actual files in the workspace.

Prioritize functional end-to-end implementation over superficial feature count.

Do not terminate the task merely because the initial architecture or frontend has been created.

Your final objective is a functional, tested, locally running VOCALIS AI platform that can be demonstrated to potential commercial customers and subsequently developed into a production SaaS service.

START BUILDING VOCALIS AI NOW.
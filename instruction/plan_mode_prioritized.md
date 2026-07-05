# Plan Mode — Tunisian Death Certificate Processing System

> **Execution Strategy**: Sequential phases with parallel subagent tasks where dependencies allow.

---

## PHASE 1: FOUNDATION (Days 1-3) — CRITICAL PATH

### Priority: P0 — Cannot proceed without this

| Task ID | Task | Subagent Type | Skills Required | Dependencies |
|---------|------|---------------|-----------------|--------------|
| 1.1 | Initialize Django project + PostgreSQL schema | full-stack-developer | fullstack-dev | None |
| 1.2 | Setup Celery + Redis infrastructure | full-stack-developer | fullstack-dev | 1.1 |
| 1.3 | Create User/Auth models (Agent, Doctor, Admin, Family) | full-stack-developer | fullstack-dev | 1.1 |
| 1.4 | Design Certificate model with all 5 sections | full-stack-developer | fullstack-dev | 1.1 |
| 1.5 | Generate synthetic training data (100+ samples) | general-purpose | pdf, image-generation | None (parallel) |

### Parallel Execution:
```
┌─────────────────────────────────────────────────────────┐
│  SUBAGENT A: Backend Setup (Tasks 1.1, 1.2, 1.3, 1.4)  │
│  ─────────────────────────────────────────────────────  │
│  - Django project initialization                         │
│  - PostgreSQL database setup                             │
│  - Celery/Redis configuration                            │
│  - User authentication system                            │
└─────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────┐
│  SUBAGENT B: Synthetic Data (Task 1.5)                  │
│  ─────────────────────────────────────────────────────  │
│  - Run generate_synthetic.py                             │
│  - Run augment_data.py                                   │
│  - Output: 300 training images                           │
└─────────────────────────────────────────────────────────┘
```

### Deliverables:
- [ ] Django project running on localhost:8000
- [ ] PostgreSQL database with migrations applied
- [ ] Celery worker connected to Redis
- [ ] User roles: Agent, Doctor, Admin, Family
- [ ] Certificate model with JSON fields for sections
- [ ] 300 synthetic certificate images in `/media/synthetic/`

---

## PHASE 2: TEMPLATE DETECTION (Days 4-5) — HIGH PRIORITY

### Priority: P1 — Required for OCR pipeline

| Task ID | Task | Subagent Type | Skills Required | Dependencies |
|---------|------|---------------|-----------------|--------------|
| 2.1 | Analyze uploaded PDFs (mod2.pdf, mod4.pdf) | Explore | VLM, pdf | Phase 1 |
| 2.2 | Extract checkbox patterns (■ vs ✓) | general-purpose | VLM | 2.1 |
| 2.3 | Map section zones per template type | general-purpose | VLM, pdf | 2.1 |
| 2.4 | Implement TemplateDetector class | full-stack-developer | fullstack-dev | 2.2, 2.3 |
| 2.5 | Write template classification tests | general-purpose | None | 2.4 |

### Template Detection Logic:
```python
# Detection based on:
# 1. Checkbox format: ■ (filled square) vs ✓ (checkmark)
# 2. Section layout structure (5 sections vs 4 sections)
# NOT based on: border color, barcode position, language
```

### Deliverables:
- [ ] `TemplateDetector` class with `detect(image) -> str` method
- [ ] Returns: "MOD2" or "MOD4"
- [ ] 95%+ accuracy on test set
- [ ] Zone coordinates JSON for both formats

---

## PHASE 3: OCR PIPELINE (Days 6-9) — HIGH PRIORITY

### Priority: P1 — Core feature

| Task ID | Task | Subagent Type | Skills Required | Dependencies |
|---------|------|---------------|-----------------|--------------|
| 3.1 | Integrate Tesseract OCR with Arabic | full-stack-developer | fullstack-dev | Phase 2 |
| 3.2 | Implement zone extraction per section | full-stack-developer | fullstack-dev | 3.1 |
| 3.3 | Create handwriting preprocessing pipeline | full-stack-developer | fullstack-dev | 3.1 |
| 3.4 | Build field extraction regex patterns | general-purpose | None | 3.2 |
| 3.5 | Add confidence scoring per field | full-stack-developer | fullstack-dev | 3.3, 3.4 |
| 3.6 | Create Celery task for async OCR | full-stack-developer | fullstack-dev | 3.5 |

### OCR Pipeline Architecture:
```
PDF/Image Upload
       ↓
Template Detection (MOD2/MOD4)
       ↓
Zone Extraction (coordinates from template_zones.json)
       ↓
Preprocessing (denoise, deskew, contrast)
       ↓
Tesseract OCR (Arabic + French)
       ↓
Field Extraction (regex + NLP)
       ↓
Confidence Scoring (0-100%)
       ↓
Database Storage (pending verification)
```

### Parallel Execution:
```
┌─────────────────────────────────────────────────────────┐
│  SUBAGENT A: OCR Core (Tasks 3.1, 3.2, 3.6)            │
│  ─────────────────────────────────────────────────────  │
│  - Tesseract integration                                │
│  - Zone extraction                                      │
│  - Celery async task                                    │
└─────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────┐
│  SUBAGENT B: Preprocessing (Task 3.3)                   │
│  ─────────────────────────────────────────────────────  │
│  - OpenCV image enhancement                             │
│  - Handwriting-specific preprocessing                   │
└─────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────┐
│  SUBAGENT C: Field Extraction (Tasks 3.4, 3.5)          │
│  ─────────────────────────────────────────────────────  │
│  - Regex patterns for Arabic fields                     │
│  - Confidence calculation algorithm                     │
└─────────────────────────────────────────────────────────┘
```

### Deliverables:
- [ ] OCR accuracy > 80% on synthetic test set
- [ ] Field extraction for: name, CIN, dates, causes
- [ ] Confidence score per extracted field
- [ ] Async OCR processing via Celery

---

## PHASE 4: AGENT WORKFLOW (Days 10-12) — MEDIUM PRIORITY

### Priority: P2 — User interface for data entry agents

| Task ID | Task | Subagent Type | Skills Required | Dependencies |
|---------|------|---------------|-----------------|--------------|
| 4.1 | Agent dashboard UI (pending certificates) | full-stack-developer | fullstack-dev, frontend-design | Phase 3 |
| 4.2 | Certificate detail view with edit forms | full-stack-developer | fullstack-dev, frontend-design | 4.1 |
| 4.3 | Section-by-section verification UI | full-stack-developer | fullstack-dev, frontend-design | 4.2 |
| 4.4 | Low-confidence field highlighting | full-stack-developer | fullstack-dev | 4.2 |
| 4.5 | Agent statistics and performance tracking | full-stack-developer | fullstack-dev | 4.1 |

### Section Permissions Implementation:
```
┌─────────────────────────────────────────────────────────┐
│  HEADER: Agent=EDIT, Doctor=READ                        │
│  SECTION 1: Agent=EDIT, Doctor=EDIT (BOTH)              │
│  SECTION 2: Agent=EDIT, Doctor=READ                     │
│  SECTION 3: Agent=EDIT, Doctor=EDIT                     │
│  SECTION 4: Agent=HIDDEN, Doctor=EDIT                   │
│  SECTION 5: Agent=HIDDEN, Doctor=EDIT                   │
└─────────────────────────────────────────────────────────┘
```

### Deliverables:
- [ ] Agent dashboard with certificate queue
- [ ] Edit forms for Sections 1, 2, 3
- [ ] Read-only view of Header
- [ ] Hidden Sections 4, 5 for Agent role
- [ ] Low-confidence field highlighting (red border)

---

## PHASE 5: DOCTOR WORKFLOW (Days 13-16) — MEDIUM PRIORITY

### Priority: P2 — Medical verification and ICD-10

| Task ID | Task | Subagent Type | Skills Required | Dependencies |
|---------|------|---------------|-----------------|--------------|
| 5.1 | Integrate WHO ICD-10 API | full-stack-developer | web-search, fullstack-dev | Phase 4 |
| 5.2 | Build ICD-10 autocomplete component | full-stack-developer | fullstack-dev, frontend-design | 5.1 |
| 5.3 | Doctor dashboard UI (pending verifications) | full-stack-developer | fullstack-dev, frontend-design | 5.1 |
| 5.4 | Section 4 & 5 medical forms | full-stack-developer | fullstack-dev, frontend-design | 5.3 |
| 5.5 | AI Anomaly Detection integration | full-stack-developer | fullstack-dev, LLM | 5.4 |
| 5.6 | Doctor decision workflow (approve/reject/modify) | full-stack-developer | fullstack-dev | 5.4 |

### ICD-10 Integration:
```python
# WHO API Integration
# Endpoint: https://id.who.int/icd/release/10/2019
# Autocomplete search for cause of death codes
# Return: code + description in Arabic/French
```

### AI Anomaly Detection Rules:
```python
ANOMALY_RULES = {
    "age_cause_mismatch": {
        "condition": "age < 1 AND cause NOT IN (P00-P96)",
        "severity": "warning"
    },
    "rare_cause": {
        "condition": "cause_code LIKE 'R%'",
        "severity": "info",
        "message": "R-codes should be avoided as primary cause"
    },
    "multiple_causes": {
        "condition": "causes_count > 4",
        "severity": "info"
    },
    "time_anomaly": {
        "condition": "death_date < birth_date",
        "severity": "error"
    }
}
```

### Deliverables:
- [ ] ICD-10 autocomplete with WHO API
- [ ] Doctor dashboard for certificate verification
- [ ] Medical forms for Sections 4, 5
- [ ] AI anomaly detection warnings
- [ ] Approve/Reject/Modify workflow

---

## PHASE 6: FAMILY PORTAL (Days 17-19) — MEDIUM PRIORITY

### Priority: P2 — Public access endpoint

| Task ID | Task | Subagent Type | Skills Required | Dependencies |
|---------|------|---------------|-----------------|--------------|
| 6.1 | Generate UUID + 6-digit PIN for certificates | full-stack-developer | fullstack-dev | Phase 5 |
| 6.2 | Family access page (no login required) | full-stack-developer | fullstack-dev, frontend-design | 6.1 |
| 6.3 | Certificate download as PDF | full-stack-developer | pdf, fullstack-dev | 6.2 |
| 6.4 | Rate limiting and abuse prevention | full-stack-developer | fullstack-dev | 6.2 |
| 6.5 | Access logging for audit trail | full-stack-developer | fullstack-dev | 6.2 |

### Family Access Flow:
```
Certificate Approved
       ↓
Generate: UUID (v4) + PIN (6 digits)
       ↓
Store in database (hashed PIN)
       ↓
Send to family via SMS/Email
       ↓
Family enters: UUID + PIN
       ↓
View certificate (read-only)
       ↓
Download as PDF
```

### Deliverables:
- [ ] UUID + PIN generation system
- [ ] Family portal with no authentication
- [ ] PDF download functionality
- [ ] Rate limiting (5 attempts per hour)
- [ ] Access audit log

---

## PHASE 7: FHIR EXPORT & ADMIN (Days 20-23) — LOWER PRIORITY

### Priority: P3 — Integration and administration

| Task ID | Task | Subagent Type | Skills Required | Dependencies |
|---------|------|---------------|-----------------|--------------|
| 7.1 | Implement FHIR Bundle structure | full-stack-developer | web-search, fullstack-dev | Phase 6 |
| 7.2 | Create FHIR Bundle resource for death certificate | full-stack-developer | fullstack-dev | 7.1 |
| 7.3 | Admin dashboard (system-wide stats) | full-stack-developer | fullstack-dev, frontend-design | Phase 6 |
| 7.4 | User management interface | full-stack-developer | fullstack-dev, frontend-design | 7.3 |
| 7.5 | System configuration panel | full-stack-developer | fullstack-dev, frontend-design | 7.3 |
| 7.6 | Audit log viewer | full-stack-developer | fullstack-dev | 7.3 |

### FHIR Bundle Structure:
```json
{
  "resourceType": "Bundle",
  "type": "document",
  "entry": [
    {
      "resource": {
        "resourceType": "Bundle",
        "id": "death-certificate-[barcode]",
        "entry": [
          { "resource": { "resourceType": "Patient", ... } },
          { "resource": { "resourceType": "Observation", "code": "cause-of-death", ... } },
          { "resource": { "resourceType": "Practitioner", "role": "certifying-physician", ... } }
        ]
      }
    }
  ]
}
```

### Deliverables:
- [ ] FHIR Bundle export endpoint
- [ ] Admin dashboard with system metrics
- [ ] User CRUD interface
- [ ] Configuration management
- [ ] Audit log visualization

---

## PHASE 8: TESTING & DEPLOYMENT (Days 24-28) — FINAL

### Priority: P3 — Quality assurance and production

| Task ID | Task | Subagent Type | Skills Required | Dependencies |
|---------|------|---------------|-----------------|--------------|
| 8.1 | Unit tests (models, services) | general-purpose | None | Phase 7 |
| 8.2 | Integration tests (API endpoints) | general-purpose | None | Phase 7 |
| 8.3 | OCR accuracy benchmarking | general-purpose | VLM | Phase 7 |
| 8.4 | Docker containerization | full-stack-developer | fullstack-dev | 8.1, 8.2 |
| 8.5 | CI/CD pipeline setup | full-stack-developer | fullstack-dev | 8.4 |
| 8.6 | Production deployment guide | general-purpose | None | 8.5 |

### Test Coverage Targets:
```
Models:           90%+
Services:         85%+
API Endpoints:    80%+
OCR Pipeline:     Manual QA with real certificates
```

### Deliverables:
- [ ] Test coverage > 85%
- [ ] Docker Compose for local development
- [ ] Dockerfile for production
- [ ] CI/CD with GitHub Actions
- [ ] Deployment documentation

---

## SUBAGENT USAGE GUIDE

### When to Use Each Subagent:

| Subagent Type | Use Case | Example Tasks |
|---------------|----------|---------------|
| `full-stack-developer` | Code implementation | Django views, React components, API endpoints |
| `general-purpose` | Research, analysis, testing | Regex patterns, test writing, documentation |
| `Explore` | Codebase exploration | Finding existing code, understanding structure |
| `Plan` | Architecture planning | System design, database schema |
| `frontend-styling-expert` | UI/UX styling | RTL layout, Arabic typography, responsive design |

### Parallel Task Assignment:

```
Phase 3 - OCR Pipeline:

  Task Tool Call:
  ├── Task 1: SUBAGENT A (full-stack-developer)
  │   └── Tasks 3.1, 3.2, 3.6
  │
  ├── Task 2: SUBAGENT B (full-stack-developer)
  │   └── Task 3.3
  │
  └── Task 3: SUBAGENT C (general-purpose)
      └── Tasks 3.4, 3.5
```

### Subagent Prompt Template:

```markdown
You are Task ID: 3.1-3.2-3.6
Context: Building OCR pipeline for death certificate processing

Read previous work from: /home/z/my-project/worklog.md

Your tasks:
1. [Task 3.1] Integrate Tesseract OCR with Arabic language support
2. [Task 3.2] Implement zone extraction using template_zones.json
3. [Task 3.6] Create Celery async task for OCR processing

Constraints:
- Use pytesseract library
- Support both Arabic and French
- Return confidence scores per field
- Handle both MOD2 and MOD4 templates

After completion, append your work log to /home/z/my-project/worklog.md
```

---

## SKILLS IMPLEMENTATION

### Required Skills for This Project:

| Skill | Usage | When to Invoke |
|-------|-------|----------------|
| `pdf` | PDF analysis, certificate extraction | Phase 2, 3 - Template analysis |
| `VLM` | Image analysis, layout detection | Phase 2 - Analyze certificate images |
| `web-search` | ICD-10 API research, FHIR docs | Phase 5, 7 - API integration |
| `image-generation` | Synthetic certificate generation | Phase 1 - Training data |
| `fullstack-dev` | Django + React development | All phases - Main development |
| `frontend-design` | RTL Arabic UI styling | Phase 4, 5, 6 - UI work |

### Skill Invocation Examples:

```
Phase 2 - Template Detection:
1. Skill(command="VLM") → Analyze mod2.pdf, mod4.pdf layouts
2. Skill(command="pdf") → Extract text and structure from PDFs

Phase 5 - ICD-10 Integration:
1. Skill(command="web-search") → Research WHO ICD-10 API documentation
2. Skill(command="fullstack-dev") → Implement API integration

Phase 1 - Synthetic Data:
1. Skill(command="image-generation") → Generate certificate backgrounds
2. Skill(command="pdf") → Create synthetic PDF certificates
```

---

## TIMELINE SUMMARY

```
Week 1: Foundation + Template Detection (Phases 1, 2)
Week 2: OCR Pipeline + Agent Workflow (Phases 3, 4)
Week 3: Doctor Workflow + Family Portal (Phases 5, 6)
Week 4: FHIR Export + Admin + Testing (Phases 7, 8)
```

### Critical Path:
```
Phase 1 → Phase 2 → Phase 3 → Phase 4 → Phase 5 → Phase 6
                                      ↓
                              Phase 7 (parallel)
                                      ↓
                              Phase 8 (final)
```

---

## VERIFICATION CHECKPOINTS

### End of Each Phase:

```markdown
## Phase X Verification

- [ ] All task deliverables completed
- [ ] Tests passing
- [ ] Code reviewed
- [ ] Documentation updated
- [ ] Worklog appended

Proceed to Phase X+1? [YES/NO]
```

---

## CHANGE MANAGEMENT

### When Requirements Change:

1. **Update**: `/home/z/my-project/download/instructions.md`
2. **Log**: `/home/z/my-project/download/lessons.md`
3. **Replan**: Adjust affected phases
4. **Communicate**: Update worklog with change impact

### Last-Minute Change Handling:

```markdown
| Change ID | Description | Affected Phases | Priority |
|-----------|-------------|-----------------|----------|
| CHG-001 | New certificate format | Phase 2, 3 | P1 |
| CHG-002 | Additional user role | Phase 4, 5 | P2 |
| CHG-003 | Export format change | Phase 7 | P3 |
```

---

## EXECUTION COMMAND

To start Phase 1 with Copilot Pro:

```
@workspace Execute Phase 1: FOUNDATION

Parallel tasks:
- Task A: Initialize Django + PostgreSQL + Celery + Auth (Subagent: full-stack-developer)
- Task B: Generate synthetic training data (Subagent: general-purpose)

Read instructions from: /home/z/my-project/download/instructions.md
Log work to: /home/z/my-project/worklog.md

Priority: P0 (CRITICAL)
Timeframe: Days 1-3
```

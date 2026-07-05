# Plan Mode Guide - Priority Framework

> How to plan and prioritize tasks effectively for the Death Certificate Processing System

---

## 1. PRIORITY LEVELS

### P0 - BLOCKER (Must Do First)
Tasks that block ALL other work. No other task can proceed without these.

```
┌─────────────────────────────────────────────────────────────────────────────┐
│ P0 - BLOCKERS (Do These First, Sequentially)                                │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│ □ Django project setup + database models                                    │
│ □ Template zone coordinates (measure from your PDFs)                        │
│ □ OCR Celery worker basic setup                                             │
│ □ One working endpoint: POST /ocr/scan/                                     │
│                                                                              │
│ WHY: Without these, nothing else can be built or tested                     │
│ TIME: 2-3 days                                                               │
│ MODE: Sequential (one after another)                                        │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

### P1 - CRITICAL (Core Functionality)
Essential features that make the system usable.

```
┌─────────────────────────────────────────────────────────────────────────────┐
│ P1 - CRITICAL (Can Parallelize After P0 Complete)                           │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│ Agent Review Page ──────────────────┐                                       │
│ Doctor Review Page ─────────────────┼──► Can run in PARALLEL               │
│ Anomaly Detection ──────────────────┤    (use subagents)                   │
│ ICD-10 Search ──────────────────────┘                                       │
│                                                                              │
│ WHY: These form the core workflow                                           │
│ TIME: 5-7 days                                                               │
│ MODE: Parallel (use subagents)                                              │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

### P2 - IMPORTANT (Required Features)
Features needed for production but not for MVP demo.

```
┌─────────────────────────────────────────────────────────────────────────────┐
│ P2 - IMPORTANT (After P1 Core Works)                                        │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│ □ FHIR Export                                                               │
│ □ Family Portal                                                             │
│ □ PDF Generation                                                            │
│ □ Audit Logging                                                            │
│ □ Template Detection (AI-based)                                             │
│                                                                              │
│ WHY: Required for production deployment                                     │
│ TIME: 4-5 days                                                               │
│ MODE: Sequential or small parallel                                          │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

### P3 - NICE TO HAVE (Enhancements)
Features that improve UX but not essential.

```
┌─────────────────────────────────────────────────────────────────────────────┐
│ P3 - ENHANCEMENTS (Last Week)                                               │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│ □ Confidence color coding improvements                                      │
│ □ Zone highlighting on image                                               │
│ □ Keyboard shortcuts                                                       │
│ □ Bulk operations                                                          │
│ □ Advanced filtering                                                       │
│                                                                              │
│ WHY: Polish and UX improvements                                             │
│ TIME: 2-3 days                                                               │
│ MODE: Pick and choose based on time                                         │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 2. PLAN MODE DECISION TREE

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                    WHEN TO ENTER PLAN MODE                                   │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│                    ┌─────────────────┐                                      │
│                    │  New Task?      │                                      │
│                    └────────┬────────┘                                      │
│                             │                                                │
│              ┌──────────────┴──────────────┐                                │
│              ▼                             ▼                                │
│     ┌────────────────┐            ┌────────────────┐                        │
│     │ 3+ Steps OR    │            │ < 3 Steps AND  │                        │
│     │ Architecture   │            │ Simple Fix     │                        │
│     │ Decision?      │            │                │                        │
│     └───────┬────────┘            └───────┬────────┘                        │
│             │                             │                                  │
│             ▼                             ▼                                  │
│     ┌────────────────┐            ┌────────────────┐                        │
│     │ 🔴 PLAN MODE   │            │ 🟢 JUST DO IT  │                        │
│     │                │            │                │                        │
│     │ 1. Write spec  │            │ Fix typo       │                        │
│     │ 2. List steps  │            │ Add log        │                        │
│     │ 3. Identify    │            │ Change label   │                        │
│     │    subagents   │            │ Update config  │                        │
│     │ 4. Get approval│            │ Simple refactor│                        │
│     └────────────────┘            └────────────────┘                        │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 3. PLAN MODE TEMPLATE

When entering plan mode, use this template:

```markdown
## PLAN: [Task Name]

### Priority: P0/P1/P2/P3

### Context
- What needs to be done
- Why it's needed
- Dependencies

### Approach
1. Step 1
2. Step 2
3. Step 3

### Subagents Needed
- [ ] Research agent: [what to research]
- [ ] Code agent: [what to build]
- [ ] Test agent: [what to verify]

### Files Affected
- file1.py
- file2.tsx

### Acceptance Criteria
- [ ] Criteria 1
- [ ] Criteria 2

### Estimated Time
- X hours / Y days
```

---

## 4. SAMPLE PRIORITIZED PLAN

### Week 1 Plan

```markdown
## WEEK 1 PLAN

### Day 1-2: P0 Blockers (Sequential)
┌────────────────────────────────────────────────────────────────────────┐
│ Task: Django Setup + Models                                             │
│ Priority: P0                                                            │
│ Mode: Sequential                                                        │
│                                                                         │
│ Steps:                                                                  │
│ 1. Create Django project structure                                      │
│ 2. Define User model with roles (agent/doctor/admin)                    │
│ 3. Define Certificate model + Part 1-5 models                          │
│ 4. Define Template + Zone models                                        │
│ 5. Run migrations                                                       │
│                                                                         │
│ Acceptance:                                                             │
│ - [ ] Django admin works                                                │
│ - [ ] Can create certificates in admin                                  │
│ - [ ] All models have correct relationships                             │
└────────────────────────────────────────────────────────────────────────┘

### Day 3: P0 Blockers (Sequential)
┌────────────────────────────────────────────────────────────────────────┐
│ Task: Measure Zone Coordinates                                          │
│ Priority: P0                                                            │
│ Mode: Sequential                                                        │
│                                                                         │
│ Steps:                                                                  │
│ 1. Open blank certificate in image viewer                              │
│ 2. Record pixel coordinates for each field                              │
│ 3. Save to template_zones.json                                          │
│ 4. Test by rendering sample data                                        │
│                                                                         │
│ Acceptance:                                                             │
│ - [ ] All fields have coordinates                                       │
│ - [ ] Test render shows text in correct positions                       │
└────────────────────────────────────────────────────────────────────────┘

### Day 4-5: P0 Blockers (Sequential)
┌────────────────────────────────────────────────────────────────────────┐
│ Task: OCR Pipeline Setup                                                │
│ Priority: P0                                                            │
│ Mode: Sequential                                                        │
│                                                                         │
│ Steps:                                                                  │
│ 1. Install Tesseract + Arabic/French language packs                     │
│ 2. Setup Redis + Celery                                                 │
│ 3. Create OCR Celery task                                               │
│ 4. Create POST /ocr/scan/ endpoint                                      │
│ 5. Create GET /ocr/jobs/{id}/ endpoint                                  │
│                                                                         │
│ Acceptance:                                                             │
│ - [ ] Upload PDF returns job_id immediately                             │
│ - [ ] Polling shows progress                                            │
│ - [ ] OCR extracts text from test certificate                           │
└────────────────────────────────────────────────────────────────────────┘
```

### Week 2 Plan (Parallel with Subagents)

```markdown
## WEEK 2 PLAN

### Day 6-10: P1 Critical (PARALLEL with Subagents)

┌───────────────────────┐  ┌───────────────────────┐  ┌───────────────────────┐
│ SUBAGENT 1            │  │ SUBAGENT 2            │  │ SUBAGENT 3            │
│                       │  │                       │  │                       │
│ Task: Agent Review    │  │ Task: Doctor Review   │  │ Task: Anomaly Detect  │
│ Priority: P1          │  │ Priority: P1          │  │ Priority: P1          │
│                       │  │                       │  │                       │
│ Files:                │  │ Files:                │  │ Files:                │
│ - AgentReviewPage.tsx │  │ - DoctorReviewPage.tsx│  │ - anomaly/detector.py │
│ - agent/api.ts        │  │ - doctor/api.ts       │  │ - anomaly/checks.py   │
│ - Part1Form.tsx       │  │ - Part4Form.tsx       │  │                       │
│                       │  │ - Part5Form.tsx       │  │                       │
│ Focus:                │  │                       │  │ Focus:                │
│ - Sections 1-3 form   │  │ Focus:                │  │ - CIN validation      │
│ - RTL Arabic inputs   │  │ - Sections 4-5 form   │  │ - Date validation     │
│ - Confidence display  │  │ - ICD-10 autocomplete │  │ - Age validation      │
│ - Manual mode button  │  │ - Causality warnings  │  │ - Anomaly routing     │
└───────────────────────┘  └───────────────────────┘  └───────────────────────┘

        │                        │                        │
        └────────────────────────┼────────────────────────┘
                                 │
                                 ▼
                    ┌─────────────────────┐
                    │ INTEGRATION TEST    │
                    │ (Main Agent)        │
                    │                     │
                    │ - Full workflow     │
                    │ - Agent → Doctor    │
                    │ - Anomaly flow      │
                    └─────────────────────┘
```

---

## 5. RE-PLANNING TRIGGERS

STOP and re-plan when:

| Trigger | Action |
|---------|--------|
| Task takes > 2x estimated time | Re-evaluate approach |
| Found unexpected dependency | Add to plan, adjust timeline |
| Architecture decision needed | Stop, document options, choose |
| Bug blocking progress | Fix bug first, then continue |
| Requirements changed | Re-prioritize entire plan |
| Stuck for > 30 minutes | Step back, ask for help, re-plan |

---

## 6. DAILY PLANNING CHECKLIST

```markdown
## Daily Planning Checklist

### Morning (Start of Day)
- [ ] Review yesterday's progress
- [ ] Check for blockers
- [ ] Identify today's priority tasks
- [ ] Decide: Sequential or Parallel with subagents
- [ ] Update task status

### During Work
- [ ] Follow plan steps
- [ ] If stuck > 30 min → STOP and re-plan
- [ ] Document decisions made
- [ ] Commit working code frequently

### End of Day
- [ ] Update progress in lessons.md
- [ ] List blockers for tomorrow
- [ ] Identify what worked / didn't work
- [ ] Plan tomorrow's priorities
```

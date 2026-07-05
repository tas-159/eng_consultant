# Subagent Strategy Guide

> How to use subagents effectively for the Death Certificate Processing System

---

## 1. WHAT ARE SUBAGENTS?

Subagents are **specialized AI workers** that handle specific tasks independently. They:

- Work in **parallel** (3 subagents = 3x faster)
- Have **focused context** (cleaner, more accurate)
- Return **structured results** (easy to integrate)

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                        SUBAGENT ARCHITECTURE                                 │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│                    ┌─────────────────┐                                      │
│                    │   MAIN AGENT    │                                      │
│                    │  (Orchestrator) │                                      │
│                    └────────┬────────┘                                      │
│                             │                                                │
│         ┌───────────────────┼───────────────────┐                           │
│         │                   │                   │                           │
│         ▼                   ▼                   ▼                           │
│  ┌──────────────┐   ┌──────────────┐   ┌──────────────┐                     │
│  │ SUBAGENT 1   │   │ SUBAGENT 2   │   │ SUBAGENT 3   │                     │
│  │              │   │              │   │              │                     │
│  │ Research     │   │ Code         │   │ Test         │                     │
│  │ Task         │   │ Generation   │   │ Verification │                     │
│  └──────────────┘   └──────────────┘   └──────────────┘                     │
│         │                   │                   │                           │
│         └───────────────────┼───────────────────┘                           │
│                             │                                                │
│                             ▼                                                │
│                    ┌─────────────────┐                                      │
│                    │ INTEGRATED      │                                      │
│                    │ RESULT          │                                      │
│                    └─────────────────┘                                      │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 2. WHEN TO USE SUBAGENTS

### ✅ USE SUBAGENTS When:

| Condition | Example |
|-----------|---------|
| **Independent tasks** | Build Agent UI + Doctor UI simultaneously |
| **Research needed** | Find best OCR preprocessing approach |
| **Large codebase search** | Find all usages of CIN validation |
| **Parallel work possible** | Write tests while building features |
| **Complex analysis** | Analyze OCR accuracy on test data |

### ❌ DON'T USE SUBAGENTS When:

| Condition | Why |
|-----------|-----|
| **Sequential dependency** | Can't build UI before API exists |
| **Simple fix (< 10 lines)** | Overhead not worth it |
| **Single file change** | Just do it directly |
| **Need immediate feedback** | Subagents work asynchronously |

---

## 3. SUBAGENT TYPES FOR YOUR PROJECT

### Type 1: Research Agent
For exploration and information gathering.

```
┌─────────────────────────────────────────────────────────────────────────────┐
│ RESEARCH AGENT                                                               │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│ Use For:                                                                     │
│ - Find best practices for Tesseract Arabic OCR                              │
│ - Research FHIR Death Certificate profile                                   │
│ - Find ICD-10 API documentation                                             │
│ - Search for Django RTL support                                             │
│ - Investigate Celery best practices                                         │
│                                                                              │
│ Prompt Template:                                                             │
│ ┌─────────────────────────────────────────────────────────────────────┐     │
│ │ "Research [TOPIC] for our death certificate system.                 │     │
│ │                                                                     │     │
│ │ Context: We're building [BRIEF CONTEXT]                            │     │
│ │                                                                     │     │
│ │ Find:                                                               │     │
│ │ 1. Best practices                                                   │     │
│ │ 2. Common pitfalls                                                  │     │
│ │ 3. Code examples                                                    │     │
│ │ 4. Recommended libraries                                            │     │
│ │                                                                     │     │
│ │ Return: Structured summary with code snippets"                      │     │
│ └─────────────────────────────────────────────────────────────────────┘     │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

### Type 2: Code Generation Agent
For building components and features.

```
┌─────────────────────────────────────────────────────────────────────────────┐
│ CODE GENERATION AGENT                                                        │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│ Use For:                                                                     │
│ - Build React components (AgentReviewPage, DoctorReviewPage)                │
│ - Create Django views and serializers                                       │
│ - Write Celery tasks                                                        │
│ - Generate API endpoints                                                    │
│ - Create database models                                                    │
│                                                                              │
│ Prompt Template:                                                             │
│ ┌─────────────────────────────────────────────────────────────────────┐     │
│ │ "Build [COMPONENT/FEATURE] for our death certificate system.        │     │
│ │                                                                     │     │
│ │ Requirements:                                                       │     │
│ │ 1. [Requirement 1]                                                  │     │
│ │ 2. [Requirement 2]                                                  │     │
│ │ 3. [Requirement 3]                                                  │     │
│ │                                                                     │     │
│ │ Tech Stack:                                                         │     │
│ │ - [Django/React/etc]                                                │     │
│ │ - Follow patterns in instructions.md                                │     │
│ │                                                                     │     │
│ │ Return:                                                             │     │
│ │ - Complete code files                                               │     │
│ │ - Brief explanation of approach"                                    │     │
│ └─────────────────────────────────────────────────────────────────────┘     │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

### Type 3: Test Agent
For verification and testing.

```
┌─────────────────────────────────────────────────────────────────────────────┐
│ TEST AGENT                                                                   │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│ Use For:                                                                     │
│ - Write unit tests for validators                                           │
│ - Create integration tests for OCR pipeline                                 │
│ - Test API endpoints                                                        │
│ - Verify RTL Arabic rendering                                               │
│ - Test anomaly detection                                                    │
│                                                                              │
│ Prompt Template:                                                             │
│ ┌─────────────────────────────────────────────────────────────────────┐     │
│ │ "Write tests for [FEATURE] in our death certificate system.         │     │
│ │                                                                     │     │
│ │ Test Cases:                                                         │     │
│ │ 1. [Test case 1 - happy path]                                       │     │
│ │ 2. [Test case 2 - edge case]                                        │     │
│ │ 3. [Test case 3 - error case]                                       │     │
│ │                                                                     │     │
│ │ Files to Test:                                                      │     │
│ │ - [file1.py]                                                        │     │
│ │ - [file2.py]                                                        │     │
│ │                                                                     │     │
│ │ Return:                                                             │     │
│ │ - Complete test file                                                │     │
│ │ - Test coverage notes"                                              │     │
│ └─────────────────────────────────────────────────────────────────────┘     │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 4. PARALLEL EXECUTION PATTERNS

### Pattern 1: UI + Backend Parallel

```
┌─────────────────────────────────────────────────────────────────────────────┐
│ PATTERN: UI + Backend Parallel                                              │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│ When you have API spec defined, run in parallel:                            │
│                                                                              │
│ ┌────────────────────────┐    ┌────────────────────────┐                    │
│ │ SUBAGENT 1: Frontend   │    │ SUBAGENT 2: Backend    │                    │
│ │                        │    │                        │                    │
│ │ Build AgentReviewPage  │    │ Build /certificates/   │                    │
│ │ - Form components      │    │ - API endpoints        │                    │
│ │ - API calls            │    │ - Serializers          │                    │
│ │ - RTL styling          │    │ - Permissions          │                    │
│ └────────────────────────┘    └────────────────────────┘                    │
│                                                                              │
│ Integration happens when both are done                                       │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

### Pattern 2: Feature + Test Parallel

```
┌─────────────────────────────────────────────────────────────────────────────┐
│ PATTERN: Feature + Test Parallel                                            │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│ When feature spec is clear, build and test in parallel:                     │
│                                                                              │
│ ┌────────────────────────┐    ┌────────────────────────┐                    │
│ │ SUBAGENT 1: Feature    │    │ SUBAGENT 2: Tests      │                    │
│ │                        │    │                        │                    │
│ │ Build anomaly detector │    │ Write tests for        │                    │
│ │ - CIN validation       │    │ - CIN validation       │                    │
│ │ - Date validation      │    │ - Date validation      │                    │
│ │ - Age validation       │    │ - Age validation       │                    │
│ └────────────────────────┘    └────────────────────────┘                    │
│                                                                              │
│ Tests are ready when feature is complete                                     │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

### Pattern 3: Research + Prototype Parallel

```
┌─────────────────────────────────────────────────────────────────────────────┐
│ PATTERN: Research + Prototype Parallel                                      │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│ When uncertain about approach, research and prototype in parallel:          │
│                                                                              │
│ ┌────────────────────────┐    ┌────────────────────────┐                    │
│ │ SUBAGENT 1: Research   │    │ SUBAGENT 2: Prototype  │                    │
│ │                        │    │                        │                    │
│ │ Research OCR accuracy  │    │ Build quick OCR test   │                    │
│ │ - Best preprocessing   │    │ - Test on 4 samples    │                    │
│ │ - Tesseract configs    │    │ - Measure accuracy      │                    │
│ │ - Arabic support       │    │ - Document results      │                    │
│ └────────────────────────┘    └────────────────────────┘                    │
│                                                                              │
│ Compare research findings with prototype results                             │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 5. SUBAGENT WORKFLOW

### Step 1: Identify Parallelizable Tasks

```markdown
## Before Starting Work

Ask yourself:
1. Can this be broken into independent pieces?
2. Are there tasks that don't depend on each other?
3. Can someone else work on part of this?

If YES to any → Use subagents
```

### Step 2: Create Clear Prompts

```markdown
## Good Subagent Prompt

┌─────────────────────────────────────────────────────────────────────────┐
│ Task ID: 2-A                                                             │
│ Agent: Code Generation Agent                                             │
│                                                                          │
│ Task: Build Part1Form component for Agent Review Page                    │
│                                                                          │
│ Context:                                                                 │
│ - Agent reviews Section 1-3 of death certificate                         │
│ - Form fields: death_date, death_time, full_name, gender, etc.          │
│ - RTL Arabic support required                                            │
│ - Confidence badges on each field                                        │
│                                                                          │
│ Requirements:                                                            │
│ 1. React + TypeScript                                                   │
│ 2. Use react-hook-form for validation                                   │
│ 3. RTL layout with Arabic labels                                        │
│ 4. ConfidenceField component for each input                              │
│ 5. Auto-save on blur                                                    │
│                                                                          │
│ Files to Create:                                                         │
│ - src/components/agent/Part1Form.tsx                                     │
│ - src/components/common/ConfidenceField.tsx                              │
│                                                                          │
│ Return:                                                                  │
│ - Complete component code                                                │
│ - List of any dependencies needed                                        │
└─────────────────────────────────────────────────────────────────────────┘
```

### Step 3: Collect and Integrate Results

```markdown
## After Subagents Complete

1. Review each subagent's output
2. Check for consistency between components
3. Integrate into main codebase
4. Run integration tests
5. Document any issues in lessons.md
```

---

## 6. EXAMPLE: WEEK 2 WITH SUBAGENTS

```markdown
## Week 2 Parallel Execution Plan

### Monday Morning: Create 3 Subagents

┌─────────────────────────────────────────────────────────────────────────────┐
│                         MONDAY: LAUNCH SUBAGENTS                             │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│ SUBAGENT A: Agent UI                                                        │
│ ┌─────────────────────────────────────────────────────────────────────┐     │
│ │ Task: Build Agent Review Page                                       │     │
│ │ Files:                                                              │     │
│ │ - src/pages/AgentReviewPage.tsx                                     │     │
│ │ - src/components/agent/Part1Form.tsx                                │     │
│ │ - src/components/agent/Part2Form.tsx                                │     │
│ │ - src/components/agent/Part3Form.tsx                                │     │
│ │ - src/components/common/ConfidenceField.tsx                         │     │
│ │ Duration: 3 days                                                    │     │
│ └─────────────────────────────────────────────────────────────────────┘     │
│                                                                              │
│ SUBAGENT B: Doctor UI                                                       │
│ ┌─────────────────────────────────────────────────────────────────────┐     │
│ │ Task: Build Doctor Review Page                                      │     │
│ │ Files:                                                              │     │
│ │ - src/pages/DoctorReviewPage.tsx                                    │     │
│ │ - src/components/doctor/Part4Form.tsx                               │     │
│ │ - src/components/doctor/Part5Form.tsx                               │     │
│ │ - src/components/common/ICDAutocomplete.tsx                         │     │
│ │ Duration: 3 days                                                    │     │
│ └─────────────────────────────────────────────────────────────────────┘     │
│                                                                              │
│ SUBAGENT C: Anomaly Detection                                               │
│ ┌─────────────────────────────────────────────────────────────────────┐     │
│ │ Task: Build Anomaly Detection System                                │     │
│ │ Files:                                                              │     │
│ │ - apps/ocr/anomaly/detector.py                                      │     │
│ │ - apps/ocr/anomaly/checks.py                                        │     │
│ │ - apps/audit/models.py (AnomalyLog)                                 │     │
│ │ Duration: 2 days                                                    │     │
│ └─────────────────────────────────────────────────────────────────────┘     │
│                                                                              │
│ Thursday: Integration                                                       │
│ ┌─────────────────────────────────────────────────────────────────────┐     │
│ │ Main Agent: Integrate all components                                │     │
│ │ - Connect UI to API                                                 │     │
│ │ - Wire anomaly detection into OCR pipeline                          │     │
│ │ - Test full workflow                                                │     │
│ │ Duration: 1 day                                                     │     │
│ └─────────────────────────────────────────────────────────────────────┘     │
│                                                                              │
│ Friday: Testing + Fixes                                                     │
│ ┌─────────────────────────────────────────────────────────────────────┐     │
│ │ Test full Agent → Doctor → Approve workflow                         │     │
│ │ Fix any integration issues                                          │     │
│ │ Update lessons.md                                                   │     │
│ │ Duration: 1 day                                                     │     │
│ └─────────────────────────────────────────────────────────────────────┘     │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 7. SUBAGENT COMMUNICATION

### Worklog Pattern

Each subagent writes to `/home/z/my-project/worklog.md`:

```markdown
---
Task ID: 2-A
Agent: Code Generation Agent
Task: Build Part1Form component

Work Log:
- Created Part1Form.tsx with all Section 1 fields
- Added RTL support with Arabic labels
- Integrated ConfidenceField component
- Added auto-save on blur

Stage Summary:
- Files created: Part1Form.tsx, ConfidenceField.tsx
- Dependencies added: react-hook-form
- Issues: None
- Ready for integration: YES
```

### Main Agent Reads Worklog

```markdown
## Main Agent Integration Checklist

- [ ] Read worklog.md from all subagents
- [ ] Check for conflicting changes
- [ ] Merge code into main branch
- [ ] Run integration tests
- [ ] Document integration issues in lessons.md
```

---

## 8. COMMON MISTAKES TO AVOID

| Mistake | Solution |
|---------|----------|
| Too many subagents | Max 3-4 at a time |
| Vague prompts | Be specific about files, requirements |
| No integration plan | Plan how pieces fit together |
| Ignoring dependencies | Check what each task needs first |
| Not reviewing results | Always review subagent output |
| Skipping documentation | Update worklog.md after each task |

---

## 9. QUICK REFERENCE

### When to Use Subagents

| Task Type | Use Subagent? | Why |
|-----------|---------------|-----|
| Django models | No | Sequential, foundational |
| API endpoints | Yes (parallel) | Independent |
| React components | Yes (parallel) | Independent |
| OCR pipeline | No | Sequential, complex |
| Tests | Yes (parallel) | After spec defined |
| Bug fixes | No | Quick, need feedback |
| Research | Yes | Independent |

### Subagent Launch Checklist

```markdown
Before launching subagent:
- [ ] Clear task definition
- [ ] List of files to create/modify
- [ ] Dependencies identified
- [ ] Acceptance criteria defined
- [ ] Time estimate reasonable
- [ ] Integration plan exists
```

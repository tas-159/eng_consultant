# Lessons Learned - Death Certificate Processing System

> Update after ANY correction. Review at session start.

---

## How to Use This File

1. **After a correction**: Add a new lesson entry below
2. **At session start**: Review relevant lessons
3. **Iterate**: Refine rules until mistakes stop

---

## Domain-Specific Lessons

### Template Detection

```
### [2025-01-17] - Lesson: Detection is ONLY Checkbox + Layout

**Mistake**: 
Used border color or barcode position for template detection.

**Correction**: 
Detection is ONLY based on:
- Checkbox format (filled squares ■ vs checkmarks ✓)
- Section layout structure (spacing, order, field count)

**Rule**: 
NEVER use border color, barcode position, or language labels for detection.

**Pattern**: 
Any template detection logic.
```

### Barcode

```
### [2025-01-17] - Lesson: Barcode is Identity Only

**Mistake**: 
Tried to interpret meaning of barcode components.

**Correction**: 
Barcode is just a unique identifier. We extract it but don't interpret.

**Rule**: 
Extract [Letter?][Year][6-9 digits] as identity. Do NOT interpret meaning.

**Pattern**: 
Any barcode processing code.
```

### Section Permissions

```
### [2025-01-17] - Lesson: Section 1 is Editable by BOTH

**Mistake**: 
Made Section 1 read-only for doctors.

**Correction**: 
Section 1 (death date, time, burial restrictions) is editable by BOTH Agent AND Doctor.

**Rule**: 
Section 1 permissions: Agent=Edit, Doctor=Edit (not read-only!).

**Pattern**: 
Any permission checks for Section 1 fields.
```

### CIN Validation

```
### [2025-01-17] - Lesson: CIN is 8 Digits, Numeric Only

**Mistake**: 
Accepted CIN with spaces or letters.

**Correction**: 
CIN must be exactly 8 numeric digits only.

**Rule**: 
Tunisian CIN: len(cin) == 8 AND cin.isdigit() AND cin[0] in ['0', '1']

**Pattern**: 
Any CIN field validation or OCR extraction.
```

### Agent Visibility

```
### [2025-01-17] - Lesson: Agent Cannot See Sections 4 and 5

**Mistake**: 
Returned Section 4/5 data as read-only to agent.

**Correction**: 
Section 4 and 5 are completely HIDDEN from agent, not just disabled.

**Rule**: 
Agent API responses must NOT include Section 4 or 5 data at all.

**Pattern**: 
Any API endpoint accessible by agent role.
```

### Synthetic Data Generation

```
### [2025-01-17] - Lesson: Need Realistic Data for OCR Training

**Mistake**: 
Tried to train OCR on only 4 real certificates.

**Correction**: 
Generate 100+ synthetic certificates with augmentation to get 400+ variations.

**Rule**: 
Use synthetic data pipeline: generate → render → augment → test

**Pattern**: 
Any OCR model training or template testing.
```

---

## General Lessons

### OCR Processing

```
### [2025-01-17] - Lesson: Always Preprocess Before OCR

**Mistake**: 
Ran Tesseract on raw scanned images.

**Correction**: 
Always preprocess: denoise → binarize → deskew → pad.

**Rule**: 
Never pass raw scanned images to OCR. Always preprocess first.

**Pattern**: 
Any OCR task.
```

### Celery Tasks

```
### [2025-01-17] - Lesson: OCR Must Be Async

**Mistake**: 
Ran OCR synchronously in Django view.

**Correction**: 
OCR takes 10-45 seconds. Must use Celery.

**Rule**: 
Always use Celery for OCR. Return job_id, poll for status.

**Pattern**: 
Any endpoint that triggers OCR.
```

---

## Quick Reference

### CIN Format
```
8 digits total
Numeric only (no spaces, letters, special chars)
Usually starts with 0 or 1
```

### Section Permissions
| Section | Agent | Doctor |
|---------|-------|--------|
| Header | Edit | Read |
| Section 1 | **Edit** | **Edit** |
| Section 2 | Edit | Read |
| Section 3 | Edit | Edit |
| Section 4 | **HIDDEN** | Edit |
| Section 5 | **HIDDEN** | Edit |

### Barcode Format
```
[Letter? (optional)] + [Year (4 digits)] + [Number (6-9 digits)]

Examples:
B2019023933 → B + 2019 + 023933
2025014150 → 2025 + 014150
```

### Template Detection
```
ONLY based on:
✅ Checkbox format (filled squares ■ vs checkmarks ✓)
✅ Section layout structure

NOT based on:
❌ Border color
❌ Barcode position
❌ Language labels
```

### Synthetic Data Pipeline
```
1. Generate data → JSON ground truth
2. Render images → Draw on blank templates
3. Augment → Rotate, noise, blur, shadow
4. Output → images + ground truth pairs

Target: 100 synthetic × 3 augmented = 300 training images
```

---

> **Remember**: Update this file after every correction to prevent repeated mistakes.

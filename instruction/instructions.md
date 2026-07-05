# Project Instructions - Death Certificate Processing System

> **Version**: 1.0 | **Last Updated**: 2025-01-17

---

## 1. PROJECT OVERVIEW

### What This System Does
A digitization system for Tunisian death certificates (شهادة الوفاة). The AI reads scanned certificates, extracts data via OCR, and routes tasks through Agent → Doctor workflow.

### Core Flow
```
┌─────────────────────────────────────────────────────────────────────────────┐
│ 1. AGENT SCANS CERTIFICATE                                                   │
│    → Upload image/PDF                                                        │
│                                                                              │
│ 2. AI TEMPLATE DETECTION                                                     │
│    → Analyze checkbox format + section layout                                │
│    → Identify template (format-v1 or format-v2)                              │
│                                                                              │
│ 3. BARCODE EXTRACTION                                                        │
│    → Extract: [Letter?] + [Year] + [6-9 digits]                             │
│    → Purpose: Certificate identity (we don't interpret meaning)              │
│                                                                              │
│ 4. ZONE-BASED OCR                                                            │
│    → Load coordinates from database for detected template                    │
│    → Crop each zone → Run Tesseract → Get value + confidence                 │
│                                                                              │
│ 5. AI ANOMALY DETECTION                                                      │
│    → Check: CIN format, dates, age, scripts, causality chain                 │
│    → Route anomalies to doctor for review                                    │
│                                                                              │
│ 6. AGENT REVIEW (Sections 1-3)                                               │
│    → Edit demographic data                                                   │
│    → Submit to doctor                                                        │
│                                                                              │
│ 7. DOCTOR REVIEW (Sections 4-5)                                              │
│    → Fill cause of death with ICD-10 codes                                   │
│    → Resolve anomalies                                                       │
│    → Approve → Generate PDF + FHIR                                           │
│                                                                              │
│ 8. FAMILY ACCESS                                                             │
│    → UUID link + 6-digit PIN                                                 │
│    → View approved certificate                                               │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 2. TEMPLATE DETECTION

### Detection Criteria (ONLY These)

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                         TEMPLATE DETECTION                                   │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│ Based ONLY on:                                                               │
│   ✅ CHECKBOX FORMAT                                                         │
│      - Format 1: Filled squares (■)                                          │
│      - Format 2: Checkmarks (✓)                                              │
│                                                                              │
│   ✅ SECTION LAYOUT STRUCTURE                                                │
│      - Number of visible sections                                            │
│      - Section spacing (wide vs narrow)                                      │
│      - Section order                                                         │
│      - Field arrangement within sections                                     │
│                                                                              │
│ NOT based on:                                                                │
│   ❌ Border color                                                            │
│   ❌ Barcode position                                                        │
│   ❌ Language labels                                                         │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

### Detection Algorithm

```python
def detect_template(image):
    """
    Detect template based on checkbox format and section layout.
    """
    features = analyze_layout(image)
    
    scores = {'format-v1': 0, 'format-v2': 0}
    
    # Checkbox format (most reliable indicator)
    if features.checkbox_style == 'filled_squares':
        scores['format-v1'] += 3  # Strong signal
    elif features.checkbox_style == 'checkmarks':
        scores['format-v2'] += 3
    
    # Section layout
    if features.section_spacing == 'wide':
        scores['format-v1'] += 1
    elif features.section_spacing == 'narrow':
        scores['format-v2'] += 1
    
    # Field count per section
    if features.section_2_field_count > 10:
        scores['format-v1'] += 1
    else:
        scores['format-v2'] += 1
    
    best = max(scores, key=scores.get)
    confidence = scores[best] / sum(scores.values())
    
    return best, confidence
```

---

## 3. SECTION ASSIGNMENTS

### Permission Matrix

| Section | Content | Agent | Doctor |
|---------|---------|-------|--------|
| **Header** | Serial number, barcode | ✅ Edit | 👁️ Read |
| **Section 1** | Death date, time, burial restrictions | ✅ Edit | ✅ **Edit** |
| **Section 2** | Deceased identity (name, CIN, etc.) | ✅ Edit | 👁️ Read |
| **Section 3** | Doctor & applicant info | ✅ Edit | ✅ Edit |
| **Section 4** | Causes of death (سري) | ❌ **HIDDEN** | ✅ Edit |
| **Section 5** | Additional medical info | ❌ **HIDDEN** | ✅ Edit |

### Section Details

```
HEADER
├── الجمهورية التونسية
├── العدد الرتبي للوفاة (Serial Number / Barcode)
└── رقم النموذج
    └── AGENT: Edit | DOCTOR: Read

SECTION 1 — Main Declaration (Both can edit!)
├── تاريخ حدوث الوفاة (Death Date)
├── ساعة الوفاة (Death Time)
├── مانع طبي شرعي للدفن (Burial Restriction)
├── فرضية وضع الجثة في تابوت مغلق (Closed Coffin)
├── حرر بـ (Place of Issue)
├── تاريخ التحرير (Issue Date)
├── ساعة التحرير (Issue Time)
└── إمضاء وختم الطبيب (Signature + Stamp)
    └── AGENT: Edit | DOCTOR: Edit

SECTION 2 — Deceased Identity
├── الجماعة المحلية (Local Community)
├── المعتمدية (Delegation)
├── الولاية (Governorate)
├── مولود(ة) في (Date of Birth)
├── مكان الميلاد (Place of Birth)
├── الجنس (Gender)
├── المهنة (Occupation)
├── الحالة المدنية (Marital Status)
├── الجنسية (Nationality)
├── مكان الوفاة - جماعة (Death Community)
└── مكان الوفاة - معتمدية/ولاية
    └── AGENT: Edit | DOCTOR: Read

SECTION 3 — Physician & Applicant
├── رقم التسجيل بالمعهد (Doctor Council ID)
├── مكان مباشرة الطبيب (Workplace)
├── هل كان هو الطبيب المباشر (Was Treating)
├── اسم مقدم طلب الشهادة (Applicant Name)
└── رقم بطاقة التعريف الوطنية (Applicant CIN)
    └── AGENT: Edit | DOCTOR: Edit

SECTION 4 — Causes of Death (سري)
├── السبب الأول (أ) + ICD code + duration
├── منجرة عن (ب) + ICD code + duration
├── منجرة عن (ج) + ICD code + duration
├── منجرة عن (د) + ICD code
└── القسم الثاني (عوامل مساعدة)
    └── AGENT: HIDDEN | DOCTOR: Edit

SECTION 5 — Additional Info
├── هل الوفاة حدثت عند الحمل
├── المدة الفاصلة
├── عارض / حادث
├── هل هو حادث شغل
├── هل سبق تشريح الجثة
└── مكان حدوث الوفاة
    └── AGENT: HIDDEN | DOCTOR: Edit
```

---

## 4. BARCODE FORMAT

### Specification

```
┌─────────────────────────────────────────────────────────────────────────────┐
│ BARCODE FORMAT                                                               │
│                                                                              │
│ Pattern: [Letter?] + [Year (4 digits)] + [Number (6-9 digits)]              │
│                                                                              │
│ Examples:                                                                    │
│   B2019023933 → Letter=B, Year=2019, Number=023933                          │
│   2025014150  → Year=2025, Number=014150 (no letter)                        │
│                                                                              │
│ Position: Header section (printed OR handwritten)                            │
│ Purpose: Unique identity of each certificate                                 │
│                                                                              │
│ We do NOT interpret the meaning - just use as identifier                     │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 5. AI ANOMALY DETECTION

### Anomaly Types

| Type | Label (AR) | Label (FR) | Severity | Route To |
|------|------------|------------|----------|----------|
| CIN_FORMAT_ERROR | خطأ في تنسيق بطاقة التعريف | Erreur format CIN | High | Doctor |
| CIN_CHECKSUM_ERROR | رقم بطاقة التعريف غير صالح | Numéro CIN invalide | High | Doctor |
| INVALID_DATE | تنسيق تاريخ غير صالح | Format date invalide | Medium | Agent |
| IMPOSSIBLE_AGE | عمر غير منطقي | Âge impossible | High | Doctor |
| ---MIXED_SCRIPT-- | خلط العربية والفرنسية | Mélange arabe/français | Low | Agent |
| LOW_CONFIDENCE | ثقة OCR منخفضة | Confiance OCR faible | Medium | Agent |
| CAUSALITY_ERROR | سلسلة السببية مشبوهة | Chaîne causale suspecte | Medium | Doctor |

### CIN Validation

```python
# Tunisian CIN: 8 digits, numeric only
def validate_cin(cin: str) -> tuple:
    """
    Validate Tunisian CIN.
    Format: 8 digits total, numeric only.
    Usually starts with 0 or 1.
    """
    if len(cin) != 8:
        return False, "CIN must be exactly 8 digits"
    if not cin.isdigit():
        return False, "CIN must contain only numbers"
    return True, None
```

---

## 6. ICD-10 INTEGRATION

### Full WHO API Integration

```python
# Search endpoint
GET /api/v1/icd/search/?q=infection&lang=fr

# Returns
{
  "results": [
    {
      "code": "A40",
      "description_fr": "Septicémie à streptocoque",
      "description_ar": "تسمم الدم بالمكورات العقدية",
      "standard": "icd10"
    }
  ]
}
```

---

## 7. FHIR EXPORT

### HL7 FHIR R4 Bundle

```json
{
  "resourceType": "Bundle",
  "type": "document",
  "entry": [
    {
      "resource": {
        "resourceType": "Patient",
        "identifier": [{"value": "01234567"}],
        "name": [{"text": "محمد الغليقة"}],
        "deceasedDateTime": "2022-03-26T14:00:00"
      }
    },
    {
      "resource": {
        "resourceType": "Condition",
        "code": {
          "coding": [{
            "system": "http://hl7.org/fhir/sid/icd-10",
            "code": "I21.9",
            "display": "Infarctus aigu du myocarde"
          }]
        }
      }
    }
  ]
}
```

---

## 8. FAMILY PORTAL

### Access Flow

```
1. Certificate approved → Generate UUID + 6-digit PIN
2. SMS sent: https://app/family/{uuid}
3. Family opens link → Enters 6-digit PIN
4. 3 failed attempts → 30-minute lockout
5. Success → 15-minute session → View certificate + PDF
6. Link expires after 30 days
```

---

## 9. SYNTHETIC DATA GENERATION

### Overview

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                    SYNTHETIC DATA PIPELINE                                   │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│ INPUT:                                                                       │
│   • 1 blank certificate template (PNG/PDF)                                  │
│   • 4 filled certificates (for reference)                                   │
│   • Zone coordinates (from template_zones.json)                             │
│                                                                              │
│ OUTPUT:                                                                      │
│   • 100-500 synthetic certificate images                                    │
│   • Ground truth JSON for each image                                        │
│   • Augmented variations (rotated, noisy, blurred)                          │
│                                                                              │
│ PIPELINE STEPS:                                                              │
│                                                                              │
│   ┌──────────────┐    ┌──────────────┐    ┌──────────────┐                 │
│   │ 1. GENERATE  │───►│ 2. RENDER    │───►│ 3. AUGMENT   │                 │
│   │    DATA      │    │    IMAGE     │    │    IMAGE     │                 │
│   └──────────────┘    └──────────────┘    └──────────────┘                 │
│        │                    │                    │                          │
│        ▼                    ▼                    ▼                          │
│   Faker +              PIL +               OpenCV +                        │
│   Domain Rules         Handwriting          Noise,                         │
│                        Fonts                Rotation,                       │
│                                            Blur                             │
│                                                                              │
│   ┌──────────────┐    ┌──────────────┐                                     │
│   │ 4. GROUND    │───►│ 5. SAVE      │                                     │
│   │    TRUTH     │    │    OUTPUT    │                                     │
│   └──────────────┘    └──────────────┘                                     │
│        │                    │                                               │
│        ▼                    ▼                                               │
│   JSON with            PNG + JSON                                           │
│   all field            pairs                                                │
│   values                                                                    │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

### Directory Structure

```
synthetic_data/
├── input/
│   ├── blank_template_v1.png        # Blank certificate format 1
│   ├── blank_template_v2.png        # Blank certificate format 2
│   └── real_samples/                # 4 real certificates for reference
│       ├── sample_001.pdf
│       ├── sample_002.pdf
│       ├── sample_003.pdf
│       └── sample_004.pdf
│
├── output/
│   ├── images/                      # Synthetic images
│   │   ├── syn_00001.png
│   │   ├── syn_00002.png
│   │   └── ...
│   ├── ground_truth/                # JSON files with expected values
│   │   ├── syn_00001.json
│   │   ├── syn_00002.json
│   │   └── ...
│   └── augmented/                   # Augmented versions
│       ├── syn_00001_rot5.png
│       ├── syn_00001_noise.png
│       └── ...
│
├── fonts/
│   ├── arabic_handwriting.ttf       # Arabic handwriting fonts
│   ├── french_handwriting.ttf       # French handwriting fonts
│   └── number_handwriting.ttf       # Number fonts
│
├── config/
│   ├── template_zones_v1.json       # Zone coordinates for format 1
│   ├── template_zones_v2.json       # Zone coordinates for format 2
│   └── generation_config.json       # Generation parameters
│
└── scripts/
    ├── generate_synthetic.py        # Main generation script
    ├── augment_data.py              # Augmentation script
    ├── faker_tunisia.py             # Custom Faker providers
    └── run_pipeline.py              # Full pipeline orchestrator
```

### Data Generation Rules

```python
# Arabic Names (Faker + custom)
ARABIC_FIRST_NAMES_MALE = [
    'محمد', 'أحمد', 'علي', 'خالد', 'سعيد', 'محمود', 'يوسف', 'عبدالله',
    'الحبيب', 'الطاهر', 'الصادق', 'البشير', 'الهادي', 'المنجي', 'فتحي'
]

ARABIC_FIRST_NAMES_FEMALE = [
    'فاطمة', 'خديجة', 'عائشة', 'مريم', 'سلمى', 'آمنة', 'حياة', 'سميرة',
    'نجاة', 'ليلى', 'سناء', 'هدى', 'نورة', 'كريمة', 'صباح'
]

ARABIC_LAST_NAMES = [
    'الغليقة', 'الباهي', 'العبيدي', 'الزواوي', 'الشريف', 'الهادي',
    'بن علي', 'بن محمد', 'الشابي', 'المقدم', 'العروسي', 'القاسمي'
]

# Tunisian Locations
GOVERNORATES = [
    'تونس', 'أريانة', 'بن عروس', 'منوبة', 'صفاقس', 'سوسة', 'المنستير',
    'نابل', 'بنزرت', 'قابس', 'مدنين', 'المهدية', 'القصرين', 'جندوبة'
]

DELEGATIONS = {
    'تونس': ['تونس', 'القرجاني', 'البحيرة', 'سيدي حسين', 'العمران'],
    'أريانة': ['أريانة', 'الدهماني', 'الهدار', 'رأس الجبل'],
    # ... more mappings
}

# Causes of Death (French - realistic)
CAUSES_OF_DEATH = {
    'immediate': [
        'Arrêt cardiaque', 'Insuffisance respiratoire', 'Infection du myocarde',
        'Choc septique', 'Hémorragie cérébrale', 'Embolie pulmonaire'
    ],
    'underlying': [
        'Diabète de type 2', 'Hypertension artérielle', 'Insuffisance rénale',
        'Cancer du poumon', 'Maladie d\'Alzheimer', 'Cirrhose hépatique'
    ]
}

# Professions
PROFESSIONS = [
    'متقاعد', 'موظف', 'معلم', 'طبيب', 'مهندس', 'تاجر', 'فلاح',
    'عامل', 'حرفي', 'طالب', 'ربة بيت', 'عاطل عن العمل'
]
```

### Handwriting Style Configuration

```python
# fonts/config.py

HANDWRITING_CONFIG = {
    # Arabic text - use connected handwriting fonts
    'arabic': {
        'font_path': 'fonts/arabic_handwriting.ttf',
        'size_range': (18, 24),        # Vary size for realism
        'color_range': [(20, 40), (20, 40), (20, 40)],  # Dark gray variations
        'offset_range': (-2, 2),       # Small random offsets
    },
    
    # French text - use Latin handwriting fonts
    'french': {
        'font_path': 'fonts/french_handwriting.ttf',
        'size_range': (16, 22),
        'color_range': [(15, 35), (15, 35), (15, 35)],
        'offset_range': (-3, 3),
    },
    
    # Numbers
    'numbers': {
        'font_path': 'fonts/number_handwriting.ttf',
        'size_range': (18, 22),
        'color_range': [(25, 45), (25, 45), (25, 45)],
        'offset_range': (-1, 1),
    },
    
    # Checkbox marks
    'checkbox': {
        'filled_square': '■',
        'checkmark': '✓',
        'cross': '✗',
    }
}
```

### Augmentation Parameters

```python
# config/augmentation_config.py

AUGMENTATION_CONFIG = {
    # Rotation
    'rotation': {
        'enabled': True,
        'range': (-8, 8),           # degrees
        'probability': 0.7
    },
    
    # Noise
    'noise': {
        'enabled': True,
        'types': ['gaussian', 'salt_pepper'],
        'intensity_range': (0.01, 0.05),
        'probability': 0.5
    },
    
    # Blur
    'blur': {
        'enabled': True,
        'types': ['gaussian', 'motion'],
        'kernel_range': (3, 7),
        'probability': 0.4
    },
    
    # Brightness/Contrast
    'brightness': {
        'enabled': True,
        'range': (-30, 30),
        'probability': 0.6
    },
    
    'contrast': {
        'enabled': True,
        'range': (0.8, 1.3),
        'probability': 0.5
    },
    
    # JPEG compression (simulates low-quality scans)
    'compression': {
        'enabled': True,
        'quality_range': (60, 95),
        'probability': 0.4
    },
    
    # Shadow (simulates scanner issues)
    'shadow': {
        'enabled': True,
        'intensity_range': (0.1, 0.3),
        'probability': 0.2
    }
}
```

### Ground Truth Format

```json
{
  "id": "syn_00001",
  "template": "format-v1",
  "barcode": {
    "raw": "B20250123456",
    "letter": "B",
    "year": "2025",
    "number": "0123456"
  },
  "sections": {
    "header": {
      "serial_number": {"value": "B20250123456", "confidence": 1.0}
    },
    "section1": {
      "death_date": {"value": "2025-01-15", "confidence": 1.0},
      "death_time": {"value": "14:30", "confidence": 1.0},
      "burial_restriction": {"value": false, "confidence": 1.0},
      "closed_coffin": {"value": false, "confidence": 1.0},
      "issue_place": {"value": "تونس", "confidence": 1.0},
      "issue_date": {"value": "2025-01-16", "confidence": 1.0},
      "issue_time": {"value": "09:00", "confidence": 1.0}
    },
    "section2": {
      "local_community": {"value": "القرجاني", "confidence": 1.0},
      "delegation": {"value": "تونس", "confidence": 1.0},
      "governorate": {"value": "تونس", "confidence": 1.0},
      "date_of_birth": {"value": "1950-03-20", "confidence": 1.0},
      "place_of_birth": {"value": "تونس", "confidence": 1.0},
      "full_name": {"value": "محمد الغليقة", "confidence": 1.0},
      "last_name": {"value": "الغليقة", "confidence": 1.0},
      "first_name": {"value": "محمد", "confidence": 1.0},
      "gender": {"value": "male", "confidence": 1.0},
      "profession": {"value": "متقاعد", "confidence": 1.0},
      "marital_status": {"value": "متزوج", "confidence": 1.0},
      "nationality": {"value": "تونسية", "confidence": 1.0}
    },
    "section3": {
      "doctor_council_id": {"value": "12345", "confidence": 1.0},
      "doctor_workplace": {"value": "المستشفى الجامعي تونس", "confidence": 1.0},
      "was_treating_physician": {"value": true, "confidence": 1.0},
      "applicant_name": {"value": "علي الغليقة", "confidence": 1.0},
      "applicant_cin": {"value": "01234567", "confidence": 1.0}
    },
    "section4": {
      "cause_a_text": {"value": "Arrêt cardiaque", "confidence": 1.0},
      "cause_a_icd": {"value": "I46.9", "confidence": 1.0},
      "cause_a_duration": {"value": "2 heures", "confidence": 1.0},
      "cause_b_text": {"value": "Diabète de type 2", "confidence": 1.0},
      "cause_b_icd": {"value": "E11.9", "confidence": 1.0},
      "cause_b_duration": {"value": "15 ans", "confidence": 1.0},
      "cause_c_text": {"value": "Hypertension artérielle", "confidence": 1.0},
      "cause_c_icd": {"value": "I10", "confidence": 1.0},
      "cause_d_text": {"value": "", "confidence": 1.0},
      "contributing_factors": {"value": "", "confidence": 1.0}
    },
    "section5": {
      "pregnancy_related": {"value": false, "confidence": 1.0},
      "work_accident": {"value": "non", "confidence": 1.0},
      "autopsy_performed": {"value": "non", "confidence": 1.0},
      "place_of_death": {"value": "hôpital", "confidence": 1.0}
    }
  },
  "anomalies": [],
  "image_path": "images/syn_00001.png",
  "augmented_versions": [
    "augmented/syn_00001_rot5.png",
    "augmented/syn_00001_noise.png"
  ]
}
```

### Running the Pipeline

```bash
# 1. Generate synthetic data (100 certificates)
python scripts/run_pipeline.py --count 100 --template format-v1

# 2. Generate for both templates
python scripts/run_pipeline.py --count 50 --template all

# 3. Generate with augmentation (creates 3x variations)
python scripts/run_pipeline.py --count 100 --template format-v1 --augment --augment-factor 3

# 4. Generate ground truth only (no images)
python scripts/run_pipeline.py --count 50 --template format-v1 --ground-truth-only

# 5. Full pipeline with everything
python scripts/run_pipeline.py \
    --count 200 \
    --template all \
    --augment \
    --augment-factor 3 \
    --output-dir synthetic_data/output
```

### Output Summary

```
After running: python scripts/run_pipeline.py --count 100 --augment --augment-factor 3

Output:
├── images/           # 100 synthetic images
├── ground_truth/     # 100 JSON files
├── augmented/        # 300 augmented images (100 × 3)
└── manifest.json     # Summary of all generated data

Total: 400 images + 100 ground truth files
```

---

## 10. TECH STACK

```
┌─────────────────────────────────────────────────────────────────┐
│                         FRONTEND                                 │
│  React + RTL Arabic + Zustand + Tailwind CSS                    │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                    DJANGO WEB FRAMEWORK                          │
│  REST API │ JWT Auth │ Celery Tasks │ Admin Panel               │
└─────────────────────────────────────────────────────────────────┘
                              │
              ┌───────────────┼───────────────┐
              ▼               ▼               ▼
┌─────────────────┐  ┌─────────────┐  ┌─────────────────┐
│   PostgreSQL    │  │    Redis    │  │     Celery      │
│   Database      │  │   Broker    │  │    Workers      │
└─────────────────┘  └─────────────┘  └─────────────────┘
```

### Libraries

| Purpose | Library |
|---------|---------|
| Web Framework | Django 5.0 |
| REST API | djangorestframework |
| Auth | djangorestframework-simplejwt |
| Task Queue | Celery + Redis |
| OCR | pytesseract (Tesseract) |
| Image Processing | opencv-python-headless |
| Barcode | pyzbar |
| PDF | WeasyPrint |
| FHIR | fhir.resources |
| ICD-10 | WHO API + local cache |
| **Synthetic Data** | **Faker, PIL, albumentations** |

### Skills to Accelerate Development

| Skill | Purpose | When to Use |
|-------|---------|-------------|
| **VLM** | Vision analysis | Extract zone coordinates, detect template type |
| **pdf** | PDF processing | Convert PDF→image, generate outputs |
| **image-generation** | Create images | Generate test certificates |
| **web-search** | Research | ICD-10 docs, OCR best practices |
| **docx** | Documentation | API docs, user manuals |

**Quick Zone Extraction (Day 1):**
```bash
z-ai vision -p "Extract all field coordinates from this certificate form. Format: field_name|x|y|width|height" -i "./blank.png"
```

**See Also:** `skills_guide.md` for complete skill documentation.

---

## 11. WORKFLOW ORCHESTRATION (6 Principles)

### 1. Plan Mode Default (Priority-Based)

**Enter Plan Mode When:**
- Task has 3+ steps OR architectural decisions
- Task affects multiple files

**Priority Framework:**
```
P0 - BLOCKERS    → Do first, sequentially (setup, models, OCR pipeline)
P1 - CRITICAL    → Do in parallel with subagents (Agent UI, Doctor UI, Anomaly)
P2 - IMPORTANT   → After P1 works (FHIR, Family Portal, PDF)
P3 - ENHANCEMENTS → Polish phase (UI improvements)
```

**Re-Plan Triggers:**
- Task takes > 2x estimated time
- Found unexpected dependency
- Stuck for > 30 minutes
- Requirements changed

### 2. Subagent Strategy (Parallel Execution)

**Use Subagents When:**
- ✅ Independent tasks (Agent UI + Doctor UI simultaneously)
- ✅ Research needed (best OCR approach)
- ✅ Large codebase search
- ✅ Parallel work possible

**Don't Use Subagents When:**
- ❌ Sequential dependency (can't build UI before API)
- ❌ Simple fix (< 10 lines)
- ❌ Need immediate feedback

**Subagent Types:**
| Type | Use For | Example Task |
|------|---------|--------------|
| Research | Information gathering | "Find best Tesseract Arabic config" |
| Code Gen | Building features | "Build Part1Form component" |
| Test | Verification | "Write tests for CIN validation" |

**Parallel Pattern (Week 2 Example):**
```
SUBAGENT A: Agent UI (3 days)
    │
SUBAGENT B: Doctor UI (3 days)    →    Integration (1 day)
    │
SUBAGENT C: Anomaly Detection (2 days)
```

### 3. Self-Improvement Loop
- After ANY correction → Update `lessons.md`
- Review lessons at session start

### 4. Verification Before Done
- Never mark complete without proving it works
- Run tests, check logs, show evidence

### 5. Demand Elegance
- Ask "Is there a more elegant way?"
- Skip for simple fixes

### 6. Autonomous Bug Fixing
- Just fix bugs, don't ask for hand-holding
- Point at logs/errors → resolve them

**See Also:** `plan_mode_guide.md` and `subagent_guide.md` for detailed instructions.

---

## 12. CODING STANDARDS

### Python
```python
# Good
def validate_cin(cin: str) -> tuple[bool, str]:
    """Validate Tunisian CIN format."""
    if len(cin) != 8:
        return False, "CIN must be 8 digits"
    return True, ""
```

### Naming
- Classes: PascalCase (`CertificateTemplate`)
- Functions: snake_case (`validate_cin`)
- Constants: SCREAMING_SNAKE_CASE (`MAX_RETRIES`)

---

## 13. BUILD ORDER

| Week | Days | Focus |
|------|------|-------|
| **Week 1** | 1-2 | Django + Models |
| | 3-4 | OCR Pipeline (Tesseract + Celery) |
| | 5-6 | Template Detection |
| | 7 | Anomaly Detection |
| **Week 2** | 8-10 | Agent UI (Sections 1-3) |
| | 11-12 | Doctor UI (Sections 4-5) |
| | 13-14 | ICD-10 Integration |
| **Week 3** | 15-16 | FHIR Export |
| | 17-18 | Family Portal |
| | 19-20 | PDF Generation |
| **Week 4** | 21-24 | Testing + Polish |
| | 25-26 | Buffer / Fixes |
| **Total** | **26 days** | |

---

## 14. DO NOT

- Never use `from django.contrib.auth.models import User`
- Never hardcode zone coordinates in code
- Never run synchronous OCR in Django view
- Never allow agent to see Section 4/5
- Never store PIN in plaintext
- Never auto-reject anomalies → always route to doctor
- Never delete audit logs

---

> **Tip**: Keep this file updated as project evolves. Use `lessons.md` to track mistakes and patterns.

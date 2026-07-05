# Skills to Accelerate Your Project

> Essential skills and tools to speed up the Death Certificate Processing System development

---

## 1. BUILT-IN SKILLS (Already Available)

These skills are pre-installed and ready to use:

### 📄 PDF Processing (`pdf` skill)

```
┌─────────────────────────────────────────────────────────────────────────────┐
│ PDF SKILL                                                                    │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│ Use For:                                                                     │
│ - Convert uploaded PDF certificates to images                               │
│ - Extract text from scanned PDFs (backup to OCR)                            │
│ - Generate final certificate PDF output                                     │
│ - Fill PDF forms with extracted data                                        │
│                                                                              │
│ How to Use:                                                                  │
│ Skill(command="pdf")                                                         │
│                                                                              │
│ Key Features:                                                                │
│ - pdfplumber for text extraction                                            │
│ - reportlab for PDF generation                                              │
│ - pdf2image for PDF → image conversion                                      │
│                                                                              │
│ Project Integration:                                                         │
│ ┌─────────────────────────────────────────────────────────────────────┐     │
│ │ # In OCR pipeline                                                   │     │
│ │ if uploaded_file.endswith('.pdf'):                                  │     │
│ │     images = convert_from_path(uploaded_file, dpi=300)              │     │
│ │     image = images[0]  # First page                                 │     │
│ └─────────────────────────────────────────────────────────────────────┘     │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

### 🖼️ Image Generation (`image-generation` skill)

```
┌─────────────────────────────────────────────────────────────────────────────┐
│ IMAGE GENERATION SKILL                                                       │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│ Use For:                                                                     │
│ - Generate certificate template backgrounds                                  │
│ - Create sample doctor stamps                                               │
│ - Generate placeholder certificate images                                   │
│ - Create visual zone overlay examples                                       │
│                                                                              │
│ How to Use:                                                                  │
│ Skill(command="image-generation")                                            │
│                                                                              │
│ CLI Usage:                                                                   │
│ z-ai-generate --prompt "Tunisian death certificate form background"         │
│ z-ai-generate --prompt "Doctor signature stamp circular"                     │
│                                                                              │
│ Project Integration:                                                         │
│ ┌─────────────────────────────────────────────────────────────────────┐     │
│ │ # Generate test images for template validation                      │     │
│ │ z-ai-generate -p "blank death certificate form Arabic French"       │     │
│ │              -o "./templates/test_blank.png"                        │     │
│ └─────────────────────────────────────────────────────────────────────┘     │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

### 👁️ Vision / VLM (`VLM` skill)

```
┌─────────────────────────────────────────────────────────────────────────────┐
│ VLM (VISION LANGUAGE MODEL) SKILL                                           │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│ Use For:                                                                     │
│ - Analyze certificate images to detect template type                        │
│ - Extract zone coordinates from blank templates                             │
│ - Validate OCR results against image                                        │
│ - Detect checkbox types (filled squares vs checkmarks)                      │
│                                                                              │
│ How to Use:                                                                  │
│ Skill(command="VLM")                                                         │
│                                                                              │
│ CLI Usage:                                                                   │
│ z-ai vision -p "Analyze this certificate layout" -i "./cert.png"            │
│                                                                              │
│ Project Integration:                                                         │
│ ┌─────────────────────────────────────────────────────────────────────┐     │
│ │ # Detect template type                                              │     │
│ │ z-ai vision -p "What checkbox style? filled squares or checkmarks?" │     │
│ │            -i "./scanned_cert.png"                                  │     │
│ │                                                                     │     │
│ │ # Extract zone coordinates                                          │     │
│ │ z-ai vision -p "Find pixel coordinates of the death date field"    │     │
│ │            -i "./blank_template.png"                                │     │
│ └─────────────────────────────────────────────────────────────────────┘     │
│                                                                              │
│ ⭐ KEY USE CASE:                                                             │
│ Use VLM to automatically measure zone coordinates from your blank PDFs!     │
│                                                                              │
│ z-ai vision -p "List all text fields in this form with their pixel         │
│            coordinates at 300 DPI. Format: field_name, x, y, width,        │
│            height" -i "./blank_certificate.png"                             │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

### 🔍 Web Search (`web-search` skill)

```
┌─────────────────────────────────────────────────────────────────────────────┐
│ WEB SEARCH SKILL                                                             │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│ Use For:                                                                     │
│ - Find ICD-10 code documentation                                            │
│ - Research Tesseract Arabic OCR best practices                              │
│ - Find FHIR Death Certificate profile examples                              │
│ - Research Django RTL Arabic support                                        │
│                                                                              │
│ How to Use:                                                                  │
│ Skill(command="web-search")                                                  │
│                                                                              │
│ Example Searches:                                                            │
│ ┌─────────────────────────────────────────────────────────────────────┐     │
│ │ # ICD-10 research                                                   │     │
│ │ "ICD-10 code for myocardial infarction French"                      │     │
│ │                                                                     │     │
│ │ # OCR research                                                      │     │
│ │ "Tesseract OCR Arabic handwriting best practices 2024"              │     │
│ │                                                                     │     │
│ │ # FHIR research                                                     │     │
│ │ "HL7 FHIR death certificate profile example"                        │     │
│ └─────────────────────────────────────────────────────────────────────┘     │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

### 📝 Document Generation (`docx` skill)

```
┌─────────────────────────────────────────────────────────────────────────────┐
│ DOCX SKILL                                                                   │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│ Use For:                                                                     │
│ - Generate project documentation                                            │
│ - Create API documentation                                                  │
│ - Build user manuals (Arabic + French)                                      │
│                                                                              │
│ How to Use:                                                                  │
│ Skill(command="docx")                                                        │
│                                                                              │
│ Project Integration:                                                         │
│ ┌─────────────────────────────────────────────────────────────────────┐     │
│ │ # Generate API documentation                                        │     │
│ │ Create Word document with all API endpoints documented              │     │
│ └─────────────────────────────────────────────────────────────────────┘     │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 2. CUSTOM SKILLS TO IMPLEMENT

Create these custom skills for your project:

### Skill 1: Zone Coordinate Extractor

```
┌─────────────────────────────────────────────────────────────────────────────┐
│ CUSTOM SKILL: zone-extractor                                                │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│ Purpose: Automatically extract zone coordinates from certificate images     │
│                                                                              │
│ Location: /skills/zone-extractor/                                           │
│                                                                              │
│ Files:                                                                       │
│ - SKILL.md           # Instructions for AI                                  │
│ - scripts/extract.py # Python script                                        │
│ - config/zones.json  # Output coordinates                                   │
│                                                                              │
│ SKILL.md:                                                                    │
│ ┌─────────────────────────────────────────────────────────────────────┐     │
│ │ # Zone Extractor Skill                                              │     │
│ │                                                                     │     │
│ │ Extract field coordinates from certificate images.                  │     │
│ │                                                                     │     │
│ │ Usage:                                                              │     │
│ │ python scripts/extract.py --image ./blank.png --output zones.json   │     │
│ │                                                                     │     │
│ │ Input: Blank certificate image at 300 DPI                           │     │
│ │ Output: JSON with field_name, x, y, width, height                   │     │
│ │                                                                     │     │
│ │ How it works:                                                       │     │
│ │ 1. Use VLM to identify field regions                                │     │
│ │ 2. Convert relative to absolute coordinates                        │     │
│ │ 3. Validate coordinates by rendering test                           │     │
│ └─────────────────────────────────────────────────────────────────────┘     │
│                                                                              │
│ Implementation:                                                              │
│ ```python                                                                    │
│ # scripts/extract.py                                                         │
│ import argparse                                                              │
│ from PIL import Image                                                        │
│ import json                                                                  │
│                                                                              │
│ def extract_zones(image_path, output_path):                                  │
│     # Use VLM to analyze image                                               │
│     # Return zone coordinates                                                │
│     pass                                                                     │
│ ```                                                                          │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

### Skill 2: OCR Confidence Analyzer

```
┌─────────────────────────────────────────────────────────────────────────────┐
│ CUSTOM SKILL: ocr-analyzer                                                  │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│ Purpose: Analyze OCR accuracy and suggest improvements                      │
│                                                                              │
│ Location: /skills/ocr-analyzer/                                             │
│                                                                              │
│ Files:                                                                       │
│ - SKILL.md                                                                   │
│ - scripts/analyze.py                                                         │
│ - scripts/preprocess.py                                                      │
│                                                                              │
│ Capabilities:                                                                │
│ - Test OCR on synthetic data                                                │
│ - Measure per-field accuracy                                                │
│ - Suggest preprocessing improvements                                        │
│ - Generate accuracy report                                                  │
│                                                                              │
│ Usage:                                                                       │
│ ┌─────────────────────────────────────────────────────────────────────┐     │
│ │ # Test OCR pipeline on synthetic data                               │     │
│ │ python scripts/analyze.py \                                         │     │
│ │     --images ./synthetic/images \                                   │     │
│ │     --ground-truth ./synthetic/ground_truth \                       │     │
│ │     --report ./accuracy_report.json                                 │     │
│ │                                                                     │     │
│ │ # Output:                                                           │     │
│ │ {                                                                   │     │
│ │   "overall_accuracy": 0.72,                                         │     │
│ │   "field_accuracy": {                                                │     │
│ │     "full_name": 0.85,                                              │     │
│ │     "date_of_birth": 0.78,                                          │     │
│ │     "cause_a_text": 0.62                                            │     │
│ │   },                                                                │     │
│ │   "recommendations": [                                               │     │
│ │     "Increase padding for cause_a_text zone",                       │     │
│ │     "Add French language pack for dates"                            │     │
│ │   ]                                                                 │     │
│ │ }                                                                   │     │
│ └─────────────────────────────────────────────────────────────────────┘     │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

### Skill 3: Anomaly Test Generator

```
┌─────────────────────────────────────────────────────────────────────────────┐
│ CUSTOM SKILL: anomaly-tester                                                │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│ Purpose: Generate test cases for anomaly detection                          │
│                                                                              │
│ Location: /skills/anomaly-tester/                                           │
│                                                                              │
│ Test Cases Generated:                                                        │
│ ┌─────────────────────────────────────────────────────────────────────┐     │
│ │ # Invalid CIN                                                       │     │
│ │ {"applicant_cin": "1234567"}   # 7 digits - should fail            │     │
│ │ {"applicant_cin": "12345678A"} # Has letter - should fail          │     │
│ │                                                                     │     │
│ │ # Invalid Date                                                      │     │
│ │ {"death_date": "32/13/2024"}  # Impossible date                    │     │
│ │ {"death_date": "01/01/2050"}  # Future date                        │     │
│ │                                                                     │     │
│ │ # Impossible Age                                                    │     │
│ │ {"date_of_birth": "01/01/2020", "death_date": "01/01/2024"}        │     │
│ │ # Age = 4, but profession = "متقاعد" (retired)                      │     │
│ │                                                                     │     │
│ │ # Causality Chain Error                                             │     │
│ │ {"cause_a_duration": "5 years", "cause_b_duration": "2 years"}      │     │
│ │ # Immediate cause longer than underlying - anomaly                  │     │
│ └─────────────────────────────────────────────────────────────────────┘     │
│                                                                              │
│ Usage:                                                                       │
│ python scripts/generate_tests.py --output ./tests/anomaly_cases.json        │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

### Skill 4: RTL Component Generator

```
┌─────────────────────────────────────────────────────────────────────────────┐
│ CUSTOM SKILL: rtl-components                                                │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│ Purpose: Generate RTL-ready React components                                │
│                                                                              │
│ Location: /skills/rtl-components/                                           │
│                                                                              │
│ Template Components:                                                         │
│ ┌─────────────────────────────────────────────────────────────────────┐     │
│ │ # RTLInput.tsx                                                      │     │
│ │ export function RTLInput({ label, value, onChange, dir }) {         │     │
│ │   return (                                                          │     │
│ │     <div className="flex flex-col" dir={dir || 'rtl'}>              │     │
│ │       <label className="text-sm mb-1">{label}</label>               │     │
│ │       <input                                                         │     │
│ │         value={value}                                                │     │
│ │         onChange={onChange}                                          │     │
│ │         className="border rounded p-2 text-right"                    │     │
│ │       />                                                             │     │
│ │     </div>                                                           │     │
│ │   );                                                                 │     │
│ │ }                                                                    │     │
│ │                                                                      │     │
│ │ # RTLForm.tsx                                                        │     │
│ │ # RTLSelect.tsx                                                      │     │
│ │ # RTLDateInput.tsx                                                   │     │
│ │ # RTLCheckbox.tsx                                                    │     │
│ └─────────────────────────────────────────────────────────────────────┘     │
│                                                                              │
│ Usage:                                                                       │
│ Skill(command="rtl-components")                                              │
│ "Generate RTL Arabic form component for [field names]"                       │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 3. SKILL PRIORITY FOR YOUR PROJECT

### Phase 1: Setup (Use These First)

| Skill | When to Use | Priority |
|-------|-------------|----------|
| **VLM** | Extract zone coordinates from blank PDFs | P0 - Day 1 |
| **pdf** | Convert PDF certificates to images | P0 - Day 1 |
| **image-generation** | Generate test certificate images | P0 - Day 2 |
| **web-search** | Research Tesseract Arabic OCR | P0 - Day 2 |

### Phase 2: Development (Use During Build)

| Skill | When to Use | Priority |
|-------|-------------|----------|
| **VLM** | Validate template detection | P1 - Week 2 |
| **web-search** | Find ICD-10 API docs | P1 - Week 2 |
| **docx** | Generate API documentation | P2 - Week 3 |

### Phase 3: Testing (Use for QA)

| Skill | When to Use | Priority |
|-------|-------------|----------|
| **VLM** | Verify OCR results visually | P1 - Week 2 |
| **pdf** | Generate test PDF outputs | P2 - Week 3 |

---

## 4. QUICK START: EXTRACT ZONE COORDINATES

Use VLM skill NOW to extract coordinates from your blank certificates:

```bash
# Step 1: Convert your blank PDF to PNG
pdf2image your_blank.pdf your_blank.png

# Step 2: Use VLM to extract coordinates
z-ai vision \
  -p "Analyze this Tunisian death certificate form. List all text input fields with their pixel coordinates (x, y, width, height) at 300 DPI. Format each line as: field_name|x|y|width|height. Include all fields: barcode, death_date, death_time, full_name, date_of_birth, place_of_birth, gender checkboxes, profession, marital_status, nationality, doctor_council_id, applicant_name, applicant_cin, cause_a_text, cause_b_text, cause_c_text, cause_d_text, etc." \
  -i "./your_blank.png" \
  -o ./zones_output.json
```

This will give you accurate coordinates for your template_zones.json!

---

## 5. SKILL INTEGRATION CHECKLIST

```markdown
## Skills to Activate

### Immediate (This Week)
- [ ] VLM skill for zone extraction
- [ ] PDF skill for image conversion
- [ ] image-generation for test data

### During Development
- [ ] web-search for research
- [ ] VLM for template detection validation

### Before Launch
- [ ] docx for documentation
- [ ] pdf for PDF generation

### Custom Skills to Build
- [ ] zone-extractor (Day 1)
- [ ] ocr-analyzer (Week 2)
- [ ] anomaly-tester (Week 2)
- [ ] rtl-components (Week 2)
```

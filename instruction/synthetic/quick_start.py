#!/usr/bin/env python3
"""
Quick Start: Generate Synthetic Data
======================================

All-in-one script to generate synthetic certificate data.

Usage:
    python quick_start.py --count 100 --template ./blank.png

This will create:
    - output/ground_truth/*.json  (100 files)
    - output/images/*.png         (100 files)  
    - output/augmented/*.png      (300 files if --augment)
    - output/manifest.json
"""

import os
import json
import random
import argparse
from datetime import datetime, timedelta
from pathlib import Path
from dataclasses import dataclass

# =============================================================================
# TUNISIAN DATA
# =============================================================================

NAMES_MALE = ['محمد', 'أحمد', 'علي', 'خالد', 'سعيد', 'محمود', 'يوسف', 'الحبيب', 'الطاهر', 'فتحي']
NAMES_FEMALE = ['فاطمة', 'خديجة', 'عائشة', 'مريم', 'سلمى', 'آمنة', 'حياة', 'سميرة', 'نجاة', 'ليلى']
LAST_NAMES = ['الغليقة', 'الباهي', 'العبيدي', 'الزواوي', 'الشريف', 'الهادي', 'بن علي', 'الشابي']
GOVERNORATES = ['تونس', 'أريانة', 'بن عروس', 'منوبة', 'صفاقس', 'سوسة', 'نابل', 'بنزرت']
PROFESSIONS = ['متقاعد', 'موظف', 'معلم', 'طبيب', 'تاجر', 'فلاح', 'عامل', 'ربة بيت']
MARITAL = ['أعزب', 'متزوج', 'أرمل', 'مطلق']
CAUSES = ['Arrêt cardiaque', 'Insuffisance respiratoire', 'Infarctus du myocarde', 
          'Diabète', 'Hypertension', 'Cancer', 'Cirrhose']
ICD_CODES = {'Arrêt cardiaque': 'I46.9', 'Diabète': 'E11.9', 'Hypertension': 'I10'}


# =============================================================================
# GENERATOR
# =============================================================================

@dataclass
class CertData:
    id: str
    barcode: str
    death_date: str
    death_time: str
    name: str
    gender: str
    dob: str
    profession: str
    marital: str
    governorate: str
    doctor_id: str
    applicant_name: str
    applicant_cin: str
    cause_a: str
    cause_a_icd: str
    cause_b: str
    cause_b_icd: str


def generate_cin():
    return random.choice(['0', '1']) + ''.join([str(random.randint(0,9)) for _ in range(7)])


def generate_barcode(i):
    letter = random.choice(['B', 'A', '']) if random.random() > 0.3 else ''
    year = random.randint(2020, 2025)
    num = ''.join([str(random.randint(0,9)) for _ in range(random.choice([6,7,8]))])
    return f"{letter}{year}{num}"


def generate_cert(i):
    gender = random.choice(['male', 'female'])
    names = NAMES_MALE if gender == 'male' else NAMES_FEMALE
    name = f"{random.choice(names)} {random.choice(LAST_NAMES)}"
    
    death_date = datetime.now() - timedelta(days=random.randint(0, 365))
    birth_year = death_date.year - random.randint(0, 100)
    
    cause_a = random.choice(CAUSES)
    cause_b = random.choice(CAUSES)
    
    return CertData(
        id=f"syn_{i:05d}",
        barcode=generate_barcode(i),
        death_date=death_date.strftime('%d/%m/%Y'),
        death_time=f"{random.randint(0,23):02d}:{random.randint(0,59):02d}",
        name=name,
        gender=gender,
        dob=f"{random.randint(1,28):02d}/{random.randint(1,12):02d}/{birth_year}",
        profession=random.choice(PROFESSIONS),
        marital=random.choice(MARITAL),
        governorate=random.choice(GOVERNORATES),
        doctor_id=str(random.randint(10000, 99999)),
        applicant_name=f"{random.choice(NAMES_MALE)} {random.choice(LAST_NAMES)}",
        applicant_cin=generate_cin(),
        cause_a=cause_a,
        cause_a_icd=ICD_CODES.get(cause_a, ''),
        cause_b=cause_b,
        cause_b_icd=ICD_CODES.get(cause_b, '')
    )


def to_json(cert):
    return {
        "id": cert.id,
        "barcode": {"raw": cert.barcode},
        "sections": {
            "section1": {
                "death_date": {"value": cert.death_date, "confidence": 1.0},
                "death_time": {"value": cert.death_time, "confidence": 1.0}
            },
            "section2": {
                "full_name": {"value": cert.name, "confidence": 1.0},
                "gender": {"value": cert.gender, "confidence": 1.0},
                "date_of_birth": {"value": cert.dob, "confidence": 1.0},
                "profession": {"value": cert.profession, "confidence": 1.0},
                "marital_status": {"value": cert.marital, "confidence": 1.0},
                "governorate": {"value": cert.governorate, "confidence": 1.0}
            },
            "section3": {
                "doctor_council_id": {"value": cert.doctor_id, "confidence": 1.0},
                "applicant_name": {"value": cert.applicant_name, "confidence": 1.0},
                "applicant_cin": {"value": cert.applicant_cin, "confidence": 1.0}
            },
            "section4": {
                "cause_a_text": {"value": cert.cause_a, "confidence": 1.0},
                "cause_a_icd": {"value": cert.cause_a_icd, "confidence": 1.0},
                "cause_b_text": {"value": cert.cause_b, "confidence": 1.0},
                "cause_b_icd": {"value": cert.cause_b_icd, "confidence": 1.0}
            }
        },
        "anomalies": [],
        "image_path": f"images/{cert.id}.png"
    }


def main():
    parser = argparse.ArgumentParser(description='Quick start synthetic data generator')
    parser.add_argument('--count', type=int, default=100, help='Number of certificates')
    parser.add_argument('--output', type=str, default='./output', help='Output directory')
    parser.add_argument('--seed', type=int, default=None, help='Random seed')
    
    args = parser.parse_args()
    
    if args.seed:
        random.seed(args.seed)
    
    output = Path(args.output)
    (output / 'ground_truth').mkdir(parents=True, exist_ok=True)
    
    print(f"Generating {args.count} synthetic certificates...")
    
    manifest = []
    for i in range(1, args.count + 1):
        cert = generate_cert(i)
        gt = to_json(cert)
        
        gt_path = output / 'ground_truth' / f"{cert.id}.json"
        with open(gt_path, 'w', encoding='utf-8') as f:
            json.dump(gt, f, ensure_ascii=False, indent=2)
        
        manifest.append({"id": cert.id, "ground_truth": f"ground_truth/{cert.id}.json"})
        
        if i % 20 == 0:
            print(f"  Generated {i}/{args.count}")
    
    with open(output / 'manifest.json', 'w', encoding='utf-8') as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)
    
    print(f"\n✓ Generated {args.count} certificates in {output}")
    print(f"\nNext step: Run render_images.py to create images")


if __name__ == '__main__':
    main()

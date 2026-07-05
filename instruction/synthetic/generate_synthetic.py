"""
Synthetic Data Generator for Tunisian Death Certificates
=========================================================

Generates realistic synthetic death certificate data with ground truth JSON.

Usage:
    python generate_synthetic.py --count 100 --template format-v1 --output-dir ./output
"""

import os
import json
import random
import argparse
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass, asdict

import numpy as np


# =============================================================================
# TUNISIAN DATA (Custom - not in standard Faker)
# =============================================================================

# Arabic Names
ARABIC_FIRST_NAMES_MALE = [
    'محمد', 'أحمد', 'علي', 'خالد', 'سعيد', 'محمود', 'يوسف', 'عبدالله',
    'الحبيب', 'الطاهر', 'الصادق', 'البشير', 'الهادي', 'المنجي', 'فتحي',
    'سمير', 'كريم', 'نبيل', 'عصام', 'رضا', 'توفيق', 'مصطفى', 'عبد الكريم',
    'حاتم', 'عماد', 'نصر', 'باسم', 'طارق', 'عادل', 'وليد', 'غازي'
]

ARABIC_FIRST_NAMES_FEMALE = [
    'فاطمة', 'خديجة', 'عائشة', 'مريم', 'سلمى', 'آمنة', 'حياة', 'سميرة',
    'نجاة', 'ليلى', 'سناء', 'هدى', 'نورة', 'كريمة', 'صباح', 'سعاد',
    'منى', 'رانا', 'هناء', 'دنيا', 'أمينة', 'سحر', 'لمياء', 'زينب'
]

ARABIC_LAST_NAMES = [
    'الغليقة', 'الباهي', 'العبيدي', 'الزواوي', 'الشريف', 'الهادي',
    'بن علي', 'بن محمد', 'الشابي', 'المقدم', 'العروسي', 'القاسمي',
    'المصري', 'التونسي', 'البحراوي', 'المنصوري', 'الحمروني', 'الجيلاني',
    'الصياد', 'الطيب', 'البراوي', 'الدغري', 'الفيتوري', 'الميار'
]

# Tunisian Locations
GOVERNORATES = {
    'تونس': 'Tunis', 'أريانة': 'Ariana', 'بن عروس': 'Ben Arous', 'منوبة': 'Manouba',
    'صفاقس': 'Sfax', 'سوسة': 'Sousse', 'المنستير': 'Monastir', 'نابل': 'Nabeul',
    'بنزرت': 'Bizerte', 'قابس': 'Gabès', 'مدنين': 'Médenine', 'المهدية': 'Mahdia',
}

DELEGATIONS = {
    'تونس': ['تونس', 'القرجاني', 'البحيرة', 'سيدي حسين', 'العمران'],
    'أريانة': ['أريانة', 'الدهماني', 'الهدار', 'رأس الجبل'],
    'بن عروس': ['بن عروس', 'حمام الأنف', 'الرقة', 'الزهراء'],
    'منوبة': ['منوبة', 'جديدات', 'طبربة', 'المرناقية'],
    'صفاقس': ['صفاقس', 'المحرس', 'القصر', 'العامرة'],
    'سوسة': ['سوسة', 'القلعة الصغيرة', 'الحامة'],
    'نابل': ['نابل', 'حمامات', 'المرسى', 'قربص'],
}

# Professions
PROFESSIONS = [
    ('متقاعد', 'Retraité'), ('موظف', 'Fonctionnaire'), ('معلم', 'Enseignant'),
    ('طبيب', 'Médecin'), ('مهندس', 'Ingénieur'), ('تاجر', 'Commerçant'),
    ('فلاح', 'Agriculteur'), ('عامل', 'Ouvrier'), ('حرفي', 'Artisan'),
    ('طالب', 'Étudiant'), ('ربة بيت', 'Femme au foyer'), ('عاطل عن العمل', 'Sans emploi'),
]

MARITAL_STATUS = [
    ('أعزب', 'Célibataire'), ('متزوج', 'Marié'), ('أرمل', 'Veuf'), ('مطلق', 'Divorcé'),
]

NATIONALITIES = [
    ('تونسية', 'Tunisienne'), ('جزائرية', 'Algérienne'), ('ليبية', 'Libyenne'),
    ('مصرية', 'Égyptienne'), ('مغربية', 'Marocaine'), ('فرنسية', 'Française'),
]

# Causes of Death (French - as written by doctors)
CAUSES_IMMEDIATE = [
    'Arrêt cardiaque', 'Insuffisance respiratoire aiguë', 'Infarctus du myocarde',
    'Choc septique', 'Hémorragie cérébrale', 'Embolie pulmonaire',
    'Insuffisance cardiaque', 'Pneumonie', 'Arrêt respiratoire',
]

CAUSES_UNDERLYING = [
    'Diabète de type 2', 'Hypertension artérielle', 'Insuffisance rénale chronique',
    'Cancer du poumon', 'Maladie d\'Alzheimer', 'Cirrhose hépatique',
    'Bronchopneumopathie chronique', 'Cardiopathie ischémique',
]

CAUSES_CONTRIBUTING = [
    'Tabagisme chronique', 'Obésité', 'Sédentarité', 'Alcoolisme chronique',
]

# ICD-10 Codes
ICD10_CODES = {
    'Arrêt cardiaque': 'I46.9', 'Insuffisance respiratoire aiguë': 'J96.0',
    'Infarctus du myocarde': 'I21.9', 'Choc septique': 'A41.9',
    'Hémorragie cérébrale': 'I61.9', 'Embolie pulmonaire': 'I26.9',
    'Diabète de type 2': 'E11.9', 'Hypertension artérielle': 'I10',
    'Insuffisance rénale chronique': 'N18.9', 'Cancer du poumon': 'C34.9',
    'Maladie d\'Alzheimer': 'G30.9', 'Cirrhose hépatique': 'K74.6',
}


# =============================================================================
# CERTIFICATE DATA CLASS
# =============================================================================

@dataclass
class CertificateData:
    """Holds all data for a single certificate."""
    id: str
    template: str
    barcode_raw: str
    barcode_letter: Optional[str]
    barcode_year: str
    barcode_number: str
    death_date: str
    death_time: str
    burial_restriction: bool
    closed_coffin: bool
    issue_place: str
    issue_date: str
    issue_time: str
    local_community: str
    delegation: str
    governorate: str
    date_of_birth: str
    place_of_birth: str
    full_name: str
    first_name: str
    last_name: str
    gender: str
    profession: str
    marital_status: str
    nationality: str
    death_local_community: str
    death_delegation: str
    death_governorate: str
    doctor_council_id: str
    doctor_workplace: str
    was_treating_physician: bool
    applicant_name: str
    applicant_cin: str
    applicant_relationship: str
    cause_a_text: str
    cause_a_icd: str
    cause_a_duration_days: Optional[int]
    cause_a_duration_months: Optional[int]
    cause_a_duration_years: Optional[int]
    cause_b_text: str
    cause_b_icd: str
    cause_b_duration_days: Optional[int]
    cause_b_duration_months: Optional[int]
    cause_b_duration_years: Optional[int]
    cause_c_text: str
    cause_c_icd: str
    cause_d_text: str
    cause_d_icd: str
    contributing_factors: str
    pregnancy_related: bool
    pregnancy_interval: str
    accident_description: str
    work_accident: str
    autopsy_performed: str
    place_of_death: str


# =============================================================================
# DATA GENERATOR CLASS
# =============================================================================

class TunisianDataGenerator:
    """Generates realistic Tunisian death certificate data."""
    
    def __init__(self, seed: Optional[int] = None):
        if seed:
            random.seed(seed)
            np.random.seed(seed)
        self.current_year = datetime.now().year
    
    def generate_barcode(self, cert_id: int) -> Tuple[str, Optional[str], str, str]:
        """Generate barcode: [Letter?][Year][6-9 digits]"""
        include_letter = random.random() > 0.3
        letter = random.choice(['B', 'A', 'C', 'D']) if include_letter else None
        year = str(random.randint(self.current_year - 5, self.current_year))
        num_digits = random.choice([6, 7, 8, 9])
        number = ''.join([str(random.randint(0, 9)) for _ in range(num_digits)])
        raw = f"{letter}{year}{number}" if letter else f"{year}{number}"
        return raw, letter, year, number
    
    def generate_name(self, gender: str) -> Tuple[str, str, str]:
        """Generate Arabic name."""
        names = ARABIC_FIRST_NAMES_MALE if gender == 'male' else ARABIC_FIRST_NAMES_FEMALE
        first_name = random.choice(names)
        last_name = random.choice(ARABIC_LAST_NAMES)
        return f"{first_name} {last_name}", first_name, last_name
    
    def generate_cin(self) -> str:
        """Generate valid Tunisian CIN (8 digits)."""
        first_digit = random.choice(['0', '1'])
        remaining = ''.join([str(random.randint(0, 9)) for _ in range(7)])
        return first_digit + remaining
    
    def generate_date_of_birth(self, death_date: datetime) -> datetime:
        """Generate date of birth (age 0-120)."""
        age = random.randint(0, 120)
        birth_year = death_date.year - age
        birth_month = random.randint(1, 12)
        birth_day = random.randint(1, 28)
        try:
            return datetime(birth_year, birth_month, birth_day)
        except ValueError:
            return datetime(birth_year, 1, 1)
    
    def generate_death_date(self) -> datetime:
        """Generate death date within past 2 years."""
        days_ago = random.randint(0, 730)
        return datetime.now() - timedelta(days=days_ago)
    
    def generate_location(self) -> Tuple[str, str, str]:
        """Generate location."""
        governorate = random.choice(list(GOVERNORATES.keys()))
        delegation = random.choice(DELEGATIONS.get(governorate, [governorate]))
        return delegation, delegation, governorate
    
    def generate_duration(self) -> Tuple[Optional[int], Optional[int], Optional[int]]:
        """Generate duration."""
        format_choice = random.choice(['days', 'months', 'years', 'mixed'])
        if format_choice == 'days':
            return random.randint(1, 30), None, None
        elif format_choice == 'months':
            return None, random.randint(1, 12), None
        elif format_choice == 'years':
            return None, None, random.randint(1, 20)
        else:
            days = random.randint(0, 30) if random.random() > 0.5 else None
            months = random.randint(0, 12) if random.random() > 0.5 else None
            years = random.randint(0, 15) if random.random() > 0.3 else None
            return days, months, years
    
    def generate_certificate(self, cert_id: int, template: str = 'format-v1') -> CertificateData:
        """Generate complete certificate data."""
        gender = random.choice(['male', 'female'])
        death_date = self.generate_death_date()
        birth_date = self.generate_date_of_birth(death_date)
        full_name, first_name, last_name = self.generate_name(gender)
        community, delegation, governorate = self.generate_location()
        death_community, death_delegation, death_governorate = self.generate_location()
        barcode_raw, barcode_letter, barcode_year, barcode_number = self.generate_barcode(cert_id)
        
        applicant_gender = random.choice(['male', 'female'])
        applicant_full_name, _, _ = self.generate_name(applicant_gender)
        applicant_relationship = random.choice(['ابن', 'ابنة', 'أخ', 'أخت', 'زوج', 'زوجة'])
        
        cause_a = random.choice(CAUSES_IMMEDIATE)
        cause_b = random.choice(CAUSES_UNDERLYING)
        cause_c = random.choice(CAUSES_UNDERLYING) if random.random() > 0.4 else ''
        cause_d = random.choice(CAUSES_UNDERLYING) if random.random() > 0.7 else ''
        
        a_days, a_months, a_years = self.generate_duration()
        b_days, b_months, b_years = self.generate_duration()
        
        return CertificateData(
            id=f"syn_{cert_id:05d}", template=template,
            barcode_raw=barcode_raw, barcode_letter=barcode_letter,
            barcode_year=barcode_year, barcode_number=barcode_number,
            death_date=death_date.strftime('%d/%m/%Y'),
            death_time=f"{random.randint(0, 23):02d}:{random.randint(0, 59):02d}",
            burial_restriction=random.random() > 0.9,
            closed_coffin=random.random() > 0.95,
            issue_place=random.choice(list(GOVERNORATES.keys())),
            issue_date=(death_date + timedelta(days=random.randint(1, 3))).strftime('%d/%m/%Y'),
            issue_time=f"{random.randint(8, 17):02d}:{random.randint(0, 59):02d}",
            local_community=community, delegation=delegation, governorate=governorate,
            date_of_birth=birth_date.strftime('%d/%m/%Y'),
            place_of_birth=random.choice(list(GOVERNORATES.keys())),
            full_name=full_name, first_name=first_name, last_name=last_name,
            gender=gender,
            profession=random.choice(PROFESSIONS)[0],
            marital_status=random.choice(MARITAL_STATUS)[0],
            nationality=random.choice(NATIONALITIES)[0],
            death_local_community=death_community,
            death_delegation=death_delegation,
            death_governorate=death_governorate,
            doctor_council_id=str(random.randint(10000, 99999)),
            doctor_workplace=random.choice(['المستشفى الجامعي تونس', 'المستشفى الجهوي صفاقس']),
            was_treating_physician=random.random() > 0.5,
            applicant_name=applicant_full_name,
            applicant_cin=self.generate_cin(),
            applicant_relationship=applicant_relationship,
            cause_a_text=cause_a, cause_a_icd=ICD10_CODES.get(cause_a, ''),
            cause_a_duration_days=a_days, cause_a_duration_months=a_months, cause_a_duration_years=a_years,
            cause_b_text=cause_b, cause_b_icd=ICD10_CODES.get(cause_b, ''),
            cause_b_duration_days=b_days, cause_b_duration_months=b_months, cause_b_duration_years=b_years,
            cause_c_text=cause_c, cause_c_icd=ICD10_CODES.get(cause_c, '') if cause_c else '',
            cause_d_text=cause_d, cause_d_icd=ICD10_CODES.get(cause_d, '') if cause_d else '',
            contributing_factors=random.choice(CAUSES_CONTRIBUTING) if random.random() > 0.6 else '',
            pregnancy_related=False if gender == 'male' else random.random() > 0.95,
            pregnancy_interval='', accident_description='',
            work_accident=random.choice(['نعم', 'لا', 'غير واضح']),
            autopsy_performed=random.choice(['لا', 'نعم متوفرة', 'نعم غير متوفرة']),
            place_of_death=random.choice(['المنزل', 'مستشفى', 'مؤسسة إيواء', 'طريق عام']),
        )
    
    def to_ground_truth(self, cert: CertificateData) -> Dict:
        """Convert to ground truth JSON format."""
        return {
            "id": cert.id, "template": cert.template,
            "barcode": {"raw": cert.barcode_raw, "letter": cert.barcode_letter,
                       "year": cert.barcode_year, "number": cert.barcode_number},
            "sections": {
                "section1": {
                    "death_date": {"value": cert.death_date, "confidence": 1.0},
                    "death_time": {"value": cert.death_time, "confidence": 1.0},
                    "burial_restriction": {"value": cert.burial_restriction, "confidence": 1.0},
                    "closed_coffin": {"value": cert.closed_coffin, "confidence": 1.0},
                },
                "section2": {
                    "full_name": {"value": cert.full_name, "confidence": 1.0},
                    "first_name": {"value": cert.first_name, "confidence": 1.0},
                    "last_name": {"value": cert.last_name, "confidence": 1.0},
                    "gender": {"value": cert.gender, "confidence": 1.0},
                    "date_of_birth": {"value": cert.date_of_birth, "confidence": 1.0},
                    "profession": {"value": cert.profession, "confidence": 1.0},
                    "marital_status": {"value": cert.marital_status, "confidence": 1.0},
                    "nationality": {"value": cert.nationality, "confidence": 1.0},
                    "local_community": {"value": cert.local_community, "confidence": 1.0},
                    "delegation": {"value": cert.delegation, "confidence": 1.0},
                    "governorate": {"value": cert.governorate, "confidence": 1.0},
                },
                "section3": {
                    "doctor_council_id": {"value": cert.doctor_council_id, "confidence": 1.0},
                    "doctor_workplace": {"value": cert.doctor_workplace, "confidence": 1.0},
                    "was_treating_physician": {"value": cert.was_treating_physician, "confidence": 1.0},
                    "applicant_name": {"value": cert.applicant_name, "confidence": 1.0},
                    "applicant_cin": {"value": cert.applicant_cin, "confidence": 1.0},
                },
                "section4": {
                    "cause_a_text": {"value": cert.cause_a_text, "confidence": 1.0},
                    "cause_a_icd": {"value": cert.cause_a_icd, "confidence": 1.0},
                    "cause_a_duration": {"days": cert.cause_a_duration_days, 
                                        "months": cert.cause_a_duration_months,
                                        "years": cert.cause_a_duration_years},
                    "cause_b_text": {"value": cert.cause_b_text, "confidence": 1.0},
                    "cause_b_icd": {"value": cert.cause_b_icd, "confidence": 1.0},
                    "cause_c_text": {"value": cert.cause_c_text, "confidence": 1.0},
                    "cause_d_text": {"value": cert.cause_d_text, "confidence": 1.0},
                    "contributing_factors": {"value": cert.contributing_factors, "confidence": 1.0},
                },
                "section5": {
                    "pregnancy_related": {"value": cert.pregnancy_related, "confidence": 1.0},
                    "work_accident": {"value": cert.work_accident, "confidence": 1.0},
                    "autopsy_performed": {"value": cert.autopsy_performed, "confidence": 1.0},
                    "place_of_death": {"value": cert.place_of_death, "confidence": 1.0},
                }
            },
            "anomalies": [],
            "image_path": f"images/{cert.id}.png"
        }


def main():
    parser = argparse.ArgumentParser(description='Generate synthetic death certificate data')
    parser.add_argument('--count', type=int, default=100, help='Number of certificates')
    parser.add_argument('--output-dir', type=str, default='./output', help='Output directory')
    parser.add_argument('--template', type=str, default='format-v1', 
                       choices=['format-v1', 'format-v2', 'all'])
    parser.add_argument('--seed', type=int, default=None, help='Random seed')
    
    args = parser.parse_args()
    
    output_dir = Path(args.output_dir)
    (output_dir / 'ground_truth').mkdir(parents=True, exist_ok=True)
    
    generator = TunisianDataGenerator(seed=args.seed)
    
    print(f"Generating {args.count} synthetic certificates...")
    
    manifest = []
    for i in range(1, args.count + 1):
        template = args.template if args.template != 'all' else random.choice(['format-v1', 'format-v2'])
        cert_data = generator.generate_certificate(i, template)
        ground_truth = generator.to_ground_truth(cert_data)
        
        gt_path = output_dir / 'ground_truth' / f"{cert_data.id}.json"
        with open(gt_path, 'w', encoding='utf-8') as f:
            json.dump(ground_truth, f, ensure_ascii=False, indent=2)
        
        manifest.append({'id': cert_data.id, 'template': cert_data.template,
                        'ground_truth': f"ground_truth/{cert_data.id}.json"})
        
        if i % 10 == 0:
            print(f"  Generated {i}/{args.count}")
    
    with open(output_dir / 'manifest.json', 'w', encoding='utf-8') as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)
    
    print(f"\n✓ Generated {args.count} certificates")
    print(f"✓ Saved to {output_dir}")


if __name__ == '__main__':
    main()

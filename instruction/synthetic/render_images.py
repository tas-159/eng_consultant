"""
Render Synthetic Certificate Images
====================================

Renders synthetic certificate images by drawing text on blank templates.

Usage:
    python render_images.py --input ./output --template ./templates/blank_v1.png
"""

import os
import json
import random
import argparse
from pathlib import Path
from typing import Dict, Tuple, Optional

import numpy as np
from PIL import Image, ImageDraw, ImageFont


# =============================================================================
# ZONE COORDINATES FOR TEMPLATES
# =============================================================================

# Format 1 zones (coordinates at 300 DPI)
# These need to be adjusted based on your actual blank template
TEMPLATE_V1_ZONES = {
    # Header
    'barcode': {'x': 100, 'y': 80, 'w': 400, 'h': 50},
    'serial_number': {'x': 100, 'y': 140, 'w': 300, 'h': 40},
    
    # Section 1 - Main Declaration
    'death_date': {'x': 600, 'y': 200, 'w': 200, 'h': 35},
    'death_time': {'x': 850, 'y': 200, 'w': 150, 'h': 35},
    'issue_place': {'x': 400, 'y': 280, 'w': 300, 'h': 35},
    'issue_date': {'x': 750, 'y': 280, 'w': 200, 'h': 35},
    
    # Section 2 - Deceased Identity
    'local_community': {'x': 350, 'y': 380, 'w': 300, 'h': 35},
    'delegation': {'x': 350, 'y': 420, 'w': 300, 'h': 35},
    'governorate': {'x': 350, 'y': 460, 'w': 300, 'h': 35},
    'date_of_birth': {'x': 350, 'y': 500, 'w': 200, 'h': 35},
    'place_of_birth': {'x': 350, 'y': 540, 'w': 300, 'h': 35},
    'full_name': {'x': 350, 'y': 580, 'w': 400, 'h': 35},
    'gender_male': {'x': 850, 'y': 580, 'w': 30, 'h': 30},
    'gender_female': {'x': 900, 'y': 580, 'w': 30, 'h': 30},
    'profession': {'x': 350, 'y': 620, 'w': 300, 'h': 35},
    'marital_status': {'x': 350, 'y': 660, 'w': 200, 'h': 35},
    'nationality': {'x': 350, 'y': 700, 'w': 200, 'h': 35},
    
    # Section 3 - Physician & Applicant
    'doctor_council_id': {'x': 400, 'y': 800, 'w': 200, 'h': 35},
    'doctor_workplace': {'x': 400, 'y': 840, 'w': 400, 'h': 35},
    'applicant_name': {'x': 400, 'y': 880, 'w': 400, 'h': 35},
    'applicant_cin': {'x': 400, 'y': 920, 'w': 200, 'h': 35},
    
    # Section 4 - Causes of Death
    'cause_a_text': {'x': 400, 'y': 1050, 'w': 500, 'h': 40},
    'cause_a_duration': {'x': 150, 'y': 1050, 'w': 150, 'h': 40},
    'cause_b_text': {'x': 400, 'y': 1100, 'w': 500, 'h': 40},
    'cause_b_duration': {'x': 150, 'y': 1100, 'w': 150, 'h': 40},
    'cause_c_text': {'x': 400, 'y': 1150, 'w': 500, 'h': 40},
    'cause_d_text': {'x': 400, 'y': 1200, 'w': 500, 'h': 40},
    'contributing_factors': {'x': 200, 'y': 1280, 'w': 700, 'h': 50},
    
    # Section 5 - Additional Info
    'work_accident_yes': {'x': 300, 'y': 1400, 'w': 30, 'h': 30},
    'work_accident_no': {'x': 400, 'y': 1400, 'w': 30, 'h': 30},
    'autopsy_no': {'x': 300, 'y': 1450, 'w': 30, 'h': 30},
    'autopsy_yes': {'x': 400, 'y': 1450, 'w': 30, 'h': 30},
    'place_of_death': {'x': 400, 'y': 1500, 'w': 300, 'h': 35},
}

TEMPLATE_V2_ZONES = {
    # Similar structure with different coordinates for format 2
    # Adjust these based on your actual blank template
    'barcode': {'x': 100, 'y': 80, 'w': 400, 'h': 50},
    'serial_number': {'x': 100, 'y': 140, 'w': 300, 'h': 40},
    'death_date': {'x': 600, 'y': 200, 'w': 200, 'h': 35},
    'death_time': {'x': 850, 'y': 200, 'w': 150, 'h': 35},
    # ... add all zones for format 2
}


# =============================================================================
# FONT CONFIGURATION
# =============================================================================

class FontConfig:
    """Configuration for handwriting-style fonts."""
    
    def __init__(self, fonts_dir: str = './fonts'):
        self.fonts_dir = Path(fonts_dir)
        
        # Default fonts (system fonts as fallback)
        self.arabic_fonts = [
            '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',  # Fallback
        ]
        self.french_fonts = [
            '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',
        ]
        self.number_fonts = [
            '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',
        ]
    
    def get_font(self, text_type: str, size: int = 20) -> ImageFont.FreeTypeFont:
        """Get appropriate font for text type."""
        if text_type == 'arabic':
            font_path = random.choice(self.arabic_fonts)
        elif text_type == 'french':
            font_path = random.choice(self.french_fonts)
        else:
            font_path = random.choice(self.number_fonts)
        
        try:
            return ImageFont.truetype(font_path, size)
        except:
            return ImageFont.load_default()
    
    def get_color(self) -> Tuple[int, int, int]:
        """Get handwriting color (dark blue/black variations)."""
        r = random.randint(10, 50)
        g = random.randint(10, 50)
        b = random.randint(20, 60)
        return (r, g, b)


# =============================================================================
# IMAGE RENDERER
# =============================================================================

class CertificateRenderer:
    """Renders synthetic certificate images."""
    
    def __init__(self, template_path: str, zones: Dict):
        self.template_path = Path(template_path)
        self.zones = zones
        self.font_config = FontConfig()
    
    def detect_text_type(self, text: str) -> str:
        """Detect if text is Arabic, French, or numbers."""
        if not text:
            return 'number'
        
        arabic_chars = sum(1 for c in text if '\u0600' <= c <= '\u06FF')
        total_chars = len([c for c in text if c.isalpha()])
        
        if total_chars > 0 and arabic_chars / total_chars > 0.5:
            return 'arabic'
        elif any(c.isalpha() for c in text):
            return 'french'
        else:
            return 'number'
    
    def add_text_variation(self, text: str) -> str:
        """Add slight variations to text for realism."""
        # Add random spaces (very rare)
        if random.random() > 0.95 and len(text) > 3:
            pos = random.randint(1, len(text) - 1)
            text = text[:pos] + ' ' + text[pos:]
        return text
    
    def draw_text_in_zone(self, draw: ImageDraw.Draw, zone_name: str, 
                          text: str, template_img: Image.Image) -> None:
        """Draw text in specified zone with handwriting style."""
        if not text or zone_name not in self.zones:
            return
        
        zone = self.zones[zone_name]
        x, y = zone['x'], zone['y']
        w, h = zone['w'], zone['h']
        
        # Add random offset for handwriting effect
        x += random.randint(-3, 3)
        y += random.randint(-2, 2)
        
        # Determine text type and get appropriate font
        text_type = self.detect_text_type(str(text))
        font_size = random.randint(16, 22)
        font = self.font_config.get_font(text_type, font_size)
        color = self.font_config.get_color()
        
        # Add variation
        text = self.add_text_variation(str(text))
        
        # Draw text
        draw.text((x, y), text, font=font, fill=color)
    
    def draw_checkbox(self, draw: ImageDraw.Draw, zone_name: str, 
                      checked: bool, template_img: Image.Image) -> None:
        """Draw checkbox mark."""
        if not checked or zone_name not in self.zones:
            return
        
        zone = self.zones[zone_name]
        x, y = zone['x'], zone['y']
        w, h = zone['w'], zone['h']
        
        color = self.font_config.get_color()
        
        # Draw filled square or checkmark
        if 'male' in zone_name or 'female' in zone_name:
            # Draw filled square
            draw.rectangle([x+2, y+2, x+w-2, y+h-2], fill=color)
        else:
            # Draw checkmark or X
            mark = random.choice(['■', '✓', 'X'])
            font = self.font_config.get_font('number', 18)
            draw.text((x, y), mark, font=font, fill=color)
    
    def render(self, ground_truth: Dict, output_path: str) -> bool:
        """Render certificate image from ground truth data."""
        try:
            # Load blank template
            template = Image.open(self.template_path)
            
            # Convert to RGB if necessary
            if template.mode != 'RGB':
                template = template.convert('RGB')
            
            draw = ImageDraw.Draw(template)
            
            sections = ground_truth.get('sections', {})
            
            # Draw barcode
            barcode = ground_truth.get('barcode', {})
            self.draw_text_in_zone(draw, 'barcode', barcode.get('raw', ''), template)
            
            # Section 1
            s1 = sections.get('section1', {})
            self.draw_text_in_zone(draw, 'death_date', s1.get('death_date', {}).get('value', ''), template)
            self.draw_text_in_zone(draw, 'death_time', s1.get('death_time', {}).get('value', ''), template)
            
            # Section 2
            s2 = sections.get('section2', {})
            self.draw_text_in_zone(draw, 'full_name', s2.get('full_name', {}).get('value', ''), template)
            self.draw_text_in_zone(draw, 'date_of_birth', s2.get('date_of_birth', {}).get('value', ''), template)
            self.draw_text_in_zone(draw, 'profession', s2.get('profession', {}).get('value', ''), template)
            self.draw_text_in_zone(draw, 'marital_status', s2.get('marital_status', {}).get('value', ''), template)
            self.draw_text_in_zone(draw, 'nationality', s2.get('nationality', {}).get('value', ''), template)
            
            # Gender checkboxes
            gender = s2.get('gender', {}).get('value', '')
            if gender == 'male':
                self.draw_checkbox(draw, 'gender_male', True, template)
            elif gender == 'female':
                self.draw_checkbox(draw, 'gender_female', True, template)
            
            # Section 3
            s3 = sections.get('section3', {})
            self.draw_text_in_zone(draw, 'doctor_council_id', s3.get('doctor_council_id', {}).get('value', ''), template)
            self.draw_text_in_zone(draw, 'applicant_name', s3.get('applicant_name', {}).get('value', ''), template)
            self.draw_text_in_zone(draw, 'applicant_cin', s3.get('applicant_cin', {}).get('value', ''), template)
            
            # Section 4
            s4 = sections.get('section4', {})
            self.draw_text_in_zone(draw, 'cause_a_text', s4.get('cause_a_text', {}).get('value', ''), template)
            self.draw_text_in_zone(draw, 'cause_b_text', s4.get('cause_b_text', {}).get('value', ''), template)
            self.draw_text_in_zone(draw, 'cause_c_text', s4.get('cause_c_text', {}).get('value', ''), template)
            self.draw_text_in_zone(draw, 'cause_d_text', s4.get('cause_d_text', {}).get('value', ''), template)
            
            # Section 5 checkboxes
            s5 = sections.get('section5', {})
            work_accident = s5.get('work_accident', {}).get('value', '')
            if work_accident == 'نعم':
                self.draw_checkbox(draw, 'work_accident_yes', True, template)
            elif work_accident == 'لا':
                self.draw_checkbox(draw, 'work_accident_no', True, template)
            
            # Save image
            template.save(output_path, quality=95)
            return True
            
        except Exception as e:
            print(f"Error rendering {output_path}: {e}")
            return False


def main():
    parser = argparse.ArgumentParser(description='Render synthetic certificate images')
    parser.add_argument('--input', type=str, default='./output', help='Input directory with ground truth')
    parser.add_argument('--template-v1', type=str, required=True, help='Blank template for format 1')
    parser.add_argument('--template-v2', type=str, default=None, help='Blank template for format 2')
    parser.add_argument('--output-dir', type=str, default=None, help='Output directory (default: input/images)')
    
    args = parser.parse_args()
    
    input_dir = Path(args.input)
    output_dir = Path(args.output_dir) if args.output_dir else input_dir / 'images'
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Load manifest
    manifest_path = input_dir / 'manifest.json'
    if not manifest_path.exists():
        print(f"Error: manifest.json not found in {input_dir}")
        return
    
    with open(manifest_path, 'r', encoding='utf-8') as f:
        manifest = json.load(f)
    
    # Create renderers
    renderer_v1 = CertificateRenderer(args.template_v1, TEMPLATE_V1_ZONES)
    renderer_v2 = None
    if args.template_v2:
        renderer_v2 = CertificateRenderer(args.template_v2, TEMPLATE_V2_ZONES)
    
    print(f"Rendering {len(manifest)} certificate images...")
    
    success = 0
    for entry in manifest:
        cert_id = entry['id']
        template = entry.get('template', 'format-v1')
        gt_path = input_dir / entry['ground_truth']
        
        with open(gt_path, 'r', encoding='utf-8') as f:
            ground_truth = json.load(f)
        
        output_path = output_dir / f"{cert_id}.png"
        
        renderer = renderer_v1 if template == 'format-v1' else renderer_v2 or renderer_v1
        if renderer.render(ground_truth, str(output_path)):
            success += 1
        
        if success % 10 == 0:
            print(f"  Rendered {success}/{len(manifest)}")
    
    print(f"\n✓ Rendered {success}/{len(manifest)} images")
    print(f"✓ Saved to {output_dir}")


if __name__ == '__main__':
    main()

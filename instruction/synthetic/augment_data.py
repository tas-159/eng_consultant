"""
Data Augmentation for Synthetic Certificates
=============================================

Applies augmentations to synthetic certificate images to simulate
real-world scanning variations.

Usage:
    python augment_data.py --input ./output --output ./augmented --factor 3
"""

import os
import json
import random
import argparse
from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np
from PIL import Image, ImageEnhance, ImageFilter
import cv2


# =============================================================================
# AUGMENTATION FUNCTIONS
# =============================================================================

def rotate_image(image: np.ndarray, angle: float) -> np.ndarray:
    """Rotate image by angle degrees."""
    h, w = image.shape[:2]
    center = (w // 2, h // 2)
    matrix = cv2.getRotationMatrix2D(center, angle, 1.0)
    rotated = cv2.warpAffine(image, matrix, (w, h), 
                             borderMode=cv2.BORDER_CONSTANT, 
                             borderValue=(255, 255, 255))
    return rotated


def add_gaussian_noise(image: np.ndarray, mean: float = 0, 
                       sigma: float = 25) -> np.ndarray:
    """Add Gaussian noise to image."""
    noise = np.random.normal(mean, sigma, image.shape).astype(np.float32)
    noisy = image.astype(np.float32) + noise
    noisy = np.clip(noisy, 0, 255).astype(np.uint8)
    return noisy


def add_salt_pepper_noise(image: np.ndarray, amount: float = 0.02) -> np.ndarray:
    """Add salt and pepper noise."""
    noisy = image.copy()
    num_salt = int(amount * image.size * 0.5)
    num_pepper = int(amount * image.size * 0.5)
    
    # Salt
    coords = [np.random.randint(0, i - 1, num_salt) for i in image.shape[:2]]
    noisy[coords[0], coords[1], :] = 255
    
    # Pepper
    coords = [np.random.randint(0, i - 1, num_pepper) for i in image.shape[:2]]
    noisy[coords[0], coords[1], :] = 0
    
    return noisy


def adjust_brightness(image: np.ndarray, factor: float) -> np.ndarray:
    """Adjust brightness."""
    pil_img = Image.fromarray(cv2.cvtColor(image, cv2.COLOR_BGR2RGB))
    enhancer = ImageEnhance.Brightness(pil_img)
    adjusted = enhancer.enhance(factor)
    return cv2.cvtColor(np.array(adjusted), cv2.COLOR_RGB2BGR)


def adjust_contrast(image: np.ndarray, factor: float) -> np.ndarray:
    """Adjust contrast."""
    pil_img = Image.fromarray(cv2.cvtColor(image, cv2.COLOR_BGR2RGB))
    enhancer = ImageEnhance.Contrast(pil_img)
    adjusted = enhancer.enhance(factor)
    return cv2.cvtColor(np.array(adjusted), cv2.COLOR_RGB2BGR)


def blur_image(image: np.ndarray, kernel_size: int = 3) -> np.ndarray:
    """Apply Gaussian blur."""
    return cv2.GaussianBlur(image, (kernel_size, kernel_size), 0)


def motion_blur(image: np.ndarray, kernel_size: int = 15) -> np.ndarray:
    """Apply motion blur."""
    kernel = np.zeros((kernel_size, kernel_size))
    kernel[int((kernel_size - 1) / 2), :] = np.ones(kernel_size)
    kernel = kernel / kernel_size
    return cv2.filter2D(image, -1, kernel)


def add_shadow(image: np.ndarray, intensity: float = 0.3) -> np.ndarray:
    """Add shadow effect."""
    h, w = image.shape[:2]
    shadow = np.ones((h, w, 3), dtype=np.float32) * (1 - intensity)
    
    # Random shadow position
    shadow_type = random.choice(['top', 'bottom', 'left', 'right', 'corner'])
    
    if shadow_type == 'top':
        shadow[:h//3, :] *= (1 - intensity * 0.5)
    elif shadow_type == 'bottom':
        shadow[2*h//3:, :] *= (1 - intensity * 0.5)
    elif shadow_type == 'left':
        shadow[:, :w//3] *= (1 - intensity * 0.5)
    elif shadow_type == 'right':
        shadow[:, 2*w//3:] *= (1 - intensity * 0.5)
    else:  # corner
        shadow[:h//3, :w//3] *= (1 - intensity * 0.7)
    
    result = image.astype(np.float32) * shadow
    return np.clip(result, 0, 255).astype(np.uint8)


def jpeg_compression(image: np.ndarray, quality: int = 75) -> np.ndarray:
    """Apply JPEG compression artifacts."""
    encode_param = [int(cv2.IMWRITE_JPEG_QUALITY), quality]
    _, encoded = cv2.imencode('.jpg', image, encode_param)
    decoded = cv2.imdecode(encoded, cv2.IMREAD_COLOR)
    return decoded


def perspective_transform(image: np.ndarray, strength: float = 0.02) -> np.ndarray:
    """Apply slight perspective transformation."""
    h, w = image.shape[:2]
    
    # Source points
    src = np.float32([[0, 0], [w, 0], [w, h], [0, h]])
    
    # Destination points with random offset
    offset = int(min(h, w) * strength)
    dst = np.float32([
        [random.randint(0, offset), random.randint(0, offset)],
        [w - random.randint(0, offset), random.randint(0, offset)],
        [w - random.randint(0, offset), h - random.randint(0, offset)],
        [random.randint(0, offset), h - random.randint(0, offset)]
    ])
    
    matrix = cv2.getPerspectiveTransform(src, dst)
    transformed = cv2.warpPerspective(image, matrix, (w, h),
                                      borderMode=cv2.BORDER_CONSTANT,
                                      borderValue=(255, 255, 255))
    return transformed


# =============================================================================
# AUGMENTATION PIPELINE
# =============================================================================

class AugmentationPipeline:
    """Applies random augmentations to images."""
    
    def __init__(self, config: Dict = None):
        self.config = config or self.default_config()
    
    def default_config(self) -> Dict:
        """Default augmentation configuration."""
        return {
            'rotation': {'enabled': True, 'range': (-8, 8), 'probability': 0.7},
            'gaussian_noise': {'enabled': True, 'sigma_range': (10, 30), 'probability': 0.5},
            'salt_pepper': {'enabled': True, 'amount_range': (0.01, 0.03), 'probability': 0.3},
            'brightness': {'enabled': True, 'range': (0.8, 1.2), 'probability': 0.6},
            'contrast': {'enabled': True, 'range': (0.8, 1.3), 'probability': 0.5},
            'blur': {'enabled': True, 'kernel_range': (3, 5), 'probability': 0.4},
            'motion_blur': {'enabled': True, 'kernel_range': (5, 15), 'probability': 0.2},
            'shadow': {'enabled': True, 'intensity_range': (0.1, 0.3), 'probability': 0.2},
            'jpeg_compression': {'enabled': True, 'quality_range': (60, 95), 'probability': 0.4},
            'perspective': {'enabled': True, 'strength_range': (0.01, 0.03), 'probability': 0.3},
        }
    
    def augment(self, image: np.ndarray, seed: int = None) -> Tuple[np.ndarray, List[str]]:
        """Apply random augmentations."""
        if seed:
            random.seed(seed)
            np.random.seed(seed)
        
        applied = []
        result = image.copy()
        
        # Perspective transform (should be first)
        cfg = self.config['perspective']
        if cfg['enabled'] and random.random() < cfg['probability']:
            strength = random.uniform(*cfg['strength_range'])
            result = perspective_transform(result, strength)
            applied.append(f'perspective_{strength:.3f}')
        
        # Rotation
        cfg = self.config['rotation']
        if cfg['enabled'] and random.random() < cfg['probability']:
            angle = random.uniform(*cfg['range'])
            result = rotate_image(result, angle)
            applied.append(f'rotation_{angle:.1f}')
        
        # Brightness
        cfg = self.config['brightness']
        if cfg['enabled'] and random.random() < cfg['probability']:
            factor = random.uniform(*cfg['range'])
            result = adjust_brightness(result, factor)
            applied.append(f'brightness_{factor:.2f}')
        
        # Contrast
        cfg = self.config['contrast']
        if cfg['enabled'] and random.random() < cfg['probability']:
            factor = random.uniform(*cfg['range'])
            result = adjust_contrast(result, factor)
            applied.append(f'contrast_{factor:.2f}')
        
        # Blur
        cfg = self.config['blur']
        if cfg['enabled'] and random.random() < cfg['probability']:
            kernel = random.choice([3, 5])
            result = blur_image(result, kernel)
            applied.append(f'blur_{kernel}')
        
        # Motion blur
        cfg = self.config['motion_blur']
        if cfg['enabled'] and random.random() < cfg['probability']:
            kernel = random.randint(*cfg['kernel_range'])
            result = motion_blur(result, kernel)
            applied.append(f'motion_blur_{kernel}')
        
        # Gaussian noise
        cfg = self.config['gaussian_noise']
        if cfg['enabled'] and random.random() < cfg['probability']:
            sigma = random.uniform(*cfg['sigma_range'])
            result = add_gaussian_noise(result, sigma=sigma)
            applied.append(f'gaussian_noise_{sigma:.1f}')
        
        # Salt and pepper
        cfg = self.config['salt_pepper']
        if cfg['enabled'] and random.random() < cfg['probability']:
            amount = random.uniform(*cfg['amount_range'])
            result = add_salt_pepper_noise(result, amount=amount)
            applied.append(f'salt_pepper_{amount:.3f}')
        
        # Shadow
        cfg = self.config['shadow']
        if cfg['enabled'] and random.random() < cfg['probability']:
            intensity = random.uniform(*cfg['intensity_range'])
            result = add_shadow(result, intensity=intensity)
            applied.append(f'shadow_{intensity:.2f}')
        
        # JPEG compression
        cfg = self.config['jpeg_compression']
        if cfg['enabled'] and random.random() < cfg['probability']:
            quality = random.randint(*cfg['quality_range'])
            result = jpeg_compression(result, quality=quality)
            applied.append(f'jpeg_{quality}')
        
        return result, applied


def main():
    parser = argparse.ArgumentParser(description='Augment synthetic certificate images')
    parser.add_argument('--input', type=str, default='./output', help='Input directory')
    parser.add_argument('--output', type=str, default='./output/augmented', help='Output directory')
    parser.add_argument('--factor', type=int, default=3, help='Number of augmented versions per image')
    parser.add_argument('--seed', type=int, default=None, help='Random seed')
    
    args = parser.parse_args()
    
    input_dir = Path(args.input)
    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Find all images
    images_dir = input_dir / 'images'
    if not images_dir.exists():
        print(f"Error: images directory not found in {input_dir}")
        return
    
    image_files = list(images_dir.glob('*.png'))
    print(f"Found {len(image_files)} images to augment")
    print(f"Creating {args.factor} augmented versions each = {len(image_files) * args.factor} total")
    
    pipeline = AugmentationPipeline()
    
    if args.seed:
        random.seed(args.seed)
        np.random.seed(args.seed)
    
    augmented_manifest = []
    
    for img_path in image_files:
        # Load image
        image = cv2.imread(str(img_path))
        if image is None:
            print(f"Warning: Could not load {img_path}")
            continue
        
        cert_id = img_path.stem
        
        for i in range(args.factor):
            # Generate augmented version
            aug_image, applied = pipeline.augment(image, seed=random.randint(0, 999999))
            
            # Save
            aug_name = f"{cert_id}_aug{i+1}"
            aug_path = output_dir / f"{aug_name}.png"
            cv2.imwrite(str(aug_path), aug_image)
            
            # Record augmentation
            augmented_manifest.append({
                'id': aug_name,
                'original': str(img_path.relative_to(input_dir)),
                'augmented': str(aug_path.name),
                'augmentations': applied
            })
        
        if len(augmented_manifest) % 30 == 0:
            print(f"  Processed {len(augmented_manifest) // args.factor}/{len(image_files)} images")
    
    # Save augmented manifest
    manifest_path = output_dir / 'augmented_manifest.json'
    with open(manifest_path, 'w', encoding='utf-8') as f:
        json.dump(augmented_manifest, f, indent=2, ensure_ascii=False)
    
    print(f"\n✓ Created {len(augmented_manifest)} augmented images")
    print(f"✓ Saved to {output_dir}")
    print(f"✓ Manifest saved to {manifest_path}")


if __name__ == '__main__':
    main()

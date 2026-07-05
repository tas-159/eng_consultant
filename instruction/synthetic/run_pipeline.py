"""
Synthetic Data Pipeline - Main Orchestrator
============================================

Complete pipeline for generating synthetic death certificate data.

Usage:
    python run_pipeline.py --count 100 --template-v1 ./templates/blank_v1.png

Pipeline Steps:
1. Generate synthetic data (JSON)
2. Render images on blank templates
3. Apply augmentations
4. Create final manifest
"""

import os
import sys
import json
import argparse
from pathlib import Path
from datetime import datetime


def run_step(step_name: str, command: str) -> bool:
    """Run a pipeline step."""
    print(f"\n{'='*60}")
    print(f"STEP: {step_name}")
    print(f"{'='*60}")
    print(f"Running: {command}")
    print()
    
    result = os.system(command)
    
    if result == 0:
        print(f"✓ {step_name} completed successfully")
        return True
    else:
        print(f"✗ {step_name} failed with code {result}")
        return False


def main():
    parser = argparse.ArgumentParser(description='Run synthetic data pipeline')
    
    # Basic options
    parser.add_argument('--count', type=int, default=100,
                       help='Number of certificates to generate')
    parser.add_argument('--output-dir', type=str, default='./output',
                       help='Output directory')
    parser.add_argument('--template', type=str, default='format-v1',
                       choices=['format-v1', 'format-v2', 'all'],
                       help='Template format to use')
    
    # Template paths
    parser.add_argument('--template-v1', type=str, required=True,
                       help='Path to blank template format 1')
    parser.add_argument('--template-v2', type=str, default=None,
                       help='Path to blank template format 2')
    
    # Augmentation options
    parser.add_argument('--augment', action='store_true',
                       help='Apply augmentations')
    parser.add_argument('--augment-factor', type=int, default=3,
                       help='Number of augmented versions per image')
    
    # Other options
    parser.add_argument('--seed', type=int, default=None,
                       help='Random seed for reproducibility')
    parser.add_argument('--skip-render', action='store_true',
                       help='Skip image rendering (JSON only)')
    parser.add_argument('--skip-augment', action='store_true',
                       help='Skip augmentation step')
    
    args = parser.parse_args()
    
    # Setup directories
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    scripts_dir = Path(__file__).parent
    
    # Timing
    start_time = datetime.now()
    
    print("="*60)
    print("SYNTHETIC DATA GENERATION PIPELINE")
    print("="*60)
    print(f"Count: {args.count}")
    print(f"Template: {args.template}")
    print(f"Output: {output_dir}")
    print(f"Augment: {args.augment} (factor: {args.augment_factor})")
    print(f"Started: {start_time}")
    print()
    
    # Step 1: Generate synthetic data
    cmd = f"python {scripts_dir}/generate_synthetic.py --count {args.count} --output-dir {output_dir} --template {args.template}"
    if args.seed:
        cmd += f" --seed {args.seed}"
    
    if not run_step("Generate Synthetic Data", cmd):
        sys.exit(1)
    
    # Step 2: Render images (if not skipped)
    if not args.skip_render:
        cmd = f"python {scripts_dir}/render_images.py --input {output_dir} --template-v1 {args.template_v1}"
        if args.template_v2:
            cmd += f" --template-v2 {args.template_v2}"
        
        if not run_step("Render Images", cmd):
            print("Warning: Image rendering had errors, continuing...")
    
    # Step 3: Augmentation (if requested)
    if args.augment and not args.skip_augment and not args.skip_render:
        cmd = f"python {scripts_dir}/augment_data.py --input {output_dir} --output {output_dir}/augmented --factor {args.augment_factor}"
        if args.seed:
            cmd += f" --seed {args.seed}"
        
        if not run_step("Augment Data", cmd):
            print("Warning: Augmentation had errors, continuing...")
    
    # Create final summary
    end_time = datetime.now()
    duration = end_time - start_time
    
    # Count outputs
    gt_count = len(list((output_dir / 'ground_truth').glob('*.json')))
    img_count = len(list((output_dir / 'images').glob('*.png'))) if (output_dir / 'images').exists() else 0
    aug_count = len(list((output_dir / 'augmented').glob('*.png'))) if (output_dir / 'augmented').exists() else 0
    
    summary = {
        'generated_at': end_time.isoformat(),
        'duration_seconds': duration.total_seconds(),
        'config': {
            'count': args.count,
            'template': args.template,
            'augment': args.augment,
            'augment_factor': args.augment_factor,
            'seed': args.seed
        },
        'output': {
            'ground_truth_files': gt_count,
            'image_files': img_count,
            'augmented_files': aug_count,
            'total_files': gt_count + img_count + aug_count
        },
        'directories': {
            'ground_truth': str(output_dir / 'ground_truth'),
            'images': str(output_dir / 'images'),
            'augmented': str(output_dir / 'augmented')
        }
    }
    
    # Save summary
    with open(output_dir / 'pipeline_summary.json', 'w') as f:
        json.dump(summary, f, indent=2)
    
    # Print final summary
    print("\n" + "="*60)
    print("PIPELINE COMPLETE")
    print("="*60)
    print(f"Duration: {duration}")
    print(f"\nOutputs:")
    print(f"  Ground Truth: {gt_count} files")
    print(f"  Images: {img_count} files")
    print(f"  Augmented: {aug_count} files")
    print(f"  Total: {gt_count + img_count + aug_count} files")
    print(f"\nLocation: {output_dir}")
    print(f"Summary: {output_dir / 'pipeline_summary.json'}")
    print()


if __name__ == '__main__':
    main()

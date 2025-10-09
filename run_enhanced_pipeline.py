#!/usr/bin/env python3
"""
Enhanced Mining Detection Pipeline with NTRO Dataset Integration
Combines satellite-based mining detection with NTRO ground truth data.
"""

import os
import sys
import subprocess
import argparse
from datetime import datetime

def run_command(command, description):
    """Run a command and handle errors."""
    print(f"\n{'='*60}")
    print(f"STEP: {description}")
    print(f"{'='*60}")
    print(f"Running: {command}")
    
    try:
        result = subprocess.run(command, shell=True, check=True, 
                              capture_output=True, text=True)
        print("SUCCESS")
        if result.stdout:
            print("Output:", result.stdout)
        return True
    except subprocess.CalledProcessError as e:
        print(f"ERROR: {e}")
        if e.stdout:
            print("Output:", e.stdout)
        if e.stderr:
            print("Error:", e.stderr)
        return False

def main():
    parser = argparse.ArgumentParser(description='Enhanced Mining Detection Pipeline with NTRO Integration')
    parser.add_argument('--input-dir', default='inputs', 
                       help='Input directory containing satellite data')
    parser.add_argument('--output-dir', default='outputs',
                       help='Output directory for results')
    parser.add_argument('--district', default='NTRO Study Area',
                       help='District name for reports')
    parser.add_argument('--state', default='India',
                       help='State name for reports')
    
    args = parser.parse_args()
    
    print("Enhanced Mining Detection Pipeline with NTRO Dataset")
    print("=" * 70)
    print(f"Start time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Input directory: {args.input_dir}")
    print(f"Output directory: {args.output_dir}")
    
    # Create directories
    os.makedirs(args.input_dir, exist_ok=True)
    os.makedirs(args.output_dir, exist_ok=True)
    
    success_count = 0
    total_steps = 0
    
    # Step 1: Process NTRO Dataset
    total_steps += 1
    cmd = f'python scripts/process_ntro_data.py'
    if run_command(cmd, "NTRO Dataset Processing"):
        success_count += 1
    else:
        print("NTRO processing failed. Continuing with standard pipeline...")
    
    # Step 2: Run Standard Mining Detection Pipeline
    total_steps += 1
    cmd = f'python run_pipeline.py --input-dir "{args.input_dir}" --output-dir "{args.output_dir}" --district "{args.district}" --state "{args.state}"'
    if run_command(cmd, "Standard Mining Detection Pipeline"):
        success_count += 1
    else:
        print("Standard pipeline failed.")
    
    # Step 3: Generate NTRO-Enhanced Visualizations
    total_steps += 1
    cmd = f'python scripts/create_enhanced_dashboard.py "{args.output_dir}" "{args.district}" "{args.state}"'
    if run_command(cmd, "Enhanced Dashboard with NTRO Integration"):
        success_count += 1
    else:
        print("Enhanced dashboard generation failed.")
    
    # Summary
    print(f"\n{'='*70}")
    print("ENHANCED PIPELINE SUMMARY")
    print(f"{'='*70}")
    print(f"Completed: {success_count}/{total_steps} steps")
    print(f"End time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    if success_count >= 2:  # At least NTRO processing and standard pipeline
        print("SUCCESS: Enhanced pipeline completed!")
        print(f"\nResults available in: {args.output_dir}")
        print("Key outputs:")
        print("  - ntro_analysis_report.txt: NTRO dataset analysis")
        print("  - enhanced_mining_report.txt: Combined analysis report")
        print("  - mining_dashboard.html: Interactive dashboard")
        print("  - All standard mining detection outputs")
        
        # Show next steps
        print(f"\nNext Steps:")
        print("1. Review the enhanced report for NTRO-satellite correlation")
        print("2. Open the dashboard: python serve_dashboard.py")
        print("3. Validate results against NTRO ground truth data")
    else:
        print("WARNING: Enhanced pipeline completed with failures.")

if __name__ == "__main__":
    main()
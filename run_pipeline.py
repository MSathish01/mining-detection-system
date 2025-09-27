#!/usr/bin/env python3
"""
Main Pipeline Execution Script
Runs the complete mining detection and analysis pipeline.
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

def check_input_files(input_dir):
    """Check if required input files exist."""
    required_files = [
        'red_band.tif',
        'nir_band.tif', 
        'swir_band.tif',
        'dem.tif'
    ]
    
    optional_files = [
        'lease_boundaries.shp'
    ]
    
    missing_required = []
    missing_optional = []
    
    for file in required_files:
        path = os.path.join(input_dir, file)
        if not os.path.exists(path):
            missing_required.append(file)
    
    for file in optional_files:
        path = os.path.join(input_dir, file)
        if not os.path.exists(path):
            missing_optional.append(file)
    
    if missing_required:
        print("ERROR: Missing required input files:")
        for file in missing_required:
            print(f"  - {file}")
        return False
    
    if missing_optional:
        print("WARNING: Missing optional files:")
        for file in missing_optional:
            print(f"  - {file}")
    
    print("Input file check passed!")
    return True

def main():
    parser = argparse.ArgumentParser(description='Mining Detection Pipeline')
    parser.add_argument('--input-dir', default='inputs', 
                       help='Input directory containing satellite data')
    parser.add_argument('--output-dir', default='outputs',
                       help='Output directory for results')
    parser.add_argument('--skip-detection', action='store_true',
                       help='Skip detection step (use existing mask)')
    parser.add_argument('--skip-volume', action='store_true',
                       help='Skip volume estimation')
    parser.add_argument('--skip-visualization', action='store_true',
                       help='Skip visualization and reporting')
    parser.add_argument('--data-type', default='optical', choices=['optical', 'sar'],
                       help='Type of satellite data (optical or sar)')
    parser.add_argument('--district', default='Sample District',
                       help='District name for official report')
    parser.add_argument('--state', default='Sample State',
                       help='State name for official report')
    
    args = parser.parse_args()
    
    print("Mining Detection & Compliance Monitoring Pipeline")
    print("=" * 60)
    print(f"Start time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Input directory: {args.input_dir}")
    print(f"Output directory: {args.output_dir}")
    
    # Create directories
    os.makedirs(args.input_dir, exist_ok=True)
    os.makedirs(args.output_dir, exist_ok=True)
    
    # Check input files
    if not args.skip_detection:
        if not check_input_files(args.input_dir):
            print("\nPlease ensure all required input files are present:")
            print("  - red_band.tif: Red band from satellite imagery")
            print("  - nir_band.tif: Near-infrared band")
            print("  - swir_band.tif: Short-wave infrared band")
            print("  - dem.tif: Digital Elevation Model")
            print("  - lease_boundaries.shp: Mining lease boundaries (optional)")
            sys.exit(1)
    
    success_count = 0
    total_steps = 0
    
    # Step 1: Mining Detection
    if not args.skip_detection:
        total_steps += 1
        red_path = os.path.join(args.input_dir, 'red_band.tif')
        nir_path = os.path.join(args.input_dir, 'nir_band.tif')
        swir_path = os.path.join(args.input_dir, 'swir_band.tif')
        
        cmd = f'python scripts/detect_mining.py "{red_path}" "{nir_path}" "{swir_path}" "{args.output_dir}"'
        if run_command(cmd, "Mining Area Detection"):
            success_count += 1
        else:
            print("Mining detection failed. Stopping pipeline.")
            sys.exit(1)
    
    # Step 2: Spatial Analysis
    total_steps += 1
    mask_path = os.path.join(args.output_dir, 'mining_mask.tif')
    lease_path = os.path.join(args.input_dir, 'lease_boundaries.shp')
    
    if os.path.exists(lease_path):
        cmd = f'python scripts/mask_to_polygons.py "{mask_path}" "{lease_path}" "{args.output_dir}"'
    else:
        cmd = f'python scripts/mask_to_polygons.py "{mask_path}" "" "{args.output_dir}"'
    
    if run_command(cmd, "Spatial Analysis & Polygon Conversion"):
        success_count += 1
    else:
        print("Spatial analysis failed. Continuing with remaining steps...")
    
    # Step 3: Volume Estimation
    if not args.skip_volume:
        total_steps += 1
        dem_path = os.path.join(args.input_dir, 'dem.tif')
        polygons_path = os.path.join(args.output_dir, 'mining_polygons.shp')
        
        if os.path.exists(dem_path) and os.path.exists(polygons_path):
            cmd = f'python scripts/compute_volume.py "{dem_path}" "{polygons_path}" "{args.output_dir}"'
            if run_command(cmd, "Volume Estimation"):
                success_count += 1
            else:
                print("Volume estimation failed. Continuing with visualization...")
        else:
            print("Skipping volume estimation - missing DEM or polygon data")
    
    # Step 4: 3D Visualization
    if not args.skip_visualization:
        total_steps += 1
        dem_path = os.path.join(args.input_dir, 'dem.tif')
        polygons_path = os.path.join(args.output_dir, 'mining_polygons.shp')
        
        if os.path.exists(dem_path) and os.path.exists(polygons_path):
            cmd = f'python scripts/visualize_3d.py "{dem_path}" "{polygons_path}" "{args.output_dir}"'
            if run_command(cmd, "3D Visualization"):
                success_count += 1
            else:
                print("3D visualization failed. Continuing...")
        else:
            print("Skipping 3D visualization - missing DEM or polygon data")
    
    # Step 5: Standard Visualization and Reporting
    if not args.skip_visualization:
        total_steps += 1
        cmd = f'python scripts/visualize_and_report.py "{args.output_dir}"'
        if run_command(cmd, "Standard Visualization & Reporting"):
            success_count += 1
        else:
            print("Standard visualization failed.")
    
    # Step 6: Official Report Generation
    if not args.skip_visualization:
        total_steps += 1
        district = args.district if hasattr(args, 'district') else "Sample District"
        state = args.state if hasattr(args, 'state') else "Sample State"
        cmd = f'python scripts/generate_official_report.py "{args.output_dir}" "{district}" "{state}"'
        if run_command(cmd, "Official Report Generation"):
            success_count += 1
        else:
            print("Official report generation failed.")
    
    # Step 7: Web Dashboard Generation
    if not args.skip_visualization:
        total_steps += 1
        district = args.district if hasattr(args, 'district') else "Sample District"
        state = args.state if hasattr(args, 'state') else "Sample State"
        cmd = f'python scripts/create_web_dashboard.py "{args.output_dir}" "{district}" "{state}"'
        if run_command(cmd, "Web Dashboard Generation"):
            success_count += 1
        else:
            print("Web dashboard generation failed.")
    
    # Summary
    print(f"\n{'='*60}")
    print("PIPELINE SUMMARY")
    print(f"{'='*60}")
    print(f"Completed: {success_count}/{total_steps} steps")
    print(f"End time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    if success_count == total_steps:
        print("SUCCESS: Pipeline completed successfully!")
        print(f"\nResults available in: {args.output_dir}")
        print("Key outputs:")
        print("  - mining_mask.tif: Binary mining detection mask")
        print("  - mining_polygons.shp: Mining area polygons")
        print("  - mining_stats.csv: Summary statistics")
        print("  - volume_results.csv: Volume estimation results (with Simpson's method)")
        print("  - mining_map.html: Interactive web map")
        print("  - mining_report.pdf: Comprehensive report")
        print("  - mining_3d_interactive.html: Interactive 3D visualization")
        print("  - official_mining_report_*.pdf: Official government report")
        print("  - mining_dashboard.html: Complete web-based dashboard")
    else:
        print("WARNING: Pipeline completed with some failures.")
        print("Check the error messages above for details.")

if __name__ == "__main__":
    main()
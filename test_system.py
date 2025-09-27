#!/usr/bin/env python3
"""
System Test Script
Tests the mining detection system with sample data.
"""

import os
import sys
import subprocess
import time

def run_test():
    """Run complete system test."""
    print("Mining Detection System - Test Suite")
    print("=" * 50)
    
    start_time = time.time()
    
    # Step 1: Generate sample data
    print("\n1. Generating sample data...")
    try:
        result = subprocess.run([
            sys.executable, "scripts/create_sample_data.py", "inputs"
        ], check=True, capture_output=True, text=True)
        print("SUCCESS: Sample data generated successfully")
    except subprocess.CalledProcessError as e:
        print(f"ERROR: Sample data generation failed: {e}")
        return False
    
    # Step 2: Run complete pipeline
    print("\n2. Running mining detection pipeline...")
    try:
        result = subprocess.run([
            sys.executable, "run_pipeline.py"
        ], check=True, capture_output=True, text=True)
        print("SUCCESS: Pipeline completed successfully")
    except subprocess.CalledProcessError as e:
        print(f"ERROR: Pipeline failed: {e}")
        print("Error output:", e.stderr)
        return False
    
    # Step 3: Verify outputs
    print("\n3. Verifying outputs...")
    expected_files = [
        "outputs/mining_mask.tif",
        "outputs/mining_polygons.shp", 
        "outputs/mining_stats.csv",
        "outputs/volume_results.csv",
        "outputs/mining_map.html",
        "outputs/mining_report.pdf",
        "outputs/mining_3d_interactive.html",
        "outputs/official_mining_report_Sample_District.pdf",
        "outputs/mining_dashboard.html"
    ]
    
    missing_files = []
    for file_path in expected_files:
        if not os.path.exists(file_path):
            missing_files.append(file_path)
    
    if missing_files:
        print("ERROR: Missing output files:")
        for file_path in missing_files:
            print(f"  - {file_path}")
        return False
    else:
        print("SUCCESS: All expected output files generated")
    
    # Step 4: Check file sizes (basic validation)
    print("\n4. Validating output files...")
    file_sizes = {}
    for file_path in expected_files:
        size = os.path.getsize(file_path)
        file_sizes[file_path] = size
        
        # Basic size checks
        if file_path.endswith('.tif') and size < 1000:
            print(f"WARNING: {file_path} seems too small ({size} bytes)")
        elif file_path.endswith('.html') and size < 10000:
            print(f"WARNING: {file_path} seems too small ({size} bytes)")
        elif file_path.endswith('.pdf') and size < 50000:
            print(f"WARNING: {file_path} seems too small ({size} bytes)")
    
    print("SUCCESS: Output file validation completed")
    
    # Summary
    end_time = time.time()
    duration = end_time - start_time
    
    print(f"\n{'=' * 50}")
    print("TEST SUMMARY")
    print(f"{'=' * 50}")
    print(f"Status: PASSED")
    print(f"Duration: {duration:.1f} seconds")
    print(f"Generated files:")
    
    for file_path, size in file_sizes.items():
        print(f"  - {file_path} ({size:,} bytes)")
    
    print(f"\nNext steps:")
    print(f"  1. Open outputs/mining_dashboard.html for complete web interface")
    print(f"  2. View outputs/mining_3d_interactive.html for 3D visualization")
    print(f"  3. Review outputs/mining_report.pdf for technical details")
    print(f"  4. Check outputs/official_mining_report_Sample_District.pdf for government report")
    
    return True

def main():
    """Main test execution."""
    if not os.path.exists("scripts"):
        print("Error: Please run this script from the mining_prototype directory")
        sys.exit(1)
    
    success = run_test()
    
    if success:
        print("\nSUCCESS: System test completed successfully!")
        sys.exit(0)
    else:
        print("\nERROR: System test failed!")
        sys.exit(1)

if __name__ == "__main__":
    main()
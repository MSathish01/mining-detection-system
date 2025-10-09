#!/usr/bin/env python3
"""
NTRO Processing Demo Script
==========================

This script demonstrates how to use the NTRO dataset processing system.
It shows step-by-step how the system works and what results you can expect.

Run this script to see a complete demonstration of NTRO data processing.
"""

import os
import sys
import json
from datetime import datetime

def print_header(title):
    """Print a formatted header."""
    print("\n" + "=" * 60)
    print(f"🎯 {title}")
    print("=" * 60)

def print_section(title):
    """Print a formatted section header."""
    print(f"\n📋 {title}")
    print("-" * 40)

def demonstrate_ntro_processing():
    """Demonstrate the NTRO processing capabilities."""
    
    print_header("NTRO DATASET PROCESSING DEMONSTRATION")
    
    print("This demonstration shows how the NTRO processing system works:")
    print("1. Extracts content from the NTRO PDF document")
    print("2. Analyzes the content for mining-related information")
    print("3. Generates comprehensive reports")
    print("4. Integrates with satellite detection results")
    
    # Check if NTRO PDF exists
    pdf_path = "Annexure_NTRO_SIH25232.pdf"
    if not os.path.exists(pdf_path):
        print(f"\n❌ NTRO PDF not found: {pdf_path}")
        print("💡 Please ensure the PDF is in the project directory")
        return False
    
    print(f"\n✅ NTRO PDF found: {pdf_path}")
    
    print_section("RUNNING NTRO PROCESSING")
    
    # Import and run the NTRO processing
    try:
        from scripts.process_ntro_data import main as process_ntro
        
        print("🚀 Starting NTRO processing...")
        success = process_ntro()
        
        if success:
            print("\n✅ NTRO processing completed successfully!")
        else:
            print("\n❌ NTRO processing failed")
            return False
            
    except ImportError as e:
        print(f"❌ Error importing NTRO processor: {e}")
        return False
    except Exception as e:
        print(f"❌ Error during processing: {e}")
        return False
    
    print_section("EXAMINING RESULTS")
    
    # Check generated files
    output_dir = "outputs"
    expected_files = [
        "NTRO_Comprehensive_Analysis.txt",
        "ntro_analysis_data.json"
    ]
    
    for filename in expected_files:
        filepath = os.path.join(output_dir, filename)
        if os.path.exists(filepath):
            print(f"✅ Generated: {filename}")
            
            # Show file size
            size = os.path.getsize(filepath)
            print(f"   📊 Size: {size:,} bytes")
            
            # Show creation time
            mtime = os.path.getmtime(filepath)
            creation_time = datetime.fromtimestamp(mtime).strftime('%Y-%m-%d %H:%M:%S')
            print(f"   🕒 Created: {creation_time}")
        else:
            print(f"❌ Missing: {filename}")
    
    print_section("ANALYZING JSON DATA")
    
    # Load and display JSON data
    json_path = os.path.join(output_dir, "ntro_analysis_data.json")
    if os.path.exists(json_path):
        try:
            with open(json_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            analysis = data['document_analysis']
            stats = analysis['content_statistics']
            
            print("📊 Key Statistics:")
            print(f"   • Pages Analyzed: {stats['pages_analyzed']}")
            print(f"   • Total Words: {stats['total_words']:,}")
            print(f"   • Keywords Found: {stats['keywords_found_total']}")
            
            print("\n🔍 Keywords by Category:")
            keywords = analysis['keywords_by_category']
            for category, keyword_list in keywords.items():
                if keyword_list:
                    print(f"   • {category.replace('_', ' ').title()}: {len(keyword_list)} keywords")
                    for keyword in keyword_list[:3]:  # Show first 3
                        print(f"     - {keyword}")
                    if len(keyword_list) > 3:
                        print(f"     ... and {len(keyword_list) - 3} more")
            
        except Exception as e:
            print(f"❌ Error reading JSON data: {e}")
    
    print_section("INTEGRATION STATUS")
    
    # Check integration with mining results
    mining_stats_path = os.path.join(output_dir, "mining_stats.csv")
    integration_report_path = os.path.join(output_dir, "NTRO_Mining_Integration_Report.txt")
    
    if os.path.exists(mining_stats_path):
        print("✅ Mining detection results found")
        
        if os.path.exists(integration_report_path):
            print("✅ Integration report generated")
            print("💡 Check the integration report for detailed insights")
        else:
            print("⚠️ Integration report not found")
    else:
        print("⚠️ No mining detection results found")
        print("💡 Run the mining detection pipeline first:")
        print("   python run_pipeline.py")
    
    print_section("NEXT STEPS")
    
    print("🎯 What you can do next:")
    print("1. 📖 Read the comprehensive analysis report")
    print("2. 🔍 Examine the structured JSON data")
    print("3. 🛰️ Run mining detection if not done already")
    print("4. 🌐 Use the web dashboard for interactive exploration")
    print("5. 📊 Generate additional reports as needed")
    
    print_header("DEMONSTRATION COMPLETED")
    
    print("🎉 The NTRO processing system is working correctly!")
    print("📁 All results are saved in the 'outputs' directory")
    print("💡 You can now use this system for your mining detection project")
    
    return True

def show_system_capabilities():
    """Show what the NTRO processing system can do."""
    
    print_header("NTRO PROCESSING SYSTEM CAPABILITIES")
    
    capabilities = [
        ("📄 PDF Content Extraction", "Extracts text, metadata, and structure from NTRO PDF documents"),
        ("🔍 Intelligent Analysis", "Identifies mining-related keywords, coordinates, dates, and numbers"),
        ("📊 Statistical Analysis", "Provides detailed statistics about document content"),
        ("🗺️ Coordinate Detection", "Finds GPS coordinates in various formats (decimal, DMS)"),
        ("📅 Date Extraction", "Identifies dates in multiple formats"),
        ("🔢 Numerical Data", "Extracts areas, distances, elevations, and other measurements"),
        ("📝 Report Generation", "Creates comprehensive, easy-to-read analysis reports"),
        ("💾 Data Export", "Saves results in JSON format for programmatic use"),
        ("🔗 Integration", "Connects with satellite mining detection results"),
        ("🌐 Web Dashboard", "Provides interactive visualization of results")
    ]
    
    for title, description in capabilities:
        print(f"\n{title}")
        print(f"   {description}")
    
    print_section("SUPPORTED DATA TYPES")
    
    data_types = [
        "Mining operation keywords",
        "Legal compliance terms",
        "Remote sensing terminology", 
        "Technical specifications",
        "NTRO-specific information",
        "Geographic coordinates",
        "Date references",
        "Area measurements",
        "Distance measurements",
        "Elevation data"
    ]
    
    for i, data_type in enumerate(data_types, 1):
        print(f"{i:2d}. {data_type}")

def main():
    """Main demonstration function."""
    
    print("🚀 Welcome to the NTRO Processing System Demo!")
    print("This script will demonstrate the capabilities of the system.")
    
    # Show capabilities first
    show_system_capabilities()
    
    # Ask user if they want to run the demo
    print("\n" + "=" * 60)
    response = input("Would you like to run the processing demonstration? (y/n): ").lower().strip()
    
    if response in ['y', 'yes']:
        success = demonstrate_ntro_processing()
        if success:
            print("\n🎉 Demo completed successfully!")
        else:
            print("\n❌ Demo encountered some issues")
            return False
    else:
        print("\n👋 Demo skipped. You can run it anytime with:")
        print("   python demo_ntro_processing.py")
    
    return True

if __name__ == "__main__":
    try:
        success = main()
        if not success:
            sys.exit(1)
    except KeyboardInterrupt:
        print("\n\n👋 Demo interrupted by user")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        sys.exit(1)
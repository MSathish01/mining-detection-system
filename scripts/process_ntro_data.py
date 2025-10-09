#!/usr/bin/env python3
"""
NTRO Dataset Processing Script - Clear & Easy to Understand
===========================================================

This script processes the NTRO Annexure PDF document for mining detection.
It extracts information, analyzes content, and creates comprehensive reports.

What this script does:
1. Reads the NTRO PDF document
2. Extracts text and metadata
3. Finds mining-related information
4. Creates detailed analysis reports
5. Integrates with satellite detection results

Author: Mining Detection System
Date: 2024
"""

import os
import sys
import re
import json
import PyPDF2
import pandas as pd
from pathlib import Path
from datetime import datetime

# ============================================================================
# STEP 1: PDF CONTENT EXTRACTION
# ============================================================================

def extract_pdf_content(pdf_path):
    """
    Extract all text content from the NTRO PDF file.
    
    Args:
        pdf_path (str): Path to the PDF file
        
    Returns:
        dict: Contains text content, metadata, and page information
    """
    print("📄 Extracting content from PDF...")
    
    try:
        with open(pdf_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            
            # Get document metadata
            metadata = {}
            if pdf_reader.metadata:
                metadata = {
                    'title': pdf_reader.metadata.get('/Title', 'Unknown'),
                    'author': pdf_reader.metadata.get('/Author', 'Unknown'),
                    'creator': pdf_reader.metadata.get('/Creator', 'Unknown'),
                    'pages': len(pdf_reader.pages),
                    'creation_date': pdf_reader.metadata.get('/CreationDate', 'Unknown')
                }
            
            # Extract text from all pages
            full_text = ""
            page_texts = []
            
            for page_num in range(len(pdf_reader.pages)):
                page = pdf_reader.pages[page_num]
                page_text = page.extract_text()
                page_texts.append(page_text)
                full_text += f"\n--- PAGE {page_num + 1} ---\n{page_text}\n"
            
            result = {
                'full_text': full_text,
                'page_texts': page_texts,
                'metadata': metadata,
                'total_pages': len(pdf_reader.pages),
                'total_characters': len(full_text),
                'extraction_success': True
            }
            
            print(f"✅ Successfully extracted {len(pdf_reader.pages)} pages")
            print(f"📊 Total characters: {len(full_text):,}")
            
            return result
            
    except Exception as e:
        print(f"❌ Error reading PDF: {e}")
        return {
            'full_text': '',
            'page_texts': [],
            'metadata': {},
            'total_pages': 0,
            'total_characters': 0,
            'extraction_success': False,
            'error': str(e)
        }

# ============================================================================
# STEP 2: INTELLIGENT CONTENT ANALYSIS
# ============================================================================

def analyze_ntro_content(pdf_data):
    """
    Analyze the extracted PDF content for mining-related information.
    
    Args:
        pdf_data (dict): Result from extract_pdf_content()
        
    Returns:
        dict: Comprehensive analysis results
    """
    print("🔍 Analyzing NTRO document content...")
    
    if not pdf_data['extraction_success']:
        return {'analysis_success': False, 'error': 'PDF extraction failed'}
    
    text = pdf_data['full_text'].lower()  # Convert to lowercase for analysis
    
    # Define comprehensive keyword categories
    keyword_categories = {
        'mining_operations': [
            'mining', 'excavation', 'quarry', 'quarrying', 'extraction', 
            'ore', 'coal', 'iron ore', 'limestone', 'granite', 'sand mining',
            'open pit', 'underground mining', 'surface mining', 'strip mining'
        ],
        'legal_compliance': [
            'lease', 'license', 'permit', 'authorization', 'approval',
            'boundary', 'demarcation', 'legal', 'illegal', 'unauthorized',
            'compliance', 'violation', 'environmental clearance'
        ],
        'remote_sensing': [
            'satellite', 'imagery', 'remote sensing', 'aerial', 'drone',
            'landsat', 'sentinel', 'modis', 'spot', 'worldview',
            'spectral', 'ndvi', 'ndbi', 'multispectral'
        ],
        'technical_terms': [
            'coordinates', 'gps', 'gis', 'latitude', 'longitude',
            'utm', 'projection', 'datum', 'survey', 'mapping',
            'polygon', 'vector', 'raster', 'dem', 'elevation'
        ],
        'ntro_specific': [
            'ntro', 'national technical research organisation',
            'surveillance', 'monitoring', 'intelligence', 'security',
            'geospatial', 'earth observation', 'reconnaissance'
        ]
    }
    
    # Find keywords in each category
    found_keywords = {}
    for category, keywords in keyword_categories.items():
        found_keywords[category] = []
        for keyword in keywords:
            if keyword in text:
                found_keywords[category].append(keyword)
    
    # Extract coordinates (various formats)
    coordinates = extract_coordinates(text)
    
    # Extract dates
    dates = extract_dates(text)
    
    # Extract numerical data
    numbers = extract_numbers(text)
    
    # Calculate content statistics
    content_stats = {
        'total_words': len(pdf_data['full_text'].split()),
        'total_lines': len(pdf_data['full_text'].split('\n')),
        'pages_analyzed': pdf_data['total_pages'],
        'keywords_found_total': sum(len(keywords) for keywords in found_keywords.values())
    }
    
    # Create analysis summary
    analysis_result = {
        'analysis_success': True,
        'document_info': {
            'type': 'NTRO Annexure Document',
            'analysis_date': datetime.now().isoformat(),
            'metadata': pdf_data['metadata']
        },
        'content_statistics': content_stats,
        'keywords_by_category': found_keywords,
        'coordinates_found': coordinates,
        'dates_found': dates,
        'numbers_found': numbers,
        'content_preview': pdf_data['full_text'][:500] + "..." if len(pdf_data['full_text']) > 500 else pdf_data['full_text']
    }
    
    print(f"✅ Analysis complete - Found {content_stats['keywords_found_total']} relevant keywords")
    
    return analysis_result

def extract_coordinates(text):
    """Extract coordinate information from text."""
    coordinates = []
    
    # Pattern for decimal degrees (e.g., 12.345, -67.890)
    decimal_pattern = r'[-+]?\d{1,3}\.\d{3,6}'
    
    # Pattern for degrees, minutes, seconds
    dms_pattern = r'\d{1,3}[°]\s*\d{1,2}[\']\s*\d{1,2}["]'
    
    # Find decimal coordinates
    decimal_matches = re.findall(decimal_pattern, text)
    for match in decimal_matches:
        coord_val = float(match)
        if -180 <= coord_val <= 180:  # Valid coordinate range
            coordinates.append(f"Decimal: {match}")
    
    # Find DMS coordinates
    dms_matches = re.findall(dms_pattern, text)
    coordinates.extend([f"DMS: {match}" for match in dms_matches])
    
    return list(set(coordinates))  # Remove duplicates

def extract_dates(text):
    """Extract date information from text."""
    date_patterns = [
        r'\d{4}-\d{2}-\d{2}',      # YYYY-MM-DD
        r'\d{2}/\d{2}/\d{4}',      # MM/DD/YYYY or DD/MM/YYYY
        r'\d{2}-\d{2}-\d{4}',      # MM-DD-YYYY or DD-MM-YYYY
        r'\d{1,2}\s+\w+\s+\d{4}',  # 15 January 2024
    ]
    
    dates = []
    for pattern in date_patterns:
        matches = re.findall(pattern, text)
        dates.extend(matches)
    
    return list(set(dates))  # Remove duplicates

def extract_numbers(text):
    """Extract important numerical data."""
    numbers = {
        'areas': [],
        'distances': [],
        'elevations': [],
        'other': []
    }
    
    # Look for area measurements
    area_pattern = r'(\d+(?:\.\d+)?)\s*(hectare|acre|sq\s*km|km2|ha)'
    area_matches = re.findall(area_pattern, text, re.IGNORECASE)
    numbers['areas'] = [f"{num} {unit}" for num, unit in area_matches]
    
    # Look for distance measurements
    distance_pattern = r'(\d+(?:\.\d+)?)\s*(km|meter|metre|m|mile)'
    distance_matches = re.findall(distance_pattern, text, re.IGNORECASE)
    numbers['distances'] = [f"{num} {unit}" for num, unit in distance_matches]
    
    # Look for elevation data
    elevation_pattern = r'(\d+(?:\.\d+)?)\s*(m|meter|metre|ft|feet)(?:\s+(?:above|elevation|height))'
    elevation_matches = re.findall(elevation_pattern, text, re.IGNORECASE)
    numbers['elevations'] = [f"{num} {unit}" for num, unit in elevation_matches]
    
    return numbers

# ============================================================================
# STEP 3: REPORT GENERATION
# ============================================================================

def create_comprehensive_report(analysis_data, output_dir):
    """
    Create a detailed, easy-to-read analysis report.
    
    Args:
        analysis_data (dict): Results from analyze_ntro_content()
        output_dir (str): Directory to save the report
        
    Returns:
        str: Path to the created report file
    """
    print("📝 Creating comprehensive analysis report...")
    
    if not analysis_data['analysis_success']:
        print("❌ Cannot create report - analysis failed")
        return None
    
    report_path = os.path.join(output_dir, 'NTRO_Comprehensive_Analysis.txt')
    
    with open(report_path, 'w', encoding='utf-8') as f:
        # Header
        f.write("NTRO DOCUMENT COMPREHENSIVE ANALYSIS REPORT\n")
        f.write("=" * 60 + "\n")
        f.write(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"Document: Annexure_NTRO_SIH25232.pdf\n")
        f.write("=" * 60 + "\n\n")
        
        # Document Information
        f.write("📄 DOCUMENT INFORMATION\n")
        f.write("-" * 25 + "\n")
        doc_info = analysis_data['document_info']
        f.write(f"Document Type: {doc_info['type']}\n")
        
        if 'metadata' in doc_info and doc_info['metadata']:
            metadata = doc_info['metadata']
            f.write(f"Total Pages: {metadata.get('pages', 'Unknown')}\n")
            f.write(f"Creator: {metadata.get('creator', 'Unknown')}\n")
            f.write(f"Creation Date: {metadata.get('creation_date', 'Unknown')}\n")
        
        f.write("\n")
        
        # Content Statistics
        f.write("📊 CONTENT STATISTICS\n")
        f.write("-" * 20 + "\n")
        stats = analysis_data['content_statistics']
        f.write(f"Total Words: {stats['total_words']:,}\n")
        f.write(f"Total Lines: {stats['total_lines']:,}\n")
        f.write(f"Pages Analyzed: {stats['pages_analyzed']}\n")
        f.write(f"Keywords Found: {stats['keywords_found_total']}\n")
        f.write("\n")
        
        # Keywords by Category
        f.write("🔍 KEYWORDS ANALYSIS\n")
        f.write("-" * 20 + "\n")
        keywords = analysis_data['keywords_by_category']
        
        for category, keyword_list in keywords.items():
            if keyword_list:
                f.write(f"\n{category.replace('_', ' ').title()}:\n")
                for keyword in keyword_list:
                    f.write(f"  • {keyword}\n")
        
        f.write("\n")
        
        # Coordinates Found
        if analysis_data['coordinates_found']:
            f.write("🗺️ COORDINATES FOUND\n")
            f.write("-" * 18 + "\n")
            for coord in analysis_data['coordinates_found']:
                f.write(f"  • {coord}\n")
            f.write("\n")
        
        # Dates Found
        if analysis_data['dates_found']:
            f.write("📅 DATES FOUND\n")
            f.write("-" * 12 + "\n")
            for date in analysis_data['dates_found']:
                f.write(f"  • {date}\n")
            f.write("\n")
        
        # Numerical Data
        numbers = analysis_data['numbers_found']
        if any(numbers.values()):
            f.write("🔢 NUMERICAL DATA\n")
            f.write("-" * 15 + "\n")
            
            if numbers['areas']:
                f.write("Areas:\n")
                for area in numbers['areas']:
                    f.write(f"  • {area}\n")
            
            if numbers['distances']:
                f.write("Distances:\n")
                for distance in numbers['distances']:
                    f.write(f"  • {distance}\n")
            
            if numbers['elevations']:
                f.write("Elevations:\n")
                for elevation in numbers['elevations']:
                    f.write(f"  • {elevation}\n")
            
            f.write("\n")
        
        # Content Preview
        f.write("📖 CONTENT PREVIEW\n")
        f.write("-" * 16 + "\n")
        f.write(analysis_data['content_preview'])
        f.write("\n\n")
        
        # Analysis Summary
        f.write("📋 ANALYSIS SUMMARY\n")
        f.write("-" * 18 + "\n")
        f.write("✅ PDF content successfully extracted and analyzed\n")
        f.write(f"✅ Found {stats['keywords_found_total']} mining-related keywords\n")
        f.write(f"✅ Identified {len(analysis_data['coordinates_found'])} coordinate references\n")
        f.write(f"✅ Extracted {len(analysis_data['dates_found'])} date references\n")
        f.write("✅ Document ready for integration with satellite detection system\n")
        
        f.write("\n" + "=" * 60 + "\n")
        f.write("Report generation completed successfully!\n")
    
    print(f"✅ Comprehensive report saved to: {os.path.basename(report_path)}")
    return report_path

def save_structured_data(analysis_data, output_dir):
    """Save analysis data in JSON format for programmatic use."""
    print("💾 Saving structured data...")
    
    json_path = os.path.join(output_dir, 'ntro_analysis_data.json')
    
    # Prepare data for JSON serialization
    json_data = {
        'analysis_timestamp': datetime.now().isoformat(),
        'document_analysis': analysis_data,
        'processing_info': {
            'script_version': '2.0',
            'processing_date': datetime.now().strftime('%Y-%m-%d'),
            'status': 'completed'
        }
    }
    
    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump(json_data, f, indent=2, ensure_ascii=False)
    
    print(f"✅ Structured data saved to: {os.path.basename(json_path)}")
    return json_path

# ============================================================================
# STEP 4: INTEGRATION WITH MINING DETECTION
# ============================================================================

def integrate_with_mining_results(analysis_data, output_dir):
    """
    Integrate NTRO analysis with existing mining detection results.
    
    Args:
        analysis_data (dict): NTRO analysis results
        output_dir (str): Output directory path
        
    Returns:
        bool: Success status
    """
    print("🔗 Integrating NTRO data with mining detection results...")
    
    # Check for existing mining detection results
    mining_stats_path = os.path.join(output_dir, 'mining_stats.csv')
    
    if not os.path.exists(mining_stats_path):
        print("⚠️ No existing mining detection results found")
        print("💡 Run the mining detection pipeline first: python run_pipeline.py")
        return False
    
    try:
        # Read existing mining results
        mining_stats = pd.read_csv(mining_stats_path)
        print(f"📊 Found {len(mining_stats)} mining detection records")
        
        # Create integration report
        integration_path = os.path.join(output_dir, 'NTRO_Mining_Integration_Report.txt')
        
        with open(integration_path, 'w', encoding='utf-8') as f:
            f.write("NTRO-MINING DETECTION INTEGRATION REPORT\n")
            f.write("=" * 50 + "\n")
            f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write("=" * 50 + "\n\n")
            
            # NTRO Analysis Summary
            f.write("📄 NTRO DOCUMENT ANALYSIS\n")
            f.write("-" * 28 + "\n")
            f.write("✅ NTRO Annexure document processed successfully\n")
            
            stats = analysis_data['content_statistics']
            f.write(f"✅ Analyzed {stats['pages_analyzed']} pages\n")
            f.write(f"✅ Found {stats['keywords_found_total']} relevant keywords\n")
            f.write(f"✅ Extracted {len(analysis_data['coordinates_found'])} coordinate references\n")
            f.write(f"✅ Identified {len(analysis_data['dates_found'])} date references\n")
            f.write("\n")
            
            # Mining Detection Summary
            f.write("🛰️ SATELLITE DETECTION RESULTS\n")
            f.write("-" * 30 + "\n")
            f.write(f"Total Mining Areas Detected: {len(mining_stats)}\n")
            
            if 'area_hectares' in mining_stats.columns:
                total_area = mining_stats['area_hectares'].sum()
                f.write(f"Total Mining Area: {total_area:.2f} hectares\n")
            
            legal_count = 0
            illegal_count = 0
            if 'legal_status' in mining_stats.columns:
                legal_count = len(mining_stats[mining_stats['legal_status'] == 'Legal'])
                illegal_count = len(mining_stats[mining_stats['legal_status'] == 'Illegal'])
                f.write(f"Legal Mining Areas: {legal_count}\n")
                f.write(f"Illegal Mining Areas: {illegal_count}\n")
            
            f.write("\n")
            
            # Integration Insights
            f.write("🔍 INTEGRATION INSIGHTS\n")
            f.write("-" * 22 + "\n")
            
            # Check for mining-related keywords in NTRO data
            mining_keywords = analysis_data['keywords_by_category'].get('mining_operations', [])
            legal_keywords = analysis_data['keywords_by_category'].get('legal_compliance', [])
            
            if mining_keywords:
                f.write(f"✅ NTRO document contains {len(mining_keywords)} mining operation references\n")
            if legal_keywords:
                f.write(f"✅ NTRO document contains {len(legal_keywords)} legal compliance references\n")
            
            f.write("\n")
            
            # Recommendations
            f.write("💡 RECOMMENDATIONS\n")
            f.write("-" * 17 + "\n")
            f.write("1. Cross-verify satellite detections with NTRO ground truth data\n")
            f.write("2. Use NTRO coordinate references for validation\n")
            f.write("3. Focus compliance monitoring on areas with legal keyword matches\n")
            f.write("4. Update monitoring protocols based on NTRO technical specifications\n")
            f.write("5. Implement continuous monitoring using identified parameters\n")
            
            if illegal_count > 0:
                f.write("6. ⚠️ PRIORITY: Investigate illegal mining areas immediately\n")
            
            f.write("\n")
            
            # Next Steps
            f.write("🎯 NEXT STEPS\n")
            f.write("-" * 11 + "\n")
            f.write("1. Review detailed NTRO analysis report\n")
            f.write("2. Examine satellite detection visualizations\n")
            f.write("3. Run enhanced mining detection with NTRO parameters\n")
            f.write("4. Generate compliance monitoring dashboard\n")
            f.write("5. Schedule regular monitoring updates\n")
        
        print(f"✅ Integration report saved to: {os.path.basename(integration_path)}")
        return True
        
    except Exception as e:
        print(f"❌ Error during integration: {e}")
        return False

# ============================================================================
# MAIN EXECUTION FUNCTION
# ============================================================================

def main():
    """
    Main function that orchestrates the entire NTRO processing workflow.
    """
    print("\n" + "=" * 70)
    print("🚀 NTRO DATASET PROCESSING SYSTEM")
    print("   Clear, Easy-to-Understand Mining Detection Analysis")
    print("=" * 70)
    print()
    
    # Setup paths
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_dir = os.path.dirname(script_dir)
    pdf_path = os.path.join(project_dir, 'Annexure_NTRO_SIH25232.pdf')
    output_dir = os.path.join(project_dir, 'outputs')
    
    # Create output directory
    os.makedirs(output_dir, exist_ok=True)
    
    # Check if PDF exists
    if not os.path.exists(pdf_path):
        print(f"❌ ERROR: PDF file not found at {pdf_path}")
        print("💡 Please ensure the NTRO PDF file is in the correct location")
        return False
    
    print(f"📁 Project Directory: {project_dir}")
    print(f"📄 Processing PDF: {os.path.basename(pdf_path)}")
    print(f"📂 Output Directory: {output_dir}")
    print()
    
    try:
        # Step 1: Extract PDF content
        print("STEP 1: PDF Content Extraction")
        print("-" * 35)
        pdf_data = extract_pdf_content(pdf_path)
        
        if not pdf_data['extraction_success']:
            print("❌ PDF extraction failed")
            return False
        
        print()
        
        # Step 2: Analyze content
        print("STEP 2: Content Analysis")
        print("-" * 25)
        analysis_data = analyze_ntro_content(pdf_data)
        
        if not analysis_data['analysis_success']:
            print("❌ Content analysis failed")
            return False
        
        print()
        
        # Step 3: Generate reports
        print("STEP 3: Report Generation")
        print("-" * 26)
        report_path = create_comprehensive_report(analysis_data, output_dir)
        json_path = save_structured_data(analysis_data, output_dir)
        
        print()
        
        # Step 4: Integration
        print("STEP 4: Mining Detection Integration")
        print("-" * 36)
        integration_success = integrate_with_mining_results(analysis_data, output_dir)
        
        print()
        
        # Final Summary
        print("=" * 70)
        print("🎉 PROCESSING COMPLETED SUCCESSFULLY!")
        print("=" * 70)
        
        print("\n📊 RESULTS SUMMARY:")
        stats = analysis_data['content_statistics']
        print(f"   • Pages Processed: {stats['pages_analyzed']}")
        print(f"   • Keywords Found: {stats['keywords_found_total']}")
        print(f"   • Coordinates Extracted: {len(analysis_data['coordinates_found'])}")
        print(f"   • Dates Identified: {len(analysis_data['dates_found'])}")
        
        print("\n📁 FILES GENERATED:")
        print(f"   • Comprehensive Report: {os.path.basename(report_path)}")
        print(f"   • Structured Data: {os.path.basename(json_path)}")
        if integration_success:
            print("   • Integration Report: NTRO_Mining_Integration_Report.txt")
        
        print("\n🎯 NEXT STEPS:")
        print("   1. Review the comprehensive analysis report")
        print("   2. Examine the structured JSON data")
        if integration_success:
            print("   3. Check the integration report for insights")
        else:
            print("   3. Run mining detection: python run_pipeline.py")
        print("   4. Use the web dashboard for interactive exploration")
        
        print("\n" + "=" * 70)
        
        return True
        
    except Exception as e:
        print(f"\n❌ UNEXPECTED ERROR: {e}")
        print("💡 Please check the error details and try again")
        return False

if __name__ == "__main__":
    success = main()
    if not success:
        print("\n⚠️ Processing failed. Check the error messages above.")
        sys.exit(1)
    else:
        print("\n✅ All processing completed successfully!")
        sys.exit(0)
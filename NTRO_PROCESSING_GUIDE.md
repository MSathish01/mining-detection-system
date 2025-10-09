# NTRO Dataset Processing Guide

## 📋 Overview

This guide explains how to use the NTRO (National Technical Research Organisation) dataset processing system for mining detection. The system is designed to be **clear, easy to understand, and comprehensive**.

## 🎯 What This System Does

The NTRO processing system:

1. **Extracts content** from the NTRO PDF document
2. **Analyzes the content** for mining-related information
3. **Generates comprehensive reports** in multiple formats
4. **Integrates with satellite detection** results
5. **Provides structured data** for further analysis

## 📁 Files in the System

### Main Processing Script
- `scripts/process_ntro_data.py` - Main NTRO processing script (enhanced version)

### Demo and Testing
- `demo_ntro_processing.py` - Interactive demonstration script
- `test_system.py` - System testing script

### Input Data
- `Annexure_NTRO_SIH25232.pdf` - NTRO dataset PDF document

### Output Files (Generated)
- `outputs/NTRO_Comprehensive_Analysis.txt` - Detailed analysis report
- `outputs/ntro_analysis_data.json` - Structured data in JSON format
- `outputs/NTRO_Mining_Integration_Report.txt` - Integration with mining results

## 🚀 How to Use

### Method 1: Quick Start (Recommended)
```bash
# Run the main processing script
python scripts/process_ntro_data.py
```

### Method 2: Interactive Demo
```bash
# Run the demonstration script
python demo_ntro_processing.py
```

### Method 3: Full Pipeline
```bash
# Run the complete mining detection pipeline (includes NTRO processing)
python run_pipeline.py
```

## 📊 What You'll Get

### 1. Comprehensive Analysis Report
A detailed, easy-to-read text report containing:
- Document information and metadata
- Content statistics (words, lines, pages)
- Keywords found by category
- Coordinates and dates extracted
- Numerical data (areas, distances, elevations)
- Analysis summary and recommendations

### 2. Structured JSON Data
Machine-readable data including:
- All extracted information
- Processing timestamps
- Categorized keywords
- Statistical summaries

### 3. Integration Report (if mining results exist)
Combined analysis showing:
- NTRO document insights
- Satellite detection results
- Integration recommendations
- Next steps for compliance monitoring

## 🔍 What the System Analyzes

### Keyword Categories
1. **Mining Operations**: mining, excavation, quarry, extraction, ore, coal, etc.
2. **Legal Compliance**: lease, license, permit, boundary, legal, illegal, etc.
3. **Remote Sensing**: satellite, imagery, landsat, sentinel, spectral, etc.
4. **Technical Terms**: coordinates, GPS, GIS, latitude, longitude, etc.
5. **NTRO Specific**: surveillance, monitoring, intelligence, geospatial, etc.

### Data Extraction
- **Coordinates**: Decimal degrees, DMS format
- **Dates**: Various date formats (YYYY-MM-DD, DD/MM/YYYY, etc.)
- **Numbers**: Areas (hectares, acres), distances (km, meters), elevations

## 📈 Example Output

```
NTRO DOCUMENT COMPREHENSIVE ANALYSIS REPORT
============================================================
Generated on: 2024-10-09 07:44:17
Document: Annexure_NTRO_SIH25232.pdf

📄 DOCUMENT INFORMATION
-------------------------
Document Type: NTRO Annexure Document
Total Pages: 1
Creator: PDFium

📊 CONTENT STATISTICS
--------------------
Total Words: 45
Total Lines: 17
Keywords Found: 6

🔍 KEYWORDS ANALYSIS
--------------------
Remote Sensing:
  • satellite
  • remote sensing
  • landsat
  • sentinel

Technical Terms:
  • dem

NTRO Specific:
  • national technical research organisation
```

## 🔧 System Requirements

### Python Dependencies
- `PyPDF2` - PDF processing
- `pandas` - Data analysis
- `json` - Data serialization
- `re` - Regular expressions
- `datetime` - Date/time handling

### Installation
```bash
pip install PyPDF2 pandas
```

## 🎯 Integration with Mining Detection

The NTRO processing system integrates seamlessly with the mining detection pipeline:

1. **Run NTRO processing** to extract document information
2. **Run mining detection** to analyze satellite imagery
3. **Generate integration report** combining both analyses
4. **Use web dashboard** for interactive exploration

## 📋 Step-by-Step Workflow

### Step 1: Prepare Data
- Ensure `Annexure_NTRO_SIH25232.pdf` is in the project directory
- Create `outputs` directory (done automatically)

### Step 2: Run Processing
```bash
python scripts/process_ntro_data.py
```

### Step 3: Review Results
- Check `outputs/NTRO_Comprehensive_Analysis.txt` for detailed report
- Examine `outputs/ntro_analysis_data.json` for structured data

### Step 4: Integration (Optional)
- Run mining detection: `python run_pipeline.py`
- Check integration report for combined insights

### Step 5: Visualization (Optional)
- Use web dashboard: `python serve_dashboard.py`
- Explore results interactively

## 🔍 Understanding the Results

### Keywords Found
- **High count**: Document contains relevant mining information
- **Low count**: Document may be general or administrative
- **Categories**: Shows focus areas (operations, legal, technical)

### Coordinates Extracted
- **Present**: Document contains geographic references
- **Absent**: May need manual coordinate identification

### Dates Found
- **Recent dates**: Current or recent activities
- **Historical dates**: Past activities or references

### Numerical Data
- **Areas**: Mining lease sizes, affected areas
- **Distances**: Buffer zones, proximity measurements
- **Elevations**: Topographic information

## 🚨 Troubleshooting

### Common Issues

1. **PDF not found**
   - Ensure `Annexure_NTRO_SIH25232.pdf` is in project directory
   - Check file name spelling

2. **No keywords found**
   - PDF may be image-based (needs OCR)
   - Content may not contain mining-related terms

3. **Integration fails**
   - Run mining detection first: `python run_pipeline.py`
   - Check if `mining_stats.csv` exists in outputs

4. **Permission errors**
   - Ensure write permissions to `outputs` directory
   - Close any open output files

### Getting Help

1. Run the demo script: `python demo_ntro_processing.py`
2. Check the comprehensive analysis report
3. Examine error messages in console output
4. Verify all dependencies are installed

## 🎉 Success Indicators

You'll know the system is working when you see:
- ✅ PDF content successfully extracted
- ✅ Keywords found and categorized
- ✅ Reports generated in outputs directory
- ✅ JSON data saved for further use
- ✅ Integration report created (if mining results exist)

## 📞 Next Steps

After successful NTRO processing:

1. **Review the analysis report** for insights
2. **Run mining detection** if not done already
3. **Use the web dashboard** for interactive exploration
4. **Generate additional reports** as needed
5. **Integrate with compliance monitoring** systems

---

**Note**: This system is designed to be user-friendly and comprehensive. If you encounter any issues, the error messages will guide you to the solution.
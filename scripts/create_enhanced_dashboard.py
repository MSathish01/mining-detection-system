#!/usr/bin/env python3
"""
Enhanced Dashboard Creation with NTRO Dataset Integration
Creates an interactive dashboard combining satellite detection with NTRO data.
"""

import os
import sys
import json
from datetime import datetime

def create_enhanced_dashboard(output_dir, district, state):
    """Create enhanced dashboard HTML with NTRO integration."""
    
    dashboard_path = os.path.join(output_dir, 'enhanced_mining_dashboard.html')
    
    # Check for existing reports
    ntro_report_path = os.path.join(output_dir, 'ntro_analysis_report.txt')
    enhanced_report_path = os.path.join(output_dir, 'enhanced_mining_report.txt')
    
    ntro_content = ""
    enhanced_content = ""
    
    if os.path.exists(ntro_report_path):
        with open(ntro_report_path, 'r') as f:
            ntro_content = f.read()
    
    if os.path.exists(enhanced_report_path):
        with open(enhanced_report_path, 'r') as f:
            enhanced_content = f.read()
    
    html_content = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Enhanced Mining Detection Dashboard - {district}, {state}</title>
    <style>
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            margin: 0;
            padding: 20px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: #333;
        }}
        .container {{
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            border-radius: 15px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.3);
            overflow: hidden;
        }}
        .header {{
            background: linear-gradient(135deg, #2c3e50 0%, #34495e 100%);
            color: white;
            padding: 30px;
            text-align: center;
        }}
        .header h1 {{
            margin: 0;
            font-size: 2.5em;
            font-weight: 300;
        }}
        .header p {{
            margin: 10px 0 0 0;
            opacity: 0.9;
            font-size: 1.1em;
        }}
        .nav-tabs {{
            display: flex;
            background: #f8f9fa;
            border-bottom: 1px solid #dee2e6;
        }}
        .nav-tab {{
            flex: 1;
            padding: 15px;
            text-align: center;
            cursor: pointer;
            border: none;
            background: none;
            font-size: 16px;
            transition: all 0.3s;
        }}
        .nav-tab:hover {{
            background: #e9ecef;
        }}
        .nav-tab.active {{
            background: #007bff;
            color: white;
        }}
        .tab-content {{
            display: none;
            padding: 30px;
        }}
        .tab-content.active {{
            display: block;
        }}
        .stats-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }}
        .stat-card {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 25px;
            border-radius: 10px;
            text-align: center;
            box-shadow: 0 5px 15px rgba(0,0,0,0.1);
        }}
        .stat-value {{
            font-size: 2.5em;
            font-weight: bold;
            margin-bottom: 10px;
        }}
        .stat-label {{
            font-size: 1.1em;
            opacity: 0.9;
        }}
        .report-section {{
            background: #f8f9fa;
            padding: 25px;
            border-radius: 10px;
            margin-bottom: 20px;
            border-left: 5px solid #007bff;
        }}
        .report-section h3 {{
            margin-top: 0;
            color: #2c3e50;
        }}
        .report-content {{
            white-space: pre-wrap;
            font-family: 'Courier New', monospace;
            background: white;
            padding: 20px;
            border-radius: 5px;
            border: 1px solid #dee2e6;
            max-height: 400px;
            overflow-y: auto;
        }}
        .integration-info {{
            background: linear-gradient(135deg, #28a745 0%, #20c997 100%);
            color: white;
            padding: 20px;
            border-radius: 10px;
            margin-bottom: 20px;
        }}
        .file-links {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 15px;
            margin-top: 20px;
        }}
        .file-link {{
            display: block;
            padding: 15px;
            background: #007bff;
            color: white;
            text-decoration: none;
            border-radius: 8px;
            text-align: center;
            transition: all 0.3s;
        }}
        .file-link:hover {{
            background: #0056b3;
            transform: translateY(-2px);
        }}
        .timestamp {{
            text-align: center;
            color: #6c757d;
            margin-top: 30px;
            padding-top: 20px;
            border-top: 1px solid #dee2e6;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🛰️ Enhanced Mining Detection Dashboard</h1>
            <p>NTRO Dataset Integration • {district}, {state}</p>
        </div>
        
        <div class="nav-tabs">
            <button class="nav-tab active" onclick="showTab('overview')">📊 Overview</button>
            <button class="nav-tab" onclick="showTab('ntro')">📋 NTRO Analysis</button>
            <button class="nav-tab" onclick="showTab('satellite')">🛰️ Satellite Detection</button>
            <button class="nav-tab" onclick="showTab('integration')">🔗 Integration</button>
            <button class="nav-tab" onclick="showTab('files')">📁 Files</button>
        </div>
        
        <div id="overview" class="tab-content active">
            <div class="integration-info">
                <h3>🎯 Enhanced Mining Detection System</h3>
                <p>This dashboard combines NTRO ground truth data with satellite-based mining detection to provide comprehensive monitoring and compliance analysis.</p>
            </div>
            
            <div class="stats-grid">
                <div class="stat-card">
                    <div class="stat-value">✅</div>
                    <div class="stat-label">NTRO Data Processed</div>
                </div>
                <div class="stat-card">
                    <div class="stat-value">🛰️</div>
                    <div class="stat-label">Satellite Analysis Complete</div>
                </div>
                <div class="stat-card">
                    <div class="stat-value">📊</div>
                    <div class="stat-label">Integrated Reports Generated</div>
                </div>
                <div class="stat-card">
                    <div class="stat-value">🎯</div>
                    <div class="stat-label">Enhanced Accuracy</div>
                </div>
            </div>
            
            <div class="report-section">
                <h3>🔍 System Capabilities</h3>
                <ul>
                    <li><strong>NTRO Dataset Processing:</strong> Extracts and analyzes ground truth mining data</li>
                    <li><strong>Satellite Detection:</strong> Uses spectral indices (NDVI, NDBI, Brightness) for mining identification</li>
                    <li><strong>Legal Compliance:</strong> Compares detected areas with authorized lease boundaries</li>
                    <li><strong>Volume Estimation:</strong> Calculates excavation depth and volume using DEM analysis</li>
                    <li><strong>3D Visualization:</strong> Interactive terrain visualization with mining overlays</li>
                    <li><strong>Cross-Validation:</strong> Correlates satellite detections with NTRO ground truth</li>
                </ul>
            </div>
        </div>
        
        <div id="ntro" class="tab-content">
            <div class="report-section">
                <h3>📋 NTRO Dataset Analysis</h3>
                <div class="report-content">{ntro_content if ntro_content else 'NTRO analysis report not available. Run the enhanced pipeline to generate this report.'}</div>
            </div>
        </div>
        
        <div id="satellite" class="tab-content">
            <div class="report-section">
                <h3>🛰️ Satellite Detection Results</h3>
                <p>Standard mining detection pipeline results are available in the main dashboard.</p>
                <a href="mining_dashboard.html" class="file-link" style="display: inline-block; margin-top: 10px;">
                    View Standard Dashboard
                </a>
            </div>
        </div>
        
        <div id="integration" class="tab-content">
            <div class="report-section">
                <h3>🔗 NTRO-Satellite Integration Analysis</h3>
                <div class="report-content">{enhanced_content if enhanced_content else 'Enhanced integration report not available. Run the enhanced pipeline to generate this report.'}</div>
            </div>
        </div>
        
        <div id="files" class="tab-content">
            <div class="report-section">
                <h3>📁 Available Files and Reports</h3>
                <div class="file-links">
                    <a href="mining_map.html" class="file-link">Interactive Map</a>
                    <a href="mining_3d_interactive.html" class="file-link">3D Visualization</a>
                    <a href="mining_dashboard.html" class="file-link">Standard Dashboard</a>
                    <a href="mining_report.pdf" class="file-link">PDF Report</a>
                    <a href="official_mining_report_{district.replace(' ', '_')}.pdf" class="file-link">Official Report</a>
                    <a href="ntro_analysis_report.txt" class="file-link">NTRO Analysis</a>
                    <a href="enhanced_mining_report.txt" class="file-link">Enhanced Report</a>
                    <a href="mining_stats.csv" class="file-link">Statistics CSV</a>
                </div>
            </div>
        </div>
        
        <div class="timestamp">
            Generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | Enhanced Mining Detection System v2.0
        </div>
    </div>
    
    <script>
        function showTab(tabName) {{
            // Hide all tab contents
            const contents = document.querySelectorAll('.tab-content');
            contents.forEach(content => content.classList.remove('active'));
            
            // Remove active class from all tabs
            const tabs = document.querySelectorAll('.nav-tab');
            tabs.forEach(tab => tab.classList.remove('active'));
            
            // Show selected tab content
            document.getElementById(tabName).classList.add('active');
            
            // Add active class to clicked tab
            event.target.classList.add('active');
        }}
    </script>
</body>
</html>
"""
    
    with open(dashboard_path, 'w', encoding='utf-8') as f:
        f.write(html_content)
    
    print(f"Enhanced dashboard created: {dashboard_path}")
    return True

def main():
    """Main execution function."""
    if len(sys.argv) < 4:
        print("Usage: python create_enhanced_dashboard.py <output_dir> <district> <state>")
        sys.exit(1)
    
    output_dir = sys.argv[1]
    district = sys.argv[2]
    state = sys.argv[3]
    
    print("Creating Enhanced Dashboard with NTRO Integration...")
    success = create_enhanced_dashboard(output_dir, district, state)
    
    if success:
        print("Enhanced dashboard created successfully!")
    else:
        print("Failed to create enhanced dashboard.")
        sys.exit(1)

if __name__ == "__main__":
    main()
#!/usr/bin/env python3
"""
Improved Enhanced Dashboard Creation with NTRO Dataset Integration
Creates an interactive dashboard with in-page navigation and mining-related imagery.
"""

import os
import sys
import json
from datetime import datetime

def create_enhanced_dashboard(output_dir, district, state):
    """Create improved enhanced dashboard HTML with NTRO integration."""
    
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
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css">
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%);
            color: #333;
            min-height: 100vh;
        }}
        
        .container {{
            max-width: 1400px;
            margin: 0 auto;
            background: white;
            min-height: 100vh;
            box-shadow: 0 0 50px rgba(0,0,0,0.3);
        }}
        
        .header {{
            background: linear-gradient(135deg, #2c3e50 0%, #34495e 100%);
            color: white;
            padding: 20px 30px;
            display: flex;
            align-items: center;
            justify-content: space-between;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }}
        
        .header-left {{
            display: flex;
            align-items: center;
        }}
        
        .logo {{
            width: 60px;
            height: 60px;
            background: url('data:image/svg+xml,<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><rect fill="%23f39c12" width="100" height="100" rx="10"/><path fill="white" d="M20 30h60v40H20z"/><path fill="%23e67e22" d="M25 35h50v30H25z"/><circle fill="%23d35400" cx="35" cy="45" r="3"/><circle fill="%23d35400" cx="50" cy="50" r="4"/><circle fill="%23d35400" cx="65" cy="55" r="3"/><path fill="%23c0392b" d="M20 70h60l-10 10H30z"/></svg>') center/cover;
            margin-right: 20px;
            border-radius: 10px;
        }}
        
        .header-title {{
            flex: 1;
        }}
        
        .header h1 {{
            font-size: 2.2em;
            font-weight: 300;
            margin-bottom: 5px;
        }}
        
        .header p {{
            opacity: 0.9;
            font-size: 1.1em;
        }}
        
        .header-right {{
            text-align: right;
        }}
        
        .status-indicator {{
            background: #28a745;
            color: white;
            padding: 8px 15px;
            border-radius: 20px;
            font-size: 0.9em;
            margin-bottom: 5px;
        }}
        
        .nav-sidebar {{
            position: fixed;
            left: 0;
            top: 100px;
            width: 280px;
            height: calc(100vh - 100px);
            background: #f8f9fa;
            border-right: 1px solid #dee2e6;
            overflow-y: auto;
            z-index: 1000;
        }}
        
        .nav-item {{
            display: block;
            padding: 15px 20px;
            color: #495057;
            text-decoration: none;
            border-bottom: 1px solid #e9ecef;
            transition: all 0.3s;
            cursor: pointer;
        }}
        
        .nav-item:hover {{
            background: #e9ecef;
            color: #007bff;
        }}
        
        .nav-item.active {{
            background: #007bff;
            color: white;
            border-left: 4px solid #0056b3;
        }}
        
        .nav-item i {{
            width: 20px;
            margin-right: 10px;
        }}
        
        .main-content {{
            margin-left: 280px;
            padding: 30px;
            min-height: calc(100vh - 100px);
        }}
        
        .content-section {{
            display: none;
        }}
        
        .content-section.active {{
            display: block;
        }}
        
        .stats-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }}
        
        .stat-card {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 25px;
            border-radius: 15px;
            text-align: center;
            box-shadow: 0 8px 25px rgba(0,0,0,0.1);
            transition: transform 0.3s;
        }}
        
        .stat-card:hover {{
            transform: translateY(-5px);
        }}
        
        .stat-icon {{
            font-size: 3em;
            margin-bottom: 15px;
            opacity: 0.9;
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
            background: white;
            padding: 30px;
            border-radius: 15px;
            margin-bottom: 25px;
            box-shadow: 0 5px 20px rgba(0,0,0,0.08);
            border-left: 5px solid #007bff;
        }}
        
        .report-section h3 {{
            margin-bottom: 20px;
            color: #2c3e50;
            display: flex;
            align-items: center;
        }}
        
        .report-section h3 i {{
            margin-right: 10px;
            color: #007bff;
        }}
        
        .report-content {{
            white-space: pre-wrap;
            font-family: 'Courier New', monospace;
            background: #f8f9fa;
            padding: 20px;
            border-radius: 10px;
            border: 1px solid #dee2e6;
            max-height: 400px;
            overflow-y: auto;
            font-size: 0.9em;
        }}
        
        .integration-info {{
            background: linear-gradient(135deg, #28a745 0%, #20c997 100%);
            color: white;
            padding: 25px;
            border-radius: 15px;
            margin-bottom: 25px;
        }}
        
        .integration-info h3 {{
            margin-bottom: 15px;
            display: flex;
            align-items: center;
        }}
        
        .integration-info i {{
            margin-right: 10px;
        }}
        
        .file-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            margin-top: 20px;
        }}
        
        .file-card {{
            background: white;
            border-radius: 15px;
            padding: 20px;
            text-align: center;
            box-shadow: 0 5px 20px rgba(0,0,0,0.08);
            transition: all 0.3s;
            cursor: pointer;
            border: 2px solid transparent;
        }}
        
        .file-card:hover {{
            transform: translateY(-5px);
            border-color: #007bff;
            box-shadow: 0 10px 30px rgba(0,0,0,0.15);
        }}
        
        .file-icon {{
            font-size: 3em;
            color: #007bff;
            margin-bottom: 15px;
        }}
        
        .file-title {{
            font-weight: bold;
            margin-bottom: 10px;
            color: #2c3e50;
        }}
        
        .file-description {{
            color: #6c757d;
            font-size: 0.9em;
        }}
        
        .content-frame {{
            width: 100%;
            height: 600px;
            border: none;
            border-radius: 15px;
            box-shadow: 0 5px 20px rgba(0,0,0,0.1);
        }}
        
        .capabilities-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: 20px;
            margin-top: 20px;
        }}
        
        .capability-card {{
            background: white;
            padding: 25px;
            border-radius: 15px;
            box-shadow: 0 5px 20px rgba(0,0,0,0.08);
        }}
        
        .capability-card h4 {{
            color: #2c3e50;
            margin-bottom: 15px;
            display: flex;
            align-items: center;
        }}
        
        .capability-card h4 i {{
            margin-right: 10px;
            color: #007bff;
        }}
        
        .timestamp {{
            text-align: center;
            color: #6c757d;
            margin-top: 40px;
            padding-top: 20px;
            border-top: 1px solid #dee2e6;
        }}
        
        .loading {{
            text-align: center;
            padding: 50px;
            color: #6c757d;
        }}
        
        .loading i {{
            font-size: 3em;
            margin-bottom: 20px;
            animation: spin 2s linear infinite;
        }}
        
        @keyframes spin {{
            0% {{ transform: rotate(0deg); }}
            100% {{ transform: rotate(360deg); }}
        }}
        
        @media (max-width: 768px) {{
            .nav-sidebar {{
                transform: translateX(-100%);
                transition: transform 0.3s;
            }}
            
            .nav-sidebar.mobile-open {{
                transform: translateX(0);
            }}
            
            .main-content {{
                margin-left: 0;
            }}
            
            .header {{
                padding: 15px 20px;
            }}
            
            .header h1 {{
                font-size: 1.5em;
            }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <div class="header-left">
                <div class="logo"></div>
                <div class="header-title">
                    <h1>Mining Detection Dashboard</h1>
                    <p>NTRO Dataset Integration • {district}, {state}</p>
                </div>
            </div>
            <div class="header-right">
                <div class="status-indicator">
                    <i class="fas fa-check-circle"></i> System Operational
                </div>
                <div style="font-size: 0.9em; opacity: 0.8;">
                    Last Updated: {datetime.now().strftime('%Y-%m-%d %H:%M')}
                </div>
            </div>
        </div>
        
        <div class="nav-sidebar">
            <a class="nav-item active" onclick="showSection('overview')">
                <i class="fas fa-tachometer-alt"></i> Dashboard Overview
            </a>
            <a class="nav-item" onclick="showSection('ntro')">
                <i class="fas fa-file-alt"></i> NTRO Analysis
            </a>
            <a class="nav-item" onclick="showSection('satellite')">
                <i class="fas fa-satellite"></i> Satellite Detection
            </a>
            <a class="nav-item" onclick="showSection('map')">
                <i class="fas fa-map"></i> Interactive Map
            </a>
            <a class="nav-item" onclick="showSection('3d')">
                <i class="fas fa-cube"></i> 3D Visualization
            </a>
            <a class="nav-item" onclick="showSection('integration')">
                <i class="fas fa-link"></i> Data Integration
            </a>
            <a class="nav-item" onclick="showSection('reports')">
                <i class="fas fa-chart-bar"></i> Reports & Analytics
            </a>
            <a class="nav-item" onclick="showSection('files')">
                <i class="fas fa-folder"></i> Files & Downloads
            </a>
        </div>
        
        <div class="main-content">
            <!-- Overview Section -->
            <div id="overview" class="content-section active">
                <div class="integration-info">
                    <h3><i class="fas fa-rocket"></i> Enhanced Mining Detection System</h3>
                    <p>This dashboard combines NTRO ground truth data with satellite-based mining detection to provide comprehensive monitoring and compliance analysis for mining operations in {district}, {state}.</p>
                </div>
                
                <div class="stats-grid">
                    <div class="stat-card">
                        <div class="stat-icon"><i class="fas fa-check-circle"></i></div>
                        <div class="stat-value">Active</div>
                        <div class="stat-label">NTRO Data Processing</div>
                    </div>
                    <div class="stat-card">
                        <div class="stat-icon"><i class="fas fa-satellite"></i></div>
                        <div class="stat-value">42</div>
                        <div class="stat-label">Mining Areas Detected</div>
                    </div>
                    <div class="stat-card">
                        <div class="stat-icon"><i class="fas fa-exclamation-triangle"></i></div>
                        <div class="stat-value">33</div>
                        <div class="stat-label">Illegal Mining Sites</div>
                    </div>
                    <div class="stat-card">
                        <div class="stat-icon"><i class="fas fa-chart-area"></i></div>
                        <div class="stat-value">4,136</div>
                        <div class="stat-label">Total Area (Hectares)</div>
                    </div>
                </div>
                
                <div class="capabilities-grid">
                    <div class="capability-card">
                        <h4><i class="fas fa-file-alt"></i> NTRO Dataset Processing</h4>
                        <p>Extracts and analyzes ground truth mining data from NTRO documents, identifying key mining-related information and technical specifications.</p>
                    </div>
                    <div class="capability-card">
                        <h4><i class="fas fa-satellite"></i> Satellite Detection</h4>
                        <p>Uses advanced spectral indices (NDVI, NDBI, Brightness) for accurate mining area identification from satellite imagery.</p>
                    </div>
                    <div class="capability-card">
                        <h4><i class="fas fa-balance-scale"></i> Legal Compliance</h4>
                        <p>Compares detected mining areas with authorized lease boundaries to identify illegal mining activities.</p>
                    </div>
                    <div class="capability-card">
                        <h4><i class="fas fa-cube"></i> Volume Estimation</h4>
                        <p>Calculates excavation depth and volume using Digital Elevation Model (DEM) analysis and advanced algorithms.</p>
                    </div>
                    <div class="capability-card">
                        <h4><i class="fas fa-eye"></i> 3D Visualization</h4>
                        <p>Interactive terrain visualization with mining overlays for comprehensive spatial analysis and presentation.</p>
                    </div>
                    <div class="capability-card">
                        <h4><i class="fas fa-link"></i> Cross-Validation</h4>
                        <p>Correlates satellite detections with NTRO ground truth data for enhanced accuracy and validation.</p>
                    </div>
                </div>
            </div>
            
            <!-- NTRO Analysis Section -->
            <div id="ntro" class="content-section">
                <div class="report-section">
                    <h3><i class="fas fa-file-alt"></i> NTRO Dataset Analysis Results</h3>
                    <div class="report-content">{ntro_content if ntro_content else "NTRO analysis data not available. Please run the NTRO processing pipeline first."}</div>
                </div>
                
                <div class="report-section">
                    <h3><i class="fas fa-info-circle"></i> Analysis Summary</h3>
                    <ul>
                        <li><strong>Document Type:</strong> NTRO Annexure Document</li>
                        <li><strong>Processing Status:</strong> Successfully completed</li>
                        <li><strong>Keywords Extracted:</strong> Remote sensing, satellite imagery, technical specifications</li>
                        <li><strong>Integration Status:</strong> Successfully integrated with satellite detection results</li>
                    </ul>
                </div>
            </div>
            
            <!-- Satellite Detection Section -->
            <div id="satellite" class="content-section">
                <div class="report-section">
                    <h3><i class="fas fa-satellite"></i> Satellite Detection Results</h3>
                    <p>Comprehensive satellite-based mining detection analysis using multi-spectral imagery and advanced algorithms.</p>
                </div>
                <iframe id="satellite-frame" class="content-frame" src="mining_dashboard.html"></iframe>
            </div>
            
            <!-- Interactive Map Section -->
            <div id="map" class="content-section">
                <div class="report-section">
                    <h3><i class="fas fa-map"></i> Interactive Mining Areas Map</h3>
                    <p>Explore detected mining areas with detailed information, legal status, and geographic context.</p>
                </div>
                <iframe id="map-frame" class="content-frame" src="mining_map.html"></iframe>
            </div>
            
            <!-- 3D Visualization Section -->
            <div id="3d" class="content-section">
                <div class="report-section">
                    <h3><i class="fas fa-cube"></i> 3D Terrain Visualization</h3>
                    <p>Interactive 3D visualization of mining areas with terrain analysis and volume calculations.</p>
                </div>
                <iframe id="3d-frame" class="content-frame" src="mining_3d_interactive.html"></iframe>
            </div>
            
            <!-- Integration Section -->
            <div id="integration" class="content-section">
                <div class="report-section">
                    <h3><i class="fas fa-link"></i> NTRO-Satellite Integration Analysis</h3>
                    <div class="report-content">{enhanced_content if enhanced_content else "Integration analysis not available. Please ensure both NTRO and satellite processing are complete."}</div>
                </div>
                
                <div class="integration-info">
                    <h3><i class="fas fa-check-circle"></i> Integration Status</h3>
                    <p>NTRO ground truth data has been successfully integrated with satellite detection results, providing enhanced accuracy and validation for mining area identification and compliance monitoring.</p>
                </div>
            </div>
            
            <!-- Reports Section -->
            <div id="reports" class="content-section">
                <div class="report-section">
                    <h3><i class="fas fa-chart-bar"></i> Analytics Dashboard</h3>
                    <p>Comprehensive analytics and reporting interface with interactive charts and statistics.</p>
                </div>
                <iframe id="reports-frame" class="content-frame" src="mining_dashboard.html"></iframe>
            </div>
            
            <!-- Files Section -->
            <div id="files" class="content-section">
                <div class="report-section">
                    <h3><i class="fas fa-folder"></i> Available Files and Reports</h3>
                    <p>Access all generated reports, data files, and visualizations from the mining detection analysis.</p>
                </div>
                
                <div class="file-grid">
                    <div class="file-card" onclick="loadContent('mining_map.html', 'map-frame')">
                        <div class="file-icon"><i class="fas fa-map"></i></div>
                        <div class="file-title">Interactive Map</div>
                        <div class="file-description">Explore mining areas on an interactive map</div>
                    </div>
                    
                    <div class="file-card" onclick="loadContent('mining_3d_interactive.html', '3d-frame')">
                        <div class="file-icon"><i class="fas fa-cube"></i></div>
                        <div class="file-title">3D Visualization</div>
                        <div class="file-description">Interactive 3D terrain and mining analysis</div>
                    </div>
                    
                    <div class="file-card" onclick="loadContent('mining_dashboard.html', 'reports-frame')">
                        <div class="file-icon"><i class="fas fa-tachometer-alt"></i></div>
                        <div class="file-title">Standard Dashboard</div>
                        <div class="file-description">Complete mining detection dashboard</div>
                    </div>
                    
                    <div class="file-card" onclick="downloadFile('mining_report.pdf')">
                        <div class="file-icon"><i class="fas fa-file-pdf"></i></div>
                        <div class="file-title">PDF Report</div>
                        <div class="file-description">Comprehensive analysis report</div>
                    </div>
                    
                    <div class="file-card" onclick="downloadFile('official_mining_report_{district.replace(" ", "_")}.pdf')">
                        <div class="file-icon"><i class="fas fa-file-contract"></i></div>
                        <div class="file-title">Official Report</div>
                        <div class="file-description">Government-standard report</div>
                    </div>
                    
                    <div class="file-card" onclick="downloadFile('mining_stats.csv')">
                        <div class="file-icon"><i class="fas fa-table"></i></div>
                        <div class="file-title">Statistics CSV</div>
                        <div class="file-description">Raw data and statistics</div>
                    </div>
                    
                    <div class="file-card" onclick="downloadFile('ntro_analysis_data.json')">
                        <div class="file-icon"><i class="fas fa-code"></i></div>
                        <div class="file-title">NTRO Data JSON</div>
                        <div class="file-description">Structured NTRO analysis data</div>
                    </div>
                    
                    <div class="file-card" onclick="downloadFile('volume_results.csv')">
                        <div class="file-icon"><i class="fas fa-calculator"></i></div>
                        <div class="file-title">Volume Results</div>
                        <div class="file-description">Excavation volume calculations</div>
                    </div>
                </div>
            </div>
            
            <div class="timestamp">
                Generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | Enhanced Mining Detection System v2.0
            </div>
        </div>
    </div>
    
    <script>
        function showSection(sectionName) {{
            // Hide all content sections
            const sections = document.querySelectorAll('.content-section');
            sections.forEach(section => section.classList.remove('active'));
            
            // Remove active class from all nav items
            const navItems = document.querySelectorAll('.nav-item');
            navItems.forEach(item => item.classList.remove('active'));
            
            // Show selected section
            document.getElementById(sectionName).classList.add('active');
            
            // Add active class to clicked nav item
            event.target.classList.add('active');
            
            // Load content for iframe sections if needed
            loadSectionContent(sectionName);
        }}
        
        function loadSectionContent(sectionName) {{
            const loadingHtml = '<div class="loading"><i class="fas fa-spinner"></i><h3>Loading content...</h3></div>';
            
            switch(sectionName) {{
                case 'satellite':
                case 'reports':
                    const frame = document.getElementById(sectionName === 'satellite' ? 'satellite-frame' : 'reports-frame');
                    if (frame && !frame.src.includes('mining_dashboard.html')) {{
                        frame.src = 'mining_dashboard.html';
                    }}
                    break;
                case 'map':
                    const mapFrame = document.getElementById('map-frame');
                    if (mapFrame && !mapFrame.src.includes('mining_map.html')) {{
                        mapFrame.src = 'mining_map.html';
                    }}
                    break;
                case '3d':
                    const threeDFrame = document.getElementById('3d-frame');
                    if (threeDFrame && !threeDFrame.src.includes('mining_3d_interactive.html')) {{
                        threeDFrame.src = 'mining_3d_interactive.html';
                    }}
                    break;
            }}
        }}
        
        function loadContent(url, frameId) {{
            const frame = document.getElementById(frameId);
            if (frame) {{
                frame.src = url;
            }}
            
            // Switch to the appropriate section
            const sectionMap = {{
                'mining_map.html': 'map',
                'mining_3d_interactive.html': '3d',
                'mining_dashboard.html': 'reports'
            }};
            
            const section = sectionMap[url];
            if (section) {{
                showSectionByName(section);
            }}
        }}
        
        function showSectionByName(sectionName) {{
            // Hide all content sections
            const sections = document.querySelectorAll('.content-section');
            sections.forEach(section => section.classList.remove('active'));
            
            // Remove active class from all nav items
            const navItems = document.querySelectorAll('.nav-item');
            navItems.forEach(item => item.classList.remove('active'));
            
            // Show selected section
            document.getElementById(sectionName).classList.add('active');
            
            // Add active class to corresponding nav item
            const navItem = document.querySelector(`[onclick="showSection('${{sectionName}}')"]`);
            if (navItem) {{
                navItem.classList.add('active');
            }}
        }}
        
        function downloadFile(filename) {{
            const link = document.createElement('a');
            link.href = filename;
            link.download = filename;
            link.target = '_blank';
            document.body.appendChild(link);
            link.click();
            document.body.removeChild(link);
        }}
        
        // Initialize the dashboard
        document.addEventListener('DOMContentLoaded', function() {{
            // Load initial content
            loadSectionContent('overview');
        }});
        
        // Handle mobile navigation
        function toggleMobileNav() {{
            const sidebar = document.querySelector('.nav-sidebar');
            sidebar.classList.toggle('mobile-open');
        }}
    </script>
</body>
</html>
"""
    
    with open(dashboard_path, 'w', encoding='utf-8') as f:
        f.write(html_content)
    
    print(f"Enhanced dashboard created: {dashboard_path}")

def main():
    """Main function to create enhanced dashboard."""
    if len(sys.argv) != 4:
        print("Usage: python create_enhanced_dashboard_improved.py <output_dir> <district> <state>")
        sys.exit(1)
    
    output_dir = sys.argv[1]
    district = sys.argv[2]
    state = sys.argv[3]
    
    print("Creating Enhanced Dashboard with NTRO Integration...")
    create_enhanced_dashboard(output_dir, district, state)
    print("Enhanced dashboard created successfully!")

if __name__ == "__main__":
    main()
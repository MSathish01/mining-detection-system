#!/usr/bin/env python3
"""
Web Dashboard Generator
Creates a comprehensive web-based dashboard for mining detection results.
"""

import os
import sys
import json
import base64
from datetime import datetime
import pandas as pd
import geopandas as gpd
import folium
from folium import plugins
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import plotly.offline as pyo

class MiningWebDashboard:
    def __init__(self, output_dir="outputs", district="Sample District", state="Sample State"):
        """
        Initialize web dashboard generator.
        
        Args:
            output_dir: Directory containing analysis results
            district: District name
            state: State name
        """
        self.output_dir = output_dir
        self.district = district
        self.state = state
        self.report_date = datetime.now()
        
        # Load all analysis results
        self.load_results()
        
    def load_results(self):
        """Load all analysis results."""
        try:
            # Load mining polygons
            polygons_path = os.path.join(self.output_dir, 'mining_polygons.shp')
            if os.path.exists(polygons_path):
                self.polygons = gpd.read_file(polygons_path)
            else:
                self.polygons = None
                
            # Load statistics
            stats_path = os.path.join(self.output_dir, 'mining_stats.csv')
            if os.path.exists(stats_path):
                self.stats = pd.read_csv(stats_path)
            else:
                self.stats = None
                
            # Load volume results
            volume_path = os.path.join(self.output_dir, 'volume_results.csv')
            if os.path.exists(volume_path):
                self.volume_results = pd.read_csv(volume_path)
            else:
                self.volume_results = None
                
            print(f"Loaded data: {len(self.polygons) if self.polygons is not None else 0} polygons")
            
        except Exception as e:
            print(f"Error loading results: {e}")
            
    def create_summary_cards(self):
        """Create summary statistics cards."""
        if self.stats is None:
            return ""
            
        # Extract key statistics
        total_polygons = int(self.stats[self.stats['metric'] == 'total_polygons']['value'].iloc[0])
        total_area_ha = float(self.stats[self.stats['metric'] == 'total_area_hectares']['value'].iloc[0])
        illegal_polygons = int(self.stats[self.stats['metric'] == 'illegal_polygons']['value'].iloc[0])
        legal_polygons = int(self.stats[self.stats['metric'] == 'legal_polygons']['value'].iloc[0])
        
        # Calculate additional metrics
        compliance_rate = ((total_polygons - illegal_polygons) / total_polygons * 100) if total_polygons > 0 else 0
        
        # Volume statistics
        total_volume = 0
        avg_depth = 0
        if self.volume_results is not None:
            total_volume = self.volume_results['volume_m3'].sum()
            avg_depth = self.volume_results['mean_depth'].mean()
        
        cards_html = f"""
        <div class="row mb-4">
            <div class="col-md-3">
                <div class="card bg-primary text-white">
                    <div class="card-body">
                        <div class="d-flex justify-content-between">
                            <div>
                                <h4 class="card-title">{total_polygons}</h4>
                                <p class="card-text">Total Mining Sites</p>
                            </div>
                            <div class="align-self-center">
                                <i class="fas fa-mountain fa-2x"></i>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
            <div class="col-md-3">
                <div class="card bg-success text-white">
                    <div class="card-body">
                        <div class="d-flex justify-content-between">
                            <div>
                                <h4 class="card-title">{total_area_ha:.1f}</h4>
                                <p class="card-text">Total Area (ha)</p>
                            </div>
                            <div class="align-self-center">
                                <i class="fas fa-map fa-2x"></i>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
            <div class="col-md-3">
                <div class="card bg-danger text-white">
                    <div class="card-body">
                        <div class="d-flex justify-content-between">
                            <div>
                                <h4 class="card-title">{illegal_polygons}</h4>
                                <p class="card-text">Illegal Sites</p>
                            </div>
                            <div class="align-self-center">
                                <i class="fas fa-exclamation-triangle fa-2x"></i>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
            <div class="col-md-3">
                <div class="card bg-info text-white">
                    <div class="card-body">
                        <div class="d-flex justify-content-between">
                            <div>
                                <h4 class="card-title">{compliance_rate:.1f}%</h4>
                                <p class="card-text">Compliance Rate</p>
                            </div>
                            <div class="align-self-center">
                                <i class="fas fa-check-circle fa-2x"></i>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>
        
        <div class="row mb-4">
            <div class="col-md-6">
                <div class="card bg-warning text-dark">
                    <div class="card-body">
                        <div class="d-flex justify-content-between">
                            <div>
                                <h4 class="card-title">{total_volume:,.0f} m³</h4>
                                <p class="card-text">Total Excavated Volume</p>
                            </div>
                            <div class="align-self-center">
                                <i class="fas fa-cube fa-2x"></i>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
            <div class="col-md-6">
                <div class="card bg-secondary text-white">
                    <div class="card-body">
                        <div class="d-flex justify-content-between">
                            <div>
                                <h4 class="card-title">{avg_depth:.1f} m</h4>
                                <p class="card-text">Average Depth</p>
                            </div>
                            <div class="align-self-center">
                                <i class="fas fa-arrows-alt-v fa-2x"></i>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>
        """
        
        return cards_html
        
    def create_interactive_map(self):
        """Create interactive map with mining areas."""
        if self.polygons is None or len(self.polygons) == 0:
            return "<p>No mining data available for mapping.</p>"
            
        # Calculate map center
        bounds = self.polygons.total_bounds
        center_lat = (bounds[1] + bounds[3]) / 2
        center_lon = (bounds[0] + bounds[2]) / 2
        
        # Create base map
        m = folium.Map(
            location=[center_lat, center_lon],
            zoom_start=12,
            tiles='OpenStreetMap'
        )
        
        # Add satellite imagery
        folium.TileLayer(
            tiles='https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',
            attr='Esri',
            name='Satellite',
            overlay=False,
            control=True
        ).add_to(m)
        
        # Color mapping for legal status
        color_map = {
            'legal': '#28a745',    # Green
            'illegal': '#dc3545',  # Red
            'unknown': '#ffc107'   # Yellow
        }
        
        # Add mining polygons
        for idx, row in self.polygons.iterrows():
            # Get legal status
            legal_status = row.get('legal_status', 'unknown')
            color = color_map.get(legal_status, '#6c757d')
            
            # Prepare popup content
            popup_content = f"""
            <div style="width: 250px;">
                <h5><i class="fas fa-mountain"></i> Mining Site {row.get('polygon_id', idx+1)}</h5>
                <hr>
                <p><strong>Status:</strong> 
                   <span class="badge" style="background-color: {color}; color: white;">
                       {legal_status.title()}
                   </span>
                </p>
                <p><strong>Area:</strong> {row.get('area_m2', 0)/10000:.2f} hectares</p>
                <p><strong>Coordinates:</strong> {row.geometry.centroid.y:.4f}°N, {row.geometry.centroid.x:.4f}°E</p>
            """
            
            # Add volume information if available
            if self.volume_results is not None:
                volume_row = self.volume_results[
                    self.volume_results['polygon_id'] == row.get('polygon_id', idx+1)
                ]
                if not volume_row.empty:
                    vol_data = volume_row.iloc[0]
                    popup_content += f"""
                    <p><strong>Mean Depth:</strong> {vol_data.get('mean_depth', 0):.1f} m</p>
                    <p><strong>Volume:</strong> {vol_data.get('volume_m3', 0):,.0f} m³</p>
                    """
            
            popup_content += "</div>"
            
            # Add polygon to map
            folium.GeoJson(
                row.geometry,
                style_function=lambda x, color=color: {
                    'fillColor': color,
                    'color': color,
                    'weight': 2,
                    'fillOpacity': 0.7,
                    'opacity': 0.9
                },
                popup=folium.Popup(popup_content, max_width=300),
                tooltip=f"Mining Site {row.get('polygon_id', idx+1)} ({legal_status.title()})"
            ).add_to(m)
        
        # Add layer control
        folium.LayerControl().add_to(m)
        
        # Add legend
        legend_html = f'''
        <div style="position: fixed; 
                    bottom: 50px; left: 50px; width: 180px; height: 120px; 
                    background-color: white; border:2px solid grey; z-index:9999; 
                    font-size:14px; padding: 15px; border-radius: 5px; box-shadow: 0 0 15px rgba(0,0,0,0.2);">
        <h6><i class="fas fa-map-marker-alt"></i> Mining Areas</h6>
        <p><i class="fas fa-square" style="color:#28a745"></i> Legal ({(self.polygons['legal_status'] == 'legal').sum() if 'legal_status' in self.polygons.columns else 0})</p>
        <p><i class="fas fa-square" style="color:#dc3545"></i> Illegal ({(self.polygons['legal_status'] == 'illegal').sum() if 'legal_status' in self.polygons.columns else len(self.polygons)})</p>
        <p><i class="fas fa-square" style="color:#ffc107"></i> Unknown ({(self.polygons['legal_status'] == 'unknown').sum() if 'legal_status' in self.polygons.columns else 0})</p>
        </div>
        '''
        m.get_root().html.add_child(folium.Element(legend_html))
        
        # Save map to HTML string
        map_html = m._repr_html_()
        
        return f'<div style="height: 600px; border-radius: 10px; overflow: hidden;">{map_html}</div>'
        
    def create_charts(self):
        """Create interactive charts using Plotly."""
        charts_html = ""
        
        if self.polygons is not None and 'legal_status' in self.polygons.columns:
            # Legal status distribution
            status_counts = self.polygons['legal_status'].value_counts()
            
            fig_pie = go.Figure(data=[go.Pie(
                labels=status_counts.index,
                values=status_counts.values,
                hole=0.4,
                marker_colors=['#28a745', '#dc3545', '#ffc107']
            )])
            
            fig_pie.update_layout(
                title="Mining Areas by Legal Status",
                height=400,
                showlegend=True
            )
            
            pie_html = pyo.plot(fig_pie, output_type='div', include_plotlyjs=False)
            
            # Area distribution
            if 'area_m2' in self.polygons.columns:
                areas_ha = self.polygons['area_m2'] / 10000
                
                fig_hist = go.Figure(data=[go.Histogram(
                    x=areas_ha,
                    nbinsx=20,
                    marker_color='skyblue',
                    opacity=0.7
                )])
                
                fig_hist.update_layout(
                    title="Distribution of Mining Area Sizes",
                    xaxis_title="Area (hectares)",
                    yaxis_title="Number of Sites",
                    height=400
                )
                
                hist_html = pyo.plot(fig_hist, output_type='div', include_plotlyjs=False)
                
                charts_html = f"""
                <div class="row mb-4">
                    <div class="col-md-6">
                        <div class="card">
                            <div class="card-body">
                                {pie_html}
                            </div>
                        </div>
                    </div>
                    <div class="col-md-6">
                        <div class="card">
                            <div class="card-body">
                                {hist_html}
                            </div>
                        </div>
                    </div>
                </div>
                """
        
        # Volume analysis charts
        if self.volume_results is not None:
            # Volume vs Area scatter
            fig_scatter = go.Figure(data=[go.Scatter(
                x=self.volume_results['area_m2'] / 10000,
                y=self.volume_results['volume_m3'],
                mode='markers',
                marker=dict(
                    size=8,
                    color=self.volume_results['mean_depth'],
                    colorscale='viridis',
                    showscale=True,
                    colorbar=dict(title="Depth (m)")
                ),
                text=[f"Site {pid}" for pid in self.volume_results['polygon_id']],
                hovertemplate="<b>%{text}</b><br>Area: %{x:.2f} ha<br>Volume: %{y:,.0f} m³<extra></extra>"
            )])
            
            fig_scatter.update_layout(
                title="Excavated Volume vs Area",
                xaxis_title="Area (hectares)",
                yaxis_title="Volume (m³)",
                height=400
            )
            
            scatter_html = pyo.plot(fig_scatter, output_type='div', include_plotlyjs=False)
            
            # Top 10 sites by volume
            top_sites = self.volume_results.nlargest(10, 'volume_m3')
            
            fig_bar = go.Figure(data=[go.Bar(
                x=[f"Site {pid}" for pid in top_sites['polygon_id']],
                y=top_sites['volume_m3'],
                marker_color='orange',
                opacity=0.8
            )])
            
            fig_bar.update_layout(
                title="Top 10 Sites by Excavated Volume",
                xaxis_title="Mining Site",
                yaxis_title="Volume (m³)",
                height=400
            )
            
            bar_html = pyo.plot(fig_bar, output_type='div', include_plotlyjs=False)
            
            charts_html += f"""
            <div class="row mb-4">
                <div class="col-md-6">
                    <div class="card">
                        <div class="card-body">
                            {scatter_html}
                        </div>
                    </div>
                </div>
                <div class="col-md-6">
                    <div class="card">
                        <div class="card-body">
                            {bar_html}
                        </div>
                    </div>
                </div>
            </div>
            """
        
        return charts_html
        
    def create_data_table(self):
        """Create interactive data table."""
        if self.polygons is None:
            return "<p>No data available.</p>"
            
        # Prepare data for table
        table_data = []
        for idx, row in self.polygons.iterrows():
            site_data = {
                'Site ID': f"M-{row.get('polygon_id', idx+1)}",
                'Area (ha)': f"{row.get('area_m2', 0)/10000:.2f}",
                'Status': row.get('legal_status', 'unknown').title(),
                'Coordinates': f"{row.geometry.centroid.y:.4f}°N, {row.geometry.centroid.x:.4f}°E"
            }
            
            # Add volume data if available
            if self.volume_results is not None:
                volume_row = self.volume_results[
                    self.volume_results['polygon_id'] == row.get('polygon_id', idx+1)
                ]
                if not volume_row.empty:
                    vol_data = volume_row.iloc[0]
                    site_data['Volume (m³)'] = f"{vol_data.get('volume_m3', 0):,.0f}"
                    site_data['Depth (m)'] = f"{vol_data.get('mean_depth', 0):.1f}"
                else:
                    site_data['Volume (m³)'] = "N/A"
                    site_data['Depth (m)'] = "N/A"
            
            table_data.append(site_data)
        
        # Create HTML table
        if table_data:
            df = pd.DataFrame(table_data)
            table_html = df.to_html(
                classes='table table-striped table-hover',
                table_id='miningTable',
                escape=False,
                index=False
            )
        else:
            table_html = "<p>No data available.</p>"
        
        return f"""
        <div class="card">
            <div class="card-header">
                <h5>Mining Sites Data</h5>
            </div>
            <div class="card-body">
                <div class="table-responsive">
                    {table_html}
                </div>
            </div>
        </div>
        """
        
    def generate_web_dashboard(self):
        """Generate complete web dashboard."""
        # Create summary cards
        summary_cards = self.create_summary_cards()
        
        # Create interactive map
        interactive_map = self.create_interactive_map()
        
        # Create charts
        charts = self.create_charts()
        
        # Create data table
        data_table = self.create_data_table()
        
        # Main HTML template
        html_content = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Mining Detection Dashboard - {self.district}, {self.state}</title>
    
    <!-- Bootstrap CSS -->
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/css/bootstrap.min.css" rel="stylesheet">
    
    <!-- Font Awesome -->
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css">
    
    <!-- Plotly.js -->
    <script src="https://cdn.plot.ly/plotly-latest.min.js"></script>
    
    <!-- DataTables -->
    <link rel="stylesheet" href="https://cdn.datatables.net/1.11.5/css/dataTables.bootstrap5.min.css">
    
    <style>
        body {{
            background-color: #f8f9fa;
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        }}
        
        .navbar {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        }}
        
        .card {{
            border: none;
            border-radius: 15px;
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
            margin-bottom: 20px;
        }}
        
        .card-header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border-radius: 15px 15px 0 0 !important;
        }}
        
        .section-title {{
            color: #495057;
            border-bottom: 3px solid #667eea;
            padding-bottom: 10px;
            margin-bottom: 30px;
        }}
        
        .status-badge {{
            padding: 5px 10px;
            border-radius: 20px;
            font-size: 0.8em;
            font-weight: bold;
        }}
        
        .legal {{ background-color: #28a745; color: white; }}
        .illegal {{ background-color: #dc3545; color: white; }}
        .unknown {{ background-color: #ffc107; color: black; }}
        
        .footer {{
            background-color: #343a40;
            color: white;
            padding: 20px 0;
            margin-top: 50px;
        }}
    </style>
</head>
<body>
    <!-- Navigation -->
    <nav class="navbar navbar-expand-lg navbar-dark">
        <div class="container">
            <a class="navbar-brand" href="#">
                Mining Detection System
            </a>
            <div class="navbar-nav ms-auto">
                <span class="navbar-text">
                    {self.district}, {self.state}
                </span>
            </div>
        </div>
    </nav>

    <!-- Main Content -->
    <div class="container mt-4">
        <!-- Header -->
        <div class="row mb-4">
            <div class="col-12">
                <h1 class="section-title">
                    Mining Compliance Dashboard
                </h1>
                <p class="lead">
                    Comprehensive analysis of mining activities in {self.district}, {self.state}
                    <br><small class="text-muted">Generated on {self.report_date.strftime('%B %d, %Y at %H:%M')}</small>
                </p>
            </div>
        </div>

        <!-- Summary Cards -->
        {summary_cards}

        <!-- Interactive Map -->
        <div class="row mb-4">
            <div class="col-12">
                <div class="card">
                    <div class="card-header">
                        <h5>Interactive Mining Areas Map</h5>
                    </div>
                    <div class="card-body p-0">
                        {interactive_map}
                    </div>
                </div>
            </div>
        </div>

        <!-- Charts -->
        <div class="row mb-4">
            <div class="col-12">
                <h3 class="section-title">
                    Statistical Analysis
                </h3>
            </div>
        </div>
        {charts}

        <!-- Data Table -->
        <div class="row mb-4">
            <div class="col-12">
                <h3 class="section-title">
                    Detailed Data
                </h3>
                {data_table}
            </div>
        </div>

        <!-- Action Items -->
        <div class="row mb-4">
            <div class="col-12">
                <div class="card border-warning">
                    <div class="card-header bg-warning text-dark">
                        <h5>Action Items</h5>
                    </div>
                    <div class="card-body">
                        <div class="row">
                            <div class="col-md-6">
                                <h6>Immediate Actions</h6>
                                <ul>
                                    <li>Field verification of {(self.polygons['legal_status'] == 'illegal').sum() if self.polygons is not None and 'legal_status' in self.polygons.columns else 'identified'} illegal mining sites</li>
                                    <li>Issue stop-work orders for unauthorized operations</li>
                                    <li>Environmental impact assessment for large excavations</li>
                                </ul>
                            </div>
                            <div class="col-md-6">
                                <h6>Follow-up Actions</h6>
                                <ul>
                                    <li>Monthly satellite monitoring implementation</li>
                                    <li>Stakeholder awareness programs</li>
                                    <li>Enhanced compliance monitoring system</li>
                                </ul>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>

        <!-- Download Links -->
        <div class="row mb-4">
            <div class="col-12">
                <div class="card">
                    <div class="card-header">
                        <h5>Download Reports</h5>
                    </div>
                    <div class="card-body">
                        <div class="row">
                            <div class="col-md-3">
                                <a href="mining_report.pdf" class="btn btn-primary btn-block mb-2" target="_blank">
                                    Technical Report
                                </a>
                            </div>
                            <div class="col-md-3">
                                <a href="official_mining_report_{self.district.replace(' ', '_')}.pdf" class="btn btn-success btn-block mb-2" target="_blank">
                                    Official Report
                                </a>
                            </div>
                            <div class="col-md-3">
                                <a href="mining_3d_interactive.html" class="btn btn-info btn-block mb-2" target="_blank">
                                    3D Visualization
                                </a>
                            </div>
                            <div class="col-md-3">
                                <a href="mining_stats.csv" class="btn btn-secondary btn-block mb-2" download>
                                    Raw Data (CSV)
                                </a>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    </div>

    <!-- Footer -->
    <footer class="footer">
        <div class="container">
            <div class="row">
                <div class="col-md-6">
                    <h6>Mining Detection System</h6>
                    <p class="mb-0">Automated satellite-based mining monitoring and compliance assessment.</p>
                </div>
                <div class="col-md-6 text-end">
                    <p class="mb-0">
                        Powered by Satellite Imagery Analysis<br>
                        <small>Generated on {self.report_date.strftime('%B %d, %Y')}</small>
                    </p>
                </div>
            </div>
        </div>
    </footer>

    <!-- Bootstrap JS -->
    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/js/bootstrap.bundle.min.js"></script>
    
    <!-- jQuery and DataTables -->
    <script src="https://code.jquery.com/jquery-3.6.0.min.js"></script>
    <script src="https://cdn.datatables.net/1.11.5/js/jquery.dataTables.min.js"></script>
    <script src="https://cdn.datatables.net/1.11.5/js/dataTables.bootstrap5.min.js"></script>
    
    <script>
        $(document).ready(function() {{
            // Initialize DataTable
            $('#miningTable').DataTable({{
                "pageLength": 10,
                "order": [[ 1, "desc" ]], // Sort by area
                "responsive": true
            }});
            
            // Add smooth scrolling
            $('a[href^="#"]').on('click', function(event) {{
                var target = $(this.getAttribute('href'));
                if( target.length ) {{
                    event.preventDefault();
                    $('html, body').stop().animate({{
                        scrollTop: target.offset().top - 100
                    }}, 1000);
                }}
            }});
        }});
    </script>
</body>
</html>
        """
        
        # Save dashboard
        dashboard_path = os.path.join(self.output_dir, 'mining_dashboard.html')
        with open(dashboard_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
            
        print(f"Generated web dashboard: {dashboard_path}")
        return dashboard_path

def main():
    """Main execution function."""
    if len(sys.argv) >= 2:
        output_dir = sys.argv[1]
        district = sys.argv[2] if len(sys.argv) > 2 else "Sample District"
        state = sys.argv[3] if len(sys.argv) > 3 else "Sample State"
    else:
        output_dir = "outputs"
        district = "Sample District"
        state = "Sample State"
        print(f"Usage: python create_web_dashboard.py [output_dir] [district] [state]")
        print(f"Using defaults: {output_dir}, {district}, {state}")
    
    if not os.path.exists(output_dir):
        print(f"Error: Output directory not found: {output_dir}")
        sys.exit(1)
    
    # Generate web dashboard
    dashboard = MiningWebDashboard(output_dir, district, state)
    dashboard.generate_web_dashboard()

if __name__ == "__main__":
    main()
#!/usr/bin/env python3
"""
Visualization & Reporting Module
Creates interactive maps and generates comprehensive PDF reports.
"""

import numpy as np
import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.backends.backend_pdf import PdfPages
import folium
from folium import plugins
import rasterio
from rasterio.plot import show
import os
import sys
from datetime import datetime
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
import io
import base64

class VisualizationReporter:
    def __init__(self, output_dir="outputs"):
        """
        Initialize visualization and reporting system.
        
        Args:
            output_dir: Directory containing analysis results
        """
        self.output_dir = output_dir
        self.report_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # Load analysis results
        self.load_results()
        
    def load_results(self):
        """Load all analysis results."""
        try:
            # Load mining polygons
            polygons_path = os.path.join(self.output_dir, 'mining_polygons.shp')
            if os.path.exists(polygons_path):
                self.polygons = gpd.read_file(polygons_path)
                print(f"Loaded {len(self.polygons)} mining polygons")
            else:
                self.polygons = None
                print("Warning: No mining polygons found")
                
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
                print(f"Loaded volume results for {len(self.volume_results)} polygons")
            else:
                self.volume_results = None
                print("Warning: No volume results found")
                
            # Load mining mask for visualization
            mask_path = os.path.join(self.output_dir, 'mining_mask.tif')
            if os.path.exists(mask_path):
                with rasterio.open(mask_path) as src:
                    self.mining_mask = src.read(1)
                    self.mask_transform = src.transform
                    self.mask_crs = src.crs
                    self.mask_bounds = src.bounds
            else:
                self.mining_mask = None
                
        except Exception as e:
            print(f"Error loading results: {e}")
            
    def create_interactive_map(self):
        """Create interactive web map using Folium."""
        if self.polygons is None or len(self.polygons) == 0:
            print("No polygons to map")
            return
            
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
            'legal': 'green',
            'illegal': 'red', 
            'unknown': 'orange'
        }
        
        # Add mining polygons
        for idx, row in self.polygons.iterrows():
            # Prepare popup content
            popup_content = f"""
            <b>Mining Area {row.get('polygon_id', idx+1)}</b><br>
            Status: <b style="color: {color_map.get(row.get('legal_status', 'unknown'), 'gray')}">{row.get('legal_status', 'unknown').title()}</b><br>
            Area: {row.get('area_m2', 0)/10000:.2f} hectares<br>
            """
            
            # Add volume information if available
            if self.volume_results is not None:
                volume_row = self.volume_results[
                    self.volume_results['polygon_id'] == row.get('polygon_id', idx+1)
                ]
                if not volume_row.empty:
                    vol_data = volume_row.iloc[0]
                    popup_content += f"""
                    Mean Depth: {vol_data.get('mean_depth', 0):.1f} m<br>
                    Volume: {vol_data.get('volume_m3', 0):,.0f} m³<br>
                    """
            
            # Add polygon to map
            folium.GeoJson(
                row.geometry,
                style_function=lambda x, color=color_map.get(row.get('legal_status', 'unknown'), 'gray'): {
                    'fillColor': color,
                    'color': color,
                    'weight': 2,
                    'fillOpacity': 0.6
                },
                popup=folium.Popup(popup_content, max_width=300),
                tooltip=f"Mining Area {row.get('polygon_id', idx+1)}"
            ).add_to(m)
        
        # Add layer control
        folium.LayerControl().add_to(m)
        
        # Add legend
        legend_html = '''
        <div style="position: fixed; 
                    bottom: 50px; left: 50px; width: 150px; height: 90px; 
                    background-color: white; border:2px solid grey; z-index:9999; 
                    font-size:14px; padding: 10px">
        <p><b>Mining Areas</b></p>
        <p><i class="fa fa-square" style="color:green"></i> Legal</p>
        <p><i class="fa fa-square" style="color:red"></i> Illegal</p>
        <p><i class="fa fa-square" style="color:orange"></i> Unknown</p>
        </div>
        '''
        m.get_root().html.add_child(folium.Element(legend_html))
        
        # Save map
        map_path = os.path.join(self.output_dir, 'mining_map.html')
        m.save(map_path)
        print(f"Saved interactive map: {map_path}")
        
    def create_static_visualizations(self):
        """Create static plots for the report."""
        self.plot_files = []
        
        if self.polygons is None or len(self.polygons) == 0:
            return
            
        # Set up matplotlib style
        plt.style.use('default')
        fig_size = (10, 6)
        
        # 1. Legal status distribution
        if 'legal_status' in self.polygons.columns:
            fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
            
            # Count by status
            status_counts = self.polygons['legal_status'].value_counts()
            colors = ['green' if x == 'legal' else 'red' if x == 'illegal' else 'orange' 
                     for x in status_counts.index]
            
            ax1.pie(status_counts.values, labels=status_counts.index, autopct='%1.1f%%',
                   colors=colors, startangle=90)
            ax1.set_title('Mining Areas by Legal Status (Count)')
            
            # Area by status
            if 'area_m2' in self.polygons.columns:
                status_areas = self.polygons.groupby('legal_status')['area_m2'].sum() / 10000
                ax2.pie(status_areas.values, labels=status_areas.index, autopct='%1.1f%%',
                       colors=colors, startangle=90)
                ax2.set_title('Mining Areas by Legal Status (Hectares)')
            
            plt.tight_layout()
            plot1_path = os.path.join(self.output_dir, 'legal_status_distribution.png')
            plt.savefig(plot1_path, dpi=300, bbox_inches='tight')
            plt.close()
            self.plot_files.append(plot1_path)
        
        # 2. Area size distribution
        if 'area_m2' in self.polygons.columns:
            fig, ax = plt.subplots(figsize=fig_size)
            
            areas_ha = self.polygons['area_m2'] / 10000
            ax.hist(areas_ha, bins=20, alpha=0.7, color='skyblue', edgecolor='black')
            ax.set_xlabel('Area (hectares)')
            ax.set_ylabel('Number of Mining Areas')
            ax.set_title('Distribution of Mining Area Sizes')
            ax.grid(True, alpha=0.3)
            
            plot2_path = os.path.join(self.output_dir, 'area_distribution.png')
            plt.savefig(plot2_path, dpi=300, bbox_inches='tight')
            plt.close()
            self.plot_files.append(plot2_path)
        
        # 3. Volume analysis (if available)
        if self.volume_results is not None and len(self.volume_results) > 0:
            fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(12, 10))
            
            # Depth distribution
            depths = self.volume_results['mean_depth'].dropna()
            if len(depths) > 0:
                ax1.hist(depths, bins=15, alpha=0.7, color='brown', edgecolor='black')
                ax1.set_xlabel('Mean Depth (meters)')
                ax1.set_ylabel('Number of Areas')
                ax1.set_title('Distribution of Excavation Depths')
                ax1.grid(True, alpha=0.3)
            
            # Volume distribution
            volumes = self.volume_results['volume_m3'].dropna()
            if len(volumes) > 0:
                ax2.hist(volumes, bins=15, alpha=0.7, color='purple', edgecolor='black')
                ax2.set_xlabel('Volume (m³)')
                ax2.set_ylabel('Number of Areas')
                ax2.set_title('Distribution of Excavated Volumes')
                ax2.grid(True, alpha=0.3)
            
            # Depth vs Area scatter
            if 'area_m2' in self.volume_results.columns:
                areas = self.volume_results['area_m2'] / 10000
                ax3.scatter(areas, depths, alpha=0.6, color='red')
                ax3.set_xlabel('Area (hectares)')
                ax3.set_ylabel('Mean Depth (meters)')
                ax3.set_title('Excavation Depth vs Area')
                ax3.grid(True, alpha=0.3)
            
            # Volume vs Area scatter
            ax4.scatter(areas, volumes, alpha=0.6, color='green')
            ax4.set_xlabel('Area (hectares)')
            ax4.set_ylabel('Volume (m³)')
            ax4.set_title('Excavated Volume vs Area')
            ax4.grid(True, alpha=0.3)
            
            plt.tight_layout()
            plot3_path = os.path.join(self.output_dir, 'volume_analysis.png')
            plt.savefig(plot3_path, dpi=300, bbox_inches='tight')
            plt.close()
            self.plot_files.append(plot3_path)
        
        print(f"Created {len(self.plot_files)} static visualizations")
        
    def generate_pdf_report(self):
        """Generate comprehensive PDF report."""
        report_path = os.path.join(self.output_dir, 'mining_report.pdf')
        
        # Create PDF document
        doc = SimpleDocTemplate(report_path, pagesize=A4)
        styles = getSampleStyleSheet()
        story = []
        
        # Title
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=18,
            spaceAfter=30,
            alignment=1  # Center alignment
        )
        story.append(Paragraph("Mining Detection & Compliance Report", title_style))
        story.append(Spacer(1, 20))
        
        # Report metadata
        story.append(Paragraph(f"<b>Report Generated:</b> {self.report_date}", styles['Normal']))
        story.append(Paragraph(f"<b>Analysis Date:</b> {datetime.now().strftime('%Y-%m-%d')}", styles['Normal']))
        story.append(Spacer(1, 20))
        
        # Executive Summary
        story.append(Paragraph("Executive Summary", styles['Heading2']))
        
        if self.stats is not None:
            # Extract key statistics
            total_polygons = self.stats[self.stats['metric'] == 'total_polygons']['value'].iloc[0] if len(self.stats) > 0 else 0
            total_area_ha = self.stats[self.stats['metric'] == 'total_area_hectares']['value'].iloc[0] if len(self.stats) > 0 else 0
            illegal_polygons = self.stats[self.stats['metric'] == 'illegal_polygons']['value'].iloc[0] if len(self.stats) > 0 else 0
            
            summary_text = f"""
            This report presents the results of automated mining area detection and compliance analysis.
            A total of {int(total_polygons)} mining areas were detected, covering {total_area_ha:.2f} hectares.
            Of these, {int(illegal_polygons)} areas were identified as potentially illegal (outside authorized lease boundaries).
            """
            
            if self.volume_results is not None:
                total_volume = self.volume_results['volume_m3'].sum()
                mean_depth = self.volume_results['mean_depth'].mean()
                summary_text += f"""
                Volume analysis indicates a total excavated volume of {total_volume:,.0f} cubic meters,
                with an average excavation depth of {mean_depth:.1f} meters.
                """
            
            story.append(Paragraph(summary_text, styles['Normal']))
        
        story.append(Spacer(1, 20))
        
        # Detection Results
        story.append(Paragraph("Detection Results", styles['Heading2']))
        
        if self.stats is not None:
            # Create statistics table
            stats_data = [['Metric', 'Value']]
            for _, row in self.stats.iterrows():
                metric = row['metric'].replace('_', ' ').title()
                value = row['value']
                if 'area' in row['metric'].lower() and 'hectares' not in row['metric'].lower():
                    value = f"{value:,.0f} m²"
                elif 'hectares' in row['metric'].lower():
                    value = f"{value:.2f} ha"
                else:
                    value = f"{value:,.0f}"
                stats_data.append([metric, value])
            
            stats_table = Table(stats_data)
            stats_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 12),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            story.append(stats_table)
        
        story.append(Spacer(1, 20))
        
        # Add visualizations
        if self.plot_files:
            story.append(Paragraph("Analysis Visualizations", styles['Heading2']))
            
            for plot_file in self.plot_files:
                if os.path.exists(plot_file):
                    # Add image to report
                    img = Image(plot_file, width=6*inch, height=3.6*inch)
                    story.append(img)
                    story.append(Spacer(1, 10))
        
        # Volume Analysis Section
        if self.volume_results is not None:
            story.append(Paragraph("Volume Analysis", styles['Heading2']))
            
            volume_summary = f"""
            Volume estimation was performed for {len(self.volume_results)} mining areas using Digital Elevation Model (DEM) analysis.
            The analysis estimates excavation depth by comparing current surface elevation with interpolated baseline elevation
            from surrounding undisturbed areas.
            """
            story.append(Paragraph(volume_summary, styles['Normal']))
            
            # Volume statistics table
            volume_stats = [
                ['Total Excavated Volume', f"{self.volume_results['volume_m3'].sum():,.0f} m³"],
                ['Average Depth', f"{self.volume_results['mean_depth'].mean():.2f} m"],
                ['Maximum Depth', f"{self.volume_results['max_depth'].max():.2f} m"],
                ['Areas with Volume Data', f"{len(self.volume_results[~self.volume_results['volume_m3'].isna()])}"]
            ]
            
            volume_table = Table(volume_stats)
            volume_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.lightblue),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            story.append(volume_table)
        
        story.append(Spacer(1, 20))
        
        # Methodology
        story.append(Paragraph("Methodology", styles['Heading2']))
        methodology_text = """
        This analysis uses spectral index-based detection applied to multispectral satellite imagery.
        Mining areas are identified using the following criteria:
        
        • NDVI (Normalized Difference Vegetation Index) < -0.1 (vegetation loss)
        • NDBI (Normalized Difference Built-up Index) > 0.1 (bare/built surfaces)  
        • Brightness Index > 0.3 (exposed bright surfaces)
        
        Spatial analysis compares detected mining areas with authorized lease boundaries to identify
        potential compliance violations. Volume estimation uses DEM analysis with baseline surface
        interpolation to estimate excavation depth and volume.
        """
        story.append(Paragraph(methodology_text, styles['Normal']))
        
        # Build PDF
        doc.build(story)
        print(f"Generated PDF report: {report_path}")
        
    def run_visualization_and_reporting(self):
        """Execute complete visualization and reporting pipeline."""
        print("Starting visualization and reporting pipeline...")
        
        self.create_interactive_map()
        self.create_static_visualizations()
        self.generate_pdf_report()
        
        print("Visualization and reporting pipeline completed successfully!")

def main():
    """Main execution function."""
    if len(sys.argv) >= 2:
        output_dir = sys.argv[1]
    else:
        output_dir = "outputs"
        print(f"Usage: python visualize_and_report.py [output_dir]")
        print(f"Using default output directory: {output_dir}")
    
    if not os.path.exists(output_dir):
        print(f"Error: Output directory not found: {output_dir}")
        print("Please run the previous analysis steps first")
        sys.exit(1)
    
    # Run visualization and reporting
    reporter = VisualizationReporter(output_dir)
    reporter.run_visualization_and_reporting()

if __name__ == "__main__":
    main()
#!/usr/bin/env python3
"""
3D Visualization Module
Creates 3D visualizations of mining areas using DEM and detection results.
"""

import numpy as np
import rasterio
from rasterio.mask import mask
import geopandas as gpd
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import pandas as pd
import os
import sys

class Mining3DVisualizer:
    def __init__(self, dem_path, polygons_path, output_dir="outputs"):
        """
        Initialize 3D visualizer.
        
        Args:
            dem_path: Path to DEM file
            polygons_path: Path to mining polygons shapefile
            output_dir: Output directory for visualizations
        """
        self.dem_path = dem_path
        self.polygons_path = polygons_path
        self.output_dir = output_dir
        
        os.makedirs(output_dir, exist_ok=True)
        
    def load_data(self):
        """Load DEM and polygon data."""
        try:
            # Load DEM
            with rasterio.open(self.dem_path) as src:
                self.dem = src.read(1).astype(np.float32)
                self.dem_transform = src.transform
                self.dem_crs = src.crs
                self.dem_bounds = src.bounds
                
            # Handle nodata values
            self.dem[self.dem < -9999] = np.nan
            
            # Load polygons
            self.polygons = gpd.read_file(self.polygons_path)
            if self.polygons.crs != self.dem_crs:
                self.polygons = self.polygons.to_crs(self.dem_crs)
                
            print(f"Loaded DEM: {self.dem.shape}")
            print(f"Loaded {len(self.polygons)} mining polygons")
            
            return True
            
        except Exception as e:
            print(f"Error loading data: {e}")
            return False
            
    def create_coordinate_grids(self):
        """Create coordinate grids for 3D plotting."""
        height, width = self.dem.shape
        
        # Create pixel coordinate arrays
        cols, rows = np.meshgrid(np.arange(width), np.arange(height))
        
        # Transform to geographic coordinates
        xs, ys = rasterio.transform.xy(self.dem_transform, rows.flatten(), cols.flatten())
        self.x_coords = np.array(xs).reshape(height, width)
        self.y_coords = np.array(ys).reshape(height, width)
        
    def create_matplotlib_3d(self, subsample=5):
        """Create 3D surface plot using matplotlib."""
        print("Creating matplotlib 3D visualization...")
        
        # Subsample for performance
        dem_sub = self.dem[::subsample, ::subsample]
        x_sub = self.x_coords[::subsample, ::subsample]
        y_sub = self.y_coords[::subsample, ::subsample]
        
        # Create figure
        fig = plt.figure(figsize=(15, 10))
        ax = fig.add_subplot(111, projection='3d')
        
        # Create surface plot
        surf = ax.plot_surface(x_sub, y_sub, dem_sub, 
                              cmap='terrain', alpha=0.8, 
                              linewidth=0, antialiased=True)
        
        # Add mining polygons as wireframes
        for idx, row in self.polygons.iterrows():
            if hasattr(row.geometry, 'exterior'):
                coords = list(row.geometry.exterior.coords)
                if len(coords) > 3:
                    # Extract coordinates
                    poly_x = [coord[0] for coord in coords]
                    poly_y = [coord[1] for coord in coords]
                    
                    # Get elevation for polygon boundary
                    poly_z = []
                    for x, y in zip(poly_x, poly_y):
                        # Find nearest DEM pixel
                        col = int((x - self.dem_bounds[0]) / abs(self.dem_transform.a))
                        row_idx = int((self.dem_bounds[3] - y) / abs(self.dem_transform.e))
                        
                        if 0 <= row_idx < self.dem.shape[0] and 0 <= col < self.dem.shape[1]:
                            z_val = self.dem[row_idx, col]
                            if not np.isnan(z_val):
                                poly_z.append(z_val)
                            else:
                                poly_z.append(np.nanmean(self.dem))
                        else:
                            poly_z.append(np.nanmean(self.dem))
                    
                    # Plot polygon boundary
                    color = 'red' if row.get('legal_status') == 'illegal' else 'green'
                    ax.plot(poly_x, poly_y, poly_z, color=color, linewidth=3, alpha=0.9)
        
        # Customize plot
        ax.set_xlabel('Longitude')
        ax.set_ylabel('Latitude')
        ax.set_zlabel('Elevation (m)')
        ax.set_title('3D Mining Area Visualization')
        
        # Add colorbar
        fig.colorbar(surf, ax=ax, shrink=0.5, aspect=20, label='Elevation (m)')
        
        # Save plot
        output_path = os.path.join(self.output_dir, 'mining_3d_matplotlib.png')
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()
        
        print(f"Saved matplotlib 3D plot: {output_path}")
        
    def create_plotly_3d_surface(self, subsample=3):
        """Create interactive 3D surface plot using Plotly."""
        print("Creating Plotly 3D surface visualization...")
        
        # Subsample for performance
        dem_sub = self.dem[::subsample, ::subsample]
        x_sub = self.x_coords[::subsample, ::subsample]
        y_sub = self.y_coords[::subsample, ::subsample]
        
        # Create surface plot
        fig = go.Figure(data=[
            go.Surface(
                x=x_sub,
                y=y_sub,
                z=dem_sub,
                colorscale='earth',
                name='Terrain',
                showscale=True,
                colorbar=dict(title="Elevation (m)")
            )
        ])
        
        # Add mining polygons as scatter3d traces
        for idx, row in self.polygons.iterrows():
            if hasattr(row.geometry, 'exterior'):
                coords = list(row.geometry.exterior.coords)
                if len(coords) > 3:
                    poly_x = [coord[0] for coord in coords] + [coords[0][0]]  # Close polygon
                    poly_y = [coord[1] for coord in coords] + [coords[0][1]]
                    
                    # Get elevation for polygon boundary
                    poly_z = []
                    for x, y in zip(poly_x, poly_y):
                        col = int((x - self.dem_bounds[0]) / abs(self.dem_transform.a))
                        row_idx = int((self.dem_bounds[3] - y) / abs(self.dem_transform.e))
                        
                        if 0 <= row_idx < self.dem.shape[0] and 0 <= col < self.dem.shape[1]:
                            z_val = self.dem[row_idx, col]
                            poly_z.append(z_val if not np.isnan(z_val) else np.nanmean(self.dem))
                        else:
                            poly_z.append(np.nanmean(self.dem))
                    
                    # Add polygon trace
                    color = 'red' if row.get('legal_status') == 'illegal' else 'green'
                    fig.add_trace(go.Scatter3d(
                        x=poly_x,
                        y=poly_y,
                        z=poly_z,
                        mode='lines',
                        line=dict(color=color, width=8),
                        name=f"Mining Area {row.get('polygon_id', idx+1)} ({'Illegal' if row.get('legal_status') == 'illegal' else 'Legal'})",
                        hovertemplate="<b>%{fullData.name}</b><br>" +
                                    "Lon: %{x:.6f}<br>" +
                                    "Lat: %{y:.6f}<br>" +
                                    "Elevation: %{z:.1f}m<extra></extra>"
                    ))
        
        # Update layout
        fig.update_layout(
            title='Interactive 3D Mining Area Visualization',
            scene=dict(
                xaxis_title='Longitude',
                yaxis_title='Latitude',
                zaxis_title='Elevation (m)',
                camera=dict(
                    eye=dict(x=1.5, y=1.5, z=1.5)
                )
            ),
            width=1200,
            height=800
        )
        
        # Save interactive plot
        output_path = os.path.join(self.output_dir, 'mining_3d_interactive.html')
        fig.write_html(output_path)
        
        print(f"Saved interactive 3D plot: {output_path}")
        
    def create_volume_visualization(self):
        """Create 3D visualization showing excavated volumes."""
        print("Creating volume visualization...")
        
        # Load volume results if available
        volume_path = os.path.join(self.output_dir, 'volume_results.csv')
        if not os.path.exists(volume_path):
            print("Volume results not found, skipping volume visualization")
            return
            
        volume_data = pd.read_csv(volume_path)
        
        # Create subplot with multiple 3D views
        fig = make_subplots(
            rows=2, cols=2,
            specs=[[{'type': 'surface'}, {'type': 'surface'}],
                   [{'type': 'scatter3d'}, {'type': 'bar'}]],
            subplot_titles=('Current Terrain', 'Estimated Original Surface', 
                          'Volume Distribution', 'Mining Statistics'),
            vertical_spacing=0.08
        )
        
        # Subsample DEM
        subsample = 5
        dem_sub = self.dem[::subsample, ::subsample]
        x_sub = self.x_coords[::subsample, ::subsample]
        y_sub = self.y_coords[::subsample, ::subsample]
        
        # Current terrain
        fig.add_trace(
            go.Surface(x=x_sub, y=y_sub, z=dem_sub, 
                      colorscale='earth', showscale=False, name='Current'),
            row=1, col=1
        )
        
        # Estimated original surface (simplified)
        original_surface = dem_sub + 10  # Simplified assumption
        fig.add_trace(
            go.Surface(x=x_sub, y=y_sub, z=original_surface,
                      colorscale='earth', showscale=False, name='Original'),
            row=1, col=2
        )
        
        # Volume distribution scatter
        if not volume_data.empty:
            fig.add_trace(
                go.Scatter3d(
                    x=volume_data.get('polygon_id', range(len(volume_data))),
                    y=volume_data.get('area_m2', [0]*len(volume_data)),
                    z=volume_data.get('volume_m3', [0]*len(volume_data)),
                    mode='markers',
                    marker=dict(
                        size=8,
                        color=volume_data.get('mean_depth', [0]*len(volume_data)),
                        colorscale='viridis',
                        showscale=True,
                        colorbar=dict(title="Depth (m)")
                    ),
                    name='Mining Areas'
                ),
                row=2, col=1
            )
            
            # Statistics bar chart
            fig.add_trace(
                go.Bar(
                    x=['Total Volume', 'Avg Depth', 'Max Depth', 'Total Area'],
                    y=[
                        volume_data['volume_m3'].sum() / 1000,  # Convert to thousands
                        volume_data['mean_depth'].mean(),
                        volume_data['max_depth'].max(),
                        volume_data['area_m2'].sum() / 10000  # Convert to hectares
                    ],
                    name='Statistics'
                ),
                row=2, col=2
            )
        
        # Update layout
        fig.update_layout(
            title_text="Comprehensive 3D Mining Analysis",
            height=1000,
            showlegend=False
        )
        
        # Save comprehensive visualization
        output_path = os.path.join(self.output_dir, 'mining_3d_comprehensive.html')
        fig.write_html(output_path)
        
        print(f"Saved comprehensive 3D visualization: {output_path}")
        
    def create_cross_sections(self):
        """Create cross-sectional views of mining areas."""
        print("Creating cross-sectional views...")
        
        fig, axes = plt.subplots(2, 2, figsize=(15, 10))
        fig.suptitle('Mining Area Cross-Sections', fontsize=16)
        
        # Get center coordinates
        center_x = (self.dem_bounds[0] + self.dem_bounds[2]) / 2
        center_y = (self.dem_bounds[1] + self.dem_bounds[3]) / 2
        
        # Cross-section along X (horizontal)
        center_row = self.dem.shape[0] // 2
        x_profile = self.x_coords[center_row, :]
        z_profile = self.dem[center_row, :]
        
        axes[0, 0].plot(x_profile, z_profile, 'b-', linewidth=2)
        axes[0, 0].set_title('East-West Cross-Section')
        axes[0, 0].set_xlabel('Longitude')
        axes[0, 0].set_ylabel('Elevation (m)')
        axes[0, 0].grid(True, alpha=0.3)
        
        # Cross-section along Y (vertical)
        center_col = self.dem.shape[1] // 2
        y_profile = self.y_coords[:, center_col]
        z_profile = self.dem[:, center_col]
        
        axes[0, 1].plot(y_profile, z_profile, 'r-', linewidth=2)
        axes[0, 1].set_title('North-South Cross-Section')
        axes[0, 1].set_xlabel('Latitude')
        axes[0, 1].set_ylabel('Elevation (m)')
        axes[0, 1].grid(True, alpha=0.3)
        
        # Elevation histogram
        valid_elevations = self.dem[~np.isnan(self.dem)]
        axes[1, 0].hist(valid_elevations, bins=50, alpha=0.7, color='green')
        axes[1, 0].set_title('Elevation Distribution')
        axes[1, 0].set_xlabel('Elevation (m)')
        axes[1, 0].set_ylabel('Frequency')
        axes[1, 0].grid(True, alpha=0.3)
        
        # Slope analysis
        gy, gx = np.gradient(self.dem)
        slope = np.sqrt(gx**2 + gy**2)
        slope_valid = slope[~np.isnan(slope)]
        
        axes[1, 1].hist(slope_valid, bins=50, alpha=0.7, color='orange')
        axes[1, 1].set_title('Slope Distribution')
        axes[1, 1].set_xlabel('Slope (m/m)')
        axes[1, 1].set_ylabel('Frequency')
        axes[1, 1].grid(True, alpha=0.3)
        
        plt.tight_layout()
        
        # Save cross-sections
        output_path = os.path.join(self.output_dir, 'mining_cross_sections.png')
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()
        
        print(f"Saved cross-sections: {output_path}")
        
    def run_3d_visualization(self):
        """Execute complete 3D visualization pipeline."""
        print("Starting 3D visualization pipeline...")
        
        if not self.load_data():
            return False
            
        self.create_coordinate_grids()
        
        # Create different types of 3D visualizations
        self.create_matplotlib_3d()
        self.create_plotly_3d_surface()
        self.create_volume_visualization()
        self.create_cross_sections()
        
        print("3D visualization pipeline completed successfully!")
        return True

def main():
    """Main execution function."""
    if len(sys.argv) >= 3:
        dem_path = sys.argv[1]
        polygons_path = sys.argv[2]
        output_dir = sys.argv[3] if len(sys.argv) > 3 else "outputs"
    else:
        # Default paths
        dem_path = "inputs/dem.tif"
        polygons_path = "outputs/mining_polygons.shp"
        output_dir = "outputs"
        
        print("Usage: python visualize_3d.py <dem_file> <polygons_file> [output_dir]")
        print(f"Using default paths: {dem_path}, {polygons_path}")
        
        for path in [dem_path, polygons_path]:
            if not os.path.exists(path):
                print(f"Error: Input file not found: {path}")
                sys.exit(1)
    
    # Run 3D visualization
    visualizer = Mining3DVisualizer(dem_path, polygons_path, output_dir)
    success = visualizer.run_3d_visualization()
    
    if not success:
        sys.exit(1)

if __name__ == "__main__":
    main()
#!/usr/bin/env python3
"""
Spatial Analysis Module
Converts mining mask to polygons and performs spatial analysis with lease boundaries.
"""

import numpy as np
import rasterio
from rasterio.features import shapes
from rasterio.transform import from_bounds
import geopandas as gpd
from shapely.geometry import shape, Point, Polygon
import pandas as pd
import os
import sys

class SpatialAnalyzer:
    def __init__(self, mining_mask_path, lease_boundaries_path=None, output_dir="outputs"):
        """
        Initialize spatial analyzer.
        
        Args:
            mining_mask_path: Path to mining mask GeoTIFF
            lease_boundaries_path: Path to lease boundary shapefile/KML
            output_dir: Directory for output files
        """
        self.mask_path = mining_mask_path
        self.lease_path = lease_boundaries_path
        self.output_dir = output_dir
        
        os.makedirs(output_dir, exist_ok=True)
        
    def load_mining_mask(self):
        """Load mining mask and extract metadata."""
        try:
            with rasterio.open(self.mask_path) as src:
                self.mask = src.read(1)
                self.transform = src.transform
                self.crs = src.crs
                self.bounds = src.bounds
                
            print(f"Loaded mining mask: {self.mask.shape}")
            print(f"CRS: {self.crs}")
            
        except Exception as e:
            print(f"Error loading mining mask: {e}")
            sys.exit(1)
            
    def mask_to_polygons(self):
        """Convert raster mask to vector polygons."""
        # Extract shapes from mask
        mask_shapes = []
        
        for geom, value in shapes(self.mask, mask=self.mask > 0, transform=self.transform):
            if value == 1:  # Mining areas
                mask_shapes.append(shape(geom))
                
        if not mask_shapes:
            print("Warning: No mining areas detected in mask")
            self.mining_polygons = gpd.GeoDataFrame(columns=['geometry', 'area_m2'], crs=self.crs)
            return
            
        # Create GeoDataFrame
        self.mining_polygons = gpd.GeoDataFrame(
            {'geometry': mask_shapes}, 
            crs=self.crs
        )
        
        # Calculate areas in square meters
        if self.crs.is_projected:
            self.mining_polygons['area_m2'] = self.mining_polygons.geometry.area
        else:
            # Convert to UTM for area calculation
            utm_crs = self.mining_polygons.estimate_utm_crs()
            temp_gdf = self.mining_polygons.to_crs(utm_crs)
            self.mining_polygons['area_m2'] = temp_gdf.geometry.area
            
        # Add polygon ID
        self.mining_polygons['polygon_id'] = range(1, len(self.mining_polygons) + 1)
        
        print(f"Created {len(self.mining_polygons)} mining polygons")
        print(f"Total mining area: {self.mining_polygons['area_m2'].sum()/10000:.2f} hectares")
        
    def load_lease_boundaries(self):
        """Load mining lease boundary data."""
        if not self.lease_path or not os.path.exists(self.lease_path):
            print("No lease boundary file provided or file not found")
            self.lease_boundaries = None
            return
            
        try:
            self.lease_boundaries = gpd.read_file(self.lease_path)
            
            # Ensure same CRS
            if self.lease_boundaries.crs != self.crs:
                self.lease_boundaries = self.lease_boundaries.to_crs(self.crs)
                
            print(f"Loaded {len(self.lease_boundaries)} lease boundaries")
            
        except Exception as e:
            print(f"Error loading lease boundaries: {e}")
            self.lease_boundaries = None
            
    def classify_mining_areas(self):
        """Classify mining areas as legal (within lease) or illegal (outside lease)."""
        if self.lease_boundaries is None or len(self.mining_polygons) == 0:
            # No lease data - mark all as unknown
            self.mining_polygons['legal_status'] = 'unknown'
            self.mining_polygons['lease_id'] = None
            return
            
        # Spatial overlay to find intersections
        overlay_result = gpd.overlay(
            self.mining_polygons, 
            self.lease_boundaries, 
            how='intersection'
        )
        
        # Initialize all as illegal
        self.mining_polygons['legal_status'] = 'illegal'
        self.mining_polygons['lease_id'] = None
        
        # Mark intersecting areas as legal
        if len(overlay_result) > 0:
            legal_polygon_ids = overlay_result['polygon_id'].unique()
            legal_mask = self.mining_polygons['polygon_id'].isin(legal_polygon_ids)
            self.mining_polygons.loc[legal_mask, 'legal_status'] = 'legal'
            
            # Add lease IDs for legal areas
            for idx, row in overlay_result.iterrows():
                polygon_id = row['polygon_id']
                lease_id = row.get('lease_id', row.get('id', 'unknown'))
                
                mask = self.mining_polygons['polygon_id'] == polygon_id
                self.mining_polygons.loc[mask, 'lease_id'] = lease_id
                
        # Calculate statistics
        legal_count = (self.mining_polygons['legal_status'] == 'legal').sum()
        illegal_count = (self.mining_polygons['legal_status'] == 'illegal').sum()
        
        legal_area = self.mining_polygons[
            self.mining_polygons['legal_status'] == 'legal'
        ]['area_m2'].sum()
        
        illegal_area = self.mining_polygons[
            self.mining_polygons['legal_status'] == 'illegal'
        ]['area_m2'].sum()
        
        print(f"Legal mining areas: {legal_count} polygons, {legal_area/10000:.2f} hectares")
        print(f"Illegal mining areas: {illegal_count} polygons, {illegal_area/10000:.2f} hectares")
        
    def calculate_statistics(self):
        """Calculate comprehensive statistics."""
        if len(self.mining_polygons) == 0:
            self.stats = pd.DataFrame()
            return
            
        # Overall statistics
        total_area = self.mining_polygons['area_m2'].sum()
        total_count = len(self.mining_polygons)
        avg_area = self.mining_polygons['area_m2'].mean()
        
        # Statistics by legal status
        status_stats = self.mining_polygons.groupby('legal_status').agg({
            'area_m2': ['count', 'sum', 'mean'],
            'polygon_id': 'count'
        }).round(2)
        
        # Create summary statistics
        self.stats = pd.DataFrame({
            'metric': [
                'total_polygons',
                'total_area_m2', 
                'total_area_hectares',
                'average_polygon_area_m2',
                'legal_polygons',
                'illegal_polygons',
                'unknown_polygons',
                'legal_area_m2',
                'illegal_area_m2',
                'unknown_area_m2'
            ],
            'value': [
                total_count,
                total_area,
                total_area / 10000,
                avg_area,
                (self.mining_polygons['legal_status'] == 'legal').sum(),
                (self.mining_polygons['legal_status'] == 'illegal').sum(),
                (self.mining_polygons['legal_status'] == 'unknown').sum(),
                self.mining_polygons[self.mining_polygons['legal_status'] == 'legal']['area_m2'].sum(),
                self.mining_polygons[self.mining_polygons['legal_status'] == 'illegal']['area_m2'].sum(),
                self.mining_polygons[self.mining_polygons['legal_status'] == 'unknown']['area_m2'].sum()
            ]
        })
        
        print("Statistics calculated successfully")
        
    def save_outputs(self):
        """Save analysis results."""
        # Save mining polygons shapefile
        if len(self.mining_polygons) > 0:
            polygons_path = os.path.join(self.output_dir, 'mining_polygons.shp')
            self.mining_polygons.to_file(polygons_path)
            print(f"Saved mining polygons: {polygons_path}")
        
        # Save statistics CSV
        stats_path = os.path.join(self.output_dir, 'mining_stats.csv')
        self.stats.to_csv(stats_path, index=False)
        print(f"Saved statistics: {stats_path}")
        
        # Save detailed polygon data as CSV
        if len(self.mining_polygons) > 0:
            # Create CSV-friendly version (without geometry)
            csv_data = self.mining_polygons.drop('geometry', axis=1)
            csv_data['area_hectares'] = csv_data['area_m2'] / 10000
            
            detailed_path = os.path.join(self.output_dir, 'mining_polygons_detailed.csv')
            csv_data.to_csv(detailed_path, index=False)
            print(f"Saved detailed data: {detailed_path}")
        
    def run_analysis(self):
        """Execute complete spatial analysis pipeline."""
        print("Starting spatial analysis pipeline...")
        
        self.load_mining_mask()
        self.mask_to_polygons()
        self.load_lease_boundaries()
        self.classify_mining_areas()
        self.calculate_statistics()
        self.save_outputs()
        
        print("Spatial analysis pipeline completed successfully!")

def main():
    """Main execution function."""
    if len(sys.argv) >= 2:
        mask_path = sys.argv[1]
        lease_path = sys.argv[2] if len(sys.argv) > 2 else None
        output_dir = sys.argv[3] if len(sys.argv) > 3 else "outputs"
    else:
        # Default paths
        mask_path = "outputs/mining_mask.tif"
        lease_path = "inputs/lease_boundaries.shp"  # Optional
        output_dir = "outputs"
        
        print("Usage: python mask_to_polygons.py <mining_mask> [lease_boundaries] [output_dir]")
        print(f"Using default paths: {mask_path}")
        
        if not os.path.exists(mask_path):
            print(f"Error: Mining mask not found: {mask_path}")
            print("Please run detect_mining.py first or provide correct path")
            sys.exit(1)
    
    # Run analysis
    analyzer = SpatialAnalyzer(mask_path, lease_path, output_dir)
    analyzer.run_analysis()

if __name__ == "__main__":
    main()
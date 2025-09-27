#!/usr/bin/env python3
"""
Volume Estimation Module
Estimates excavation depth and volume for mining polygons using DEM data.
"""

import numpy as np
import rasterio
from rasterio.mask import mask
from rasterio.features import rasterize
import geopandas as gpd
import pandas as pd
from scipy.interpolate import griddata
from scipy import ndimage
import os
import sys

class VolumeEstimator:
    def __init__(self, dem_path, polygons_path, output_dir="outputs"):
        """
        Initialize volume estimator.
        
        Args:
            dem_path: Path to Digital Elevation Model (DEM) GeoTIFF
            polygons_path: Path to mining polygons shapefile
            output_dir: Directory for output files
        """
        self.dem_path = dem_path
        self.polygons_path = polygons_path
        self.output_dir = output_dir
        
        os.makedirs(output_dir, exist_ok=True)
        
    def load_dem(self):
        """Load DEM data."""
        try:
            with rasterio.open(self.dem_path) as src:
                self.dem = src.read(1).astype(np.float32)
                self.dem_transform = src.transform
                self.dem_crs = src.crs
                self.dem_bounds = src.bounds
                
            # Handle nodata values
            self.dem[self.dem < -9999] = np.nan
            
            print(f"Loaded DEM: {self.dem.shape}")
            print(f"Elevation range: {np.nanmin(self.dem):.1f} to {np.nanmax(self.dem):.1f} meters")
            
        except Exception as e:
            print(f"Error loading DEM: {e}")
            sys.exit(1)
            
    def load_polygons(self):
        """Load mining polygons."""
        try:
            self.polygons = gpd.read_file(self.polygons_path)
            
            # Ensure same CRS as DEM
            if self.polygons.crs != self.dem_crs:
                self.polygons = self.polygons.to_crs(self.dem_crs)
                
            print(f"Loaded {len(self.polygons)} mining polygons")
            
        except Exception as e:
            print(f"Error loading polygons: {e}")
            sys.exit(1)
            
    def create_coordinate_arrays(self):
        """Create coordinate arrays for DEM."""
        height, width = self.dem.shape
        
        # Create coordinate arrays
        cols, rows = np.meshgrid(np.arange(width), np.arange(height))
        
        # Transform to geographic coordinates
        xs, ys = rasterio.transform.xy(self.dem_transform, rows, cols)
        self.dem_x = np.array(xs)
        self.dem_y = np.array(ys)
        
    def estimate_baseline_surface(self, polygon_geom, buffer_distance=100):
        """
        Estimate baseline (pre-mining) surface elevation for a polygon.
        
        Args:
            polygon_geom: Shapely polygon geometry
            buffer_distance: Buffer distance in meters for baseline estimation
        """
        # Create buffer around polygon for baseline estimation
        buffered = polygon_geom.buffer(buffer_distance)
        
        # Extract DEM values within buffer but outside mining area
        try:
            # Mask DEM to buffer area
            buffer_mask, buffer_transform = mask(
                rasterio.open(self.dem_path), 
                [buffered], 
                crop=True, 
                filled=False
            )
            buffer_dem = buffer_mask[0]
            
            # Mask DEM to mining polygon
            mining_mask, mining_transform = mask(
                rasterio.open(self.dem_path),
                [polygon_geom],
                crop=True,
                filled=False
            )
            
            # Get coordinates for buffer area
            buffer_height, buffer_width = buffer_dem.shape
            buffer_cols, buffer_rows = np.meshgrid(
                np.arange(buffer_width), 
                np.arange(buffer_height)
            )
            buffer_xs, buffer_ys = rasterio.transform.xy(
                buffer_transform, buffer_rows, buffer_cols
            )
            
            # Create mask for baseline area (buffer minus mining area)
            baseline_mask = ~buffer_dem.mask.copy()
            
            # Remove mining area from baseline
            mining_raster = rasterize(
                [polygon_geom],
                out_shape=buffer_dem.shape,
                transform=buffer_transform,
                fill=0,
                default_value=1
            )
            baseline_mask = baseline_mask & (mining_raster == 0)
            
            # Extract baseline elevation points
            baseline_elevations = buffer_dem.data[baseline_mask]
            baseline_x = np.array(buffer_xs)[baseline_mask]
            baseline_y = np.array(buffer_ys)[baseline_mask]
            
            if len(baseline_elevations) < 10:
                # Not enough baseline points, use mean elevation
                return np.nanmean(buffer_dem.data[~buffer_dem.mask])
            
            # Get coordinates for mining area
            mining_height, mining_width = mining_mask.shape
            mining_cols, mining_rows = np.meshgrid(
                np.arange(mining_width),
                np.arange(mining_height)
            )
            mining_xs, mining_ys = rasterio.transform.xy(
                mining_transform, mining_rows, mining_cols
            )
            
            mining_points = np.column_stack([
                np.array(mining_xs)[~mining_mask[0].mask],
                np.array(mining_ys)[~mining_mask[0].mask]
            ])
            
            baseline_points = np.column_stack([baseline_x, baseline_y])
            
            # Interpolate baseline surface over mining area
            if len(mining_points) > 0 and len(baseline_points) > 0:
                interpolated_baseline = griddata(
                    baseline_points,
                    baseline_elevations,
                    mining_points,
                    method='linear',
                    fill_value=np.nanmean(baseline_elevations)
                )
                return interpolated_baseline, mining_mask[0], mining_transform
            else:
                return np.nanmean(baseline_elevations), mining_mask[0], mining_transform
                
        except Exception as e:
            print(f"Warning: Could not estimate baseline surface: {e}")
            # Fallback to simple buffer mean
            try:
                buffer_mask, _ = mask(
                    rasterio.open(self.dem_path),
                    [buffered],
                    crop=True,
                    filled=False
                )
                return np.nanmean(buffer_mask[0].data[~buffer_mask[0].mask])
            except:
                return np.nan
                
    def simpson_volume_calculation(self, depths, pixel_area, mining_transform):
        """
        Calculate volume using Simpson's 1/3 rule for more accurate estimation.
        
        Args:
            depths: 2D array of depth values
            pixel_area: Area of each pixel in m²
            mining_transform: Raster transform for coordinate conversion
        """
        if depths.size == 0:
            return 0
            
        # Reshape depths to 2D if needed
        if depths.ndim == 1:
            # Estimate dimensions (square root approximation)
            side = int(np.sqrt(len(depths)))
            if side * side == len(depths):
                depths = depths.reshape(side, side)
            else:
                # Fallback to simple volume calculation
                return np.sum(depths) * pixel_area
        
        rows, cols = depths.shape
        
        # Apply Simpson's rule in both directions
        if rows >= 3 and cols >= 3:
            # Ensure odd number of intervals for Simpson's rule
            if rows % 2 == 0:
                depths = depths[:-1, :]
                rows -= 1
            if cols % 2 == 0:
                depths = depths[:, :-1]
                cols -= 1
            
            # Simpson's coefficients
            h_x = abs(mining_transform.a)  # pixel width
            h_y = abs(mining_transform.e)  # pixel height
            
            # Create coefficient matrix for Simpson's rule
            coeff = np.ones((rows, cols))
            
            # Apply Simpson's coefficients
            for i in range(rows):
                for j in range(cols):
                    coeff_x = 4 if i % 2 == 1 else (2 if 0 < i < rows-1 else 1)
                    coeff_y = 4 if j % 2 == 1 else (2 if 0 < j < cols-1 else 1)
                    coeff[i, j] = coeff_x * coeff_y
            
            # Calculate volume using Simpson's rule
            volume = (h_x * h_y / 9) * np.sum(depths * coeff)
            
        else:
            # Fallback to trapezoidal rule for small areas
            volume = np.sum(depths) * pixel_area
            
        return volume
    
    def calculate_volume_for_polygon(self, idx, polygon_row):
        """Calculate volume for a single polygon using enhanced methods."""
        polygon_geom = polygon_row.geometry
        polygon_id = polygon_row.get('polygon_id', idx + 1)
        
        try:
            # Extract DEM values within polygon
            mining_mask, mining_transform = mask(
                rasterio.open(self.dem_path),
                [polygon_geom],
                crop=True,
                filled=False
            )
            
            mining_dem = mining_mask[0]
            
            if mining_dem.mask.all():
                print(f"Warning: No DEM data for polygon {polygon_id}")
                return {
                    'polygon_id': polygon_id,
                    'mean_elevation': np.nan,
                    'baseline_elevation': np.nan,
                    'mean_depth': np.nan,
                    'max_depth': np.nan,
                    'volume_m3': np.nan,
                    'volume_simpson_m3': np.nan,
                    'area_m2': polygon_row.get('area_m2', polygon_geom.area)
                }
            
            # Get current elevation statistics
            current_elevations = mining_dem.data[~mining_dem.mask]
            mean_elevation = np.nanmean(current_elevations)
            
            # Estimate baseline surface
            baseline_result = self.estimate_baseline_surface(polygon_geom)
            
            if isinstance(baseline_result, tuple):
                baseline_surface, mask_2d, transform_2d = baseline_result
                if isinstance(baseline_surface, np.ndarray):
                    baseline_elevation = np.nanmean(baseline_surface)
                    # Calculate depth for each pixel
                    current_2d = mining_dem.data[~mining_dem.mask]
                    if len(baseline_surface) == len(current_2d):
                        depths = baseline_surface - current_2d
                        depths_2d = np.zeros_like(mining_dem.data)
                        depths_2d[~mining_dem.mask] = depths
                    else:
                        depths = baseline_elevation - current_elevations
                        depths_2d = None
                else:
                    baseline_elevation = baseline_surface
                    depths = baseline_elevation - current_elevations
                    depths_2d = None
            else:
                baseline_elevation = baseline_result
                depths = baseline_elevation - current_elevations
                depths_2d = None
            
            # Calculate depth statistics
            depths = depths[~np.isnan(depths)]
            depths = depths[depths > 0]  # Only positive depths (excavation)
            
            if len(depths) == 0:
                mean_depth = 0
                max_depth = 0
                volume = 0
                volume_simpson = 0
            else:
                mean_depth = np.mean(depths)
                max_depth = np.max(depths)
                
                # Calculate volume using simple method
                pixel_area = abs(mining_transform.a * mining_transform.e)
                volume = np.sum(depths) * pixel_area
                
                # Calculate volume using Simpson's method if 2D data available
                if depths_2d is not None:
                    depths_positive = np.maximum(depths_2d, 0)
                    volume_simpson = self.simpson_volume_calculation(
                        depths_positive, pixel_area, mining_transform
                    )
                else:
                    volume_simpson = volume
            
            return {
                'polygon_id': polygon_id,
                'mean_elevation': mean_elevation,
                'baseline_elevation': baseline_elevation,
                'mean_depth': mean_depth,
                'max_depth': max_depth,
                'volume_m3': volume,
                'volume_simpson_m3': volume_simpson,
                'area_m2': polygon_row.get('area_m2', polygon_geom.area)
            }
            
        except Exception as e:
            print(f"Error calculating volume for polygon {polygon_id}: {e}")
            return {
                'polygon_id': polygon_id,
                'mean_elevation': np.nan,
                'baseline_elevation': np.nan,
                'mean_depth': np.nan,
                'max_depth': np.nan,
                'volume_m3': np.nan,
                'volume_simpson_m3': np.nan,
                'area_m2': polygon_row.get('area_m2', polygon_geom.area)
            }
            
    def calculate_all_volumes(self):
        """Calculate volumes for all mining polygons."""
        print("Calculating volumes for all polygons...")
        
        volume_results = []
        
        for idx, row in self.polygons.iterrows():
            print(f"Processing polygon {idx + 1}/{len(self.polygons)}")
            result = self.calculate_volume_for_polygon(idx, row)
            volume_results.append(result)
            
        self.volume_results = pd.DataFrame(volume_results)
        
        # Add additional calculated fields
        self.volume_results['volume_per_area'] = (
            self.volume_results['volume_m3'] / self.volume_results['area_m2']
        )
        
        # Summary statistics
        total_volume = self.volume_results['volume_m3'].sum()
        total_area = self.volume_results['area_m2'].sum()
        mean_depth = self.volume_results['mean_depth'].mean()
        
        print(f"Volume calculation complete:")
        print(f"  Total excavated volume: {total_volume:,.0f} m³")
        print(f"  Total mining area: {total_area/10000:.2f} hectares")
        print(f"  Average excavation depth: {mean_depth:.2f} meters")
        
    def save_results(self):
        """Save volume calculation results."""
        results_path = os.path.join(self.output_dir, 'volume_results.csv')
        self.volume_results.to_csv(results_path, index=False)
        print(f"Saved volume results: {results_path}")
        
        # Create summary statistics
        summary_stats = {
            'total_polygons': len(self.volume_results),
            'total_volume_m3': self.volume_results['volume_m3'].sum(),
            'total_area_m2': self.volume_results['area_m2'].sum(),
            'mean_depth_m': self.volume_results['mean_depth'].mean(),
            'max_depth_m': self.volume_results['max_depth'].max(),
            'mean_elevation_m': self.volume_results['mean_elevation'].mean()
        }
        
        summary_df = pd.DataFrame([summary_stats])
        summary_path = os.path.join(self.output_dir, 'volume_summary.csv')
        summary_df.to_csv(summary_path, index=False)
        print(f"Saved volume summary: {summary_path}")
        
    def run_volume_estimation(self):
        """Execute complete volume estimation pipeline."""
        print("Starting volume estimation pipeline...")
        
        self.load_dem()
        self.load_polygons()
        self.create_coordinate_arrays()
        self.calculate_all_volumes()
        self.save_results()
        
        print("Volume estimation pipeline completed successfully!")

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
        
        print("Usage: python compute_volume.py <dem_file> <polygons_file> [output_dir]")
        print(f"Using default paths: {dem_path}, {polygons_path}")
        
        for path in [dem_path, polygons_path]:
            if not os.path.exists(path):
                print(f"Error: Input file not found: {path}")
                if 'polygons' in path:
                    print("Please run mask_to_polygons.py first")
                sys.exit(1)
    
    # Run volume estimation
    estimator = VolumeEstimator(dem_path, polygons_path, output_dir)
    estimator.run_volume_estimation()

if __name__ == "__main__":
    main()
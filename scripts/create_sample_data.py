#!/usr/bin/env python3
"""
Sample Data Generator
Creates synthetic satellite imagery and DEM data for testing the mining detection pipeline.
"""

import numpy as np
import rasterio
from rasterio.transform import from_bounds
from rasterio.crs import CRS
import geopandas as gpd
from shapely.geometry import Polygon, Point
import os
import sys

class SampleDataGenerator:
    def __init__(self, output_dir="inputs", width=1000, height=1000):
        """
        Initialize sample data generator.
        
        Args:
            output_dir: Directory to save sample data
            width: Image width in pixels
            height: Image height in pixels
        """
        self.output_dir = output_dir
        self.width = width
        self.height = height
        
        # Define geographic bounds (example: somewhere in Australia)
        self.bounds = (115.0, -32.0, 115.1, -31.9)  # (west, south, east, north)
        
        # Create transform
        self.transform = from_bounds(*self.bounds, width, height)
        self.crs = CRS.from_epsg(4326)  # WGS84
        
        os.makedirs(output_dir, exist_ok=True)
        
    def create_base_terrain(self):
        """Create base terrain with elevation and land cover."""
        # Create coordinate grids
        x = np.linspace(0, 1, self.width)
        y = np.linspace(0, 1, self.height)
        X, Y = np.meshgrid(x, y)
        
        # Base elevation (rolling hills)
        elevation = (
            100 + 50 * np.sin(X * 4 * np.pi) * np.cos(Y * 3 * np.pi) +
            30 * np.sin(X * 8 * np.pi) +
            20 * np.cos(Y * 6 * np.pi) +
            10 * np.random.random((self.height, self.width))
        )
        
        # Vegetation cover (NDVI-like)
        vegetation = (
            0.6 + 0.3 * np.sin(X * 2 * np.pi) * np.cos(Y * 2 * np.pi) +
            0.1 * np.random.random((self.height, self.width))
        )
        vegetation = np.clip(vegetation, 0, 1)
        
        # Water bodies (low areas)
        water_mask = elevation < 80
        vegetation[water_mask] = 0.1
        
        return elevation, vegetation
        
    def add_mining_areas(self, elevation, vegetation):
        """Add synthetic mining areas to the terrain."""
        mining_areas = []
        
        # Define several mining sites
        mining_sites = [
            {'center': (0.3, 0.3), 'size': 0.08, 'depth': 25},
            {'center': (0.7, 0.2), 'size': 0.06, 'depth': 15},
            {'center': (0.5, 0.7), 'size': 0.10, 'depth': 30},
            {'center': (0.2, 0.8), 'size': 0.05, 'depth': 20},
            {'center': (0.8, 0.6), 'size': 0.07, 'depth': 18}
        ]
        
        # Create coordinate grids
        x = np.linspace(0, 1, self.width)
        y = np.linspace(0, 1, self.height)
        X, Y = np.meshgrid(x, y)
        
        for site in mining_sites:
            cx, cy = site['center']
            size = site['size']
            depth = site['depth']
            
            # Create circular mining area
            distance = np.sqrt((X - cx)**2 + (Y - cy)**2)
            mining_mask = distance < size
            
            # Add some irregularity
            noise = 0.02 * np.random.random((self.height, self.width))
            mining_mask = mining_mask & (distance < (size + noise))
            
            # Modify elevation (excavation)
            elevation[mining_mask] -= depth * (1 - distance[mining_mask] / size)
            
            # Remove vegetation
            vegetation[mining_mask] = 0.05 + 0.1 * np.random.random(np.sum(mining_mask))
            
            # Store mining area polygon for lease boundaries
            # Convert to geographic coordinates
            center_geo = rasterio.transform.xy(self.transform, 
                                             int(cy * self.height), 
                                             int(cx * self.width))
            
            # Create polygon (approximate)
            size_geo = size * (self.bounds[2] - self.bounds[0])  # Convert to degrees
            mining_polygon = Point(center_geo).buffer(size_geo * 0.8)  # Slightly smaller for legal area
            mining_areas.append(mining_polygon)
        
        return elevation, vegetation, mining_areas
        
    def generate_spectral_bands(self, elevation, vegetation):
        """Generate synthetic spectral bands."""
        # Normalize elevation for spectral calculations
        elev_norm = (elevation - elevation.min()) / (elevation.max() - elevation.min())
        
        # Red band (visible red)
        # Higher for bare soil, lower for vegetation and water
        red = (
            0.3 + 0.4 * (1 - vegetation) + 0.2 * elev_norm +
            0.1 * np.random.random((self.height, self.width))
        )
        red = np.clip(red, 0, 1)
        
        # NIR band (near-infrared)
        # High for vegetation, moderate for soil, low for water
        nir = (
            0.2 + 0.6 * vegetation + 0.1 * elev_norm +
            0.1 * np.random.random((self.height, self.width))
        )
        nir = np.clip(nir, 0, 1)
        
        # SWIR band (short-wave infrared)
        # High for bare soil and rock, low for vegetation and water
        swir = (
            0.4 + 0.3 * (1 - vegetation) + 0.2 * elev_norm +
            0.1 * np.random.random((self.height, self.width))
        )
        swir = np.clip(swir, 0, 1)
        
        # Convert to typical satellite DN values (0-10000)
        red = (red * 10000).astype(np.uint16)
        nir = (nir * 10000).astype(np.uint16)
        swir = (swir * 10000).astype(np.uint16)
        
        return red, nir, swir
        
    def save_raster(self, data, filename, dtype=rasterio.float32):
        """Save raster data to GeoTIFF."""
        profile = {
            'driver': 'GTiff',
            'dtype': dtype,
            'nodata': None,
            'width': self.width,
            'height': self.height,
            'count': 1,
            'crs': self.crs,
            'transform': self.transform,
            'compress': 'lzw'
        }
        
        filepath = os.path.join(self.output_dir, filename)
        with rasterio.open(filepath, 'w', **profile) as dst:
            dst.write(data.astype(dtype), 1)
        
        print(f"Saved: {filepath}")
        
    def save_lease_boundaries(self, mining_polygons):
        """Save mining lease boundaries as shapefile."""
        # Create some legal lease areas (larger than actual mining)
        lease_polygons = []
        lease_ids = []
        
        for i, mining_poly in enumerate(mining_polygons[:3]):  # First 3 are legal
            # Expand mining area to create lease boundary
            lease_poly = mining_poly.buffer(0.01)  # Add buffer
            lease_polygons.append(lease_poly)
            lease_ids.append(f"LEASE_{i+1:03d}")
        
        # Create GeoDataFrame
        gdf = gpd.GeoDataFrame({
            'lease_id': lease_ids,
            'status': 'active',
            'area_ha': [poly.area * 111000 * 111000 / 10000 for poly in lease_polygons]  # Rough conversion
        }, geometry=lease_polygons, crs=self.crs)
        
        # Save shapefile
        filepath = os.path.join(self.output_dir, 'lease_boundaries.shp')
        gdf.to_file(filepath)
        print(f"Saved: {filepath}")
        
    def generate_sample_data(self):
        """Generate complete sample dataset."""
        print("Generating sample mining detection dataset...")
        print(f"Image size: {self.width} x {self.height} pixels")
        print(f"Geographic bounds: {self.bounds}")
        
        # Create base terrain
        elevation, vegetation = self.create_base_terrain()
        
        # Add mining areas
        elevation, vegetation, mining_areas = self.add_mining_areas(elevation, vegetation)
        
        # Generate spectral bands
        red, nir, swir = self.generate_spectral_bands(elevation, vegetation)
        
        # Save all data
        self.save_raster(red, 'red_band.tif', rasterio.uint16)
        self.save_raster(nir, 'nir_band.tif', rasterio.uint16)
        self.save_raster(swir, 'swir_band.tif', rasterio.uint16)
        self.save_raster(elevation, 'dem.tif', rasterio.float32)
        
        # Save lease boundaries
        if mining_areas:
            self.save_lease_boundaries(mining_areas)
        
        print(f"\nSample data generated successfully!")
        print(f"Files saved to: {self.output_dir}")
        print("\nGenerated files:")
        print("  - red_band.tif: Red spectral band")
        print("  - nir_band.tif: Near-infrared spectral band") 
        print("  - swir_band.tif: Short-wave infrared spectral band")
        print("  - dem.tif: Digital Elevation Model")
        print("  - lease_boundaries.shp: Mining lease boundaries")
        print("\nYou can now run the mining detection pipeline:")
        print("  python run_pipeline.py")

def main():
    """Main execution function."""
    if len(sys.argv) >= 2:
        output_dir = sys.argv[1]
    else:
        output_dir = "inputs"
        print(f"Usage: python create_sample_data.py [output_dir]")
        print(f"Using default output directory: {output_dir}")
    
    # Generate sample data
    generator = SampleDataGenerator(output_dir)
    generator.generate_sample_data()

if __name__ == "__main__":
    main()
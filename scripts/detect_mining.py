#!/usr/bin/env python3
"""
Mining Detection Module
Processes multispectral satellite imagery to detect mining areas using spectral indices.
"""

import numpy as np
import rasterio
from rasterio.transform import from_bounds
from scipy import ndimage
from skimage import morphology
import os
import sys

class MiningDetector:
    def __init__(self, red_band_path, nir_band_path, swir_band_path, output_dir="outputs"):
        """
        Initialize mining detector with band file paths.
        
        Args:
            red_band_path: Path to red band GeoTIFF
            nir_band_path: Path to NIR band GeoTIFF  
            swir_band_path: Path to SWIR band GeoTIFF
            output_dir: Directory for output files
        """
        self.red_path = red_band_path
        self.nir_path = nir_band_path
        self.swir_path = swir_band_path
        self.output_dir = output_dir
        
        # Create output directory
        os.makedirs(output_dir, exist_ok=True)
        
    def load_bands(self):
        """Load and validate input bands."""
        try:
            with rasterio.open(self.red_path) as src:
                self.red = src.read(1).astype(np.float32)
                self.profile = src.profile
                self.transform = src.transform
                self.crs = src.crs
                
            with rasterio.open(self.nir_path) as src:
                self.nir = src.read(1).astype(np.float32)
                
            with rasterio.open(self.swir_path) as src:
                self.swir = src.read(1).astype(np.float32)
                
            print(f"Loaded bands: Red {self.red.shape}, NIR {self.nir.shape}, SWIR {self.swir.shape}")
            
        except Exception as e:
            print(f"Error loading bands: {e}")
            sys.exit(1)
            
    def calculate_indices(self):
        """Calculate spectral indices for mining detection."""
        # Avoid division by zero
        epsilon = 1e-8
        
        # NDVI: (NIR - Red) / (NIR + Red)
        ndvi_denom = self.nir + self.red + epsilon
        self.ndvi = np.divide(self.nir - self.red, ndvi_denom, 
                             out=np.zeros_like(self.nir), where=ndvi_denom!=0)
        
        # NDBI: (SWIR - NIR) / (SWIR + NIR) 
        ndbi_denom = self.swir + self.nir + epsilon
        self.ndbi = np.divide(self.swir - self.nir, ndbi_denom,
                             out=np.zeros_like(self.swir), where=ndbi_denom!=0)
        
        # Brightness Index: (Red + NIR + SWIR) / 3
        self.brightness = (self.red + self.nir + self.swir) / 3.0
        
        # Normalize brightness to 0-1 range
        if self.brightness.max() > 1:
            self.brightness = self.brightness / self.brightness.max()
            
        print("Calculated spectral indices")
        
    def detect_mining_areas(self, ndvi_thresh=-0.1, ndbi_thresh=0.1, brightness_thresh=0.3):
        """
        Apply detection criteria to identify mining areas.
        
        Args:
            ndvi_thresh: NDVI threshold (default: -0.1)
            ndbi_thresh: NDBI threshold (default: 0.1) 
            brightness_thresh: Brightness threshold (default: 0.3)
        """
        # Apply detection criteria
        mining_mask = ((self.ndvi < ndvi_thresh) & 
                      (self.ndbi > ndbi_thresh) & 
                      (self.brightness > brightness_thresh))
        
        # Apply morphological filtering to reduce noise
        # Remove small isolated pixels
        mining_mask = morphology.remove_small_objects(mining_mask, min_size=50)
        
        # Fill small holes
        mining_mask = morphology.remove_small_holes(mining_mask, area_threshold=25)
        
        # Apply median filter to smooth boundaries
        mining_mask = ndimage.median_filter(mining_mask.astype(np.uint8), size=3).astype(bool)
        
        self.mining_mask = mining_mask.astype(np.uint8)
        
        total_pixels = mining_mask.size
        mining_pixels = np.sum(mining_mask)
        mining_percentage = (mining_pixels / total_pixels) * 100
        
        print(f"Mining detection complete:")
        print(f"  Total pixels: {total_pixels:,}")
        print(f"  Mining pixels: {mining_pixels:,}")
        print(f"  Mining coverage: {mining_percentage:.2f}%")
        
    def save_outputs(self):
        """Save detection results to files."""
        # Update profile for output
        output_profile = self.profile.copy()
        output_profile.update(dtype=rasterio.float32, count=1, compress='lzw')
        
        # Save mining mask
        mask_path = os.path.join(self.output_dir, 'mining_mask.tif')
        with rasterio.open(mask_path, 'w', **output_profile) as dst:
            dst.write(self.mining_mask.astype(np.float32), 1)
        print(f"Saved mining mask: {mask_path}")
        
        # Save spectral indices as multi-band file
        indices_profile = output_profile.copy()
        indices_profile.update(count=3)
        
        indices_path = os.path.join(self.output_dir, 'spectral_indices.tif')
        with rasterio.open(indices_path, 'w', **indices_profile) as dst:
            dst.write(self.ndvi, 1)
            dst.write(self.ndbi, 2) 
            dst.write(self.brightness, 3)
            dst.descriptions = ('NDVI', 'NDBI', 'Brightness')
        print(f"Saved spectral indices: {indices_path}")
        
    def run_detection(self):
        """Execute complete mining detection pipeline."""
        print("Starting mining detection pipeline...")
        
        self.load_bands()
        self.calculate_indices()
        self.detect_mining_areas()
        self.save_outputs()
        
        print("Mining detection pipeline completed successfully!")

def main():
    """Main execution function."""
    # Check for input arguments or use default paths
    if len(sys.argv) >= 4:
        red_path = sys.argv[1]
        nir_path = sys.argv[2] 
        swir_path = sys.argv[3]
        output_dir = sys.argv[4] if len(sys.argv) > 4 else "outputs"
    else:
        # Default paths - user should modify these
        input_dir = "inputs"
        red_path = os.path.join(input_dir, "red_band.tif")
        nir_path = os.path.join(input_dir, "nir_band.tif")
        swir_path = os.path.join(input_dir, "swir_band.tif")
        output_dir = "outputs"
        
        print("Usage: python detect_mining.py <red_band> <nir_band> <swir_band> [output_dir]")
        print(f"Using default paths: {red_path}, {nir_path}, {swir_path}")
        
        # Check if default files exist
        for path in [red_path, nir_path, swir_path]:
            if not os.path.exists(path):
                print(f"Error: Input file not found: {path}")
                print("Please provide correct file paths or place files in 'inputs' directory")
                sys.exit(1)
    
    # Run detection
    detector = MiningDetector(red_path, nir_path, swir_path, output_dir)
    detector.run_detection()

if __name__ == "__main__":
    main()
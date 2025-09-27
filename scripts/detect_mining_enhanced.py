#!/usr/bin/env python3
"""
Enhanced Mining Detection Module
Supports both optical (EO) and SAR data for mining area detection.
"""

import numpy as np
import rasterio
from rasterio.transform import from_bounds
from scipy import ndimage
from skimage import morphology, filters, segmentation
import os
import sys

class EnhancedMiningDetector:
    def __init__(self, data_type="optical", output_dir="outputs"):
        """
        Initialize enhanced mining detector.
        
        Args:
            data_type: "optical" for multispectral, "sar" for SAR data
            output_dir: Directory for output files
        """
        self.data_type = data_type.lower()
        self.output_dir = output_dir
        
        os.makedirs(output_dir, exist_ok=True)
        
    def load_optical_data(self, red_path, nir_path, swir_path):
        """Load optical multispectral data."""
        try:
            with rasterio.open(red_path) as src:
                self.red = src.read(1).astype(np.float32)
                self.profile = src.profile
                self.transform = src.transform
                self.crs = src.crs
                
            with rasterio.open(nir_path) as src:
                self.nir = src.read(1).astype(np.float32)
                
            with rasterio.open(swir_path) as src:
                self.swir = src.read(1).astype(np.float32)
                
            print(f"Loaded optical bands: Red {self.red.shape}, NIR {self.nir.shape}, SWIR {self.swir.shape}")
            return True
            
        except Exception as e:
            print(f"Error loading optical data: {e}")
            return False
            
    def load_sar_data(self, vv_path, vh_path=None):
        """Load SAR data (VV and optionally VH polarization)."""
        try:
            with rasterio.open(vv_path) as src:
                self.vv = src.read(1).astype(np.float32)
                self.profile = src.profile
                self.transform = src.transform
                self.crs = src.crs
                
            if vh_path and os.path.exists(vh_path):
                with rasterio.open(vh_path) as src:
                    self.vh = src.read(1).astype(np.float32)
            else:
                self.vh = None
                
            # Convert to dB if needed (assuming linear values)
            if np.max(self.vv) > 1:
                self.vv = 10 * np.log10(np.maximum(self.vv, 1e-10))
                if self.vh is not None:
                    self.vh = 10 * np.log10(np.maximum(self.vh, 1e-10))
                    
            print(f"Loaded SAR data: VV {self.vv.shape}")
            if self.vh is not None:
                print(f"VH polarization also loaded: {self.vh.shape}")
            return True
            
        except Exception as e:
            print(f"Error loading SAR data: {e}")
            return False
            
    def detect_optical_mining(self, ndvi_thresh=-0.1, ndbi_thresh=0.1, brightness_thresh=0.3):
        """Detect mining areas using optical spectral indices."""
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
            
        # Apply detection criteria
        mining_mask = ((self.ndvi < ndvi_thresh) & 
                      (self.ndbi > ndbi_thresh) & 
                      (self.brightness > brightness_thresh))
        
        return mining_mask
        
    def detect_sar_mining(self, vv_thresh=-12, texture_thresh=0.5):
        """Detect mining areas using SAR data characteristics."""
        # SAR-based mining detection using backscatter and texture
        
        # 1. Backscatter analysis - mining areas often have high backscatter
        high_backscatter = self.vv > vv_thresh
        
        # 2. Texture analysis using GLCM-based variance
        # Calculate local variance as texture measure
        texture = filters.rank.variance(
            ((self.vv + 30) * 255 / 60).astype(np.uint8),  # Normalize to 0-255
            morphology.disk(3)
        ) / 255.0
        
        high_texture = texture > texture_thresh
        
        # 3. Edge detection for mining boundaries
        edges = filters.sobel(self.vv)
        strong_edges = edges > np.percentile(edges, 85)
        
        # Combine criteria
        mining_mask = high_backscatter & (high_texture | strong_edges)
        
        # If dual-pol data available, use polarization ratio
        if self.vh is not None:
            pol_ratio = self.vv - self.vh  # VV/VH ratio in dB
            # Mining areas often have specific polarization characteristics
            pol_mining = (pol_ratio > 3) & (pol_ratio < 15)
            mining_mask = mining_mask & pol_mining
            
        self.texture = texture
        self.edges = edges
        
        return mining_mask
        
    def apply_morphological_filtering(self, mining_mask):
        """Apply morphological operations to clean up the mask."""
        # Remove small isolated pixels
        mining_mask = morphology.remove_small_objects(mining_mask, min_size=100)
        
        # Fill small holes
        mining_mask = morphology.remove_small_holes(mining_mask, area_threshold=50)
        
        # Apply opening to separate connected areas
        mining_mask = morphology.opening(mining_mask, morphology.disk(2))
        
        # Apply closing to fill gaps
        mining_mask = morphology.closing(mining_mask, morphology.disk(3))
        
        # Apply median filter to smooth boundaries
        mining_mask = ndimage.median_filter(mining_mask.astype(np.uint8), size=3).astype(bool)
        
        return mining_mask
        
    def detect_mining_areas(self, **kwargs):
        """Main detection function that routes to appropriate method."""
        if self.data_type == "optical":
            mining_mask = self.detect_optical_mining(**kwargs)
        elif self.data_type == "sar":
            mining_mask = self.detect_sar_mining(**kwargs)
        else:
            raise ValueError(f"Unsupported data type: {self.data_type}")
            
        # Apply morphological filtering
        mining_mask = self.apply_morphological_filtering(mining_mask)
        
        self.mining_mask = mining_mask.astype(np.uint8)
        
        # Calculate statistics
        total_pixels = mining_mask.size
        mining_pixels = np.sum(mining_mask)
        mining_percentage = (mining_pixels / total_pixels) * 100
        
        print(f"Enhanced mining detection complete ({self.data_type}):")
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
        
        # Save analysis products based on data type
        if self.data_type == "optical":
            # Save spectral indices
            indices_profile = output_profile.copy()
            indices_profile.update(count=3)
            
            indices_path = os.path.join(self.output_dir, 'spectral_indices.tif')
            with rasterio.open(indices_path, 'w', **indices_profile) as dst:
                dst.write(self.ndvi, 1)
                dst.write(self.ndbi, 2) 
                dst.write(self.brightness, 3)
                dst.descriptions = ('NDVI', 'NDBI', 'Brightness')
            print(f"Saved spectral indices: {indices_path}")
            
        elif self.data_type == "sar":
            # Save SAR analysis products
            sar_profile = output_profile.copy()
            sar_profile.update(count=2)
            
            sar_path = os.path.join(self.output_dir, 'sar_analysis.tif')
            with rasterio.open(sar_path, 'w', **sar_profile) as dst:
                dst.write(self.texture, 1)
                dst.write(self.edges, 2)
                dst.descriptions = ('Texture', 'Edges')
            print(f"Saved SAR analysis: {sar_path}")
        
    def run_detection(self, *args, **kwargs):
        """Execute complete enhanced mining detection pipeline."""
        print(f"Starting enhanced mining detection pipeline ({self.data_type})...")
        
        # Load data based on type
        if self.data_type == "optical":
            if len(args) >= 3:
                success = self.load_optical_data(args[0], args[1], args[2])
            else:
                print("Error: Optical detection requires red, nir, and swir band paths")
                return False
        elif self.data_type == "sar":
            if len(args) >= 1:
                vh_path = args[1] if len(args) > 1 else None
                success = self.load_sar_data(args[0], vh_path)
            else:
                print("Error: SAR detection requires at least VV polarization path")
                return False
        else:
            print(f"Error: Unsupported data type: {self.data_type}")
            return False
            
        if not success:
            return False
            
        self.detect_mining_areas(**kwargs)
        self.save_outputs()
        
        print("Enhanced mining detection pipeline completed successfully!")
        return True

def main():
    """Main execution function."""
    if len(sys.argv) < 2:
        print("Usage:")
        print("  Optical: python detect_mining_enhanced.py optical <red> <nir> <swir> [output_dir]")
        print("  SAR: python detect_mining_enhanced.py sar <vv> [vh] [output_dir]")
        sys.exit(1)
    
    data_type = sys.argv[1].lower()
    
    if data_type == "optical":
        if len(sys.argv) < 5:
            print("Error: Optical detection requires red, nir, and swir band paths")
            sys.exit(1)
        red_path = sys.argv[2]
        nir_path = sys.argv[3]
        swir_path = sys.argv[4]
        output_dir = sys.argv[5] if len(sys.argv) > 5 else "outputs"
        
        detector = EnhancedMiningDetector("optical", output_dir)
        success = detector.run_detection(red_path, nir_path, swir_path)
        
    elif data_type == "sar":
        if len(sys.argv) < 3:
            print("Error: SAR detection requires at least VV polarization path")
            sys.exit(1)
        vv_path = sys.argv[2]
        vh_path = sys.argv[3] if len(sys.argv) > 3 and not sys.argv[3].startswith('/') else None
        output_dir = sys.argv[-1] if sys.argv[-1] != vh_path and sys.argv[-1] != vv_path else "outputs"
        
        detector = EnhancedMiningDetector("sar", output_dir)
        success = detector.run_detection(vv_path, vh_path)
        
    else:
        print(f"Error: Unsupported data type: {data_type}")
        print("Supported types: optical, sar")
        sys.exit(1)
    
    if not success:
        sys.exit(1)

if __name__ == "__main__":
    main()
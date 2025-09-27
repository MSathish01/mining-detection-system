# Project Structure

This document describes the organization and structure of the Mining Detection System project.

## Directory Structure

```
mining_prototype/
├── .github/
│   └── workflows/
│       └── test.yml                    # GitHub Actions CI/CD pipeline
├── inputs/
│   ├── .gitkeep                       # Placeholder for input data
│   ├── red_band.tif                   # Red spectral band (generated)
│   ├── nir_band.tif                   # Near-infrared band (generated)
│   ├── swir_band.tif                  # Short-wave infrared band (generated)
│   ├── dem.tif                        # Digital Elevation Model (generated)
│   └── lease_boundaries.shp           # Mining lease boundaries (generated)
├── outputs/
│   ├── .gitkeep                       # Placeholder for output files
│   ├── mining_mask.tif                # Binary mining detection mask
│   ├── mining_polygons.shp            # Mining area polygons
│   ├── mining_stats.csv               # Summary statistics
│   ├── volume_results.csv             # Volume estimation results
│   ├── mining_map.html                # Interactive web map
│   ├── mining_dashboard.html          # Complete web dashboard
│   ├── mining_3d_interactive.html     # 3D visualization
│   ├── mining_report.pdf              # Technical report
│   └── official_mining_report_*.pdf   # Government report
├── scripts/
│   ├── detect_mining.py               # Basic mining detection
│   ├── detect_mining_enhanced.py      # Enhanced multi-sensor detection
│   ├── mask_to_polygons.py            # Spatial analysis module
│   ├── compute_volume.py              # Volume estimation with Simpson's method
│   ├── visualize_and_report.py        # Standard visualization
│   ├── visualize_3d.py                # 3D visualization module
│   ├── generate_official_report.py    # Government report generator
│   ├── create_web_dashboard.py        # Web dashboard generator
│   └── create_sample_data.py          # Sample data generator
├── .gitignore                         # Git ignore rules
├── LICENSE                            # MIT License
├── README.md                          # Main project documentation
├── ENHANCED_FEATURES.md               # Enhanced features documentation
├── CONTRIBUTING.md                    # Contribution guidelines
├── PROJECT_STRUCTURE.md               # This file
├── requirements.txt                   # Python dependencies
├── run_pipeline.py                    # Main pipeline execution
├── test_system.py                     # System test suite
└── serve_dashboard.py                 # Local web server
```

## Core Modules

### Detection Modules
- **`detect_mining.py`**: Basic spectral index-based detection
- **`detect_mining_enhanced.py`**: Advanced multi-sensor detection supporting both optical and SAR data

### Analysis Modules
- **`mask_to_polygons.py`**: Converts detection masks to vector polygons and performs legal compliance analysis
- **`compute_volume.py`**: Estimates excavation volumes using DEM analysis and Simpson's method

### Visualization Modules
- **`visualize_and_report.py`**: Creates standard visualizations and PDF reports
- **`visualize_3d.py`**: Generates interactive 3D terrain visualizations
- **`create_web_dashboard.py`**: Creates comprehensive web-based dashboard

### Report Generation
- **`generate_official_report.py`**: Produces government-standard PDF reports
- **`create_web_dashboard.py`**: Generates interactive web interface

### Utilities
- **`create_sample_data.py`**: Generates synthetic test data
- **`serve_dashboard.py`**: Local web server for dashboard viewing
- **`run_pipeline.py`**: Main pipeline orchestrator
- **`test_system.py`**: Automated testing suite

## Data Flow

```
Input Data → Detection → Spatial Analysis → Volume Estimation → Visualization → Reports
     ↓            ↓            ↓               ↓                ↓            ↓
Satellite    Mining      Polygons +      Volume +         Web Maps +   PDF Reports
Imagery      Mask        Legal Status    Depth Data       3D Views     + Dashboard
```

## Configuration Files

- **`requirements.txt`**: Python package dependencies
- **`.gitignore`**: Files and directories to exclude from version control
- **`.github/workflows/test.yml`**: Continuous integration configuration

## Output Files

### Raster Outputs
- **`mining_mask.tif`**: Binary mask of detected mining areas
- **`spectral_indices.tif`**: Calculated spectral indices (NDVI, NDBI, Brightness)

### Vector Outputs
- **`mining_polygons.shp`**: Polygon features with attributes
- **`mining_polygons_detailed.csv`**: Tabular data export

### Analysis Results
- **`mining_stats.csv`**: Summary statistics
- **`volume_results.csv`**: Volume calculations per polygon
- **`volume_summary.csv`**: Aggregated volume statistics

### Visualizations
- **`mining_map.html`**: Interactive Folium map
- **`mining_dashboard.html`**: Complete web dashboard
- **`mining_3d_interactive.html`**: 3D terrain visualization
- **`*.png`**: Static plots and charts

### Reports
- **`mining_report.pdf`**: Technical analysis report
- **`official_mining_report_*.pdf`**: Government-format report

## Dependencies

### Core Dependencies
- **rasterio**: Geospatial raster I/O
- **geopandas**: Geospatial vector data processing
- **numpy/scipy**: Numerical computing
- **matplotlib**: Static plotting
- **plotly**: Interactive visualizations
- **folium**: Web mapping

### Optional Dependencies
- **reportlab**: PDF generation
- **scikit-image**: Image processing
- **kaleido**: Static image export for Plotly

## Testing

- **Unit Tests**: Individual module testing
- **Integration Tests**: Full pipeline testing
- **System Tests**: End-to-end validation
- **CI/CD**: Automated testing on multiple platforms

## Deployment

The system can be deployed in several ways:
1. **Local Installation**: Direct Python execution
2. **Docker Container**: Containerized deployment
3. **Cloud Platform**: AWS/GCP/Azure deployment
4. **Web Service**: REST API deployment

## Maintenance

- Regular dependency updates
- Performance monitoring
- Bug fixes and improvements
- Documentation updates
- Community contributions
# Taunggyi GeoAI Agricultural Economic Intelligence Prototype

## Overview
This prototype targets Taunggyi District, Shan State, Myanmar. It focuses on building a reproducible GeoAI pipeline for agricultural investment intelligence by combining environmental, agricultural, economic, and demographic factors.

## Phase 1: Taunggyi District boundary
- Obtain a reliable district-level boundary for Taunggyi District.
- Validate boundary metadata and geometry.
- Produce an interactive Folium map for visual inspection.

## Project structure
- `data/`
  - `raw/`
  - `processed/`
  - `boundaries/`
  - `external/`
- `src/`
  - `gis/`
  - `data/`
  - `ml/`
  - `visualization/`
- `notebooks/`
- `models/`
- `output/`
  - `maps/`
  - `tables/`
  - `reports/`
- `tests/`
- `config/`

## Phase 1 artifacts
- `data/boundaries/taunggyi_district.geojson`
- `output/maps/taunggyi_boundary.html`
- `notebooks/01_taunggyi_boundary.ipynb`

## Phase 2 candidate environmental datasets
- Rainfall: CHIRPS v2.0 global monthly precipitation (UCSB CHC)
- Soil: SoilGrids global soil property rasters (ISRIC)
- Elevation: Copernicus DEM 30m / 90m via public AWS bucket endpoints
- Slope: derived from elevation raster clipped to Taunggyi District
- Land cover: ESA WorldCover 2020 attempted, but public bucket paths tested here returned 404; alternate land-cover sources may be required.

## Phase 1 boundary data
- Source: GADM 4.1 ADM2
- Administrative Level: District (ADM2)
- Country: Myanmar
- State/Region: Shan
- District: Taunggyi / Taunggye
- CRS: EPSG:4326
- Processing: downloaded GADM Myanmar ADM2 shapefile, extracted the Taunggyi district feature, validated geometry and CRS, and saved the result as GeoJSON. Created an interactive Folium map for visual inspection.
- Limitations: GADM may use the alternate local name `Taunggye`; this prototype uses GADM as a reputable public fallback because Earth Engine Python API is unavailable in the current environment.

## Notes
- Use EPSG:4326 for stored geographic data and web mapping.
- Use a projected CRS for area/distance calculations over Taunggyi.
- Do not hardcode credentials or commit secrets.

## Data provenance
Maintain `data/DATA_CATALOG.md` for dataset metadata, including source, version, resolution, CRS, units, and limitations.

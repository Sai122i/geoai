# Data Catalog

## Taunggyi District boundary
- Dataset: GADM 4.1 ADM2
- Source: GADM / geodata.ucdavis.edu
- URL: https://geodata.ucdavis.edu/gadm/gadm4.1/shp/gadm41_MMR_shp.zip
- Version/date: GADM 4.1
- Administrative level: District (ADM2)
- CRS: EPSG:4326
- Units: degrees
- Processing: downloaded GADM Myanmar ADM2 shapefile, filtered to Taunggyi District in Shan State, saved as GeoJSON.
- Limitations: depends on GADM administrative boundaries; verify the dataset against local Myanmar administrative definitions.

## Phase 2 candidate environmental datasets
### Rainfall (CHIRPS)
- Dataset: CHIRPS v2.0 global monthly precipitation
- Source: UCSB Climate Hazards Center (CHC)
- URL: https://data.chc.ucsb.edu/products/CHIRPS-2.0/global_monthly/tifs/
- Version/date: 1981-present
- Resolution: 0.05° (~5 km)
- CRS: EPSG:4326 (source raster grid)
- Units: millimeters per month
- Notes: public directory listing is accessible from the current network; file names are monthly TIFF archives like `chirps-v2.0.YYYY.MM.tif.gz`.

### Soil (SoilGrids)
- Dataset: SoilGrids global soil property layers
- Source: ISRIC SoilGrids
- URL: https://files.isric.org/soilgrids/latest/data/
- Version/date: latest
- Resolution: 250 m raster grid
- CRS: EPSG:4326
- Notes: soil property directories including `clay/` and `sand/` are accessible; use layer-specific VRTs for services such as `clay_0-5cm_mean.vrt` and `sand_0-5cm_mean.vrt`.

### Elevation (Copernicus DEM)
- Dataset: Copernicus Global DEM
- Source: AWS public bucket
- URL: https://copernicus-dem-30m.s3.amazonaws.com/ and https://copernicus-dem-90m.s3.amazonaws.com/
- Version/date: public access
- Notes: bucket endpoints respond from the current network, but listing is not exposed via simple HTML index. Further file name discovery or documented AWS key patterns are required.

### Land cover (WorldCover)
- Dataset: ESA WorldCover 2020
- Source: ESA WorldCover public AWS bucket
- URL: https://esa-worldcover.s3.eu-central-1.amazonaws.com/
- Notes: tested public bucket paths and candidate tile names returned 404 from the current environment. A different land-cover source or authenticated/alternate endpoint will be required to complete land-cover layer acquisition.

## GAEZ (Global Agro-Ecological Zones)
- Dataset: GAEZ v4 / v5 (portal indicates v5 available; v4 data access pages remain active)
- Source: FAO GAEZ Data Portal
- URL: https://gaez.fao.org/ (data links reference S3: data.gaezdev.aws.fao.org)
- Themes: Land & Water Resources, Agro-climatic Resources, Agro-climatic Potential Yield, Suitability and Attainable Yield, Actual Yields & Production, Yield & Production Gaps
- Candidate layers of interest for Phase 3: crop suitability (Theme 4), attainable/potential yield (Theme 3), actual yields and production (Theme 5), yield gaps (Theme 6)
- Notes: GAEZ data files are referenced from FAO pages and S3 buckets (e.g., data.gaezdev.aws.fao.org). In the current environment, direct S3 listing and some object access may be restricted (403/404). The recommended workflow in this notebook is to programmatically probe the FAO GAEZ pages for downloadable links; if direct download fails due to access restrictions, manually download the required GAEZ files from the FAO portal and place them under `data/raw/gaez/`.

### Phase 3 guidance
- Target crops: Rice, Mango, Coffee — verify per-crop availability before processing.
- Expected file formats: GeoTIFF rasters (suitability classes or suitability index, yield rasters in tonnes/ha or similar units).
- Processing outputs: clipped GeoTIFFs saved to `data/processed/gaez/` and visualization PNG/HTML under `output/maps/`.
- Status: Investigation in progress; automatic downloads may be partially blocked by S3 permissions. See `notebooks/03_gaez_suitability.ipynb` for the investigative and processing workflow.

## Phase 6: Economic & Population datasets

### Population (WorldPop / GPW)
- Dataset: WorldPop / GPW population grids (preferred sources)
- Source: WorldPop (https://www.worldpop.org/) and CIESIN/GPW (https://sedac.ciesin.columbia.edu/)
- Expected formats: GeoTIFF population rasters (counts per cell), population density rasters
- Suggested path: `data/processed/population/`
- Notes: Download access may require agreeing to data use terms; if automatic download is blocked, manually place rasters under `data/raw/population/` then process into `data/processed/population/`.

### Accessibility and infrastructure (OpenStreetMap)
- Dataset: OpenStreetMap road network, points-of-interest (markets, urban centers)
- Source: Overpass API / Geofabrik extracts (https://download.geofabrik.de/) / local government datasets
- Expected formats: GeoJSON / OSM PBF vector data
- Suggested path: `data/processed/economic/`
- Notes: Use Geofabrik country/region extracts to get stable OSM data rather than live Overpass queries for reproducibility. Compute distance-to-road, distance-to-market, and distance-to-urban-center in a projected CRS. Document method and assumptions.

### Land price
- Dataset: official/research land price data (if available).\n- If unavailable: identify defensible proxies (e.g., proximity to urban centers, distance-to-road, land cover class, rental prices) and label them clearly as proxies. Do not present proxies as actual land prices.

### Outputs and directories
- `data/processed/economic/` — derived accessibility layers and proxy variables
- `data/processed/population/` — population rasters and aggregated statistics per sample location
- `notebooks/06_economic_population.ipynb` — investigative notebook, processing steps, visualizations, and limitations

### Status and notes
- Phase 6 is exploratory: automated downloads may be blocked or require data agreements. The notebook includes both automated probes and clear manual steps for reproducible processing.

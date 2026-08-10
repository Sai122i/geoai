import os
import tempfile
import geopandas as gpd
import requests
from zipfile import ZipFile
from io import BytesIO

try:
    import ee
except ImportError:
    ee = None

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
BOUNDARY_DIR = os.path.join(BASE_DIR, "data", "boundaries")
BOUNDARY_PATH = os.path.join(BOUNDARY_DIR, "taunggyi_district.geojson")

GADM_URL = "https://geodata.ucdavis.edu/gadm/gadm4.1/shp/gadm41_MMR_shp.zip"
EXPECTED_PROVINCE = "Shan"
EXPECTED_COUNTRY = "Myanmar"
EXPECTED_DISTRICT_PATTERNS = ["Taunggyi", "Taunggye", "Taunggyi District", "Taunggye District"]


def earth_engine_available() -> bool:
    if ee is None:
        return False
    try:
        ee.Initialize()
        return True
    except Exception:
        return False


def download_gadm(url: str) -> bytes:
    response = requests.get(url, timeout=120)
    response.raise_for_status()
    return response.content


def _find_shapefile_path(tmp_dir: str) -> str:
    shapefiles = []
    for root, _, files in os.walk(tmp_dir):
        for filename in files:
            if filename.lower().endswith(".shp"):
                shapefiles.append(os.path.join(root, filename))
    if not shapefiles:
        raise FileNotFoundError("No shapefile found in GADM archive")
    district_files = [p for p in shapefiles if p.endswith("_2.shp")]
    return district_files[0] if district_files else shapefiles[0]


def read_gadm_shapefile(zip_bytes: bytes) -> gpd.GeoDataFrame:
    with tempfile.TemporaryDirectory() as tmpdir:
        with ZipFile(BytesIO(zip_bytes)) as zf:
            zf.extractall(tmpdir)
        shp_path = _find_shapefile_path(tmpdir)
        return gpd.read_file(shp_path)


def _find_admin_field(gdf: gpd.GeoDataFrame, candidates):
    for candidate in candidates:
        if candidate in gdf.columns:
            return candidate
    raise KeyError(f"None of the expected admin fields were found: {candidates}")


def extract_taunggyi(gdf: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    name1_field = _find_admin_field(gdf, ["NAME_1", "NAME_1_", "ADM1_NAME", "province"])
    name2_field = _find_admin_field(gdf, ["NAME_2", "NAME_2_", "ADM2_NAME", "shapeName", "district"])

    district_match = False
    for pattern in EXPECTED_DISTRICT_PATTERNS:
        if gdf[name2_field].astype(str).str.contains(pattern, case=False, na=False).any():
            filtered = gdf[
                gdf[name1_field].astype(str).str.contains(EXPECTED_PROVINCE, case=False, na=False)
                & gdf[name2_field].astype(str).str.contains(pattern, case=False, na=False)
            ]
            district_match = True
            break
    if not district_match:
        filtered = gdf[
            gdf[name1_field].astype(str).str.contains(EXPECTED_PROVINCE, case=False, na=False)
            & gdf[name2_field].astype(str).isin(EXPECTED_DISTRICT_PATTERNS)
        ]

    if filtered.empty:
        raise ValueError("No Taunggyi district boundary found in the downloaded GADM dataset")

    if len(filtered) > 1:
        dissolved = filtered.dissolve(by=name2_field)
        dissolved = dissolved.reset_index(drop=True)
        filtered = dissolved

    return filtered


def save_boundary(gdf: gpd.GeoDataFrame, path: str) -> None:
    gdf_4326 = gdf.to_crs("EPSG:4326")
    gdf_4326.to_file(path, driver="GeoJSON")
    print(f"Saved Taunggyi boundary to {path}")


def main() -> None:
    os.makedirs(BOUNDARY_DIR, exist_ok=True)
    if earth_engine_available():
        print("Earth Engine is available, but this script currently uses GADM fallback when GEE is not configured.")
    else:
        print("Earth Engine unavailable or not initialized; using GADM fallback.")

    zip_bytes = download_gadm(GADM_URL)
    gdf = read_gadm_shapefile(zip_bytes)
    gdf_taunggyi = extract_taunggyi(gdf)
    save_boundary(gdf_taunggyi, BOUNDARY_PATH)


if __name__ == "__main__":
    main()

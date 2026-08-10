import os
from pathlib import Path
import warnings
import geopandas as gpd
import rasterio
from rasterio.windows import from_bounds
import numpy as np
import pandas as pd
from shapely.geometry import Point
from shapely.prepared import prep
from pyproj import Transformer

warnings.filterwarnings('ignore')

BASE = Path(__file__).resolve().parents[2]
BOUNDARY_PATH = BASE / 'data' / 'boundaries' / 'taunggyi_district.geojson'
PROC_DIR = BASE / 'data' / 'processed'
OUT_CSV = PROC_DIR / 'taunggyi_features.csv'


def find_rasters(proc_dir: Path):
    rasters = list(proc_dir.rglob('*.tif')) + list(proc_dir.rglob('*.tif.gz'))
    return rasters


def raster_resolution(path: Path):
    with rasterio.open(path) as src:
        a = abs(src.transform.a)
        e = abs(src.transform.e)
        return max(a, e)


def select_base_raster(rasters):
    if not rasters:
        return None
    rasters = sorted(rasters, key=lambda p: raster_resolution(p))
    return rasters[0]


def sample_grid_from_raster(base_path: Path, boundary_gdf: gpd.GeoDataFrame):
    with rasterio.open(base_path) as src:
        raster_crs = src.crs
        # reproject boundary to raster CRS
        b_r = boundary_gdf.to_crs(raster_crs)
        bounds = b_r.total_bounds  # left, bottom, right, top
        window = from_bounds(bounds[0], bounds[1], bounds[2], bounds[3], src.transform)
        row_start = int(max(0, np.floor(window.row_off)))
        col_start = int(max(0, np.floor(window.col_off)))
        row_stop = int(min(src.height, np.ceil(window.row_off + window.height)))
        col_stop = int(min(src.width, np.ceil(window.col_off + window.width)))

        polygon = b_r.unary_union
        prep_poly = prep(polygon)

        # transformer to EPSG:4326 for output lat/lon
        tf_to4326 = Transformer.from_crs(src.crs, 'EPSG:4326', always_xy=True)

        coords = []
        for row in range(row_start, row_stop):
            for col in range(col_start, col_stop):
                x, y = src.transform * (col + 0.5, row + 0.5)
                if not prep_poly.contains(Point(x, y)):
                    continue
                lon, lat = tf_to4326.transform(x, y)
                coords.append((x, y, lon, lat))

        return coords


def sample_rasters_at_points(raster_paths, points_xy):
    """points_xy: list of (x,y,lon,lat) in raster CRS of the base raster"""
    features = {}
    for rp in raster_paths:
        colname = rp.stem
        try:
            with rasterio.open(rp) as src:
                # ensure same CRS as base assumed by caller
                vals = []
                for x, y, lon, lat in points_xy:
                    try:
                        for val in src.sample([(x, y)]):
                            v = val[0]
                            if src.nodata is not None and v == src.nodata:
                                v = np.nan
                            # if masked array
                            if hasattr(v, 'item'):
                                v = v.item()
                    except Exception:
                        v = np.nan
                    vals.append(v)
                features[colname] = vals
        except Exception as e:
            print('Could not read raster', rp, type(e).__name__, e)
            features[colname] = [np.nan] * len(points_xy)
    return features


def build_feature_table():
    if not BOUNDARY_PATH.exists():
        raise FileNotFoundError(f'Boundary not found: {BOUNDARY_PATH}')

    rasters = find_rasters(PROC_DIR)
    if not rasters:
        print('No processed rasters found under', PROC_DIR)
        return False

    base = select_base_raster(rasters)
    print('Selected base raster for sampling:', base)

    gdf = gpd.read_file(BOUNDARY_PATH)
    with rasterio.open(base) as src:
        base_crs = src.crs

    # reproject boundary to base CRS and sample grid
    coords = sample_grid_from_raster(base, gdf)
    if not coords:
        print('No sample points found within boundary for base raster window')
        return False

    print('Sampling count:', len(coords))

    # For each raster, we need to open in base CRS; if raster CRS differs, we attempt to transform points
    # For simplicity, require rasters to be in same CRS as base; if not, try to open and transform coords
    features = {'x': [], 'y': [], 'lon': [], 'lat': []}
    for x, y, lon, lat in coords:
        features['x'].append(x)
        features['y'].append(y)
        features['lon'].append(lon)
        features['lat'].append(lat)

    # Sample each raster using coordinates transformed to that raster's CRS
    for rp in rasters:
        try:
            with rasterio.open(rp) as src:
                if src.crs != base_crs:
                    # transform points to this raster's CRS
                    tf = Transformer.from_crs(base_crs, src.crs, always_xy=True)
                    pts_for_raster = [tf.transform(x, y) for x, y, _, _ in coords]
                    vals = []
                    for px, py in pts_for_raster:
                        try:
                            for v in src.sample([(px, py)]):
                                vv = v[0]
                                if src.nodata is not None and vv == src.nodata:
                                    vv = np.nan
                                vals.append(vv)
                        except Exception:
                            vals.append(np.nan)
                else:
                    vals = []
                    for x, y, _, _ in coords:
                        try:
                            for v in src.sample([(x, y)]):
                                vv = v[0]
                                if src.nodata is not None and vv == src.nodata:
                                    vv = np.nan
                                vals.append(vv)
                        except Exception:
                            vals.append(np.nan)
        except Exception as e:
            print('Error reading', rp, type(e).__name__, e)
            vals = [np.nan] * len(coords)

        # column name normalize
        col = rp.stem.replace('.', '_')
        features[col] = vals

    df = pd.DataFrame(features)
    # drop duplicates
    before = len(df)
    df = df.drop_duplicates(subset=['lon', 'lat'])
    after = len(df)
    print(f'Dropped {before-after} duplicate locations')

    # Save
    PROC_DIR.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT_CSV, index=False)
    print('Saved feature table to', OUT_CSV)
    return True


if __name__ == '__main__':
    ok = build_feature_table()
    if not ok:
        print('Feature building did not complete — check logs and input files')

import os
import geopandas as gpd

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
path = os.path.join(BASE_DIR, 'data', 'boundaries', 'taunggyi_district.geojson')
gdf = gpd.read_file(path)
print('columns:', list(gdf.columns))
print('first row:')
for key, value in dict(gdf.iloc[0].items()).items():
    print(f'{key}: {value}')

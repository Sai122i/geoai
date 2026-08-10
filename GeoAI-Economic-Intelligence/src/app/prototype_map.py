"""Generate an interactive Folium prototype map for Taunggyi.

Usage:
    python -m src.app.prototype_map

The script reads existing processed feature table and boundary GeoJSON (if present)
and writes `output/maps/taunggyi_prototype.html` with layer controls.
"""
from pathlib import Path
import sys
import os
import json
import folium
import geopandas as gpd
import pandas as pd
from shapely.geometry import Point

# Ensure project root is on sys.path so `from src...` imports work
ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.models.investment_scoring import (
    compute_agricultural_score,
    compute_accessibility_score,
    compute_economic_score,
    compute_demand_score,
    combine_scores,
)


OUT_DIR = ROOT / 'output' / 'maps'
OUT_DIR.mkdir(parents=True, exist_ok=True)


def load_boundary():
    path = ROOT / 'data' / 'boundaries' / 'taunggyi_district.geojson'
    if path.exists():
        return gpd.read_file(path)
    return None


def load_features():
    path = ROOT / 'data' / 'processed' / 'taunggyi_features.csv'
    if path.exists():
        df = pd.read_csv(path)
        # ensure geometry
        if 'geometry' not in df.columns and {'longitude', 'latitude'}.issubset(df.columns):
            df['geometry'] = df.apply(lambda r: Point(r['longitude'], r['latitude']), axis=1)
        return gpd.GeoDataFrame(df, geometry='geometry', crs='EPSG:4326')
    return None


def safe_center(boundary_gdf, features_gdf):
    if boundary_gdf is not None and not boundary_gdf.empty:
        return [boundary_gdf.geometry.unary_union.centroid.y, boundary_gdf.geometry.unary_union.centroid.x]
    if features_gdf is not None and not features_gdf.empty:
        return [features_gdf.geometry.y.mean(), features_gdf.geometry.x.mean()]
    return [20.8, 96.7]  # Taunggyi approximate


def add_geojson_layer(fmap, gdf, name, style_func=None, popup_fields=None):
    if gdf is None or gdf.empty:
        return
    geojson = json.loads(gdf.to_json())
    folium.GeoJson(
        geojson,
        name=name,
        style_function=style_func,
        tooltip=folium.GeoJsonTooltip(fields=popup_fields) if popup_fields else None,
    ).add_to(fmap)


def main():
    boundary = load_boundary()
    features = load_features()

    center = safe_center(boundary, features)
    fmap = folium.Map(location=center, zoom_start=10, tiles='CartoDB positron')

    if boundary is not None:
        folium.GeoJson(boundary.to_json(), name='Taunggyi boundary', style_function=lambda x: {'color': 'blue', 'weight': 2, 'fill': False}).add_to(fmap)

    # component scores from features
    if features is not None:
        # compute component scores
        ag_rice = compute_agricultural_score(features, 'rice')
        ac = compute_accessibility_score(features)
        ec = compute_economic_score(features)
        de = compute_demand_score(features)
        overall = combine_scores({'agricultural': ag_rice, 'economic': ec, 'accessibility': ac, 'demand': de},
                                 {'agricultural': 0.4, 'economic': 0.25, 'accessibility': 0.15, 'demand': 0.2})

        features = features.copy()
        features['agricultural_rice'] = ag_rice
        features['accessibility_score'] = ac
        features['economic_score'] = ec
        features['demand_score'] = de
        features['overall_score'] = overall

        # Add overall score as choropleth-like circle markers
        fg_overall = folium.FeatureGroup(name='Overall opportunity (points)', show=True)
        for _, row in features.iterrows():
            popup = folium.Popup(html=f"<b>Overall:</b> {row['overall_score']:.3f}<br>" \
                                        f"<b>Agricultural (rice):</b> {row['agricultural_rice']:.3f}<br>" \
                                        f"<b>Economic:</b> {row['economic_score']:.3f}<br>" \
                                        f"<b>Accessibility:</b> {row['accessibility_score']:.3f}<br>" \
                                        f"<b>Demand:</b> {row['demand_score']:.3f}")
            folium.CircleMarker(location=(row.geometry.y, row.geometry.x), radius=3 + float(row['overall_score'] * 6),
                                color=None, fill=True, fill_opacity=0.7,
                                fill_color=folium.utilities.color_brewer('YlOrRd', int(row['overall_score'] * 8) + 1)[-1],
                                popup=popup).add_to(fg_overall)
        fg_overall.add_to(fmap)

        # Add separate agricultural layer (rice)
        fg_ag = folium.FeatureGroup(name='Agricultural suitability (rice)', show=False)
        for _, row in features.iterrows():
            folium.CircleMarker(location=(row.geometry.y, row.geometry.x), radius=2 + float(row['agricultural_rice'] * 4),
                                color=None, fill=True, fill_opacity=0.6,
                                fill_color=folium.utilities.color_brewer('YlGn', int(row['agricultural_rice'] * 8) + 1)[-1],
                                popup=f"Agricultural (rice): {row['agricultural_rice']:.3f}").add_to(fg_ag)
        fg_ag.add_to(fmap)

    # If ML predictions exist, add them
    preds_path = ROOT / 'data' / 'processed' / 'rice_predictions.geojson'
    if preds_path.exists():
        try:
            gpreds = gpd.read_file(preds_path)
            add_geojson_layer(fmap, gpreds, 'RF rice predictions', popup_fields=['prediction', 'probability'])
        except Exception:
            pass

    folium.LayerControl(collapsed=False).add_to(fmap)

    out = OUT_DIR / 'taunggyi_prototype.html'
    fmap.save(str(out))
    print('Wrote map to', out)


if __name__ == '__main__':
    main()

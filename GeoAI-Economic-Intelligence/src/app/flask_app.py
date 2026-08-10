"""Small Flask app to serve the Folium prototype map and provide point queries.

Usage:
    python -m src.app.flask_app

Endpoints:
    /         - serves the generated map HTML (generates it if missing)
    /api/point_info?lat=...&lon=...&crop=rice - returns JSON with component scores and explanation
"""
from pathlib import Path
import sys
from flask import Flask, send_file, request, jsonify
import geopandas as gpd
import pandas as pd
import numpy as np

# Ensure project root is on sys.path when running this script directly
ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.app.prototype_map import main as generate_map, ROOT
from src.models.investment_scoring import (
    compute_agricultural_score,
    compute_accessibility_score,
    compute_economic_score,
    compute_demand_score,
    combine_scores,
)

app = Flask(__name__)
MAP_PATH = ROOT / 'output' / 'maps' / 'taunggyi_prototype.html'
FEATURE_CSV = ROOT / 'data' / 'processed' / 'taunggyi_features.csv'

_FEATURES = None


def load_features():
    global _FEATURES
    if _FEATURES is None:
        if FEATURE_CSV.exists():
            df = pd.read_csv(FEATURE_CSV)
            if 'longitude' in df.columns and 'latitude' in df.columns:
                df['lon'] = df['longitude']
                df['lat'] = df['latitude']
            _FEATURES = df
        else:
            _FEATURES = pd.DataFrame()
    return _FEATURES


@app.route('/')
def index():
    if not MAP_PATH.exists():
        # generate map
        try:
            generate_map()
        except Exception as e:
            return f'Failed to generate map: {e}', 500
    return send_file(MAP_PATH)


@app.route('/api/point_info')
def point_info():
    lat = request.args.get('lat', type=float)
    lon = request.args.get('lon', type=float)
    crop = request.args.get('crop', default='rice', type=str)
    if lat is None or lon is None:
        return jsonify({'error': 'Provide lat and lon'}), 400

    df = load_features()
    if df.empty:
        return jsonify({'error': 'Feature table not available'}), 404

    # find nearest point (euclidean in lat/lon)
    pts = np.vstack([df['lat'].values, df['lon'].values]).T
    q = np.array([lat, lon])
    dists = np.linalg.norm(pts - q, axis=1)
    idx = int(dists.argmin())
    row = df.iloc[idx]

    ag = float(compute_agricultural_score(pd.DataFrame([row]), crop).iloc[0])
    ac = float(compute_accessibility_score(pd.DataFrame([row])).iloc[0])
    ec = float(compute_economic_score(pd.DataFrame([row])).iloc[0])
    de = float(compute_demand_score(pd.DataFrame([row])).iloc[0])
    overall = float(combine_scores({'agricultural': pd.Series([ag]), 'economic': pd.Series([ec]), 'accessibility': pd.Series([ac]), 'demand': pd.Series([de])},
                                   {'agricultural': 0.4, 'economic': 0.25, 'accessibility': 0.15, 'demand': 0.2}).iloc[0])

    # main contributors: rank component contributions
    comps = {'agricultural': ag, 'economic': ec, 'accessibility': ac, 'demand': de}
    sorted_comps = sorted(comps.items(), key=lambda x: x[1], reverse=True)

    result = {
        'crop': crop,
        'location': {'lat': lat, 'lon': lon},
        'scores': {'agricultural': ag, 'economic': ec, 'accessibility': ac, 'demand': de, 'overall': overall},
        'top_reasons': [{'component': k, 'value': v} for k, v in sorted_comps[:3]],
        'nearest_point_index': idx,
    }
    return jsonify(result)


if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000, debug=True)

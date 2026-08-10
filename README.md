# geoai

## Phase 8 — Interactive prototype (Map + API)

This repository includes a lightweight Folium-based prototype and a small Flask API to explore Taunggyi investment opportunity scores.

Files added:
- `src/app/prototype_map.py` — generates `output/maps/taunggyi_prototype.html` (Folium map) from `data/processed/taunggyi_features.csv` and `data/boundaries/taunggyi_district.geojson`.
- `src/app/flask_app.py` — serves the generated map and provides `/api/point_info?lat=&lon=&crop=` to retrieve component scores and top contributing reasons for a location.

Run steps:

1. Generate the map (requires `data/processed/taunggyi_features.csv` and/or boundary file):

```powershell
py -3 -m src.app.prototype_map
```

2. Serve the prototype (Flask):

```powershell
py -3 -m src.app.flask_app
# then open http://127.0.0.1:5000/ in a browser
```

API example (point query):

```
GET /api/point_info?lat=20.78&lon=97.03&crop=rice
```

Notes:
- The prototype is intentionally lightweight and uses the existing feature table and scoring utilities. If required input files are missing the scripts will return informative errors.\
- The map and API are prototypes for exploration and demonstration only — results are "High modeled opportunity based on available spatial data." not investment advice.

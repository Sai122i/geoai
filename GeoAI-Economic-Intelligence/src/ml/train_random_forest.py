"""Train a Random Forest classifier for GAEZ rice suitability.

Outputs:
- models/rice_random_forest.pkl
- output/tables/model_metrics.csv
- data/processed/rice_predictions.geojson

The script is defensive: it checks for required input and exits with messages if data or target columns are missing.
"""
from pathlib import Path
import os
import sys
import json
import warnings
import joblib
import numpy as np
import pandas as pd
import geopandas as gpd
from shapely.geometry import Point

from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import GroupKFold
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.cluster import KMeans

warnings.filterwarnings('ignore')

REPO_ROOT = Path(__file__).resolve().parents[2]
FEATURE_CSV = REPO_ROOT / 'data' / 'processed' / 'taunggyi_features.csv'
MODELS_DIR = REPO_ROOT / 'models'
OUTPUT_TABLES = REPO_ROOT / 'output' / 'tables'
OUTPUT_FIGS = REPO_ROOT / 'output' / 'figures'
PRED_GEOJSON = REPO_ROOT / 'data' / 'processed' / 'rice_predictions.geojson'

for p in (MODELS_DIR, OUTPUT_TABLES, OUTPUT_FIGS):
    p.mkdir(parents=True, exist_ok=True)


def find_rice_target(df: pd.DataFrame):
    # heuristics to find rice suitability column
    cols = df.columns.tolist()
    candidates = []
    for c in cols:
        cl = c.lower()
        if 'rice' in cl and any(x in cl for x in ['suit', 'class', 'index', 'suitability']):
            candidates.append(c)
    if candidates:
        return candidates[0]
    # fallback: columns that contain rice
    for c in cols:
        if 'rice' in c.lower():
            return c
    return None


def load_features(path: Path):
    if not path.exists():
        print('Feature CSV not found:', path)
        return None
    df = pd.read_csv(path)
    return df


def prepare_xy(df: pd.DataFrame, target_col: str):
    # remove rows with missing target
    df = df.copy()
    df = df.dropna(subset=[target_col])
    # remove duplicates by lon/lat if present
    if set(['lon', 'lat']).issubset(df.columns):
        df = df.drop_duplicates(subset=['lon', 'lat'])

    # target values may be numeric or categorical
    y = df[target_col]
    # if numeric but small integer classes, convert to int
    if pd.api.types.is_float_dtype(y) and y.dropna().apply(float.is_integer).all():
        y = y.astype('Int64')

    # select features: numeric columns except coords and target
    exclude = {target_col, 'lon', 'lat', 'x', 'y'}
    feature_cols = [c for c in df.columns if c not in exclude]
    X = df[feature_cols]
    # split numeric and categorical
    num_cols = X.select_dtypes(include=[np.number]).columns.tolist()
    cat_cols = [c for c in feature_cols if c not in num_cols]

    # simple imputation for numeric
    imputer = SimpleImputer(strategy='median')
    X_num = pd.DataFrame(imputer.fit_transform(X[num_cols]), columns=num_cols)

    # one-hot encode small-cardinality categoricals
    if cat_cols:
        X_cat = pd.get_dummies(X[cat_cols].fillna('NA').astype(str), dummy_na=False)
        X_proc = pd.concat([X_num.reset_index(drop=True), X_cat.reset_index(drop=True)], axis=1)
    else:
        X_proc = X_num

    # keep coords for spatial CV and saving predictions
    coords = None
    if 'lon' in df.columns and 'lat' in df.columns:
        coords = df[['lon', 'lat']].reset_index(drop=True)

    return X_proc, y.reset_index(drop=True), coords, feature_cols


def spatial_groups(coords: pd.DataFrame, n_groups=5):
    # cluster lon/lat into n_groups for spatial CV
    if coords is None or len(coords) < 2:
        return None
    k = min(n_groups, len(coords))
    km = KMeans(n_clusters=k, random_state=42)
    labels = km.fit_predict(coords.values)
    return labels


def evaluate_model(X, y, groups):
    # use GroupKFold with groups
    n_splits = min(5, len(np.unique(groups))) if groups is not None else 5
    if groups is None or len(np.unique(groups)) < 2:
        print('Insufficient groups for spatial CV — falling back to random KFold-like split')
        groups = np.arange(len(y)) % n_splits

    gkf = GroupKFold(n_splits=n_splits)
    metrics = []
    cms = []
    importances = []

    for fold, (train_idx, test_idx) in enumerate(gkf.split(X, y, groups)):
        X_train, X_test = X.iloc[train_idx], X.iloc[test_idx]
        y_train, y_test = y.iloc[train_idx], y.iloc[test_idx]

        pipe = Pipeline([
            ('scaler', StandardScaler()),
            ('rf', RandomForestClassifier(n_estimators=200, random_state=42, n_jobs=-1))
        ])
        pipe.fit(X_train, y_train)
        y_pred = pipe.predict(X_test)

        acc = accuracy_score(y_test, y_pred)
        prec = precision_score(y_test, y_pred, average='macro', zero_division=0)
        rec = recall_score(y_test, y_pred, average='macro', zero_division=0)
        f1 = f1_score(y_test, y_pred, average='macro', zero_division=0)
        cm = confusion_matrix(y_test, y_pred)
        metrics.append({'fold': fold, 'accuracy': acc, 'precision': prec, 'recall': rec, 'f1': f1})
        cms.append(cm)
        # feature importance from rf
        rf = pipe.named_steps['rf']
        importances.append(rf.feature_importances_)

    metrics_df = pd.DataFrame(metrics)
    mean_importance = np.mean(importances, axis=0) if importances else None
    return metrics_df, cms, mean_importance


def main():
    df = load_features(FEATURE_CSV)
    if df is None:
        sys.exit(2)

    target = find_rice_target(df)
    if target is None:
        print('Could not find a rice suitability target in the feature table.\nPlease ensure a GAEZ rice suitability column exists in', FEATURE_CSV)
        sys.exit(3)

    print('Using target column:', target)
    X, y, coords, raw_feature_cols = prepare_xy(df, target)

    # ensure at least two classes
    if y.nunique() < 2:
        print('Target has less than 2 classes — cannot train classifier')
        sys.exit(4)

    groups = spatial_groups(coords, n_groups=5)
    if groups is None:
        # fallback to simple grouping by index
        groups = np.arange(len(y))

    metrics_df, cms, mean_importance = evaluate_model(X, y, groups)

    # save metrics
    metrics_out = OUTPUT_TABLES / 'model_metrics.csv'
    metrics_df.to_csv(metrics_out, index=False)
    print('Saved CV metrics to', metrics_out)

    # train final model on full data
    final_pipe = Pipeline([
        ('scaler', StandardScaler()),
        ('rf', RandomForestClassifier(n_estimators=200, random_state=42, n_jobs=-1))
    ])
    final_pipe.fit(X, y)

    # save model
    model_path = MODELS_DIR / 'rice_random_forest.pkl'
    joblib.dump(final_pipe, model_path)
    print('Saved final model to', model_path)

    # feature importance mapping
    feature_names = X.columns.tolist()
    if mean_importance is not None:
        fi = pd.DataFrame({'feature': feature_names, 'importance': mean_importance})
        fi = fi.sort_values('importance', ascending=False)
        fi.to_csv(OUTPUT_FIGS / 'feature_importances.csv', index=False)
        print('Saved feature importances to', OUTPUT_FIGS / 'feature_importances.csv')

    # predictions for spatial output (use original coords)
    preds = final_pipe.predict(X)
    if coords is not None:
        gdf = gpd.GeoDataFrame({'prediction': preds}, geometry=[Point(xy) for xy in zip(df['lon'], df['lat'])], crs='EPSG:4326')
        gdf.to_file(PRED_GEOJSON, driver='GeoJSON')
        print('Saved spatial predictions to', PRED_GEOJSON)

    # save confusion matrix aggregated
    # aggregate cms into a simple CSV per fold
    cms_out = OUTPUT_TABLES / 'confusion_matrices.json'
    cms_serial = [cm.tolist() for cm in cms]
    with open(cms_out, 'w') as fh:
        json.dump({'matrices': cms_serial}, fh)
    print('Saved confusion matrices to', cms_out)

    print('Training and evaluation complete.')


if __name__ == '__main__':
    main()

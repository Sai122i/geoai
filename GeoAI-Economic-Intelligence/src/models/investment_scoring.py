"""Investment scoring utilities.

Provides functions to compute component scores (agricultural, economic, accessibility, demand)
and combine them with user-configurable weights. Includes sensitivity analysis helpers.
"""
from typing import Dict, Any
import numpy as np
import pandas as pd


def normalize_series(s: pd.Series, method: str = 'minmax') -> pd.Series:
    if method == 'minmax':
        mn = s.min()
        mx = s.max()
        if mx - mn == 0:
            return pd.Series(0.5, index=s.index)
        return (s - mn) / (mx - mn)
    elif method == 'zscore':
        return (s - s.mean()) / (s.std(ddof=0) + 1e-9)
    else:
        raise ValueError('Unknown normalization')


def compute_agricultural_score(features: pd.DataFrame, crop: str) -> pd.Series:
    """Compute a crop-specific agricultural score (0-1) based on heuristics.

    This is a configurable baseline. Users must review and adjust weights.
    """
    crop = crop.lower()
    scores = []
    if crop == 'rice':
        # example: rainfall, soil_clay, temp, slope
        parts = []
        if 'rainfall' in features.columns:
            parts.append(normalize_series(features['rainfall']))
        if 'clay' in features.columns:
            parts.append(1 - normalize_series(features['clay']))  # lower clay may be beneficial depending on metric
        if 'temp' in features.columns:
            parts.append(normalize_series(features['temp']))
        if 'slope' in features.columns:
            parts.append(1 - normalize_series(features['slope']))
        if not parts:
            return pd.Series(0.5, index=features.index)
        dfp = pd.concat(parts, axis=1)
        return dfp.mean(axis=1)
    elif crop == 'mango':
        parts = []
        for v in ['temp', 'elevation', 'soil_ph', 'rainfall']:
            if v in features.columns:
                parts.append(normalize_series(features[v]))
        if not parts:
            return pd.Series(0.5, index=features.index)
        return pd.concat(parts, axis=1).mean(axis=1)
    elif crop == 'coffee':
        parts = []
        for v in ['elevation', 'temp', 'rainfall', 'slope']:
            if v in features.columns:
                parts.append(normalize_series(features[v]))
        if not parts:
            return pd.Series(0.5, index=features.index)
        return pd.concat(parts, axis=1).mean(axis=1)
    else:
        # generic score using available environmental numeric variables
        num = features.select_dtypes(include=[np.number])
        if num.shape[1] == 0:
            return pd.Series(0.5, index=features.index)
        return normalize_series(num.mean(axis=1))


def compute_accessibility_score(features: pd.DataFrame) -> pd.Series:
    # expects distance_to_road, distance_to_market, distance_to_city in meters or degrees
    parts = []
    if 'distance_to_road' in features.columns:
        parts.append(1 - normalize_series(features['distance_to_road']))
    if 'distance_to_market' in features.columns:
        parts.append(1 - normalize_series(features['distance_to_market']))
    if 'distance_to_city' in features.columns:
        parts.append(1 - normalize_series(features['distance_to_city']))
    if not parts:
        return pd.Series(0.5, index=features.index)
    return pd.concat(parts, axis=1).mean(axis=1)


def compute_economic_score(features: pd.DataFrame) -> pd.Series:
    parts = []
    if 'land_price_proxy' in features.columns:
        parts.append(normalize_series(features['land_price_proxy']))
    if 'nighttime_lights' in features.columns:
        parts.append(normalize_series(features['nighttime_lights']))
    if 'population_density' in features.columns:
        parts.append(normalize_series(features['population_density']))
    if not parts:
        return pd.Series(0.5, index=features.index)
    return pd.concat(parts, axis=1).mean(axis=1)


def compute_demand_score(features: pd.DataFrame) -> pd.Series:
    parts = []
    if 'population' in features.columns:
        parts.append(normalize_series(features['population']))
    if 'population_growth' in features.columns:
        parts.append(normalize_series(features['population_growth']))
    if 'market_accessibility' in features.columns:
        parts.append(normalize_series(features['market_accessibility']))
    if not parts:
        return pd.Series(0.5, index=features.index)
    return pd.concat(parts, axis=1).mean(axis=1)


def combine_scores(scores: Dict[str, pd.Series], weights: Dict[str, float]) -> pd.Series:
    # Normalize weights
    wsum = sum(weights.values())
    if wsum == 0:
        raise ValueError('Sum of weights must be > 0')
    norm_w = {k: v / wsum for k, v in weights.items()}
    total = None
    for k, s in scores.items():
        w = norm_w.get(k, 0)
        if total is None:
            total = s * w
        else:
            total = total + s * w
    return total


def sensitivity_analysis(features: pd.DataFrame, crop: str, weight_sets: Dict[str, Dict[str, float]]):
    results = {}
    for name, weights in weight_sets.items():
        ag = compute_agricultural_score(features, crop)
        ec = compute_economic_score(features)
        ac = compute_accessibility_score(features)
        de = compute_demand_score(features)
        combined = combine_scores({'agricultural': ag, 'economic': ec, 'accessibility': ac, 'demand': de}, weights)
        results[name] = combined
    return results

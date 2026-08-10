import os
import json
import geopandas as gpd
import folium
from shapely.ops import unary_union

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
BOUNDARY_PATH = os.path.join(BASE_DIR, "data", "boundaries", "taunggyi_district.geojson")
OUTPUT_MAP = os.path.join(BASE_DIR, "output", "maps", "taunggyi_boundary.html")

EXPECTED_PROVINCE = "Shan"
EXPECTED_COUNTRY = "Myanmar"
EXPECTED_DISTRICT_PATTERNS = ["Taunggyi", "Taunggye", "Taunggyi District", "Taunggye District"]

PROJECTED_CRS = "EPSG:32647"  # UTM zone 47N, suitable for Myanmar region around Taunggyi


def load_boundary(path: str) -> gpd.GeoDataFrame:
    gdf = gpd.read_file(path)
    return gdf


def validate_boundary(gdf: gpd.GeoDataFrame) -> dict:
    report = {}

    report["feature_count"] = len(gdf)
    report["has_geometry"] = "geometry" in gdf.columns
    report["geometry_valid"] = bool(gdf.is_valid.all())
    report["geometry_empty"] = bool(gdf.is_empty.any())
    report["crs_present"] = gdf.crs is not None

    if report["crs_present"]:
        try:
            gdf_4326 = gdf.to_crs("EPSG:4326")
            report["crs_convertible_to_4326"] = True
        except Exception:
            report["crs_convertible_to_4326"] = False
    else:
        report["crs_convertible_to_4326"] = False

    if report["feature_count"] == 1:
        row = gdf.iloc[0]
        country = str(row.get("COUNTRY", "")) or str(row.get("ADM0_NAME", "")) or str(row.get("country", "")) or str(row.get("NAME_0", ""))
        province = str(row.get("NAME_1", "")) or str(row.get("ADM1_NAME", "")) or str(row.get("province", "")) or str(row.get("state", "")) or str(row.get("region", ""))
        district = str(row.get("NAME_2", "")) or str(row.get("ADM2_NAME", "")) or str(row.get("district", "")) or str(row.get("shapeName", ""))
        variant = str(row.get("VARNAME_2", "")) or str(row.get("NL_NAME_2", ""))

        report["country_match"] = EXPECTED_COUNTRY.lower() in country.lower()
        report["province_match"] = EXPECTED_PROVINCE.lower() in province.lower()
        report["district_match"] = any(pattern.lower() in district.lower() for pattern in EXPECTED_DISTRICT_PATTERNS) or any(pattern.lower() in variant.lower() for pattern in EXPECTED_DISTRICT_PATTERNS)
    else:
        report["country_match"] = False
        report["province_match"] = False
        report["district_match"] = False

    return report


def print_validation(report: dict) -> None:
    print("STUDY AREA VALIDATION")
    print(f"Feature count: {report['feature_count']} {'✓' if report['feature_count'] == 1 else '✗'}")
    print(f"CRS present: {report['crs_present']} {'✓' if report['crs_present'] else '✗'}")
    print(f"CRS convertible to EPSG:4326: {report['crs_convertible_to_4326']} {'✓' if report['crs_convertible_to_4326'] else '✗'}")
    print(f"Geometry valid: {report['geometry_valid']} {'✓' if report['geometry_valid'] else '✗'}")
    print(f"Geometry empty: {'Yes' if report['geometry_empty'] else 'No'} {'✓' if not report['geometry_empty'] else '✗'}")
    print(f"Country match: {report['country_match']} {'✓' if report['country_match'] else '✗'}")
    print(f"Province/Region match: {report['province_match']} {'✓' if report['province_match'] else '✗'}")
    print(f"District match: {report['district_match']} {'✓' if report['district_match'] else '✗'}")

    if not all([
        report['feature_count'] == 1,
        report['crs_present'],
        report['crs_convertible_to_4326'],
        report['geometry_valid'],
        not report['geometry_empty'],
        report['country_match'],
        report['province_match'],
        report['district_match'],
    ]):
        raise ValueError("Boundary validation failed. Review the input dataset and metadata.")


def build_map(gdf: gpd.GeoDataFrame, output_path: str) -> None:
    gdf_4326 = gdf.to_crs("EPSG:4326")
    centroid = gdf_4326.geometry.union_all().centroid
    m = folium.Map(location=[centroid.y, centroid.x], zoom_start=8)

    def style_function(feature):
        return {
            "fillColor": "#3388ff",
            "color": "#000000",
            "weight": 2,
            "fillOpacity": 0.3,
        }

    tooltip_fields = []
    tooltip_aliases = []
    for field, alias in [
        ("COUNTRY", "Country"),
        ("NAME_1", "Region/State"),
        ("NAME_2", "District"),
        ("ADM0_NAME", "Country"),
        ("ADM1_NAME", "Region/State"),
        ("ADM2_NAME", "District"),
        ("country", "Country"),
        ("state", "Region/State"),
        ("region", "Region/State"),
        ("district", "District"),
    ]:
        if field in gdf_4326.columns and field not in tooltip_fields:
            tooltip_fields.append(field)
            tooltip_aliases.append(alias)

    tooltip = folium.GeoJsonTooltip(fields=tooltip_fields, aliases=tooltip_aliases, localize=True)

    folium.GeoJson(
        gdf_4326,
        style_function=style_function,
        tooltip=tooltip,
        name="Taunggyi District Boundary",
    ).add_to(m)

    folium.LayerControl().add_to(m)
    m.save(output_path)
    print(f"Saved boundary map to {output_path}")


def main() -> None:
    if not os.path.isfile(BOUNDARY_PATH):
        raise FileNotFoundError(f"Boundary file not found: {BOUNDARY_PATH}")

    gdf = load_boundary(BOUNDARY_PATH)
    report = validate_boundary(gdf)
    print_validation(report)
    build_map(gdf, OUTPUT_MAP)


if __name__ == "__main__":
    main()

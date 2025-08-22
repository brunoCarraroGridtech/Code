import json

# Load  GeoJSON
with open("original.json", "r", encoding="utf-8") as f:
    data = json.load(f)

new_features = []

for feature in data["features"]:
    geom = feature["geometry"]
    props = feature["properties"]

    # Convert MultiPolygon -> Polygon (using the first polygon only)
    if geom["type"] == "MultiPolygon":
        geom = {
            "type": "Polygon",
            "coordinates": geom["coordinates"][0]  # take first polygon
        }

    new_feature = {
        "type": "Feature",
        "geometry": geom,
        "properties": {
            "name": props.get("name_muni"),
            "name_en": props.get("name_muni")
        }
    }
    new_features.append(new_feature)

# Build new FeatureCollection
new_data = {
    "type": "FeatureCollection",
    "features": new_features
}

# Save result
with open("converted.json", "w", encoding="utf-8") as f:
    json.dump(new_data, f, ensure_ascii=False, indent=2)

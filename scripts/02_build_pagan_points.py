import json

with open("data/osm_pagan_raw.json") as f:
    raw = json.load(f)

features = []
for e in raw["elements"]:
    tags = e.get("tags", {})
    if e["type"] == "node":
        lat, lon = e.get("lat"), e.get("lon")
    else:
        c = e.get("center", {})
        lat, lon = c.get("lat"), c.get("lon")
    if lat is None or lon is None:
        continue
    features.append({
        "type": "Feature",
        "geometry": {"type": "Point", "coordinates": [lon, lat]},
        "properties": {
            "name": tags.get("name"),
            "denomination": tags.get("denomination", "unspecified"),
            "osm_type": e["type"],
            "osm_id": e["id"],
        }
    })

fc = {"type": "FeatureCollection", "features": features}
with open("data/pagan_points.geojson", "w") as f:
    json.dump(fc, f)

from collections import Counter
denoms = Counter(f["properties"]["denomination"] for f in features)
print(len(features), "real OSM points saved")
for d, c in denoms.most_common():
    print(" ", d, c)

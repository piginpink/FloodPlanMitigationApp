import math
import time
import os
import copy
import collections
import rasterio
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

# Point this to your new Virtual Raster
VRT_PATH = "elevation_data/merged.vrt"

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/geocode")
def geocode():
    import requests as http
    city = request.args.get("city", "").strip()
    if not city:
        return jsonify({"error": "city parameter is required"}), 400
    try:
        resp = http.get(
            "https://nominatim.openstreetmap.org/search",
            params={"q": city, "format": "json", "limit": 1, "polygon_geojson": 1},
            headers={"User-Agent": "FloodMitigationTool/1.0"},
            timeout=10,
        )
        results = resp.json()
        if not results:
            return jsonify({"error": f"City '{city}' not found"}), 404
        r = results[0]
        return jsonify({
            "name":    r["display_name"],
            "lat":     float(r["lat"]),
            "lon":     float(r["lon"]),
            "bbox":    r.get("boundingbox"),
            "geojson": r.get("geojson"),
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/flood-zones")
def flood_zones():
    import requests as http
    south = request.args.get("south")
    north = request.args.get("north")
    west  = request.args.get("west")
    east  = request.args.get("east")

    if not all([south, north, west, east]):
        return jsonify({"error": "south, north, west, east required"}), 400

    try:
        resp = http.get(
            "https://hazards.fema.gov/gis/nfhl/rest/services/public/NFHL/MapServer/28/query",
            params={
                "geometry":          f"{west},{south},{east},{north}",
                "geometryType":      "esriGeometryEnvelope",
                "spatialRel":        "esriSpatialRelIntersects",
                "outFields":         "FLD_ZONE,ZONE_SUBTY,SFHA_TF,STATIC_BFE,DEPTH",
                "returnGeometry":    "true",
                "f":                 "geojson",
                "inSR":              "4326",
                "outSR":             "4326",
                "resultRecordCount": "2000",
            },
            timeout=20,
        )
        return jsonify(resp.json())
    except Exception as e:
        return jsonify({"error": str(e)}), 500

def _in_ring(lat, lon, ring):
    x, y, inside, j = lon, lat, False, len(ring) - 1
    for i in range(len(ring)):
        xi, yi = ring[i][0], ring[i][1]
        xj, yj = ring[j][0], ring[j][1]
        if ((yi > y) != (yj > y)) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
            inside = not inside
        j = i
    return inside

def _in_geojson(lat, lon, geojson):
    if not geojson:
        return True
    t = geojson.get("type", "")
    if t == "Polygon":
        return _in_ring(lat, lon, geojson["coordinates"][0])
    if t == "MultiPolygon":
        return any(_in_ring(lat, lon, poly[0]) for poly in geojson["coordinates"])
    return True

ELEVATION_CACHE = {}

def get_local_elevations(points):
    """Samples elevation from the local VRT instantly."""
    if not os.path.exists(VRT_PATH):
        print(f"ERROR: Local VRT not found at {VRT_PATH}")
        return [None] * len(points)

    elevations = [None] * len(points)
    
    try:
        with rasterio.open(VRT_PATH) as src:
            bounds = src.bounds
            valid_points = []
            valid_indices = []
            
            # Filter out coordinates that are outside our downloaded bounding boxes
            for i, (lat, lon) in enumerate(points):
                if bounds.left <= lon <= bounds.right and bounds.bottom <= lat <= bounds.top:
                    valid_points.append((lon, lat))
                    valid_indices.append(i)
            
            if valid_points:
                # rasterio.sample takes an iterable of (lon, lat)
                for idx, val in zip(valid_indices, src.sample(valid_points)):
                    elev = val[0]
                    # -32768 is the standard 'NoData' value for SRTM
                    if elev > -10000:  
                        elevations[idx] = elev
                        
        return elevations
    except Exception as e:
        print(f"Rasterio extraction error: {e}")
        return elevations

def refine_hydraulic_connectivity(features):
    """
    Treats the ocean (Extreme Risk) as a source and propagates risk inland using BFS.
    If a low-lying tile has no 'low-elevation path' to the sea, its risk is
    downgraded to match the height of the lowest 'pass' required to reach it.
    """
    tier_weights = {
        'extreme': 7, 'very_high': 6, 'high': 5, 
        'moderate_high': 4, 'moderate': 3, 
        'low_moderate': 2, 'low': 1, 'unknown': 0
    }
    weight_to_tier = {v: k for k, v in tier_weights.items()}

    # 1. Build the grid dictionary for O(1) coordinate lookups
    grid = {}
    for f in features:
        parts = f['properties']['grid_key'].split('_')
        # Parts format: [refLat, r, c]
        if len(parts) >= 3:
            r, c = int(parts[1]), int(parts[2])
            grid[(r, c)] = f

    # 2. Identify "Ocean Sources" (any tile that is Extreme or Very High risk)
    reachable_risk = {coord: 0 for coord in grid}
    queue = collections.deque()

    for coord, feat in grid.items():
        w = tier_weights.get(feat['properties']['risk_tier'], 0)
        # Seed the queue with coastal/water tiles
        if w >= 6: 
            reachable_risk[coord] = w
            queue.append(coord)

    # 3. Propagate Risk (Breadth-First Search)
    while queue:
        curr_r, curr_c = queue.popleft()
        curr_w = reachable_risk[(curr_r, curr_c)]

        for dr, dc in [(-1,0), (1,0), (0,-1), (0,1)]:
            neighbor_coord = (curr_r + dr, curr_c + dc)
            if neighbor_coord in grid:
                feat = grid[neighbor_coord]
                # The 'potential' risk this tile faces based purely on its own elevation
                intrinsic_w = tier_weights.get(feat['properties']['risk_tier'], 0)
                
                # Actual risk is bottlenecked by the highest terrain the water had to cross
                effective_w = min(curr_w, intrinsic_w)

                if effective_w > reachable_risk[neighbor_coord]:
                    reachable_risk[neighbor_coord] = effective_w
                    queue.append(neighbor_coord)

    # 4. Apply the refined risk back to the features
    for coord, feat in grid.items():
        new_w = reachable_risk[coord]
        
        # If the tile was entirely unreachable by water from the ocean sources, mark it low
        if new_w == 0:
            feat['properties']['risk_tier'] = 'low'
            feat['properties']['note'] = 'Hydraulically isolated from coastline'
        else:
            feat['properties']['risk_tier'] = weight_to_tier[new_w]

    return list(grid.values())

@app.route("/risk-grid", methods=["POST"])
def risk_grid():
    body = request.get_json(silent=True) or {}
    try:
        south = float(body["south"])
        north = float(body["north"])
        west  = float(body["west"])
        east  = float(body["east"])
    except (KeyError, TypeError, ValueError):
        return jsonify({"error": "south, north, west, east required"}), 400

    geojson = body.get("geojson")

    TILE_M     = 150 * 0.3048                              
    MAX_TILES  = 15000  # Maxed out for broad hydraulic context and browser limits                                  
    
    lat_step   = TILE_M / 111_320.0
    ref_lat    = round((south + north) / 2) 
    lon_step   = TILE_M / (111_320.0 * math.cos(math.radians(ref_lat)))

    start_lat_idx = int(math.floor(south / lat_step))
    end_lat_idx   = int(math.ceil(north / lat_step))
    start_lon_idx = int(math.floor(west / lon_step))
    end_lon_idx   = int(math.ceil(east / lon_step))

    points_to_fetch = []
    cached_features = []
    
    for r in range(start_lat_idx, end_lat_idx):
        for c in range(start_lon_idx, end_lon_idx):
            lat = (r + 0.5) * lat_step
            lon = (c + 0.5) * lon_step
            
            if _in_geojson(lat, lon, geojson):
                key = f"{ref_lat}_{r}_{c}" 
                
                if key in ELEVATION_CACHE:
                    cached_features.append(ELEVATION_CACHE[key])
                else:
                    points_to_fetch.append((lat, lon, key))

    points_to_fetch = points_to_fetch[:MAX_TILES]
    coords_only = [(lat, lon) for lat, lon, _ in points_to_fetch]
    
    # One massive, instant query to the local hard drive
    elevations = get_local_elevations(coords_only)

    def tier(elev):
        if elev is None: return "unknown"
        if elev < 0:     return "extreme"
        if elev < 3:     return "very_high"
        if elev < 6:     return "high"
        if elev < 12:    return "moderate_high"
        if elev < 25:    return "moderate"
        if elev < 50:    return "low_moderate"
        return                  "low"

    new_features = []
    for idx, elev in enumerate(elevations):
        lat, lon, key = points_to_fetch[idx]
        
        feature = {
            "type": "Feature",
            "geometry": {
                "type": "Polygon",
                "coordinates": [[[lon - lon_step/2, lat - lat_step/2],
                                  [lon + lon_step/2, lat - lat_step/2],
                                  [lon + lon_step/2, lat + lat_step/2],
                                  [lon - lon_step/2, lat + lat_step/2],
                                  [lon - lon_step/2, lat - lat_step/2]]]
            },
            "properties": {
                "grid_key":     key, 
                "elevation_m":  round(float(elev), 1)           if elev is not None else None,
                "elevation_ft": round(float(elev) * 3.28084, 1) if elev is not None else None,
                "risk_tier":    tier(elev),
            }
        }
        new_features.append(feature)
        
        # Only cache valid data, storing the raw, un-filtered elevation risk.
        if elev is not None:
            ELEVATION_CACHE[key] = feature

    # Combine cached and newly fetched tiles
    all_features = cached_features + new_features
    
    # Deepcopy to ensure our hydraulic BFS doesn't permanently overwrite the raw elevation cache
    working_features = copy.deepcopy(all_features)
    
    # Apply the hydraulic path-to-ocean connectivity filter
    processed_features = refine_hydraulic_connectivity(working_features)

    return jsonify({"type": "FeatureCollection", "features": processed_features})

@app.route("/elevation")
def elevation():
    lat = request.args.get("lat")
    lon = request.args.get("lon")

    if not lat or not lon:
        return jsonify({"error": "lat and lon are required"}), 400

    lat = float(lat)
    lon = float(lon)
    
    elevations = get_local_elevations([(lat, lon)])
    elev_m = elevations[0]

    if elev_m is None:
        return jsonify({
            "latitude": round(lat, 5),
            "longitude": round(lon, 5),
            "elevation_ft": None,
            "elevation_m": None,
            "note": "No elevation data at this point (likely open water or outside downloaded map tiles)"
        })

    elev_m = float(elev_m)
    elev_ft = elev_m * 3.28084
    return jsonify({
        "latitude":     round(lat, 5),
        "longitude":    round(lon, 5),
        "elevation_ft": round(elev_ft, 2),
        "elevation_m":  round(elev_m, 2),
    })

if __name__ == "__main__":
    app.run(debug=True, port=5001)
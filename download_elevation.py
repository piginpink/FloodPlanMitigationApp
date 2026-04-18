import os
import time
import requests

# Paste your free OpenTopography API key here
API_KEY = "de84dd671d1b9d3823b4e9328bc944cf"
DOWNLOAD_DIR = "elevation_data"

MAX_TILE_SIZE = 2.0 

US_COASTS = {
    "pacific_nw":   (42.0, 48.5, -125.0, -122.0),
    "california":   (32.5, 42.0, -124.5, -117.0),
    "texas_gulf":   (25.8, 30.5, -97.5, -93.5),
    "central_gulf": (28.5, 30.5, -93.5, -87.5),
    "florida":      (24.5, 31.0, -83.5, -79.5),
    "se_atlantic":  (30.5, 36.5, -81.5, -75.0),
    "mid_atlantic": (36.5, 41.5, -76.5, -73.5),
    "northeast":    (41.0, 45.5, -72.0, -66.5)
}

def generate_tiles(bounds, max_span):
    south, north, west, east = bounds
    tiles = []
    lat = south
    while lat < north:
        lon = west
        while lon < east:
            next_lat = min(lat + max_span, north)
            next_lon = min(lon + max_span, east)
            tiles.append((round(lat, 2), round(next_lat, 2), round(lon, 2), round(next_lon, 2)))
            lon += max_span
        lat += max_span
    return tiles

def download_tile(name, tile_bounds):
    south, north, west, east = tile_bounds
    filename = f"{name}_{south}_{north}_{west}_{east}.tif"
    filepath = os.path.join(DOWNLOAD_DIR, filename)
    
    if os.path.exists(filepath):
        print(f"⏭ Skipping (already exists): {filename}")
        return

    url = (
        f"https://portal.opentopography.org/API/globaldem"
        f"?demtype=SRTMGL1&south={south}&north={north}&west={west}&east={east}"
        f"&outputFormat=GTiff&API_Key={API_KEY}"
    )

    print(f"⬇ Downloading {filename}...")
    response = requests.get(url, stream=True)

    if response.status_code == 200:
        with open(filepath, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
        print(f"✔ Success!")
    elif response.status_code == 401:
        print("✖ Error: Invalid API Key.")
        exit()
    else:
        print(f"✖ Failed: HTTP {response.status_code} - {response.text}")
        
    time.sleep(2)

if __name__ == "__main__":
    if not os.path.exists(DOWNLOAD_DIR):
        os.makedirs(DOWNLOAD_DIR)
        
    total_tiles = 0
    for region_name, macro_bbox in US_COASTS.items():
        print(f"\n--- Processing Macro Region: {region_name.upper()} ---")
        tiles = generate_tiles(macro_bbox, MAX_TILE_SIZE)
        for tile in tiles:
            download_tile(region_name, tile)
            total_tiles += 1
            
    print(f"\nFinished! Processed {total_tiles} coastal tiles.")
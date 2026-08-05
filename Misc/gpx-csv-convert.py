import gpxpy
import pandas as pd

def gpx_to_csv(gpx_file_path, csv_file_path):
    # Open and parse the GPX file
    with open(gpx_file_path, 'r') as gpx_file:
        gpx = gpxpy.parse(gpx_file)
    
    route_data = []
    
    # Loop through tracks, segments, and points
    for track in gpx.tracks:
        for segment in track.segments:
            for point in segment.points:
                route_data.append({
                    'Latitude': point.latitude,
                    'Longitude': point.longitude,
                    'Elevation (m)': point.elevation,
                    'Time': point.time
                })
                
    # Convert list of dicts to a Dataframe and save to CSV
    df = pd.DataFrame(route_data)
    df.to_csv(csv_file_path, index=False)
    print(f"Successfully converted {gpx_file_path} to {csv_file_path}")

# Run the function
gpx_to_csv('/Volumes/Storage/622425992081965368_Zushi_Namiko_20260712.gpx', '/Volumes/Storage/622425992081965368_Zushi_Namiko_20260712.csv')

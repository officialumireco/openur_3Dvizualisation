import math

def meters_to_latlon(origin_lat, origin_lon, x_meters, y_meters):
    """
    Convert x/y offsets in meters to latitude/longitude.
    
    x_meters: offset to the east (positive) or west (negative)
    y_meters: offset to the north (positive) or south (negative)
    
    Returns: (latitude, longitude)
    """
    R = 6378137.0  # Earth's radius in meters (WGS84 equatorial radius)

    # Change in latitude (north-south is simple, constant scale)
    dlat = y_meters / R
    new_lat = origin_lat + math.degrees(dlat)

    # Change in longitude (depends on latitude, since meridians converge)
    dlon = x_meters / (R * math.cos(math.radians(origin_lat)))
    new_lon = origin_lon + math.degrees(dlon)

    return new_lat, new_lon

# Example usage
origin_lat = 35.6895   # Tokyo latitude
origin_lon = 139.6917  # Tokyo longitude

path_xyz = '/Volumes/Storage/model-color.xyz.ply'
path_xyz_new = '/Volumes/Storage/model-new.xyz'
path_xyz_color_new = '/Volumes/Storage/model-color-new.xyz'

with open(path_xyz) as f_xyz:
    for line in f_xyz.readlines():
        d = line.split()
        x = float(d[0])*1000.0
        y = float(d[1])*1000.0
        z = float(d[2])/100.0
        r = int(d[3])
        g = int(d[4])
        b = int(d[5])

        new_lat, new_lon = meters_to_latlon(origin_lat, origin_lon, x, y)
        print(f"New point: ({new_lat}, {new_lon})")

        with open(path_xyz_new,'a+') as f_xyzn:
            f_xyzn.write(str(new_lon)+','+str(new_lat)+','+str(z)+'\n')

        with open(path_xyz_color_new,'a+') as f_xyzn:
            f_xyzn.write(str(new_lon)+','+str(new_lat)+','+str(z)+','+str(r)+','+str(g)+','+str(b) + '\n')
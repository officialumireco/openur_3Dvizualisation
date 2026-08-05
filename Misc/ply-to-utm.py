'''
Summary: Convert PLY file to UTM52
Input: ply file, lat and lon of origin 
Output: XYZ and XYZRGB file
'''
import utm
from   pyproj import Transformer

# Example usage
origin_lat = 26.707462
origin_lon = 127.961405

path_ply = '/Volumes/Storage/3D/reef.ply'

e, n, zone_number, zone_letter = utm.from_latlon(origin_lat, origin_lon)
zone_transform_code = "EPSG:" + str(32600 + zone_number)
transformer = Transformer.from_crs("EPSG:4326", zone_transform_code)
easting, northing = transformer.transform(origin_lat, origin_lon)

print(easting)
print(northing)
print(e)
print(n)

print(zone_number)
print(zone_letter)
input('Does this look ok?')

path_xyzrgb = path_ply.replace('.ply','reef_colors_UTM' + str(zone_number) + '.xyz')
path_xyz    = path_ply.replace('.ply','reef_points_UTM' + str(zone_number) + '.xyz')


with open(path_ply) as f_ply:
    all_lines = f_ply.readlines()

line_ctr = 0
for line in all_lines:
    if 'element vertex' in line:
        d          = line.split()
        num_vertex = int(d[2])
    if 'end_header' in line:
        start_line = line_ctr + 1
        end_line   = start_line + num_vertex
    line_ctr = line_ctr + 1

print('Start line > ' + str(start_line))
print('End line   > ' + str(end_line))

data_lines = all_lines[start_line:end_line]

for line in data_lines:
    d = line.split()
    x = (float(d[0])/10.0) + easting
    y = (float(d[1])/10.0) + northing
    z = (float(d[2])/10.0) + 5.0
    r = d[3]
    g = d[4]    
    b = d[5]
    with open(path_xyz,'a+') as f_xyz:
        f_xyz.write(str(str(round(x,3))) + ','+str(str(round(y,3))) + ',' + str(str(round(z,3)))+'\n')

    with open(path_xyzrgb,'a+') as f_xyzrgb:
        f_xyzrgb.write(str(round(x,3)) + ',' + str(round(y,3)) + ',' + str(round(z,3)) + ',' + str(r) + ',' + str(g) + ',' + str(b) + '\n')
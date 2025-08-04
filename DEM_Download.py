import requests
import geopandas as gpd
import numpy
import arcpy
import csv
import urllib.request
import shutil
from shapely.geometry import box, polygon, Polygon
import matplotlib.pyplot as plt
import json


##import a shapefile or polygon
#input_poly = arcpy.GetParameterAsTest(0)
input_poly=r"G:\Jobs2400\T2400_QuickRequests\GISData_Requests\Test_polygon.shp"

##select county by location
counties = r"H:\USA\Boundaries\Counties\UScounties.shp"
scrCnties = r"H:\USA\Boundaries\Counties\USCountiesScratch.shp"
selCnties = r"H:\USA\Boundaries\Counties\USCountiesSelect.shp"
arcpy.management.Delete(scrCnties)
arcpy.management.MakeFeatureLayer(counties, scrCnties)
selCounties = arcpy.management.SelectLayerByLocation(scrCnties, "INTERSECT", input_poly)
arcpy.management.Delete(selCnties)
arcpy.conversion.ExportFeatures(selCounties, selCnties)

##use pandas to get either the center lat long, or the polygon points
def_poly = gpd.read_file(input_poly)
#p = list(def_poly["geometry"][0].exterior.coords)


# bounds for individual geometries -- add solution to multiple counties being selected
poly_geom = def_poly.bounds
b = poly_geom.apply(lambda row: box(row.minx, row.miny, row.maxx, row.maxy), axis=1)
boxes = gpd.GeoDataFrame(poly_geom, geometry=b)
boxes.drop_duplicates(subset = None, keep = 'first', inplace = False)
frame = boxes["geometry"][0].exterior.coords
p = list(frame)
##s = gpd.GeoSeries(d)
##p = s.remove_repeated_points(tolerance=0.0)

print("list p is" + str(p))

#TO REVERSE 
##rev_p = []
##rev_p = sorted(p, reverse=True)
##print("reverse of list is" + str(rev_p))


##for x in list print blah blah to remove brackets, maybe need to remove paratheses?
pList=[]


##NON REVERSE
for x in p:
    for y in x:
        pList.append(str(y))
print(pList)
#addQu =  ' '.join('"' + item + '"' for item in pList)
#print("addQu is" +str(addQu))
points =(', '.join(str(a)for a in pList))
print(points)


##REVERSE
##for x in rev_p:
##    for y in x:
##        pList.append(str(y))
##print(pList)
##addQu =  ', '.join('"' + item + '"' for item in pList)
##points =(' '.join(str(a)for a in pList))
##print(points)


##import those points into polygon in request url
url = "https://tnmaccess.nationalmap.gov/api/v1/products?bbox=2338617.7847347707, 7938875.374710962, 2338617.7847347707, 7941405.247692734, 2335240.183928922, 7941405.247692734, 2335240.183928922, 7938875.374710962%20&datasets=National%20Elevation%20Dataset%20%28NED%29%201%2F3%20arc-second&prodFormats=1%20x%201%20degree&prodExtents=GeoTIFF&outputFormat=JSON"
#url ="https://tnmaccess.nationalmap.gov/api/v1/products?bbox="+str(points)+"&datasets=National%20Elevation%20Dataset%20%28NED%29%201%2F3%20arc-second&prodFormats=1%20x%201%20degree&prodExtents=GeoTIFF&outputFormat=JSON"
print(url)
response = requests.get(url)
print(response)
data = response.text
print(data)
parse_json = json.loads(data)
print(parse_json)



#url2 = "https://tnmaccess.nationalmap.gov/api/v1/products?polygon="+str(points)+"&datasets=National%20Elevation%20Dataset%20%28NED%29%201%2F9%20arc-second&prodFormats=1%20x%201%20degree&prodExtents=GeoTIFF&offset=5&outputFormat=JSON"
url2 = "https://tnmaccess.nationalmap.gov/api/v1/products?polygon=-97.48413599999999 33.433681, -97.48413599999999  33.991552999999996, -97.979046 33.991552999999996, -97.979046 33.433681, -97.48413599999999 33.433681&datasets=National%20Elevation%20Dataset%20%28NED%29%201%2F9%20arc-second&prodFormats=1%20x%201%20degree&prodExtents=GeoTIFF&offset=5&outputFormat=JSON"
print(url2)
response2 = requests.get(url2)
print(response2)
results2 = response2.json()
print(results2)

##retreive geoTIFF download url

#Download data from url
#folder_name= arcpy.GetParameterAsText(1)
folder_name = r""
for i in range(len(results)):
   tifURL = results[i]['downloadURL']
   def download_file(tifURL, folder_name):
    local_filename = tifURL.split('/')[-1]
    path = os.path.join("/{}/{}".format(folder_name, local_filename))
    with requests.get(tifURL, stream=True) as r:
        with open(path, 'wb') as f:
            shutil.copyfileobj(r.raw, f)
    return local_filename  






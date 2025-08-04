
import arcpy, numpy
import os

arcpy.AddMessage("Before Parameters")
Selected_project_area = arcpy.GetParameterAsText(0)
ExportFolder = arcpy.GetParameterAsText(1)
Output_Coordinate_System = arcpy.GetParameterAsText(2)
Input_Raster = arcpy.GetParameterAsText(3)
MapName = arcpy.GetParameterAsText(4)
aprx = arcpy.mp.ArcGISProject("CURRENT")
aprxMap = aprx.listMaps(MapName)[0]
Selection_layers = arcpy.GetParameterAsText(5)
selList = [x.strip() for x in Selection_layers.split(";")]
Clip_layers = arcpy.GetParameterAsText(6)
clipList = [x.strip() for x in Clip_layers.split(";")]
Buffer_num = arcpy.GetParameterAsText(7)
scratchPath = r"G:\Jobs2400\T2400_QuickRequests\GISData_Requests\GISData_Requests.gdb"


arcpy.AddMessage("Input Parameters complete")

    # To allow overwriting outputs change overwriteOutput option to True.
arcpy.env.overwriteOutput = True

    # Check out any necessary licenses.
arcpy.CheckOutExtension("3D")
arcpy.CheckOutExtension("spatial")


arcpy.AddMessage("Layer definitions complete")
    # Process: Buffer 500ft (Buffer) (analysis)
Output_Buffer = os.path.join(ExportFolder,"Buffer.shp")
with arcpy.EnvManager(outputCoordinateSystem=Output_Coordinate_System):
    arcpy.analysis.Buffer(in_features=Selected_project_area, out_feature_class=Output_Buffer, buffer_distance_or_field= Buffer_num + " Feet", dissolve_option="ALL", method="GEODESIC")
aprxMap.addDataFromPath(Output_Buffer)
arcpy.AddMessage("Buffer Complete")

for x in selList:
    arcpy.AddMessage(x)
    Layer_With_Selection = arcpy.management.SelectLayerByLocation(x,"INTERSECT",Output_Buffer)
    count = int(arcpy.GetCount_management(Layer_With_Selection).getOutput (0))
    #strip name of layer and add it to export folder
    layer_name = x.split('\\')[-1]
    arcpy.AddMessage(layer_name)
    folderLoc = os.path.join(ExportFolder,layer_name)
    if count !=0:
        with arcpy.EnvManager(outputCoordinateSystem=Output_Coordinate_System):
           arcpy.conversion.ExportFeatures(Layer_With_Selection, folderLoc)
        #aprxMap.addDataFromPath(folderLoc)
    else:
      arcpy.AddMessage("No selection for" + str(layer_name))
    
    # Process: Clip Raster (Clip Raster) (management)
raster_clip = r"G:\Jobs2400\T2400_QuickRequests\GISData_Requests\GISData_Requests.gdb\raster_clip"
with arcpy.EnvManager(pyramid="NONE", rasterStatistics="NONE"):
    arcpy.management.Clip(in_raster=Input_Raster, rectangle="#", out_raster=raster_clip, in_template_dataset=Output_Buffer)
#raster_clip1 = arcpy.Raster(raster_clip)

    # Process: Contour (Contour) (3d)
contour2ft = r"G:\Jobs2400\T2400_QuickRequests\GISData_Requests\GISData_Requests.gdb\contour2ft"
arcpy.ddd.Contour(in_raster=raster_clip, out_polyline_features=contour2ft, contour_interval=2, z_factor=3.28084)

    # Process: Feature To 3D By Attribute (Feature To 3D By Attribute) (3d)
_2ftContour_3D = os.path.join(ExportFolder, "2ftContour_3D.shp")
with arcpy.EnvManager(outputCoordinateSystem=Output_Coordinate_System):
    arcpy.ddd.FeatureTo3DByAttribute(in_features=contour2ft, out_feature_class=_2ftContour_3D, height_field="CONTOUR")
    aprxMap.addDataFromPath(_2ftContour_3D)

    # Process: Clip (Clip) (analysis)
for x in clipList:
    arcpy.AddMessage(x)
    layer_name = x.split('\\')[-1]
    out_layer = os.path.join(scratchPath, layer_name)
    arcpy.management.MakeFeatureLayer(x, out_layer)   
    layer_path = os.path.join(ExportFolder,layer_name)
    with arcpy.EnvManager(outputCoordinateSystem=Output_Coordinate_System):
        arcpy.analysis.Clip(out_layer, Output_Buffer, layer_path)
    #aprxMap.addDataFromPath(layer_path)
    arcpy.management.Delete(out_layer)
arcpy.AddMessage("Clips Complete")


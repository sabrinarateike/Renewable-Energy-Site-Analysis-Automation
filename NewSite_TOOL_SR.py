
import arcpy, numpy 
import os
from sys import argv
from datetime import datetime as dt

now = dt.now()
dStr = now.strftime('%Y%m%d')

Input_Datasets = arcpy.GetParameterAsText(0)
valueList = [x.strip() for x in Input_Datasets.split(";")]

arcpy.env.overwriteOutput = True
 
Site = arcpy.GetParameterAsText(1)
statePlane = arcpy.GetParameterAsText(2)
aprx = arcpy.mp.ArcGISProject("CURRENT")
aprxMap = aprx.listMaps("Map")[0]

mergeOutput = str(Site)+"_Parcels_Merge"
WSpace = r"G:\Jobs\20003245_DTE_MI_Solar_Development\Shapefiles\Land\AdditionalParcels_2024.gdb"    
if statePlane == "South":
    southPath = "Parcels_MI_South"
    fullPath = os.path.join(WSpace, southPath,mergeOutput)
if statePlane == "Central":
    centralPath = "Parcels_MI_Central"
    fullPath =os.path.join(WSpace,centralPath,mergeOutput)
if statePlane == "North":
    northPath = "Parcels_MI_North"
    fullPath = os.path.join(WSpace,northPath,mergeOutput)

arcpy.AddMessage("State plane selection made")

arcpy.management.Merge(inputs=Input_Datasets, output= fullPath)

aprxMap.addDataFromPath(fullPath)
arcpy.AddMessage("Merge completed")
      
# Process: Make Feature Layer (Make Feature Layer) (management)
Output_Layer = str(mergeOutput)+"Layer"
arcpy.management.MakeFeatureLayer(in_features=fullPath, out_layer=Output_Layer)

      
# Process: Select Layer By Attribute (2) (Select Layer By Attribute) (management)
Selection = arcpy.management.SelectLayerByAttribute(Output_Layer,"NEW_SELECTION", "APN IS NULL OR 'APN' =' '")
count = int (arcpy.GetCount_management (Output_Layer).getOutput (0))

# Process: If Selection Exists (If Selection Exists) ()

if count != 0:
   Updated_Input_Table = arcpy.management.CalculateField(Selection,"apn",'"Unknown"+str(!OBJECTID!)', "PYTHON3")[0]
    arcpy.AddMessage("Number of updated APNS = "+str(count))
else:
    arcpy.AddMessage("No updated APN's")
# Process: Select Layer By Attribute (Select Layer By Attribute) (management)
Clearedselection = arcpy.management.SelectLayerByAttribute(Output_Layer,"CLEAR_SELECTION")
arcpy.AddMessage("Select by Attribute complete")

# Process: Delete Identical (Delete Identical) (management)
NoIdentical = arcpy.management.DeleteIdentical(Clearedselection, fields=["Shape"])[0]
arcpy.AddMessage("Delete identical complete")

#Repair geometry
RepairedGeo = arcpy.management.RepairGeometry(in_features=NoIdentical, validation_method="ESRI")[0]
arcpy.AddMessage("Repair Geometry complete")

# Process: Dissolve (Dissolve) (management)

dissolvePath = r"G:\Jobs\20003245_DTE_MI_Solar_Development\Projects\Parcel_Acquisition\DTESolar_ParcelSelectionWorkspace5_SR"
dissolveName = Site+"_Parcels_Dissolve.shp"
fullPath_Dissolve = os.path.join(dissolvePath, dissolveName)
dissolveField = ["APN"]
tempLayer = r"G:\Jobs\20003245_DTE_MI_Solar_Development\Projects\Parcel_Acquisition\DTESolar_ParcelSelectionWorkspace5_SR\tempLayer.shp"
arcpy.management.MakeFeatureLayer(RepairedGeo, tempLayer)
arcpy.management.Dissolve(tempLayer, fullPath_Dissolve,
                          dissolveField, "", "MULTI_PART",
                          "")
aprxMap.addDataFromPath(fullPath_Dissolve)

arcpy.AddMessage("Dissolve by APN complete")
val_res = arcpy.management.ValidateJoin(fullPath_Dissolve, "apn", tempLayer, "apn")
matched = int(val_res[2]) 
row_count = int(val_res[1])
arcpy.AddMessage("Matched=" + str(matched)+ " and Row Count =" +str(row_count))

siteFinal = str(Site)+"_Parcels_"+str(dStr)
if statePlane == "South":
    southPath = "Parcels_MI_South"
    sitePath = os.path.join(WSpace, southPath,siteFinal)
if statePlane == "Central":
    centralPath = "Parcels_MI_Central"
    sitePath =os.path.join(WSpace,centralPath,siteFinal)
if statePlane == "North":
    northPath = "Parcels_MI_North"
    sitePath = os.path.join(WSpace,northPath,siteFinal)

if matched != 0:
    joined = arcpy.management.AddJoin(fullPath_Dissolve, "apn", tempLayer, "apn")
    arcpy.conversion.ExportFeatures(joined, sitePath)
    aprxMap.addDataFromPath(sitePath)
else:
    arcpy.AddMessage("Join failed")

arcpy.AddMessage("Join complete")                
arcpy.management.Delete(Output_Layer, tempLayer)
arcpy.AddMessage("Complete!")

                          
                        


import arcpy, numpy 
import os
from sys import argv

arcpy.env.workspace = arcpy.GetParameterAsText(0)

##Iterate through feature classes and create feature datasets

fdS= arcpy.ListDatasets('Site*', 'feature')
arcpy.AddMessage(fdS)

Ufields=['Distance', 'Label']
for fc in fdS:
    for Bndry in arcpy.ListFeatureClasses('','',fc):
        fcU = arcpy.management.AddField(Bndry, "Label","TEXT")[0]
        cursor = arcpy.UpdateCursor(fcU, Ufields)
        for row in cursor:
            ringDis = row.getValue('Distance')
            if ringDis is None:
                row.setValue(Ufields[1], "Project Boundary")
            if ringDis == 1:
                row.setValue(Ufields[1],"1 Mile Buffer Ring")
            if ringDis == 2:
                row.setValue(Ufields[1],"2 Mile Buffer Ring")
            if ringDis == 11.51:
                row.setValue(Ufields[1],"10 Nautical Mile Buffer Ring")
            cursor.updateRow(row)
arcpy.AddMessage("Complete")




import arcpy, numpy 
import os
from sys import argv

arcpy.env.overwriteOutput = True

#NLCD = r"G:\Jobs\20003245_NR_DTE_MI_Solar_Development\Projects\CIAs\DTE_Solar_CIAs.gdb\NLCD_TEST"
inputLayers = arcpy.GetParameterAsText(0)
lyrs = [x.strip() for x in inputLayers.split(";")]
arcpy.AddMessage(lyrs)
for NLCD in lyrs:
    arcpy.management.AddField(NLCD, "Percentage", "DOUBLE")
    summed_total = 0
    with arcpy.da.SearchCursor(NLCD, "CalcAc") as cursor:
        for row in cursor:
            summed_total = summed_total + row[0]
        arcpy.AddMessage("Summed total is" + str(summed_total))
    del cursor

    fields = ['CalcAc', 'Percentage']
    cursor = arcpy.UpdateCursor(NLCD, fields)
    for row in cursor:
        calcAc = row.getValue("CalcAc")
        Perc = calcAc / summed_total*100
        row.setValue(fields[1], Perc)
        cursor.updateRow(row)
    del cursor





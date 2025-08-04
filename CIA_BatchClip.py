import arcpy, numpy 
import os
from sys import argv
import fnmatch
from collections import defaultdict
from copy import deepcopy

aprx = arcpy.mp.ArcGISProject("CURRENT")
aprxMap = aprx.listMaps("Workspace")[0]

coordSouth = "PROJCS[\"NAD_1983_StatePlane_Michigan_South_FIPS_2113_Feet_Intl\",GEOGCS[\"GCS_North_American_1983\",DATUM[\"D_North_American_1983\",SPHEROID[\"GRS_1980\",6378137.0,298.257222101]],PRIMEM[\"Greenwich\",0.0],UNIT[\"Degree\",0.0174532925199433]],PROJECTION[\"Lambert_Conformal_Conic\"],PARAMETER[\"False_Easting\",13123359.58005249],PARAMETER[\"False_Northing\",0.0],PARAMETER[\"Central_Meridian\",-84.36666666666666],PARAMETER[\"Standard_Parallel_1\",42.1],PARAMETER[\"Standard_Parallel_2\",43.66666666666666],PARAMETER[\"Latitude_Of_Origin\",41.5],UNIT[\"Foot\",0.3048]]"[0]
coordCentral ="PROJCS[\"NAD_1983_StatePlane_Michigan_Central_FIPS_2112_Feet_Intl\",GEOGCS[\"GCS_North_American_1983\",DATUM[\"D_North_American_1983\",SPHEROID[\"GRS_1980\",6378137.0,298.257222101]],PRIMEM[\"Greenwich\",0.0],UNIT[\"Degree\",0.0174532925199433]],PROJECTION[\"Lambert_Conformal_Conic\"],PARAMETER[\"False_Easting\",19685039.37007874],PARAMETER[\"False_Northing\",0.0],PARAMETER[\"Central_Meridian\",-84.36666666666666],PARAMETER[\"Standard_Parallel_1\",44.18333333333333],PARAMETER[\"Standard_Parallel_2\",45.7],PARAMETER[\"Latitude_Of_Origin\",43.31666666666667],UNIT[\"Foot\",0.3048]]"[0]
coordNorth = "PROJCS[\"NAD_1983_StatePlane_Michigan_North_FIPS_2111_Feet_Intl\",GEOGCS[\"GCS_North_American_1983\",DATUM[\"D_North_American_1983\",SPHEROID[\"GRS_1980\",6378137.0,298.257222101]],PRIMEM[\"Greenwich\",0.0],UNIT[\"Degree\",0.0174532925199433]],PROJECTION[\"Lambert_Conformal_Conic\"],PARAMETER[\"False_Easting\",26246719.16010498],PARAMETER[\"False_Northing\",0.0],PARAMETER[\"Central_Meridian\",-87.0],PARAMETER[\"Standard_Parallel_1\",45.48333333333333],PARAMETER[\"Standard_Parallel_2\",47.08333333333334],PARAMETER[\"Latitude_Of_Origin\",44.78333333333333],UNIT[\"Foot\",0.3048]]"[0]
arcpy.env.workspace = arcpy.GetParameterAsText(0)
sLoc = r"H:\Michigan\StateWide\Elevation\Michigan_10m_SlopePoly.gdb"
exDict = {'A': sLoc + '\SlopeA' , 'B': sLoc + '\SlopeB', 'C': sLoc + '\SlopeC',
          'D': sLoc + '\SlopeD', 'DJ': sLoc + '\SlopeDJ','E': sLoc + '\SlopeE',
          'F': sLoc + '\SlopeF', 'G': sLoc + '\SlopeG', 'H': sLoc + '\SlopeH',
          'I': sLoc + '\SlopeI', 'J': sLoc + '\SlopeJ', 'K': sLoc + '\SlopeK',
          'L': sLoc + '\SlopeL', 'M': sLoc + '\SlopeM', 'N': sLoc + '\SlopeN',
          'O': sLoc + '\SlopeO', 'P': sLoc + '\SlopeP', 'Q': sLoc + '\SlopeQ',
          'R': sLoc + '\SlopeR', 'S': sLoc + '\SlopeS', 'T': sLoc + '\SlopeT',
          'U': sLoc + '\SlopeU', 'V': sLoc + '\SlopeV', 'W': sLoc + '\SlopeW',
          'X': sLoc + '\SlopeX', 'Y': sLoc + '\SlopeY', 'Z': sLoc + '\SlopeZ',
          'ZA': sLoc + '\SlopeZA', 'ZB': sLoc + '\SlopeZB', 'ZC': sLoc + '\SlopeZC',
          'ZD': sLoc + '\SlopeZD', 'ZE': sLoc + '\SlopeZE', 'ZF': sLoc + '\SlopeZF',
          'ZG': sLoc + '\SlopeZG', 'ZH': sLoc + '\SlopeZH', 'ZI': sLoc + '\SlopeZI',
          'ZJ': sLoc + '\SlopeZJ'}


fdS= arcpy.ListDatasets('Site*', 'feature')
Extents = r"H:\Michigan\StateWide\Elevation\Michigan_10m_SlopePoly.gdb\Extents"
extentLyr = r"extentLyr"
arcpy.management.MakeFeatureLayer(Extents, extentLyr)
fields = 'Label'
extenList = []
fdS= arcpy.ListDatasets('ProjectBoundaries_South', 'feature')
arcpy.AddMessage("South dataset is" +str(fdS))
clpDict = {'Floodzone_FEMA': r"H:\Michigan\StateWide\FEMA\S_FLD_HAZ_AR_20230902_DISSOLVE_fldzn_zonesubty.shp",
           'Soils_SSURGO': r"H:\Michigan\StateWide\Soils\gSSURGO_MI\gSSURGO_MI_ATW_20230421.gdb\MUPOLYGON_Dissolve_MUKEY_Muaggatt_MajorComponent",
           'Wetlands_NWI': r"H:\Michigan\StateWide\Wetlands\Wetlands_NWI_20230309\MI_geodatabase_wetlands.gdb\MI_Wetlands",
            'NLCD_2021_MISouth': r"H:\Michigan\StateWide\LandUse_LandCover\NLCD2021\NLCD_2021_StatePlane.gdb\NLCD_2021_MISouth",
           'NLCD_2021_MICentral' : r"H:\Michigan\StateWide\LandUse_LandCover\NLCD2021\NLCD_2021_StatePlane.gdb\NLCD_2021_MICentral",
        'NLCD_2021_MINorth' : r"H:\Michigan\StateWide\LandUse_LandCover\NLCD2021\NLCD_2021_StatePlane.gdb\NLCD_2021_MINorth"}
SclpList = ['Floodzone_FEMA', 'Soils_SSURGO', 'Wetlands_NWI','NLCD_2021_MISouth']
CclpList = ['Floodzone_FEMA', 'Soils_SSURGO', 'Wetlands_NWI','NLCD_2021_MICentral']
NclpList = ['Floodzone_FEMA', 'Soils_SSURGO', 'Wetlands_NWI','NLCD_2021_MINentral']

##SOUTH
for fc in fdS:
    southSites= arcpy.ListFeatureClasses('','',fc)
    arcpy.AddMessage("southSites are"+ str(southSites))
for site in southSites:
    siteFD = arcpy.ListDatasets(site, 'feature')
    arcpy.AddMessage("Site feature dataset is" + str(siteFD))
    for fc in fdS:
        siteFC= arcpy.ListFeatureClasses(site,'',fc)
        arcpy.AddMessage(str(siteFC) +"is site FC path")
        for f in siteFC:
            siteFCpath = os.path.join(arcpy.env.workspace, "ProjectBoundaries_South", f)
            arcpy.AddMessage(str(siteFCpath)+"is site FC path")
            selExtent = arcpy.management.SelectLayerByLocation(extentLyr,"INTERSECT", siteFCpath,'', "NEW_SELECTION", '')      
            with arcpy.da.SearchCursor(selExtent,fields) as cursor:
                saved_extenList = deepcopy(extenList)
                for row in cursor:
                    saved_extenList.append(row[0])
            arcpy.AddMessage(saved_extenList)
            del cursor
            for lt in saved_extenList:
                lyrName = str(site)+"_Slope"+str(lt)
                outSlope = os.path.join(arcpy.env.workspace, site, lyrName)
                arcpy.AddMessage(outSlope)
                arcpy.analysis.Clip(exDict[lt], siteFCpath, outSlope)
                aprxMap.addDataFromPath(outSlope)
                arcpy.management.CalculateGeometryAttributes(outSlope,[["CalcAc", "AREA_GEODESIC"]],"","ACRES")
            del saved_extenList
            for lyr in SclpList:
                out_layer = os.path.join(arcpy.env.workspace, site, str(site)+'_'+str(lyr))
                arcpy.AddMessage(out_layer)
                arcpy.analysis.Clip(clpDict[lyr], siteFCpath, out_layer)
                aprxMap.addDataFromPath(out_layer)
                arcpy.management.CalculateGeometryAttributes(out_layer,[["CalcAc", "AREA_GEODESIC"]],"","ACRES") 

##CENTRAL
fdC= arcpy.ListDatasets('ProjectBoundaries_Central', 'feature')               
for fc in fdC:
    centralSites= arcpy.ListFeatureClasses('','',fc)
    arcpy.AddMessage("centralSites are"+ str(centralSites))
for site in centralSites:
    siteFD = arcpy.ListDatasets(site, 'feature')
    arcpy.AddMessage("Site feature dataset is" + str(siteFD))
    for fc in fdC:
        siteFC= arcpy.ListFeatureClasses(site,'',fc)
        arcpy.AddMessage(str(siteFC) +"is site FC path")
        for f in siteFC:
            siteFCpath = os.path.join(arcpy.env.workspace, "ProjectBoundaries_Central", f)
            arcpy.AddMessage(str(siteFCpath)+"is site FC path")
            selExtent = arcpy.management.SelectLayerByLocation(extentLyr,"INTERSECT", siteFCpath,'', "NEW_SELECTION", '')      
            with arcpy.da.SearchCursor(selExtent,fields) as cursor:
                saved_extenList = deepcopy(extenList)
                for row in cursor:
                    saved_extenList.append(row[0])
            arcpy.AddMessage(saved_extenList)
            del cursor
            for lt in saved_extenList:
                lyrName = str(site)+"_Slope"+str(lt)
                outSlope = os.path.join(arcpy.env.workspace, site, lyrName)
                arcpy.AddMessage(outSlope)
                arcpy.analysis.Clip(exDict[lt], siteFCpath, outSlope)
                aprxMap.addDataFromPath(outSlope)
                arcpy.management.CalculateGeometryAttributes(outSlope,[["CalcAc", "AREA_GEODESIC"]],"","ACRES")
            del saved_extenList
            for lyr in CclpList:
                out_layer = os.path.join(arcpy.env.workspace, site, str(site)+'_'+str(lyr))
                arcpy.AddMessage(out_layer)
                arcpy.analysis.Clip(clpDict[lyr], siteFCpath, out_layer)
                aprxMap.addDataFromPath(out_layer)
                arcpy.management.CalculateGeometryAttributes(out_layer,[["CalcAc", "AREA_GEODESIC"]],"","ACRES")
##NORTH
fdN= arcpy.ListDatasets('ProjectBoundaries_North', 'feature')               
for fc in fdN:
    northSites= arcpy.ListFeatureClasses('','',fc)
    arcpy.AddMessage("northSites are"+ str(northSites))
for site in northSites:
    siteFD = arcpy.ListDatasets(site, 'feature')
    arcpy.AddMessage("Site feature dataset is" + str(siteFD))
    for fc in fdN:
        siteFC= arcpy.ListFeatureClasses(site,'',fc)
        arcpy.AddMessage(str(siteFC) +"is site FC path")
        for f in siteFC:
            siteFCpath = os.path.join(arcpy.env.workspace, "ProjectBoundaries_North", f)
            arcpy.AddMessage(str(siteFCpath)+"is site FC path")
            selExtent = arcpy.management.SelectLayerByLocation(extentLyr,"INTERSECT", siteFCpath,'', "NEW_SELECTION", '')      
            with arcpy.da.SearchCursor(selExtent,fields) as cursor:
                saved_extenList = deepcopy(extenList)
                for row in cursor:
                    saved_extenList.append(row[0])
            arcpy.AddMessage(saved_extenList)
            del cursor
            for lt in saved_extenList:
                lyrName = str(site)+"_Slope"+str(lt)
                outSlope = os.path.join(arcpy.env.workspace, site, lyrName)
                arcpy.AddMessage(outSlope)
                arcpy.analysis.Clip(exDict[lt], siteFCpath, outSlope)
                aprxMap.addDataFromPath(outSlope)
                arcpy.management.CalculateGeometryAttributes(outSlope,[["CalcAc", "AREA_GEODESIC"]],"","ACRES")
            del saved_extenList
            for lyr in NclpList:
                out_layer = os.path.join(arcpy.env.workspace, site, str(site)+'_'+str(lyr))
                arcpy.AddMessage(out_layer)
                arcpy.analysis.Clip(clpDict[lyr], siteFCpath, out_layer)
                aprxMap.addDataFromPath(out_layer)
                arcpy.management.CalculateGeometryAttributes(out_layer,[["CalcAc", "AREA_GEODESIC"]],"","ACRES")
arcpy.AddMessage("Complete")



'''
Created on 24 May 2025

@author: joshu
'''
import numpy as np ;
import pandas as pd;
from datetime import datetime;

import os;
from apport.hookutils import read_file
from _datetime import date

homeDir="/home/etherealmech/eclipse-workspace/project_deamon"
os.chdir(homeDir)

print("home %s"  %(os.getcwd()))



# df=pd.read_csv('/home/etherealmech/eclipse-workspace/project_deamon/data/extracts/findata_20250701_20250731_draft.csv',delimiter='|',header=0)
# print(df[:5])
# daystoexpiry=[]
#
# # df['days_to_expiry']=df.apply(lambda  row: datetime.strptime(row['fininstrmactlxprydt'].astype(str), format='%Y-%m-%d')-datetime.strptime(row['traddt'].astype(str), format='%Y-%m-%d')\
# #                                     if datetime.strptime(row['fininstrmactlxprydt'].astype(str), format='%Y-%m-%d')>datetime.strptime(row['traddt'].astype(str), format='%Y-%m-%d') else 0,axis=1)
# # pd.to_datetime(df['fininstrmactlxprydt'], format='%Y-%m-%d')
# df['fininstrmactlxprydt']=pd.to_datetime(df['fininstrmactlxprydt'], format='%Y-%m-%d')
# df['traddt']=pd.to_datetime(df['traddt'], format='%Y-%m-%d')
# df['days_to_expiry']=df.apply(lambda row: (row['fininstrmactlxprydt']-row['traddt']),axis=1)
#
# print(df['days_to_expiry'][5:])
# df['days_to_expiry']=df['days_to_expiry'].dt.days
#
# print(df[:5])

print(datetime.now().format)

auth_credentials = {
     "AppKey":"v95qBVc684a698E459kZv810N)91`ue0",
     "time_stamp":"20-Sep-2025 18:00:00",
     "JSONPostData": {"UserID": "WK366309", "API_Session": "36", "APPKey": "v95qBVc684a698E459kZv810N)91`ue0"},  # if required
     "Checksum": ""  # if required
 }



print( auth_credentials["Checksum"])
auth_credentials["Checksum"]="1111"
print( auth_credentials)


'''
Created on 5 May 2025

@author: joshu
'''

if __name__ == '__main__':
    pass

'''
importing libraries
'''
import os
import pandas as pd
import datetime as dt
from zipfile import ZipFile
import fnmatch
import numpy as np
import shutil 


def fn_readfile():
    fnoFile="C:\\Users\\joshu\\eclipse-workspace\\project_deamon\\data\\cm_data.csv"
    return fnoFile 
    
def opt_premiumdecay ():
    print("In opt_premiumdecay")
    fno_file=fn_readfile();
    fileDF=pd.read_csv(filepath_or_buffer=fno_file,header=[1])
    print(fileDF.shape)
       
    

def main():
    print("Start")
    opt_premiumdecay()
    
    
main()
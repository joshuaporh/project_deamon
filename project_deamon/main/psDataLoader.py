'''
Created on Jul 13, 2025

@author: etherealmech
'''
'''
imports

'''
import os
import pandas as pd
import datetime as dt
from zipfile import ZipFile
import fnmatch
import psycopg2
import numpy as np
import shutil 
import psycopg ; 
'''
initialize the paths
'''
fnoFile='/fno'
cmFile="/cm"
cmDelFile="/cmdel"
# niftycm="\\cash"
# niftype="\\pe"
homeDir="/home/etherealmech/eclipse-workspace/project_deamon"
# archivalHome="/home/etherealmech/eclipse-workspace/project_deamon/data/archive"
archivalHome="/media/etherealmech/garbage/Market_Data/archive"
dataDir=homeDir+"/data/load"
fnoArchive=archivalHome+"/fno" 
cmArchive=archivalHome+"/cm"
# nfityarchive="C:\\Market_Data\\archive\\nifty50"
errList=[]


#postgres connection
def connDB():
    try:
        connection = psycopg.connect( 
       'host=localhost port=5432 dbname=ethdb user=xxeth password=Admin123'
       
    )
        return connection
    
    except Exception as err:
        print('connDB_err:%s' %(err))


#extract file
def extractFile(fileName):
    print("extractFile_log: start of extractFile %s" %(fileName))
    try:
        zip=ZipFile(fileName)
        #no folder created
        zip.extractall()
    except Exception as err:
        logMsg=('extractFile_err:'+"Error in extractFile %s" %(err))
        print(logMsg)
        errList.append(logMsg)

#file archival

def fileArchival(sourceFile,filetype):
    try:
        arhivalDir=archivalHome+"/"+filetype
        shutil.move(sourceFile,arhivalDir)   
        logMsg=('fileArchival_log:'+"fileArchivaled %s" %(sourceFile))
        print(logMsg)        
    except Exception as err:
        logMsg=('fileArchival_error:'+"Error in fileArchival %s" %(err))
        print(logMsg)
        errList.append(logMsg)
        
def fnoData():
    fnoData=dataDir+fnoFile
    fileFir=fnoData
    print("fnoData_log:changing dir to %s" %(fileFir))
    errList.append("fnoData_log:changing dir to %s" %(fileFir))
    importError="N"
    #change os present working dir    
    os.chdir(fileFir)
    #unzip func
    dirFiles=os.listdir(fileFir)
    fnoDBconn=connDB()
    cur=fnoDBconn.cursor()
    for lfiles in dirFiles:
        #unzip file    
        abszipFilePath=os.getcwd()+"/"+lfiles
        print("*****************************************************")
        print("fnoData_log:filename :%s" %(abszipFilePath))
        errList.append("fnoData_log:filename :%s" %(abszipFilePath))
        fileNameSplit=abszipFilePath.split('.')
        fnofile=fileNameSplit[0]+".csv"
        extractFile(abszipFilePath)        
        if os.path.isfile(fnofile):
            try:                
                fileDF=pd.read_csv(fnofile,header=[0])    
                row, cols= fileDF.shape  
                print("noData_log: loading %s" %(fnofile))
                #delete table public.fno_data_stage"
                try:
                    cur.execute("delete from public.fno_data_stage")
                    logMsg="fnoData_log:  Delete from  fno_data_stage"
                    print(logMsg)
                    errList.append(logMsg)
                    #interating through the DF
                    logMsg=("fnoData_log: inserting data for %s" %(fnofile))
                    print(logMsg)
                    errList.append(logMsg)  
                    for i in range(row):              
                        try:
                            cur.execute("INSERT INTO public.fno_data_stage (" +\
                                       " traddt, bizdt, sgmt, src, fininstrmtp, fininstrmid," +\
                                        " isin, tckrsymb, sctysrs, xprydt, fininstrmactlxprydt,strkpric," +\
                                        " optntp, fininstrmnm, opnpric, hghpric, lwpric,clspric," +\
                                        " lastpric, prvsclsgpric, undrlygpric, sttlmpric,opnintrst,chnginopnintrst, " +\
                                        "  ttltradgvol, ttltrfval,ttlnboftxsexctd, ssnid, newbrdlotqty, rmks, " +\
                                        " rsvd1, rsvd2,rsvd3, rsvd4" +\
                                        ") values (" +\
                                        " %s, %s, %s, %s, %s,  %s," +\
                                        " %s, %s, %s, %s, %s,  %s," +\
                                         " %s, %s, %s, %s, %s, %s," +\
                                         " %s, %s, %s, %s, %s, %s," +\
                                         " %s, %s, %s,%s, %s, %s," +\
                                           "%s, %s, %s, %s " +\
                                           ")",
                                           (fileDF.iloc[i]['TradDt'],fileDF.iloc[i]['BizDt'],fileDF.iloc[i]['Sgmt'],fileDF.iloc[i]['Src'],fileDF.iloc[i]['FinInstrmTp'],fileDF.iloc[i]['FinInstrmId'], 
    fileDF.iloc[i]['ISIN'],fileDF.iloc[i]['TckrSymb'],fileDF.iloc[i]['SctySrs'],fileDF.iloc[i]['XpryDt'],fileDF.iloc[i]['FininstrmActlXpryDt'],fileDF.iloc[i]['StrkPric'], 
    fileDF.iloc[i]['OptnTp'],fileDF.iloc[i]['FinInstrmNm'],fileDF.iloc[i]['OpnPric'],fileDF.iloc[i]['HghPric'], fileDF.iloc[i]['LwPric'], fileDF.iloc[i]['ClsPric'], 
    fileDF.iloc[i]['LastPric'],fileDF.iloc[i]['PrvsClsgPric'],fileDF.iloc[i]['UndrlygPric'],fileDF.iloc[i]['SttlmPric'], fileDF.iloc[i]['OpnIntrst'],fileDF.iloc[i]['ChngInOpnIntrst'], 
    fileDF.iloc[i]['TtlTradgVol'],fileDF.iloc[i]['TtlTrfVal'],fileDF.iloc[i]['TtlNbOfTxsExctd'], fileDF.iloc[i]['SsnId'],fileDF.iloc[i]['NewBrdLotQty'],fileDF.iloc[i]['Rmks'], 
    fileDF.iloc[i]['Rsvd1'],fileDF.iloc[i]['Rsvd2'],fileDF.iloc[i]['Rsvd3'],fileDF.iloc[i]['Rsvd4']));
                        except Exception as fnoDBerr:
                            print('fnoData:'+"Error while processing %s row id %s. %s" %(fnofile,i,fnoDBerr))
                            errList.append('fnoData:'+"Error while %s row id %s. %s" %(fnofile,i,fnoDBerr))
                            fnoDBconn.rollback();
                            importError="Y"
                    
                    if importError!="Y":
                        fnoDBconn.commit()
                        #delete file       
                        logMsg=   ( "fnoData_log:data insert over for %s . importError flag %s" %(abszipFilePath,importError))
                        print(logMsg)
                    
                    if importError!="Y":
                        try:
                            cur.execute("select public.datamovefunc('FNO')")
                            fnoDBconn.commit()
                        except Exception as err:
                            logMsg =('fnoData_err: call to  datamovefunc failed.Error: %s' %(err))
                            print(logMsg)
                            errList.append(logMsg)
                                                
                    #removing csv file
                    try:
                        os.remove(fnofile)
                        print('fnoData_log:removing file %s' %(fnofile))               
                    except Exception as err:
                        print('fnoData_err:removing file %s' %(err))
                        errList.append('fnoData_err:removing file %s' %(err))
                    if importError!="Y":    
                        try:
                            fileArchival(abszipFilePath,'fno')         
                            print('fnoData_log:moving to archive file %s ' %(abszipFilePath))     
                        except Exception as err:
                            print('fnoData_err:moving to archive file %s %s' %(abszipFilePath,err))
                            errList.append('fnoData_err:moving to archive file %s %s' %(abszipFilePath,err))                               
                except Exception as err:
                    logMsg=("fnoData_err:  Delete from  fno_data_stage failed. Err %s"  %(err))
                    print(logMsg)
                    errList.append(logMsg)
                    try:
                        os.remove(fnofile)
                        print('fnoData_log:removing file %s' %(fnofile))               
                    except Exception as err:
                        print('fnoData_err:removing file %s' %(err))
                        errList.append('cmData_err:removing file %s' %(err))                     
            except  Exception as err:
                print('fnoData_err:'+"Error in extractFile %s" %(err))
                errList.append('fnoData_err:'+"Error in extractFile %s" %(err))
            except KeyboardInterrupt:
                print("fnoData_log:KeyboardInterrupt")
                errList.append("fnoData_log:KeyboardInterrupt")
                fnoDBconn.close()
                                         
        else:
            print("fnoData_log: not a file %s" %(fnofile))
            errList.append("fnoData_log: not a file %s" %(fnofile))
    fnoDBconn.close()  
    print("fnoData_log:end of fnoData")
    errList.append("fnoData_log:end of fnoData")

def cmData():
    cmData=dataDir+cmFile
    fileFir=cmData
    print("cmData_log:changing dir to %s" %(fileFir))
    errList.append("cmData_log:changing dir to %s" %(fileFir))
    importError="N"
    #change os present working dir    
    os.chdir(fileFir)
    #unzip func
    dirFiles=os.listdir(fileFir)
    cmDBconn=connDB()
    cur=cmDBconn.cursor()
    for lfiles in dirFiles:
        #unzip file    
        abszipFilePath=os.getcwd()+"/"+lfiles
        print("*****************************************************")
        print("cmData_log:filename :%s" %(abszipFilePath))
        errList.append("cmData_log:filename :%s" %(abszipFilePath))
        fileNameSplit=abszipFilePath.split('.')
        cmfile=fileNameSplit[0]+".csv"
        extractFile(abszipFilePath)        
        if os.path.isfile(cmfile):
            try:                
                fileDF=pd.read_csv(cmfile,header=[0])    
                row, cols= fileDF.shape  
                print("cmData_log: loading %s" %(cmfile))
                #delete table public.fno_data_stage"
                try:
                    cur.execute("delete from public.cm_data_stage")
                    logMsg="cmData_log:  Delete from  cm_data_stage"
                    print(logMsg)
                    errList.append(logMsg)
                    #interating through the DF
                    logMsg=("cmData_log: inserting data for %s" %(cmfile))
                    print(logMsg)
                    errList.append(logMsg)  
                    for i in range(row):              
                        try:
                            cur.execute("INSERT INTO public.cm_data_stage (" +\
                                       " traddt, bizdt, sgmt, src, fininstrmtp, fininstrmid," +\
                                        " isin, tckrsymb, sctysrs, xprydt, fininstrmactlxprydt,strkpric," +\
                                        " optntp, fininstrmnm, opnpric, hghpric, lwpric,clspric," +\
                                        " lastpric, prvsclsgpric, undrlygpric, sttlmpric,opnintrst,chnginopnintrst, " +\
                                        "  ttltradgvol, ttltrfval,ttlnboftxsexctd, ssnid, newbrdlotqty, rmks, " +\
                                        " rsvd1, rsvd2,rsvd3, rsvd4" +\
                                        ") values (" +\
                                        " %s, %s, %s, %s, %s,  %s," +\
                                        " %s, %s, %s, %s, %s,  %s," +\
                                         " %s, %s, %s, %s, %s, %s," +\
                                         " %s, %s, %s, %s, %s, %s," +\
                                         " %s, %s, %s,%s, %s, %s," +\
                                           "%s, %s, %s, %s " +\
                                           ")",
                                           (fileDF.iloc[i]['TradDt'],fileDF.iloc[i]['BizDt'],fileDF.iloc[i]['Sgmt'],fileDF.iloc[i]['Src'],fileDF.iloc[i]['FinInstrmTp'],fileDF.iloc[i]['FinInstrmId'], 
    fileDF.iloc[i]['ISIN'],fileDF.iloc[i]['TckrSymb'],fileDF.iloc[i]['SctySrs'],fileDF.iloc[i]['XpryDt'],fileDF.iloc[i]['FininstrmActlXpryDt'],fileDF.iloc[i]['StrkPric'], 
    fileDF.iloc[i]['OptnTp'],fileDF.iloc[i]['FinInstrmNm'],fileDF.iloc[i]['OpnPric'],fileDF.iloc[i]['HghPric'], fileDF.iloc[i]['LwPric'], fileDF.iloc[i]['ClsPric'], 
    fileDF.iloc[i]['LastPric'],fileDF.iloc[i]['PrvsClsgPric'],fileDF.iloc[i]['UndrlygPric'],fileDF.iloc[i]['SttlmPric'], fileDF.iloc[i]['OpnIntrst'],fileDF.iloc[i]['ChngInOpnIntrst'], 
    fileDF.iloc[i]['TtlTradgVol'],fileDF.iloc[i]['TtlTrfVal'],fileDF.iloc[i]['TtlNbOfTxsExctd'], fileDF.iloc[i]['SsnId'],fileDF.iloc[i]['NewBrdLotQty'],fileDF.iloc[i]['Rmks'], 
    fileDF.iloc[i]['Rsvd1'],fileDF.iloc[i]['Rsvd2'],fileDF.iloc[i]['Rsvd3'],fileDF.iloc[i]['Rsvd4']));
                        except Exception as cmDBerr:
                            print('cmData_err:'+"Error while processing %s row id %s. %s" %(cmfile,i,cmDBerr))
                            errList.append('cmData_err:'+"Error while %s row id %s. %s" %(cmfile,i,cmDBerr))
                            cmDBconn.rollback();
                            importError="Y"
                    
                    if importError!="Y":
                        cmDBconn.commit()
                        #delete file       
                        logMsg=   ( "cmData_log:data insert over for %s . importError flag %s" %(abszipFilePath,importError))
                        print(logMsg)
                    
                    if importError!="Y":
                        try:
                            cur.execute("select public.datamovefunc('CM')")
                            cmDBconn.commit()
                        except Exception as err:
                            logMsg =('cmData_err: call to  datamovefunc failed.Error: %s' %(err))
                            print(logMsg)
                            errList.append(logMsg)
                                                
                    #removing csv file
                    try:
                        os.remove(cmfile)
                        print('cmData_log:removing file %s' %(cmfile))               
                    except Exception as err:
                        print('cmData_err:removing file %s' %(err))
                        errList.append('cmData_err:removing file %s' %(err))
                    if importError!="Y":    
                        try:
                            fileArchival(abszipFilePath,'cm')         
                            print('cmData_log:moving to archive file %s ' %(abszipFilePath))     
                        except Exception as err:
                            print('cmData_err:moving to archive file %s %s' %(abszipFilePath,err))
                            errList.append('cmData_err:moving to archive file %s %s' %(abszipFilePath,err))                               
                except Exception as err:
                    logMsg=("cmData_err:  Delete from  cm_data_stage failed. Err %s"  %(err))
                    print(logMsg)
                    errList.append(logMsg)
                    try:
                        os.remove(cmfile)
                        print('cmData_log:removing file %s' %(cmfile))               
                    except Exception as err:
                        print('cmData_err:removing file %s' %(err))
                        errList.append('cmData_err:removing file %s' %(err))
                                               
            except  Exception as err:
                print('cmData_err:'+"Error in extractFile %s" %(err))
                errList.append('cmData_err:'+"Error in extractFile %s" %(err))
            except KeyboardInterrupt:
                print("cmData_log:KeyboardInterrupt")
                errList.append("cmData_log:KeyboardInterrupt")
                cmDBconn.close()
                                         
        else:
            print("cmData_log: not a file %s" %(cmfile))
            errList.append("cmData_log: not a file %s" %(cmfile))
    cmDBconn.close()  
    print("cmData_log:end of cmData")
    errList.append("cmData_log:end of cmData")
    
def cmDelData():
    cmDelData=dataDir+cmDelFile
    fileFir=cmDelData
    print("cmDelData_log:changing dir to %s" %(fileFir))
    errList.append("cmDelData_log:changing dir to %s" %(fileFir))
    importError="N"
    #change os present working dir    
    os.chdir(fileFir)
    #unzip func
    dirFiles=os.listdir(fileFir)
    CmDelDBconn=connDB()
    cur=CmDelDBconn.cursor()
    for lfiles in dirFiles:
        #unzip file    
        abszipFilePath=os.getcwd()+"/"+lfiles
        print("cmDelData_log:filename :%s" %(abszipFilePath))
        errList.append("cmDelData_log:filename :%s" %(abszipFilePath))
        fileNameSplit=abszipFilePath.split('.')
        cmDelfile=fileNameSplit[0]+".DAT"
        tradeDate =str(dt.datetime.strptime(lfiles[4:][:8],'%d%m%Y'))[:10]
        #no zip
        #extractFile(abszipFilePath)        
        if os.path.isfile(cmDelfile):
            try:                
                fileDF=pd.read_csv(filepath_or_buffer=cmDelfile,header=[3])    
                row, cols= fileDF.shape  
                print("loading %s" %(cmDelfile))                          
                #interating through the DF
                for i in range(row):              
                    try:    
                        if fileDF.iloc[i]['Name of Security']=="EQ":
                            #print("row %s" %(i))
                            cur.execute("insert into mto_data(TRADE_DATE,SYMBOL,QUANTITY_TRADED,DEL_QUANTT) values (%s, %s, %s, %s)" , (tradeDate,fileDF.iloc[i]['Sr No'] ,fileDF.iloc[i]['Quantity Traded'].astype(float),fileDF.iloc[i]['Deliverable Quantity(gross across client level)'].astype(float)));
                    except Exception as cmDelDBerr:
                        print('cmDelData:'+"Error while %s row id %s. %s" %(cmDelfile,i,cmDelDBerr))
                        errList.append('cmDelData:'+"Error while %s row id %s. %s" %(cmDelfile,i,cmDelDBerr))
                        CmDelDBconn.rollback();
                        importError="Y"
                    # data insert over
                if importError!="Y":
                    CmDelDBconn.commit()
                    #delete file                    
                print("cmDelData_log:data insert over for %s" %(abszipFilePath))
            except  Exception as err:
                print('cmDelData_err:'+"Error in extractFile %s" %(err))
                errList.append('cmDelData_err:'+"Error in extractFile %s" %(err))
            #removing csv file
            # try:
            #     os.remove(cmDelfile)                
            # except Exception as err:
            #     print('cmDelData_err:removing file %s' %(err))
            #     errList.append('cmDelData_err:removing file %s' %(err))
            if importError!="Y":    
                try:
                    fileArchival(abszipFilePath,'cmdel')              
                except Exception as err:
                    print('cmDelData_err:moving to archive file %s %s' %(abszipFilePath,err))
                    errList.append('cmDelData_err:moving to archive file %s %s' %(abszipFilePath,err))                                
        else:
            print("cmDelData_log: not a file %s" %(cmDelfile))
            errList.append("cmDelData_log: not a file %s" %(cmDelfile))
    CmDelDBconn.close()  
    print("cmDelData_log:end of cmDelData")
    errList.append("cmDelData_log:end of cmDelData")    

def main():
      #check the files
    # load to df
    # file 1 file 2 file 3  
    print('*'*10,'logs starts','*'*10)
    print("start %s" %(dt.datetime.now()))
    try:
        print ("dataDir %s" %(dataDir))
        #listFiles()
        #for every day
        #calling fno
        print ("calling fnoData ")
        errList.append('calling fnoData')
        fnoData()
        errList.append('end fnoData')
        print ("calling cmDelData ")
        errList.append('calling cmDelData')
        cmDelData()
        errList.append('end cmDelData')
        errList.append('calling cmData')
        cmData()
        errList.append('end cmData')
        print('*'*10,'logs ends','*'*10)
        print("end %s" %(dt.datetime.now()))
    except Exception as err:
        print("Error in main %s" %(err))
  

if __name__ == '__main__':
    main()

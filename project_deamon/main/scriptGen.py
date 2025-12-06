'''
Created on Aug 4, 2025

@author: etherealmech
@note: This is script generator for ollma
'''

import numpy as np ;
import pandas as pd;
from datetime import datetime;
import json;

import os;
from apport.hookutils import read_file

homeDir="/home/etherealmech/eclipse-workspace/project_deamon"
os.chdir(homeDir)

print("home %s"  %(os.getcwd()))

#calling ollama 1111
111

from langchain_ollama import OllamaLLM

llm = OllamaLLM(model="deepseek-r1:latest")


# promptfile=read_file('/home/etherealmech/eclipse-workspace/project_deamon/main/ipoQuery.txt')
# response = llm.invoke(promptfile)
# # response = llm.invoke("can you calculate max pain , iv, theta , delta and gamma for an option chain")
# print(response)
#
# if __name__ == '__main__':
#     pass

text=json.dumps({"AppKey":"v95qBVc684a698E459kZv810N)91`ue0","time_stamp":"20-Sep-2025 18:00:00","JSONPostData":{"UserID":"WK366309","API_Session":"36","APPKey":"v95qBVc684a698E459kZv810N)91`ue0"},"Checksum":"18a21c5295705941addef4ad78e95ff277e9b8c097ac4ac4523c5951044f20d2"}
)
print(text)
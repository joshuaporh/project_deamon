'''
Created on Aug 16, 2025

@author: etherealmech
'''
import seaborn as sns
import matplotlib.pyplot as plt
from pandas import read_csv
import pandas as pd
import numpy as np


#load data 

df=pd.read_csv('/home/etherealmech/eclipse-workspace/project_deamon/data/extracts/options_analysis_results.csv')
#plot the change of max pain 
print(df.shape)
df.info()
x,y=df.shape
dayofWeek=pd.DataFrame(np.zeros((x,1)),columns=['dayofweek'])
dayofWeek['dayofweek']=pd.to_datetime(df['traddt'], format='%Y-%m-%d')
temp=dayofWeek['dayofweek'].apply(lambda x:x.isoweekday())
dayofWeek=temp
print(dayofWeek)
df.insert(y,"dayofweek",dayofWeek,True)
x,y=df.shape
df.insert(y,'dt_day_of_week',df['traddt'].str.cat(df['dayofweek'].astype(str),sep = ' '))
print(df.info())

#plotting 
# filter data where is_max_pain_ce and is_max_pain_pe are TRUE
filtered_data = df[df["is_max_pain_ce"] == True]

# create a figure and axis object
# fig, ax = plt.subplots(1, 2, figsize=(15, 8))
# plt.figure(figsize=(15, 8))
fig,ax1= plt.subplots()


# plot the price vs trading time graph on primary axis
sns.lineplot(x="dt_day_of_week", y="strkpric", data=filtered_data,color='red',ax=ax1,label='strikeprice')
sns.lineplot(x="dt_day_of_week", y="undrlygpric_ce", data=filtered_data,color='blue',ax=ax1,label='underlyingprice')
plt.title("Max Pain Options - Strike Price and underlying vs Trading Time")

# set the y axis range to 10000 above and below the mean value
plt.ylim(filtered_data['strkpric'].mean() * 0.95, filtered_data['strkpric'].mean() * 1.05)
# add legend on top right corner

ax2 = ax1.twinx()  # Create a secondary y-axis
sns.lineplot(x='dt_day_of_week', y='implied_volatility_ce', data=filtered_data,ax=ax2, color='black', label='IV at max pain')

legend = plt.legend(loc='upper right')

# show the plot
plt.show()


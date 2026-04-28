import pandas as pd
import numpy as np
from matplotlib import pyplot as plt
import matplotlib
matplotlib.rc('xtick',labelsize=25)
matplotlib.rc('ytick',labelsize=25)

def group_by_winter_month(dd):
    mon=dd.month
    if mon in [1,2,3,4]:
        winter='%04d-%04dwinter'%(dd.year-1,dd.year)
    else:
        winter='%04d-%04dwinter'%(dd.year,dd.year+1)
    return winter,mon

if __name__=='__main__':
  #define weather regimes
  regimes={'TC':['TYW','TC100','TC200','TC300','TC500'], #only the distance of TC is less than 500 km is included 
           'FT':['FT',],
           'CS':['CS',],
           'NE':['NE','SNE'],
           'SW':['SWF','SSWF'],
          }

  #load weather events table
  a=pd.read_csv('../data/weather_event_1980to2020.csv',header=0,parse_dates=[0])
  print(a.shape)
  yr_start=2001
  yr_end=2020
  weather=a[['yyyymmdd','CS','TYW','TC100','TC200','TC300','TC500','TC1000','FT','NE','SNE','SWF','SSWF']].copy()
  print(weather.columns)
  weather.fillna(0.0,inplace=True)
  weather['total']=weather.apply(lambda ser: ser.iloc[1:13].sum(),axis=1)
  weather['month']=weather.apply(lambda ser: ser.yyyymmdd.month,axis=1)
  weather['doy']=weather.apply(lambda ser: ser.yyyymmdd.dayofyear,axis=1)
  weather['year']=weather.apply(lambda ser: ser.yyyymmdd.year,axis=1)
  #get the JFMA+OND from yr_start to yr_end
  stime=pd.to_datetime('%d-01-01'%yr_start)
  etime=pd.to_datetime('%d-12-31'%yr_end)
  wx=weather[(weather.yyyymmdd>=stime)&(weather.yyyymmdd<=etime)]
  wx_warm_season=wx[wx.month.isin([5,6,7,8,9,10])].copy()
  for c in wx_warm_season.columns:
    print(c,wx_warm_season[c].unique())

  def getWeatherClass(ser):
    wr='LCD'
    for r in regimes.keys():
      cnt=np.sum([ser[c] for c in regimes[r]])
      if (cnt>0)&(wr=='LCD'):
        wr=r
    return wr
  wx_warm_season['regime']=wx_warm_season.apply(getWeatherClass,axis=1)

  final=wx_warm_season[['yyyymmdd','doy','regime']].rename(columns={'yyyymmdd':'date'})
  final['yyyymmdd']=final.apply(lambda ser: pd.to_datetime(ser.date).strftime('%Y%m%d'), axis=1)
  final.to_csv('../data/warm_season_weather_regimes.%d-%d.csv'%(yr_start,yr_end),index=False)
  final[final.regime=='LCD'][['yyyymmdd']].to_csv('../data/LCD_warm_season.%d-%d.csv'%(yr_start,yr_end),index=False,header=False)

    

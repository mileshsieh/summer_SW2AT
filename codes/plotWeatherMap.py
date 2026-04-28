import os,sys
#os.environ['PROJ_LIB'] = r'/home/mileshsieh/anaconda3/pkgs/proj4-5.2.0-h295c915_1001/share/proj'
#from mpl_toolkits.basemap import Basemap,cm
import matplotlib
#matplotlib.use('Agg')
matplotlib.rc('xtick',labelsize=25)
matplotlib.rc('ytick',labelsize=25)
from matplotlib import pyplot as plt
import numpy as np
import pandas as pd
import datetime
from netCDF4 import Dataset as netcdf       # netcdf4-python module
#from netCDF4 import num2date

pltCfg={'CWV':['Column Integreted Water Vapor (mm)','CWV(mm)',np.linspace(0.0,70.0,71,endpoint=True),'max'],
        'MSE':['Mosit Static Energy (K)''MSE/Cp (K)','MSE(K)',np.linspace(310,390,21,endpoint=True),'both'],
       }

Cp=1004.0
g=9.8
Lv=2264760.0
R=8.314
rho_w=997

def getData(fname,var):
  nc_f=fname
  nc_fid = netcdf(nc_f, 'r')
  varData=nc_fid.variables[var][:].data
  nc_fid.close()
  return varData

def getDimension(fname):
  nc_f=fname
  nc_fid = netcdf(nc_f, 'r')
  lon=nc_fid.variables['longitude'][:].data
  lat=nc_fid.variables['latitude'][:].data
  lev=nc_fid.variables['level'][:].data
  nc_fid.close()
  return lon,lat,lev

def plotOnMap(var,lat,lon,data,dateStr,hgt,u,v,step=7):
  lonLL=lon[0]
  lonUR=lon[-1]
  latLL=lat[0]
  latUR=lat[-1]
  #plot
  plt.close()
  fig = plt.figure(figsize=(16,20))
  ax = fig.add_axes([0.1,0.1,0.7,0.8])
  m = Basemap(llcrnrlon=lonLL,llcrnrlat=latLL,urcrnrlon=lonUR,urcrnrlat=latUR,
              projection='cyl',
              #resolution ='h')
              resolution ='i')
  # draw coastlines, state and country boundaries, edge of map.
  m.drawcoastlines(color='k')
  # draw parallels.
  parallels = np.arange(latLL,latUR+1,10.)
  m.drawparallels(parallels,labels=[1,0,1,0],fontsize=25)
  # draw meridians
  meridians = np.arange(lonLL,lonUR+1,10.)
  m.drawmeridians(meridians,labels=[0,0,0,1],fontsize=25)
  lons, lats = np.meshgrid(lon,lat)
  x, y = m(lons, lats) # compute map proj coordinates.
  # draw filled contours.
  cs = m.contourf(x,y,data,cmap='jet',levels=pltCfg[var][2],extend=pltCfg[var][3])
  #cs2 = m.contour(x,y,hgt,levels=np.arange(5600,6000,40),linewidths=[1.5,1.5,1.5,1.5,1.5,1.5,1.5,3.0,1.5,1.5],colors='k')
  cs2 = m.contour(x,y,hgt,colors='k')
  plt.clabel(cs2, inline=1, fmt='%.0f', fontsize=30)
  #draw wind
  q1=m.quiver(x[::step,::step],y[::step,::step],u[::step,::step],v[::step,::step],color='k',units='xy')

  # color bar of var
  cax_sprec=fig.add_axes([0.85, 0.13, 0.05, 0.7])
  cbar_lwp=plt.colorbar(cs, cax=cax_sprec,ticks=pltCfg[var][2][::10])
  cbar_lwp.set_label(pltCfg[var][1],fontsize=30)
  qk=ax.quiverkey(q1,0.87,0.87, 10, '10 m/s', labelpos='E',coordinates='figure',fontproperties={'size':30},zorder=6)
  # add title
  #ax.set_title(pltCfg[var][0],fontsize=30)
  #plt.suptitle(dateStr,fontsize=30)
  ax.set_title(dateStr,fontsize=50)
  ax.set_title('CWV\nH@500\nWind@850',loc='right',fontsize=30)
  
  plt.savefig('./synop/%s.png'%dateStr)
  return plt,ax

def plotPDF(data,bins,dateStr):
  plt.close()
  plt.figure(figsize=(20,16))
  total_cnt=data.shape[0]
  digitized = np.digitize(data, bins, right=True)
  bin_cnt = np.array([data[digitized == i].shape[0] for i in range(1, len(bins))])/total_cnt
  #thd=np.percentile(data,99)
  plt.close()
  plt.figure(figsize=(20,16))
  #plt.scatter((bins[1:]+bins[:-1])/2,bin_cnt,s=200,c=clr[case],label=case)
  plt.plot((bins[1:]+bins[:-1])/2,bin_cnt,'r-',lw='2',label=dateStr)

  plt.grid()
  plt.legend(loc=1,fontsize=30)
  #plt.yscale('log')
  plt.xlim(0,80)
  plt.ylim(0,0.1)
  plt.xlabel('CWV (mm)',fontsize=30)
  plt.ylabel('Frequency',fontsize=30)
  plt.title('PDF of CWV over sea (30S to 30N)',fontsize=40)
  plt.savefig('cwvOverSea.%s.pdf.png'%dateStr)
  return bin_cnt

def plot_p_profile(var,data,pres,dateStr):
  plt.close()
  plt.figure(figsize=(16,20))
  plt.plot(data,pres,'r-',lw='2',label=dateStr)
  plt.gca().invert_yaxis()
  plt.gca().set_yscale('log')
  plt.gca().set_yticks([1000,925,850,700,500,300,100])
  plt.gca().yaxis.set_minor_locator(plt.FixedLocator([]))
  plt.gca().get_yaxis().set_major_formatter(matplotlib.ticker.ScalarFormatter())
  plt.ylim(1000,100)
  plt.grid()
  plt.legend(loc=0,fontsize=30)
  plt.xlabel(var,fontsize=30)
  plt.ylabel('Pressure(hPa)',fontsize=30)
  plt.title('Composite of MSE over sea (30S to 30N)',fontsize=40)
  plt.savefig('%s.%s.png'%(var,dateStr))

  return

def drawSynoptic(dateStr,step=10):
  dTime=pd.to_datetime(dateStr)
  iday=dTime.dayofyear-1
  print('%s is %d day of year'%(dateStr,iday))
  lon,lat,lev=getDimension('/data/C.mileshsieh/ERA5_EAsia_00z/ERA5_EAsia_hourly_2019_00Z.nc')
  k850=np.where(lev>=850)[0][0]
  k500=np.where(lev>=500)[0][0]
  u850=getData('/data/C.mileshsieh/ERA5_EAsia_00z/ERA5_EAsia_hourly_%04d_00Z.nc'%dTime.year,'u')[iday,k850,:,:]
  v850=getData('/data/C.mileshsieh/ERA5_EAsia_00z/ERA5_EAsia_hourly_%04d_00Z.nc'%dTime.year,'v')[iday,k850,:,:]
  T=getData('/data/C.mileshsieh/ERA5_EAsia_00z/ERA5_EAsia_hourly_%04d_00Z.nc'%dTime.year,'t')[iday,:,:,:]
  qv=getData('/data/C.mileshsieh/ERA5_EAsia_00z/ERA5_EAsia_hourly_%04d_00Z.nc'%dTime.year,'q')[iday,:,:,:]
  Z=getData('/data/C.mileshsieh/ERA5_EAsia_00z/ERA5_EAsia_hourly_%04d_00Z.nc'%dTime.year,'z')[iday,:,:,:]
  h500=Z[k500,:,:]/g
  #calculate CWV
  cwv=np.sum(-qv[1:,:,:]*(lev[:-1]-lev[1:]).reshape((-1,1,1))*100.0/g/rho_w*1000.0,axis=0)
  plt,ax=plotOnMap('CWV',lat[::-1],lon,cwv[::-1,:],dateStr,h500[::-1,:],u850[::-1,:],v850[::-1,:]) 
  #draw map
  return u850,v850
  


if __name__ == "__main__":
  lon,lat,lev=getDimension('/data/C.mileshsieh/ERA5_EAsia_00z/ERA5_EAsia_hourly_2019_00Z.nc')
  for coord in [lon,lat,lev]:
    print(coord.shape,coord.max(),coord.min())
  nz=lev.shape[0]
  print(lev)
  #print(lon)
  #print(lat)
  k925=np.where(lev>=925)[0][0]
  k850=np.where(lev>=850)[0][0]
  #for yr in [2020,]:
  for yr in range(1980,2020):
    noWx=pd.read_csv('noWx.oct2apr.%04d.csv'%yr,header=0)
    dateList=noWx.yyyymmdd.values
    days=noWx.doy.values-1
    nday=days.shape[0]

    u850=getData('/data/C.mileshsieh/ERA5_EAsia_00z/ERA5_EAsia_hourly_%04d_00Z.nc'%yr,'u')[days,k850,:,:]
    v850=getData('/data/C.mileshsieh/ERA5_EAsia_00z/ERA5_EAsia_hourly_%04d_00Z.nc'%yr,'v')[days,k850,:,:]
    T=getData('/data/C.mileshsieh/ERA5_EAsia_00z/ERA5_EAsia_hourly_%04d_00Z.nc'%yr,'t')[days,:,:,:]
    qv=getData('/data/C.mileshsieh/ERA5_EAsia_00z/ERA5_EAsia_hourly_%04d_00Z.nc'%yr,'q')[days,:,:,:]
    Z=getData('/data/C.mileshsieh/ERA5_EAsia_00z/ERA5_EAsia_hourly_%04d_00Z.nc'%yr,'z')[days,:,:,:]
    h925=Z[:,k925,:,:]/g
    #calculate CWV
    cwv=np.sum(-qv[:,1:,:,:]*((lev[:-1]-lev[1:]).reshape((1,-1,1,1)))*100.0/g/rho_w*1000.0,axis=1)
    
    for iday in range(nday):
    #for iday in range(1):
      dateStr=dateList[iday]
      print(iday,dateStr)
      plotOnMap('CWV',lat[::-1],lon,cwv[iday,::-1,:],dateStr,h925[iday,::-1,:],u850[iday,::-1,:],v850[iday,::-1,:])
      


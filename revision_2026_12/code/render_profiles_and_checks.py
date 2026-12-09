"""Restyle saved entropy/DST figures and display all-country solar associations."""
from pathlib import Path
import argparse
import hashlib
import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from matplotlib.ticker import MaxNLocator
from PIL import Image
from scipy.stats import zscore
from figure_style import apply, clean, save, panel_label, BLUE, RED, GRAY
from solar_correlations import calculate as calculate_solar

COUNTRIES=['United States','India','United Kingdom','Canada']
SHORT=['US','India','UK','Canada']
GREEN='#3D8E62'

def read(path):
    return pd.read_csv(path, float_precision='round_trip')

def solar(ax, data, country):
    q=data.loc[data.country.eq(country)].sort_values('month')
    for name,marker,color in [('sunrise','^',GREEN),('sunset','v',RED)]:
        ax.errorbar(q[name+'_mean'],q.month,xerr=q[name+'_std'].fillna(0),
                    fmt=marker,ms=3,color=color,ecolor='white',elinewidth=.75,
                    markeredgewidth=0,zorder=4)

def title(ax, text):
    ax.set_title(text,fontsize=9,pad=7)

def colorbar_label(cb, text):
    cb.ax.tick_params(labelsize=7, pad=2, length=3)
    cb.set_label(text,fontsize=8)
    cb.ax.yaxis.set_label_coords(5.0,.5)

def cosinor(hour, values):
    w=2*np.pi/24
    x=np.asarray(hour)
    beta=np.linalg.lstsq(np.c_[np.ones(len(x)),np.cos(w*x),np.sin(w*x)],values,rcond=None)[0]
    fine=np.linspace(0,23,250)
    return fine,np.c_[np.ones(len(fine)),np.cos(w*fine),np.sin(w*fine)]@beta

def figure1(data,assets,out):
    q=read(data/'core/local_hour.csv')
    fig=plt.figure(figsize=(175/25.4,178/25.4))
    map_ax=fig.add_axes([.015,.305,.97,.66])
    map_ax.imshow(Image.open(assets/'Figure_1_map_unchanged.png'),interpolation='none')
    map_ax.axis('off')
    fig.text(.018,.97,'A',fontsize=12,fontweight='bold')
    grid=fig.add_gridspec(1,4,left=.095,right=.975,bottom=.09,top=.265,wspace=.47)
    for i,(country,short) in enumerate(zip(COUNTRIES,SHORT)):
        ax=fig.add_subplot(grid[0,i]);p=q.loc[q.country.eq(country)].sort_values('hour')
        x,y=cosinor(p.hour,p.local_mean)
        ax.plot(x,y,color=RED,lw=1.75)
        ax.errorbar(p.hour,p.local_mean,yerr=np.array([p.local_mean-p.ci_low,p.ci_high-p.local_mean]),
                    fmt='o',ms=2.8,color=BLUE,elinewidth=1.1,capsize=1.3)
        ax.set(xlim=(-.5,24),xticks=[0,6,12,18,24],xlabel='Local time (h)')
        title(ax,short);clean(ax)
        if i==0:ax.set_ylabel('Local semantic entropy');panel_label(ax,'B',x=-.45,y=1.23)
    save(fig,out,'Figure_1')
    q.to_csv(out/'Figure_1_plot_data.csv',index=False)

def figure2(data,out):
    monthly=read(data/'core/local_month_hour.csv');sun=read(data/'core/sun_month.csv')
    hourly=read(data/'dst/dst_hourly.csv');daily=read(data/'dst/dst_daily_phase.csv')
    fig=plt.figure(figsize=(175/25.4,235/25.4))
    top=fig.add_gridspec(1,4,left=.095,right=.89,bottom=.79,top=.94,wspace=.32)
    for i,(country,short) in enumerate(zip(COUNTRIES,SHORT)):
        ax=fig.add_subplot(top[0,i])
        matrix=monthly.loc[monthly.country.eq(country)].pivot(index='month',columns='hour',values='local_mean').reindex(index=range(1,13),columns=range(24))
        image=ax.imshow(matrix,aspect='auto',interpolation='none',rasterized=True,cmap='cividis',
                        extent=(-.5,23.5,12.5,.5),vmin=monthly.local_mean.min(),vmax=monthly.local_mean.max())
        solar(ax,sun,country);ax.set(xticks=[0,6,12,18],yticks=[1,6,12])
        title(ax,short);panel_label(ax,chr(65+i),x=-.25,y=1.18)
        if i==0:ax.set_ylabel('Month')
    fig.text(.5,.75,'Local time (h)',ha='center')
    cb=fig.colorbar(image,cax=fig.add_axes([.91,.79,.013,.15]));colorbar_label(cb,'Local semantic entropy')
    statistics,solar_points=calculate_solar(data,out.parent/'solar_analysis')
    mid=fig.add_gridspec(1,4,left=.105,right=.96,bottom=.545,top=.68,wspace=.42)
    display_audit=[]
    for i,(country,short) in enumerate(zip(COUNTRIES,SHORT)):
        ax=fig.add_subplot(mid[0,i])
        ax.axhline(0,color=GRAY,lw=.65,alpha=.6);ax.axvline(0,color=GRAY,lw=.65,alpha=.6)
        country_points=solar_points.loc[solar_points.country.eq(country)&solar_points.plotted_matched_pair]
        x_values=country_points.delta_solar_h.to_numpy()
        y_values=country_points.delta_extremum_h.to_numpy()
        x_range=float(np.ptp(x_values));y_range=float(np.ptp(y_values))
        x_pad=max(.10,.12*x_range)
        y_pad=max(.25,.12*y_range)
        annotation_space=max(.8,.42*y_range)
        ax.set_xlim(float(x_values.min()-x_pad),float(x_values.max()+x_pad))
        ax.set_ylim(float(y_values.min()-y_pad),float(y_values.max()+annotation_space))
        ax.xaxis.set_major_locator(MaxNLocator(3))
        ax.yaxis.set_major_locator(MaxNLocator(3))
        for j,(predictor,response,marker,color) in enumerate([('sunrise','peak','o',GREEN),('sunset','trough','^',RED)]):
            p=solar_points.loc[solar_points.country.eq(country)&solar_points.solar.eq(predictor)&solar_points.response.eq(response)].sort_values('month')
            x=p.delta_solar_h.to_numpy();y=p.delta_extremum_h.to_numpy()
            ax.scatter(x,y,s=14,marker=marker,color=color,zorder=3)
            fine=np.linspace(x.min(),x.max(),100)
            ax.plot(fine,np.polyval(np.polyfit(x,y,1),fine),color=color,lw=1.75)
            row=statistics.loc[statistics.country.eq(country)&statistics.solar.eq(predictor)&statistics.response.eq(response)].iloc[0]
            significant=bool(np.isfinite(row.p_nominal_unwrapped) and row.p_nominal_unwrapped<.05)
            if np.isfinite(row.r_unwrapped):
                text=f'r = {row.r_unwrapped:.2f}'
                if significant:
                    text+='*'
            else:
                text='r undefined'
            ax.text(.97,.95-j*.14,text,color=color,ha='right',va='top',transform=ax.transAxes,
                    fontsize=8,fontweight='bold' if significant else 'normal')
        title(ax,short);panel_label(ax,chr(69+i),x=-.26,y=1.22);clean(ax)
        if i==0:ax.set_ylabel('Extremum deviation (h)')
        display_audit.append(dict(country=country,panel=chr(69+i),
            x_limits_h=list(ax.get_xlim()),y_limits_h=list(ax.get_ylim()),
            points=len(country_points)))
    fig.legend(handles=[Line2D([],[],color=GREEN,marker='o',lw=1.75,ms=3,label='Sunrise–peak'),Line2D([],[],color=RED,marker='^',lw=1.75,ms=3,label='Sunset–trough')],loc='center',bbox_to_anchor=(.535,.723),ncol=2,frameon=False,fontsize=8)
    fig.text(.53,.49,'Solar timing deviation (h)',ha='center')
    fig.text(.53,.466,'* Nominal P < 0.05; no association passes FDR correction.',ha='center',fontsize=7)
    heat=fig.add_gridspec(1,4,left=.095,right=.89,bottom=.247,top=.428,wspace=.32)
    events=[('US/Canada','US/Canada'),('UK','UK'),('India-March10','India (10 March)'),('India-March31','India (31 March)')]
    cmap=plt.get_cmap('viridis').copy();cmap.set_bad('#CED2D6')
    for i,(key,name) in enumerate(events):
        ax=fig.add_subplot(heat[0,i])
        q=hourly.loc[hourly.series.eq(key)&hourly.event_day.between(-30,30)]
        matrix=q.pivot(index='event_day',columns='local_hour_event',values='fit_mean').reindex(index=range(-30,31),columns=range(24))
        image=ax.imshow(matrix,aspect='auto',interpolation='none',rasterized=True,cmap=cmap,
                        extent=(-.5,23.5,30.5,-30.5),vmin=hourly.fit_mean.min(),vmax=hourly.fit_mean.max())
        p=daily.loc[daily.series.eq(key)].sort_values('event_day');weak=p.phase_weak.to_numpy(bool)
        h=(p.phase_h.to_numpy()+.5)%24-.5
        ax.scatter(h[~weak],p.event_day.to_numpy()[~weak],s=6,facecolor='white',edgecolor='#30343B',lw=.4,zorder=4)
        ax.scatter(h[weak],p.event_day.to_numpy()[weak],s=11,facecolor='none',edgecolor='white',lw=.8,zorder=4)
        ax.axhline(0,color='white',lw=1.1,ls='--')
        transition=pd.Timestamp(p.transition_date.iloc[0])
        for day in range(-30,31):
            if (transition+pd.Timedelta(days=day)).day==1:ax.axhline(day-.5,color='white',lw=.8,ls=':',alpha=.75)
        ax.set(xticks=[0,6,12,18],yticks=[-30,0,30]);title(ax,name)
        panel_label(ax,chr(73+i),x=-.25,y=1.18)
        if i==0:ax.set_ylabel('Days from transition')
    fig.text(.5,.205,'Civil time (h)',ha='center')
    cb=fig.colorbar(image,cax=fig.add_axes([.91,.247,.013,.181]));colorbar_label(cb,'Local semantic entropy')
    low=fig.add_gridspec(1,2,left=.12,right=.95,bottom=.067,top=.15,wspace=.4)
    for i,event in enumerate(['US/Canada','UK']):
        ax=fig.add_subplot(low[0,i]);p=daily.loc[daily.event.eq(event)&daily.cohort.eq('DST')].sort_values('event_day')
        control=daily.loc[daily.event.eq(event)&daily.cohort.eq('India')].sort_values('event_day');ok=p.delta_phase_reliable.to_numpy(bool)
        ax.axhline(0,color=GRAY,lw=1.1);ax.axhline(1,color=RED,lw=1.1,ls=':');ax.axvline(0,color='#30343B',lw=1.1,ls='--')
        ax.scatter(control.event_day,control.delta_phase_descriptive_h,s=10,marker='s',facecolor='none',edgecolor=GRAY,lw=.7)
        ax.scatter(p.event_day.to_numpy()[ok],p.delta_phase_descriptive_h.to_numpy()[ok],s=9,color=BLUE)
        ax.scatter(p.event_day.to_numpy()[~ok],p.delta_phase_descriptive_h.to_numpy()[~ok],s=12,facecolor='none',edgecolor=BLUE,lw=.8)
        ax.set(xlim=(-31,31),xticks=[-30,-15,0,15,30],ylim=(-12.4,12.4),yticks=[-12,0,12])
        title(ax,event);panel_label(ax,chr(77+i),x=-.14,y=1.36);clean(ax)
        if i==0:ax.set_ylabel('Δphase (h)')
    fig.text(.53,.018,'Days from transition',ha='center')
    save(fig,out,'Figure_2')
    solar_points.loc[solar_points.plotted_matched_pair].to_csv(out/'Figure_2_solar_plot_data.csv',index=False)
    (out/'Figure_2_display.json').write_text(json.dumps(dict(
        country_specific_limits=display_audit,
        significance_marker='* = nominal Pearson P < 0.05; none passes BH FDR',
        plotted_values_reselected=False),indent=2),encoding='utf-8')

def figure7(data,out):
    source=data/'estimator_checks'
    glob=read(source/'annual_global_hourly.csv');kl=read(source/'annual_legacy_KL_hourly.csv')
    phase=read(source/'five_day_phase.csv')
    fig=plt.figure(figsize=(175/25.4,190/25.4))
    grids=[fig.add_gridspec(1,4,left=.105,right=.975,bottom=lo,top=hi,wspace=.5)
           for lo,hi in [(.752,.93),(.435,.613),(.12,.298)]]
    audit=[]
    for i,(country,short) in enumerate(zip(COUNTRIES,SHORT)):
        ax=fig.add_subplot(grids[0][0,i]);q=glob.loc[glob.country.eq(country)].sort_values('hour')
        center=float(q.global_mean.mean());x=q.hour.to_numpy()
        ax.fill_between(x,q.null_low-center,q.null_high-center,color=GRAY,alpha=.2,lw=0)
        ax.plot(x,q.null_mean-center,color=GRAY,lw=1.4,ls='--')
        ax.fill_between(x,q.subsample_low-center,q.subsample_high-center,color=BLUE,alpha=.15,lw=0)
        ax.plot(x,q.global_mean-center,'o-',color=BLUE,lw=1.75,ms=2.8)
        ax.set(xticks=[0,6,12,18,24],xlim=(-.5,24));title(ax,short);panel_label(ax,chr(65+i),x=-.3,y=1.2);clean(ax)
        ax.text(1.0,1.1,'**',ha='right',va='bottom',transform=ax.transAxes,fontweight='bold',fontsize=10)
        if i==0:ax.set_ylabel('Global score (nats)')
        audit.extend(dict(panel=chr(65+i),country=country,hour=int(r.hour),plotted_observed=float(r.global_mean-center),plotted_null_mean=float(r.null_mean-center),subtracted_constant=center) for r in q.itertuples())
        ax=fig.add_subplot(grids[1][0,i]);q=kl.loc[kl.country.eq(country)&kl.metric.eq('kl_mle')].sort_values('hour')
        ax.fill_between(x,q.null_low-q.null_mean,q.null_high-q.null_mean,color=GRAY,alpha=.2,lw=0)
        ax.axhline(0,color=GRAY,ls='--',lw=1.4);ax.plot(x,q.null_centered_mean,'o-',color=BLUE,lw=1.75,ms=2.8)
        ax.set(xticks=[0,6,12,18,24],xlim=(-.5,24));panel_label(ax,chr(69+i),x=-.3,y=1.2);clean(ax)
        ax.text(1.0,1.1,'**',ha='right',va='bottom',transform=ax.transAxes,fontweight='bold',fontsize=10)
        if i==0:ax.set_ylabel('Local KL score\n(observed − shuffle)')
        audit.extend(dict(panel=chr(69+i),country=country,hour=int(r.hour),plotted_observed=float(r.null_centered_mean),plotted_null_mean=0,subtracted_constant=float(r.null_mean)) for r in q.itertuples())
    for i,(series,name) in enumerate([('US/Canada','US/Canada'),('UK','UK'),('India-March10','India (10 March)'),('India-March31','India (31 March)')]):
        ax=fig.add_subplot(grids[2][0,i]);q=phase.loc[phase.series.eq(series)&phase.scheme.eq('nonoverlap')].sort_values('center_day')
        color=BLUE if i<2 else GRAY
        ax.axhline(0,color=GRAY,lw=1.1);ax.axhline(1,color=RED,lw=1.1,ls=':');ax.axvline(0,color='#30343B',lw=1.1,ls='--')
        for r in q.itertuples():
            ax.plot([r.window_start-.5,r.window_end+.5],[r.delta_phase_descriptive_h]*2,color=color,lw=1.1,alpha=.9 if r.delta_phase_reliable else .4)
            if r.delta_phase_reliable:
                for shift in [-24,0,24]:
                    lo,hi=max(-12,r.delta_ci_low_h+shift),min(12,r.delta_ci_high_h+shift)
                    if lo<=hi:ax.plot([r.center_day]*2,[lo,hi],color=color,lw=1.1)
        ok=q.delta_phase_reliable.to_numpy(bool)
        ax.scatter(q.center_day.to_numpy()[ok],q.delta_phase_descriptive_h.to_numpy()[ok],s=16,c=color,edgecolor='white',lw=.45,zorder=5)
        ax.scatter(q.center_day.to_numpy()[~ok],q.delta_phase_descriptive_h.to_numpy()[~ok],s=16,facecolor='white',edgecolor=color,lw=.85,alpha=.65,zorder=4)
        title(ax,name);panel_label(ax,chr(73+i),x=-.3,y=1.2)
        ax.set(xlim=(-31,31),ylim=(-12.4,12.4),xticks=[-30,0,30],yticks=[-12,0,12]);clean(ax)
        if i==0:ax.set_ylabel('Δacrophase (h)')
    fig.text(.54,.69,'Local time (h)',ha='center')
    fig.text(.54,.373,'Local time (h)',ha='center')
    fig.text(.54,.058,'Days from transition',ha='center')
    save(fig,out,'Figure_7')
    pd.DataFrame(audit).to_csv(out/'Figure_7_plot_values.csv',index=False)

def supplementary(data,assets,out):
    g=read(data/'core/global_month_hour.csv');sun=read(data/'core/sun_month.csv')
    fig=plt.figure(figsize=(175/25.4,112/25.4))
    grid=fig.add_gridspec(2,4,left=.095,right=.89,bottom=.15,top=.9,wspace=.32,hspace=.65)
    rows=[]
    for i,(country,short) in enumerate(zip(COUNTRIES,SHORT)):
        q=g.loc[g.loc_country.eq(country)]
        entropy=q.pivot(index='month',columns='local_hour',values='global_entropy').reindex(index=range(1,13),columns=range(24))
        counts=q.pivot(index='month',columns='local_hour',values='n_posts').reindex(index=range(1,13),columns=range(24))
        z=zscore(entropy.to_numpy(),axis=0,nan_policy='omit');percent=100*counts.to_numpy()/counts.to_numpy().max()
        for j,(matrix,cmap,limits) in enumerate([(z,'Reds',(-3,3)),(percent,'gray_r',(0,100))]):
            ax=fig.add_subplot(grid[j,i]);im=ax.imshow(matrix,aspect='auto',interpolation='none',rasterized=True,cmap=cmap,vmin=limits[0],vmax=limits[1],extent=(-.5,23.5,12.5,.5))
            solar(ax,sun,country);ax.set(xticks=[0,6,12,18],yticks=[1,6,12])
            if j==0:title(ax,short)
            if i==0:ax.set_ylabel('Month');panel_label(ax,'A' if j==0 else 'B',x=-.55,y=1.15)
            if i==3:
                box=ax.get_position();cb=fig.colorbar(im,cax=fig.add_axes([.91,box.y0,.013,box.height]));colorbar_label(cb,'Global semantic entropy (z)' if j==0 else 'Posts (% maximum)')
        for month in range(1,13):
            for h in range(24):rows.append(dict(country=country,month=month,hour=h,global_entropy=float(entropy.loc[month,h]),z_global_entropy=float(z[month-1,h]),n_posts=int(counts.loc[month,h]),posts_percent=float(percent[month-1,h])))
    fig.text(.5,.525,'Local time (h)',ha='center');fig.text(.5,.055,'Local time (h)',ha='center')
    save(fig,out,'Figure_S3');pd.DataFrame(rows).to_csv(out/'Figure_S3_plot_data.csv',index=False)
    image=Image.open(assets/'Figure_S2.png')
    fig=plt.figure(figsize=(175/25.4,(175*image.height/image.width)/25.4));ax=fig.add_axes([0,0,1,1]);ax.imshow(image,interpolation='none');ax.axis('off');save(fig,out,'Figure_S2')

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[1]);a=p.parse_args()
    apply();data=a.root/'source_data';assets=a.root/'source_assets';out=a.root/'Figures'
    figure1(data,assets,out);figure2(data,out);figure7(data,out);supplementary(data,assets,out)
    print('Rendered Figures 1, 2, 7, S2 and S3.')

if __name__=='__main__':main()

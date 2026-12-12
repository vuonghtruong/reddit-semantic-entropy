"""Restyle saved Figures 3–6, preserving observations and summary calculations."""
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator, LogLocator, NullFormatter
import numpy as np
import pandas as pd
from scipy.stats import linregress, zscore, pearsonr
from PIL import Image

from figure_style import apply, clean, save, panel_label, BLUE, RED, GRAY, ORANGE

COUNTRIES = ['United States', 'India', 'United Kingdom', 'Canada']
NAMES = ['US', 'India', 'UK', 'Canada']
W = 2 * np.pi / 24
GREEN = '#3D8E62'


def read(path):
    return pd.read_csv(path, float_precision='round_trip')


def solar(ax, table, country):
    q = table.loc[table.country.eq(country)].sort_values('month')
    for name, marker, color in [('sunrise', '^', GREEN), ('sunset', 'v', RED)]:
        ax.errorbar(q[name + '_mean'], q.month, xerr=q[name + '_std'].fillna(0),
                    fmt=marker, ms=3.1, color=color, ecolor='white',
                    elinewidth=.8, markeredgewidth=0, zorder=3)


def regression(ax, x, y, linecolor=RED, pointcolor=BLUE, pointsize=6):
    ax.scatter(x, y, s=pointsize, color=pointcolor, alpha=.62, linewidths=0, rasterized=True)
    fine = np.linspace(np.min(x), np.max(x), 100)
    ax.plot(fine, np.polyval(np.polyfit(x, y, 1), fine), color=linecolor, lw=1.75)
    clean(ax)


def figure3(inputs, output):
    apply()
    monthly, sun = read(inputs/'core/local_month_hour.csv'), read(inputs/'core/sun_month.csv')
    fig = plt.figure(figsize=(175/25.4, 108/25.4))
    grid = fig.add_gridspec(2, 4, left=.105, right=.875, bottom=.135, top=.90,
                            hspace=.66, wspace=.27, height_ratios=[1, 1.05])
    correlations = []
    for i, country in enumerate(COUNTRIES):
        q = monthly.loc[monthly.country.eq(country)]
        values = q.pivot(index='month', columns='hour', values='sentiment_mean').reindex(index=range(1,13), columns=range(24))
        ax = fig.add_subplot(grid[0,i])
        im = ax.imshow(values, origin='upper', aspect='auto', interpolation='none', rasterized=True,
                       extent=(-.5,23.5,12.5,.5), cmap='plasma', vmin=-.05, vmax=.27)
        solar(ax,sun,country)
        ax.set(xticks=[0,6,12,18], yticks=[1,6,12], xlabel='Local time (h)')
        ax.set_title(NAMES[i], pad=5)
        if i == 0: ax.set_ylabel('Month')
        else: ax.set_yticklabels([])
        clean(ax)
        for spine in ax.spines.values():
            spine.set_visible(True)
            spine.set_linewidth(1.6)
        x = q.pivot(index='month',columns='hour',values='local_mean').reindex(index=range(1,13),columns=range(24)).to_numpy().ravel()
        y = values.to_numpy().ravel()
        mask = np.isfinite(x) & np.isfinite(y)
        x,y = x[mask],y[mask]
        ax = fig.add_subplot(grid[1,i])
        regression(ax,x,y)
        r = float(np.corrcoef(x,y)[0,1])
        ax.text(.04,.94,f'$r$ = {r:.2f}***',transform=ax.transAxes,va='top',fontsize=8)
        ax.set(xlim=(monthly.local_mean.min()-.02,monthly.local_mean.max()+.02),
               ylim=(monthly.sentiment_mean.min()-.02,monthly.sentiment_mean.max()+.02),
               xlabel='Local semantic entropy')
        ax.xaxis.set_major_locator(MaxNLocator(3))
        ax.yaxis.set_major_locator(MaxNLocator(4))
        if i == 0: ax.set_ylabel('Sentiment')
        else: ax.set_yticklabels([])
        correlations.append(dict(country=country,r=r,p_nominal=float(pearsonr(x,y).pvalue),n=len(x)))
    cb = fig.colorbar(im,cax=fig.add_axes([.90,.595,.013,.305]),ticks=[-.05,.05,.15,.25])
    cb.set_label('Sentiment')
    fig.text(.022,.94,'A',fontweight='bold',fontsize=12)
    fig.text(.022,.46,'B',fontweight='bold',fontsize=12)
    save(fig,output,'Figure_3')
    return pd.DataFrame(correlations)


def figure4(inputs, output):
    apply()
    uk=read(inputs/'core/uk_sentiment_hour.csv')
    pos=pd.read_csv(inputs/'core/extracted_posemo.csv')
    sad=pd.read_csv(inputs/'core/extracted_sadness.csv')
    profile=uk[['hour','semantic_entropy']].merge(pos[['hour','SD']].rename(columns={'SD':'posemo_SD'}),on='hour').merge(sad[['hour','SD']].rename(columns={'SD':'sadness_SD'}),on='hour')
    fig=plt.figure(figsize=(175/25.4,67/25.4))
    row=fig.add_gridspec(1,3,left=.095,right=.965,bottom=.24,top=.78,
                         width_ratios=[1.6,1,1],wspace=.70)
    ax=fig.add_subplot(row[0,0]); twin=ax.twinx()
    ax.plot(profile.hour,profile.semantic_entropy,color='black',lw=1.8)
    twin.plot(profile.hour,profile.posemo_SD,color='#A85C57',ls='--',lw=1.75)
    twin.plot(profile.hour,profile.sadness_SD,color='#426884',ls=':',lw=1.9)
    ax.set(xlim=(0,24),xticks=[0,6,12,18,24],ylabel='Local semantic entropy',xlabel='Local time (h)')
    twin.set_ylabel('Word usage SD',labelpad=7)
    ax.yaxis.set_major_locator(MaxNLocator(4));twin.yaxis.set_major_locator(MaxNLocator(4))
    clean(ax);twin.spines['top'].set_visible(False);twin.spines['left'].set_visible(False)
    twin.spines['right'].set_linewidth(1.6);twin.tick_params(width=1.35,length=3.8)
    panel_label(ax,'A',x=-.20,y=1.16)
    records=[]
    for i,(name,table,line) in enumerate([('Posemo',pos,'#A85C57'),('Sadness',sad,'#426884')]):
        q=uk.merge(table[['hour','mean_usage']],on='hour',validate='one_to_one').sort_values('hour')
        x,y=q.mean_usage.to_numpy(),q.sentiment_mean.to_numpy()
        ax=fig.add_subplot(row[0,i+1]);regression(ax,x,y,linecolor=line,pointcolor='#333333',pointsize=13)
        r=float(np.corrcoef(x,y)[0,1]);suffix='**' if i==0 else ' n.s.'
        ax.text(.02,1.03,f'$r$ = {r:.2f}{suffix}',transform=ax.transAxes,va='bottom',fontsize=8)
        ax.set(xlabel=f'{name} usage',ylim=(uk.sentiment_mean.min()-.008,uk.sentiment_mean.max()+.008))
        ax.xaxis.set_major_locator(MaxNLocator(3));ax.yaxis.set_major_locator(MaxNLocator(3))
        if i==1:
            ax.set_ylabel('Sentiment',labelpad=7)
            ax.yaxis.set_label_position('right')
        panel_label(ax,chr(66+i),x=-.30,y=1.16)
        records.append(dict(comparison=f'Sentiment vs {name} mean',r=r,p_nominal=float(pearsonr(x,y).pvalue),n=len(x)))
    save(fig,output,'Figure_4')
    for column in ['posemo_SD','sadness_SD']:
        r,p=pearsonr(profile.semantic_entropy,profile[column])
        records.append(dict(comparison=f'Local entropy vs {column}',r=r,p_nominal=p,n=len(profile)))
    return pd.DataFrame(records)


def global_values(table):
    hourly,ordered,fits=[],[],[]
    for country in COUNTRIES:
        sub=table.loc[table.loc_country.eq(country)]
        h=sub.groupby('local_hour').global_entropy.mean().reindex(range(24))
        n=sub.groupby('local_hour').n_posts.sum().reindex(range(24))
        mask=h.notna() & n.notna();t=h.index.to_numpy()[mask];y=zscore(h.to_numpy()[mask])
        beta=np.linalg.lstsq(np.c_[np.ones(len(t)),np.cos(W*t),np.sin(W*t)],y,rcond=None)[0]
        hourly.extend(dict(country=country,hour=int(hour),global_entropy=float(value),z=float(z),count=int(count)) for hour,value,z,count in zip(t,h.to_numpy()[mask],y,n.to_numpy()[mask]))
        e=sub.groupby(['month','local_hour']).global_entropy.mean().unstack().reindex(index=range(1,13),columns=range(24)).to_numpy().ravel()
        counts=sub.groupby(['month','local_hour']).n_posts.sum().unstack().reindex(index=range(1,13),columns=range(24)).to_numpy().ravel()
        valid=np.isfinite(counts)&np.isfinite(e)&(counts>0);x,e=counts[valid],-e[valid]
        order=np.argsort(x);x,e=x[order],e[order]
        cumulative,gradient=np.cumsum(x),np.gradient(np.cumsum(e),np.cumsum(x));split=len(gradient)//7
        early=linregress(np.log10(cumulative[:split]),np.log10(gradient[:split]))
        late=linregress(np.log10(cumulative[split:]),np.log10(gradient[split:]))
        ordered.extend(dict(country=country,index=int(i),cumulative=int(c),gradient=float(g),early=i<split) for i,(c,g) in enumerate(zip(cumulative,gradient)))
        fits.append(dict(country=country,beta=beta.tolist(),early=[float(early.slope),float(early.intercept)],late=[float(late.slope),float(late.intercept)]))
    return pd.DataFrame(hourly),pd.DataFrame(ordered),fits


def figure5(inputs,output):
    apply()
    hourly,_,corrected=global_values(read(inputs/'core/global_month_hour.csv'))
    _,ordered,legacy=global_values(read(inputs/'core/legacy_global_month_hour.csv'))
    fig=plt.figure(figsize=(175/25.4,105/25.4))
    grid=fig.add_gridspec(2,4,left=.105,right=.91,bottom=.135,top=.90,hspace=.66,wspace=.60)
    fine=np.linspace(0,24,300)
    limits=(min(-4,float(hourly.z.min())-.2),max(1.65,float(hourly.z.max())+.2))
    for i,country in enumerate(COUNTRIES):
        q=hourly.loc[hourly.country.eq(country)].sort_values('hour')
        ax=fig.add_subplot(grid[0,i]);twin=ax.twinx()
        twin.bar(q.hour,q['count']/1e4,width=.8,color='#B9BDC3',alpha=.58,lw=0)
        twin.set_ylim(0,(q['count']/1e4).max()*1.12);twin.yaxis.set_major_locator(MaxNLocator(3))
        twin.tick_params(axis='y',colors='#858585',labelsize=7,pad=2,width=1.1,length=3)
        twin.spines['top'].set_visible(False);twin.spines['right'].set_color('#B9BDC3')
        twin.spines['right'].set_linewidth(1.1)
        ax.set_zorder(2);ax.patch.set_visible(False)
        beta=np.array(corrected[i]['beta']);ax.plot(fine,beta[0]+beta[1]*np.cos(W*fine)+beta[2]*np.sin(W*fine),color='#CC3156',lw=1.75)
        ax.scatter(q.hour,q.z,s=9,color='#CC3156',lw=0)
        ax.set(xlim=(-.5,24),ylim=limits,xticks=[0,6,12,18,24],xlabel='Local time (h)')
        ax.set_title(NAMES[i],pad=5);ax.yaxis.set_major_locator(MaxNLocator(3))
        if i==0:ax.set_ylabel('Global semantic entropy (z)',color='#CC3156')
        clean(ax)
        ax=fig.add_subplot(grid[1,i]);q=ordered.loc[ordered.country.eq(country)]
        ax.plot(q.cumulative,q.gradient,color='#282D33',lw=1.75)
        for key,color in [('early','#2E7E57'),('late','#D8852B')]:
            part=q.loc[q.early.eq(key=='early')];slope,intercept=legacy[i][key]
            ax.plot(part.cumulative,10**intercept*part.cumulative**slope,ls='--',color=color,lw=1.75)
        ax.set(xscale='log',yscale='log',xlabel='Cumulative submissions')
        ax.xaxis.set_major_locator(LogLocator(base=10,numticks=3));ax.yaxis.set_major_locator(LogLocator(base=10,numticks=3))
        ax.xaxis.set_minor_formatter(NullFormatter());ax.yaxis.set_minor_formatter(NullFormatter());ax.minorticks_off()
        if i==0:ax.set_ylabel('Gradient of summed\npool scores')
        clean(ax)
    fig.text(.022,.95,'A',fontsize=12,fontweight='bold');fig.text(.022,.46,'B',fontsize=12,fontweight='bold')
    fig.text(.987,.73,'Posts (×10⁴)',ha='center',va='center',rotation=90,fontsize=8,color='#858585')
    save(fig,output,'Figure_5')
    return pd.DataFrame([dict(country=r['country'],first_41_slope=r['early'][0],remaining_247_slope=r['late'][0]) for r in legacy])


def cluster_values(inputs):
    with np.load(inputs/'assets/cluster_hour_counts.npz',allow_pickle=False) as counts:
        hourly=counts['hourly'].astype(np.int64)
    sizes=hourly.sum(axis=0);bins=np.logspace(np.log10(sizes.min()),np.log10(sizes.max()),40)
    histogram,edges=np.histogram(sizes,bins=bins);centers=(edges[:-1]+edges[1:])/2
    positive=histogram>0;slope=np.polyfit(np.log10(centers[positive]),np.log10(histogram[positive]),1)[0]
    return hourly,sizes,histogram,centers,slope


def figure6(inputs,output):
    apply()
    hourly,sizes,histogram,centers,slope=cluster_values(inputs)
    fig=plt.figure(figsize=(175/25.4,100/25.4))
    top=fig.add_gridspec(1,6,left=.04,right=.98,bottom=.59,top=.91,wspace=.08)
    for i,hour in enumerate(range(0,24,4)):
        ax=fig.add_subplot(top[0,i])
        ax.imshow(Image.open(inputs/'assets'/f'cluster_scatter_{hour:02d}.png'),interpolation='none',rasterized=True)
        ax.set(xticks=[],yticks=[])
        ax.set_aspect('equal',adjustable='box');ax.set_title(f'{hour} h',pad=4)
        for spine in ax.spines.values():spine.set_visible(False)
    bottom=fig.add_gridspec(1,2,left=.115,right=.97,bottom=.15,top=.43,wspace=.43)
    ax=fig.add_subplot(bottom[0,0]);positive=histogram>0
    ax.loglog(centers[positive],histogram[positive],'o',ms=3.4,color='#2679a6',mec='white',mew=.35)
    ax.set(xlabel='Cluster size (submissions)',ylabel='Clusters')
    ax.xaxis.set_major_locator(LogLocator(base=10,numticks=4));ax.yaxis.set_major_locator(LogLocator(base=10,numticks=4))
    ax.minorticks_off();clean(ax);panel_label(ax,'B',x=-.20,y=1.13)
    ax=fig.add_subplot(bottom[0,1]);ordered=np.argsort(-sizes,kind='stable');cumulative=np.cumsum(hourly[:,ordered],axis=0)
    ax.plot(np.arange(24),cumulative,color='black',alpha=.15,lw=.55,rasterized=True)
    ax.set(xlim=(-.4,23.4),ylim=(0,float(sizes.max())*1.055),xticks=[0,6,12,18,23],xlabel='Local time (h)',ylabel='Cumulative submissions')
    ax.yaxis.set_major_locator(MaxNLocator(4,integer=True));clean(ax);panel_label(ax,'C',x=-.24,y=1.13)
    fig.text(.02,.95,'A',fontsize=12,fontweight='bold')
    save(fig,output,'Figure_6')
    return pd.DataFrame([dict(n_clusters=len(sizes),assigned_posts=int(sizes.sum()),log_bin_slope=float(slope))])

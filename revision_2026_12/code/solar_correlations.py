"""All country/solar/extremum associations from saved monthly profiles."""
from pathlib import Path
import argparse
import json
import numpy as np
import pandas as pd
from scipy.stats import pearsonr

COUNTRIES=['United States','India','United Kingdom','Canada']

def pearson(x,y):
    if np.ptp(x)<1e-12 or np.ptp(y)<1e-12:return np.nan,np.nan
    result=pearsonr(x,y)
    return float(result.statistic),float(result.pvalue)

def adjust_bh(values):
    values=np.asarray(values,float)
    result=np.full(len(values),np.nan)
    valid=np.flatnonzero(np.isfinite(values))
    order=valid[np.argsort(values[valid])]
    adjusted=values[order]*len(order)/np.arange(1,len(order)+1)
    result[order]=np.minimum(1,np.minimum.accumulate(adjusted[::-1])[::-1])
    return result

def calculate(data,output):
    local=pd.read_csv(data/'core/local_month_hour.csv',float_precision='round_trip')
    solar=pd.read_csv(data/'core/sun_month.csv',float_precision='round_trip')
    records=[];points=[]
    for country in COUNTRIES:
        matrix=local.loc[local.country.eq(country)].pivot(index='month',columns='hour',values='local_mean').reindex(index=range(1,13),columns=range(24))
        if matrix.isna().any().any():raise ValueError('Need all 288 monthly/hourly values.')
        sun=solar.loc[solar.country.eq(country)].set_index('month').reindex(range(1,13))
        for response,raw in [('peak',matrix.idxmax(axis=1).to_numpy(float)),('trough',matrix.idxmin(axis=1).to_numpy(float))]:
            circular_mean=float(np.angle(np.mean(np.exp(2j*np.pi*raw/24)))%(2*np.pi)*24/(2*np.pi))
            unwrapped=circular_mean+(raw-circular_mean+12)%24-12
            delta_y=unwrapped-unwrapped.mean()
            for predictor in ['sunrise','sunset']:
                x=sun[predictor+'_mean'].to_numpy(float)
                if not np.isfinite(x).all():raise ValueError('Missing monthly solar timing.')
                r_raw,p_raw=pearson(x,raw);r,p=pearson(x,unwrapped)
                matched=(predictor,response) in [('sunrise','peak'),('sunset','trough')]
                records.append(dict(country=country,solar=predictor,response=response,n_months=12,
                    plotted_matched_pair=matched,r_raw_clock=r_raw,p_nominal_raw_clock=p_raw,
                    r_unwrapped=r,p_nominal_unwrapped=p,circular_mean_extremum_h=circular_mean,
                    arithmetic_mean_unwrapped_h=float(unwrapped.mean()),
                    midnight_wrap_changes_values=bool(np.any(np.abs(unwrapped-raw)>1e-9)),
                    constant_extremum=bool(np.ptp(raw)<1e-12)))
                for month,xx,yy,uu,dy in zip(range(1,13),x,raw,unwrapped,delta_y):
                    points.append(dict(country=country,solar=predictor,response=response,month=month,
                        solar_hour=float(xx),extremum_clock_hour=float(yy),extremum_unwrapped_hour=float(uu),
                        delta_solar_h=float(xx-x.mean()),delta_extremum_h=float(dy),plotted_matched_pair=matched))
    table=pd.DataFrame(records);table['q_bh_unwrapped']=adjust_bh(table.p_nominal_unwrapped)
    table['q_bh_raw_clock']=adjust_bh(table.p_nominal_raw_clock)
    points=pd.DataFrame(points)
    output.mkdir(parents=True,exist_ok=True)
    table.to_csv(output/'all_solar_correlations.csv',index=False)
    points.to_csv(output/'monthly_solar_points.csv',index=False)
    summary=dict(country_count=4,planned_associations=16,estimable_associations=int(table.r_unwrapped.notna().sum()),
        nominal_p_under_005=int(table.p_nominal_unwrapped.lt(.05).sum()),
        bh_q_under_005=int(table.q_bh_unwrapped.lt(.05).sum()),minimum_bh_q=float(table.q_bh_unwrapped.min()),
        plotting='Four country panels, each with separate sunrise–peak and sunset–trough fits. Each series is centered independently. No pooled correlation.',
        circular_handling='Each extremum series is unwrapped within ±12h of its 12-month circular mean, then centered on its arithmetic mean for plotting. Raw clock-hour results are retained as a sensitivity.',
        family='BH across all 14 estimable of the 16 specified country/solar/extremum pairings; US peak is constant for both solar comparisons.',
        interpretation='Exploratory descriptive associations among 12 seasonally dependent monthly observations; nominal P and BH q do not establish light entrainment or a causal mechanism.')
    (output/'SUMMARY.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
    return table,points

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[1]);a=p.parse_args()
    table,points=calculate(a.root/'source_data',a.root/'solar_analysis')
    print(table.loc[table.plotted_matched_pair,['country','solar','response','r_unwrapped','p_nominal_unwrapped','q_bh_unwrapped']].to_string(index=False))

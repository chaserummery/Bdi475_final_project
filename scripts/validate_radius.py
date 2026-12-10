#!/usr/bin/env python3
"""Reproduce RADIUS Q1-Q10 figures and exercise assignment edge cases."""
import csv, json, statistics, math
from collections import defaultdict, Counter
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'data/college_town_home_sales.csv'

def load():
    with SOURCE.open(newline='', encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))

def num(v):
    try: return float(v) if v not in ('', None) else None
    except ValueError: return None

def med(xs): return statistics.median(xs) if xs else None

def valid(r):
    p = num(r['sale_price'])
    return p is not None and 10000 <= p <= 5000000

def city(r): return f"{r['city']}, {r['state']}"
def campus(r): return r['university']
def dom(r):
    if not r['list_date'] or not r['contract_date']: return None
    return (date.fromisoformat(r['contract_date']) - date.fromisoformat(r['list_date'])).days

def grouped(rows, key, val):
    out=defaultdict(list)
    for r in rows:
        x=val(r)
        if x is not None: out[key(r)].append(x)
    return out

def q1(rows):
    g=grouped([r for r in rows if valid(r)], city, lambda r:num(r['sale_price']))
    return sorted([{'city':k,'sales':len(v),'median':med(v)} for k,v in g.items()], key=lambda x:(-x['median'],x['city']))
def q2(rows):
    g=grouped(rows, city, lambda r:num(r['sale_price']))
    out=[]
    for k,v in g.items():
        m=med(v); mean=statistics.mean(v)
        out.append({'city':k,'sales':len(v),'mean':mean,'median':m,'gap_pct':(mean-m)/m*100 if m else None})
    return sorted(out,key=lambda x:(-x['gap_pct'],x['city']))
def q3(rows):
    allg=grouped(rows, city,lambda r:num(r['sale_price']))
    vrows=[r for r in rows if valid(r)]
    vgood=grouped(vrows,city,lambda r:num(r['sale_price']))
    a=sorted(allg,key=lambda k:(-statistics.mean(allg[k]),k)); b=sorted(vgood,key=lambda k:(-statistics.mean(vgood[k]),k))
    ar={k:i+1 for i,k in enumerate(a)}; br={k:i+1 for i,k in enumerate(b)}
    return [{'city':k,'all_rank':ar[k],'valid_rank':br[k],'change':ar[k]-br[k]} for k in a]
def q4(rows):
    out=[]
    for k in sorted({campus(r) for r in rows}):
        vals={y:[num(r['sale_price']) for r in rows if campus(r)==k and valid(r) and r['sale_date'].startswith(str(y))] for y in (2024,2025)}
        a,b=med(vals[2024]),med(vals[2025]); out.append({'campus':k,'sales_2024':len(vals[2024]),'sales_2025':len(vals[2025]),'change_pct':(b-a)/a*100 if a else None})
    return sorted(out,key=lambda x:(-(x['change_pct'] if x['change_pct'] is not None else -math.inf),x['campus']))
def q5(rows):
    g=grouped([r for r in rows if valid(r)],campus,dom)
    return sorted([{'campus':k,'sales':len(v),'median_days':med(v)} for k,v in g.items()],key=lambda x:(x['median_days'],x['campus']))
def tax_eligible(r):
    p=num(r['sale_price']); t=num(r['tax_annual_amount'])
    return valid(r) and p is not None and t is not None and 0<t<.1*p
def q6(rows):
    g=defaultdict(lambda:[0,0,0])
    for r in rows:
        p=num(r['sale_price']); t=num(r['tax_annual_amount'])
        if tax_eligible(r):
            a=g[campus(r)]; a[0]+=t; a[1]+=p; a[2]+=1
    return sorted([{'campus':k,'eligible_sales':n,'tax_sum':t,'price_sum':p,'burden_pct':t/p*100} for k,(t,p,n) in g.items()],key=lambda x:(-x['burden_pct'],x['campus']))
def q7(rows, beds):
    g=grouped([r for r in rows if valid(r) and num(r['beds'])==beds],city,lambda r:num(r['sale_price']))
    return sorted([{'city':k,'sales':len(v),'median':med(v)} for k,v in g.items()],key=lambda x:(x['median'],x['city']))
def q8(rows, lo, hi):
    if lo>hi: return []
    chosen=[r for r in rows if valid(r) and lo<=num(r['sale_price'])<=hi and dom(r) is not None]
    g=grouped(chosen,city,dom)
    return sorted([{'city':k,'sales':len(v),'median_days':med(v)} for k,v in g.items()],key=lambda x:(x['median_days'],x['city']))
def q9(rows, c, year):
    counts=Counter(int(r['sale_date'][5:7]) for r in rows if city(r)==c and r['sale_date'].startswith(f'{year}-'))
    return [counts[i] for i in range(1,13)]
def q10(rows, uni, budget, beds):
    chosen=[r for r in rows if campus(r)==uni and valid(r) and num(r['sale_price'])<=budget and num(r['beds']) is not None and num(r['beds'])>=beds]
    distances=[num(r['miles_to_campus']) for r in chosen if num(r['miles_to_campus']) is not None]
    return {'sales':len(chosen),'distance_n':len(distances),'median_distance':med(distances)}
def main():
    rows=load()
    all_prices=[num(r['sale_price']) for r in rows]
    assert len(rows)==35442 and all(p is not None for p in all_prices)
    assert valid({'sale_price':'10000'}) and valid({'sale_price':'5000000'})
    assert not valid({'sale_price':'9999'}) and not valid({'sale_price':'5000001'})
    assert dom({'list_date':'2024-01-01','contract_date':'2024-01-01'})==0
    assert dom({'list_date':'','contract_date':'2024-01-01'}) is None
    assert len(rows)==len({r['listing_id'] for r in rows})
    assert q8(rows,200000,100000)==[]
    affordable=q7(rows,2)
    assert affordable and affordable[0]['median'] is not None
    speed=q8(rows,200000,400000)
    assert speed and speed[0]['median_days'] is not None
    fastest=q5(rows)
    assert sum(x['median_days']==fastest[0]['median_days'] for x in fastest)>=2  # tied fastest markets
    assert tax_eligible({'sale_price':'100000','tax_annual_amount':'9999'})
    assert not tax_eligible({'sale_price':'100000','tax_annual_amount':'10000'})
    assert not tax_eligible({'sale_price':'100000','tax_annual_amount':'0'})
    assert not tax_eligible({'sale_price':'9999','tax_annual_amount':'1'})
    assert any(r['has_basement']=='' for r in rows) and any(r['has_basement']=='0' for r in rows)
    assert q9(rows,'nonexistent, ZZ',2025)==[0]*12
    assert q10(rows,'nonexistent',0,99)['sales']==0
    summary={'dataset_rows':len(rows),'campus_areas':len({campus(r) for r in rows}),'cities':len({city(r) for r in rows}),'valid_price_rows':sum(valid(r) for r in rows),'Q1':q1(rows),'Q2':q2(rows),'Q3':q3(rows),'Q4':q4(rows),'Q5':q5(rows),'Q6':q6(rows),'Q7_nondefault_beds_2':q7(rows,2),'Q8_nondefault_200k_400k':q8(rows,200000,400000),'Q9_nondefault_Davis_2024':q9(rows,'Davis, CA',2024),'Q10_nondefault_Purdue_250k_3beds':q10(rows,'Purdue University',250000,3)}
    print(json.dumps(summary,indent=2))
    print('\nValidation: valid-price boundaries, missing and same-day dates, unique listing IDs, reversed price ranges, non-default Q7–Q10 inputs, tied fastest markets, tax thresholds, missing feature values, zero-sales months, and empty results passed.')
if __name__=='__main__': main()

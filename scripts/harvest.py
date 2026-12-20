"""Fetch every brand SKU of every NPPA-scheduled formulation from the public Pharma Sahi Daam portal."""
import requests, json, time, sys
B='https://nppaipdms.gov.in/NPPA/rest/'
s=requests.Session(); s.headers['User-Agent']='ceiling-price-check student project (contact: github adhybx-stylish)'
combo=s.get(B+'scheduledFormulationComboNew',timeout=40).json()
print(len(combo),'scheduled formulations',flush=True)
rows=[]; fail=[]
for i,c in enumerate(combo):
    fid=c['schFormulationId']
    for attempt in range(3):
        try:
            r=s.get(f'{B}formulationDataTableNew/{fid}/0/0',timeout=60); r.raise_for_status()
            for x in r.json():
                x['schFormulationId']=fid; x['schFormulationName']=c['schFormulationName']; rows.append(x)
            break
        except Exception as e:
            time.sleep(2*(attempt+1))
    else: fail.append(fid)
    if i%50==0: print(i,len(rows),flush=True)
    time.sleep(0.4)
json.dump(rows,open('data/portal_skus.json','w'))
print('done',len(rows),'rows; failed',fail)

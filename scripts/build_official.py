"""Build the site dataset from official Pharma Sahi Daam listings (Oct 2026) of scheduled tablets/capsules."""
import pandas as pd, re
t=pd.read_pickle('data/tabs.pkl')
m=pd.read_csv('data/meds.csv'); m=m[~m.Is_discontinued]
m['units']=pd.to_numeric(m.pack_size_label.str.extract(r'of (\d+)')[0],errors='coerce'); m['u2']=m['price(₹)']/m.units
key=lambda s: s.str.upper().str.replace(r'[^A-Z0-9 ]','',regex=True).str.split().str[:2].str.join(' ')
m['k']=key(m.name); t['k']=key(t.skuName)
t=t.merge(m.groupby('k').agg(second_source_unit=('u2','median'),second_is_combo=('short_composition2',lambda x:x.notna().mean()>0.5)),on='k',how='left')
t['second_is_combo']=t.second_is_combo.fillna(False).astype(bool)
t['second_ratio']=t.second_source_unit/t.ceilingPrice
COMBO=r'\b(CV|LS|LB|PLUS|SPAZ|DSR|AZ|OZ|TZ|MR|SP|AP|AM|AT|H|M|D|P|CT|XL)\b'
t['combo_hint']=t.skuName.str.replace(r'\(.*?\)','',regex=True).str.contains(COMBO,regex=True)
def v(r):
    if r.ratio<=1.05: return 'Within ceiling'
    if r.ratio<=1.12: return 'Slightly above'
    if r.combo_hint or r.second_is_combo: return 'Possible mislabel'
    if r.ratio>5: return 'Possible entry error'
    if pd.notna(r.second_ratio) and r.second_ratio<=1.12: return 'Possible entry error'
    return 'Listed above ceiling'
t['verdict']=t.apply(v,axis=1)
t['medicine']=t.composition.str.title()
out=t.rename(columns={'skuName':'product','packSize':'pack','ceilingPrice':'ceiling','unit':'mrp_per_unit'})[
 ['product','medicine','company','pack','mrp','mrp_per_unit','ceiling','ratio','second_source_unit','verdict','yearMonth']]
out['ratio']=out.ratio.round(3); out['mrp_per_unit']=out.mrp_per_unit.round(3); out['second_source_unit']=out.second_source_unit.round(2)
out.to_csv('ceiling-vs-mrp/data/official.csv',index=False)
print(out.verdict.value_counts()); print(out.medicine.nunique(),'medicine-strengths', out.company.nunique(),'companies')
a=out[out.verdict=='Above ceiling']
print(a.sort_values('ratio',ascending=False).head(12)[['product','company','mrp_per_unit','ceiling','ratio','second_source_unit']].to_string())
c=out.groupby('company').agg(n=('ratio','size'),above=('verdict',lambda s:(s=='Above ceiling').sum())).query('n>=40')
c['pct']=c.above/c.n*100; print(c.sort_values('pct',ascending=False).head(8))

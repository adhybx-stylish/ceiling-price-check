import pdfplumber, re, pandas as pd, sys
rows=[]
with pdfplumber.open('data/nppa.pdf') as pdf:
    for pi in range(0,40):
        p=pdf.pages[pi]
        txt=p.extract_text() or ''
        if 'RETAIL PRICES OF NEW DRUGS' in txt.upper(): print('stop at page',pi); break
        for t in p.extract_tables():
            for r in t:
                if r and r[0] and re.fullmatch(r'\d+\.',r[0].strip()) and len(r)>=7:
                    c=[(x or '').replace('\n',' ').strip() for x in r]
                    rows.append(dict(page=pi+1,sl=int(c[0][:-1]),drug=c[1],form_strength=c[2],unit=c[3],ceiling=c[4],so=c[5],date=c[-1]))
df=pd.DataFrame(rows)
df['ceiling']=pd.to_numeric(df.ceiling.str.replace(',',''),errors='coerce')
print(df.shape, df.sl.min(), df.sl.max(), df.sl.is_monotonic_increasing, df.ceiling.isna().sum())
missing=set(range(1,df.sl.max()+1))-set(df.sl); print('missing serials',sorted(missing)[:30],len(missing))
df.to_csv('data/ceiling_parsed.csv',index=False)
print(df.sample(8,random_state=1).to_string())

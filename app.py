import pandas as pd, plotly.express as px, streamlit as st

st.set_page_config(page_title="Ceiling Price Check", page_icon="₹", layout="wide")
st.markdown("""<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600&family=Newsreader:opsz,wght@6..72,500&display=swap');
html, body, [class*="css"], .stMarkdown {font-family:'IBM Plex Sans',system-ui,sans-serif;}
.stApp {background:#faf7f0;}
.block-container {max-width:1080px; padding-top:2.4rem;}
h1, h2, h3 {font-family:'Newsreader',Georgia,serif; font-weight:500; letter-spacing:-0.01em;}
.note {color:#6b6558; font-size:0.88rem; line-height:1.45;}
.pill {display:inline-block; padding:2px 10px; border-radius:99px; font-size:0.82rem; font-weight:500; color:white;}
</style>""", unsafe_allow_html=True)

COL = {"Within ceiling": "#5b8a72", "Slightly above": "#d4a64a", "Listed above ceiling": "#c0563f",
       "Possible mislabel": "#8f8a80", "Possible entry error": "#bdb8ad"}
ORDER = list(COL)
PORTAL = "https://nppaipdms.gov.in/NPPA/PharmaSahiDaam/searchMedicine"

@st.cache_data
def load():
    return pd.read_csv("data/official.csv")
df = load()
pill = lambda v: f"<span class='pill' style='background:{COL[v]}'>{v}</span>"

st.title("Ceiling Price Check")
st.write("India caps the price of essential medicines. This site takes every scheduled tablet and capsule "
         "listed on NPPA's own Pharma Sahi Daam portal and checks its MRP per tablet against the ceiling price, "
         "after allowing for 5% GST.")
a, b, c = st.columns(3)
a.metric("Listings checked", f"{len(df):,}")
b.metric("Within ceiling + GST", f"{(df.verdict=='Within ceiling').mean()*100:.0f}%")
c.metric("Listed above it", f"{(df.verdict=="Listed above ceiling").sum():,}")
st.markdown(f"<p class='note'>Prices as listed on the portal for {df.yearMonth.iloc[0]}. A listing above the ceiling may be a "
            f"typing error on the portal, not what you pay. Check the MRP printed on your strip and the "
            f"<a href='{PORTAL}'>official portal</a>.</p>", unsafe_allow_html=True)

t1, t2, t3, t4 = st.tabs(["Check a brand", "Browse a medicine", "What I found", "Method and sources"])

with t1:
    q = st.text_input("Brand name", placeholder="e.g. Dolo, Crocin, Azithral")
    if q:
        r = df[df["product"].str.contains(q.strip(), case=False, na=False)].head(40)
        if r.empty:
            st.info("Not found. Only scheduled (price-controlled) plain tablets and capsules are covered.")
        for _, x in r.iterrows():
            with st.container(border=True):
                c1, c2, c3, c4 = st.columns([3, 1.3, 1.3, 2])
                c1.markdown(f"**{x['product'].title()}**  \n{x.company.title()}  \n<span class='note'>{x.medicine}</span>", unsafe_allow_html=True)
                c2.metric("MRP per unit", f"₹{x.mrp_per_unit:.2f}")
                c3.metric("Ceiling", f"₹{x.ceiling:.2f}")
                c4.markdown(f"{pill(x.verdict)}<br><span class='note'>{x.ratio:.2f}× the ceiling. "
                            f"Ceiling + 5% GST = ₹{x.ceiling*1.05:.2f}</span>", unsafe_allow_html=True)

with t2:
    meds = sorted(df.medicine.unique())
    default = meds.index("Paracetamol Tablet 650 Mg") if "Paracetamol Tablet 650 Mg" in meds else 0
    e = st.selectbox("Medicine and strength", meds, index=default)
    s = df[df.medicine == e].copy()
    st.write(f"Ceiling **₹{s.ceiling.iloc[0]:.2f}** per unit (₹{s.ceiling.iloc[0]*1.05:.2f} with GST) · {len(s)} listings")
    p = s[s.ratio < 5]
    fig = px.strip(p, x="ratio", color="verdict", color_discrete_map=COL, category_orders={"verdict": ORDER},
                   hover_data={"product": True, "company": True, "mrp_per_unit": ":.2f", "ratio": ":.2f"},
                   labels={"ratio": "MRP per unit ÷ ceiling price"})
    fig.add_vline(x=1.05, line_dash="dash", line_color="#444", annotation_text="ceiling + GST")
    fig.update_layout(height=230, plot_bgcolor="#faf7f0", paper_bgcolor="#faf7f0", margin=dict(l=0, r=0, t=20, b=0), legend_title=None)
    st.plotly_chart(fig, width="stretch")
    st.dataframe(s.sort_values("ratio", ascending=False)[["product", "company", "pack", "mrp", "mrp_per_unit", "ratio", "verdict"]],
                 hide_index=True, width="stretch")

with t3:
    v = df.verdict.value_counts().reindex(ORDER).fillna(0).reset_index(); v.columns = ["verdict", "listings"]
    st.plotly_chart(px.bar(v, x="listings", y="verdict", orientation="h", color="verdict", color_discrete_map=COL, text="listings")
                    .update_layout(showlegend=False, height=280, yaxis_title=None, plot_bgcolor="#faf7f0", paper_bgcolor="#faf7f0",
                                   margin=dict(l=0, r=0, t=10, b=0)), width="stretch")
    big = df[df["product"].str.match(r"^(DOLO|CROCIN|CALPOL) ")][["product", "mrp_per_unit", "ceiling", "ratio"]]
    st.markdown("""
- **Most listings respect the cap.** The best-known paracetamol brands sit at 1.03–1.05× the ceiling, which is the ceiling plus 5% GST.
- **Many extreme cases are data problems.** Some listings are hundreds of times the ceiling for a single tablet, which looks like a typing error. Others are combination products filed under a single-drug ceiling. These are kept separate instead of being called overpriced.
- **What remains** are listings over the ceiling + GST that pass these checks. They are worth verifying, and if your strip shows the same price, NPPA takes complaints on the portal.
""")
    st.dataframe(big, hide_index=True)
    top = df[df.verdict == "Listed above ceiling"].groupby("medicine").size().sort_values(ascending=False).head(12).reset_index(name="listings above")
    st.subheader("Medicines with the most listings above the ceiling")
    st.dataframe(top, hide_index=True, width="stretch")

with t4:
    st.markdown(f"""
**How each listing is judged**

MRP per unit = pack MRP ÷ tablets or capsules in the pack. It is divided by NPPA's ceiling price for that medicine and strength.
Ceiling prices exclude GST, and most medicines now carry 5% GST, so 1.05× is the line.

| Verdict | Rule |
|---|---|
| Within ceiling | up to 1.05× |
| Slightly above | 1.05–1.12×, e.g. old stock printed under the earlier 12% GST rate |
| Possible mislabel | above 1.12× and the name suggests a combination (CV, LS, Plus…) |
| Possible entry error | above 5×, or a second independent dataset prices the brand normally |
| Listed above ceiling | above 1.12× and passes the checks above |

**Data**
- Brand MRPs and ceiling prices: [Pharma Sahi Daam, NPPA]({PORTAL}), listings for {df.yearMonth.iloc[0]}, all scheduled formulations
- Ceiling price list as on 27 May 2026: [NPPA updated price list (Drugs Controller, Kerala)](https://dc.kerala.gov.in/wp-content/uploads/2026/06/NPPA-UPDATED-PRICE-LIST-AS-ON-27-05-2026.pdf)
- Second source for checking typing errors: [Indian Medicine Dataset](https://github.com/junioralive/Indian-Medicine-Dataset)
- GST on most medicines cut from 12% to 5%: [PIB, Sept 2025](https://static.pib.gov.in/WriteReadData/specificdocs/documents/2025/sep/doc2025912633801.pdf)
- Legal basis: [Drugs (Prices Control) Order, 2013](https://www.pharma-dept.gov.in/sites/default/files/DPCO%202013.pdf)

**Limits**
- Covers plain scheduled tablets and capsules only. Liquids and injections use mixed units on the portal and are left out.
- 9 large formulations (including diclofenac, moxifloxacin and methotrexate) could not be downloaded from the portal and are missing.
- A few medicines (about 33) carry nil GST, so for them the true line is 1.00×, not 1.05×.
- This is a screening tool for study and awareness, not legal advice or proof of overcharging.
""")

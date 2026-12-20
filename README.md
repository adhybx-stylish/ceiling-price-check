# Ceiling Price Check

India caps the retail price of essential ("scheduled") medicines through ceiling prices fixed by NPPA under the Drugs (Prices Control) Order, 2013. This project checks every scheduled tablet and capsule listed on NPPA's Pharma Sahi Daam portal against its ceiling price, after allowing for 5% GST.

**Result (Oct 2026 listings):** 8,227 listings from 610 companies, covering 351 medicine strengths. About 80% are within ceiling + GST. 846 are listed above it after filtering out likely typing errors and mislabelled combination products.

## Pipeline
| Script | What it does |
|---|---|
| `scripts/parse_ceiling.py` | Reads the 1,003-page NPPA ceiling list PDF (as on 27 May 2026) into a table of 905 entries |
| `scripts/harvest.py` | Downloads all brand listings for the 437 scheduled formulations from the public portal |
| `scripts/build_official.py` | Computes MRP per unit, compares with the ceiling and assigns a verdict |
| `app.py` | Streamlit website |

## Verdicts
- **Within ceiling:** up to 1.05× (ceiling + 5% GST)
- **Slightly above:** 1.05–1.12× (for example, old stock printed under the earlier 12% GST rate)
- **Possible mislabel:** the name or a second dataset suggests a combination product
- **Possible entry error:** over 5×, or a second dataset prices the brand normally
- **Listed above ceiling:** everything else above 1.12×

## Limits
- Only plain tablets and capsules are covered.
- 9 large formulations failed to download.
- Medicines with nil GST should use 1.00×, not 1.05×.
- These are listings, not proof of overcharging.

## References
1. NPPA, Pharma Sahi Daam portal: https://nppaipdms.gov.in/NPPA/PharmaSahiDaam/searchMedicine
2. NPPA updated price list as on 27/05/2026 (Drugs Controller, Kerala): https://dc.kerala.gov.in/wp-content/uploads/2026/06/NPPA-UPDATED-PRICE-LIST-AS-ON-27-05-2026.pdf
3. Drugs (Prices Control) Order, 2013: https://www.pharma-dept.gov.in/sites/default/files/DPCO%202013.pdf
4. PIB, GST for Affordable Healthcare (12 Sep 2025): https://static.pib.gov.in/WriteReadData/specificdocs/documents/2025/sep/doc2025912633801.pdf
5. PIB, NPPA price control measures under DPCO 2013: https://pib.gov.in/PressReleasePage.aspx?PRID=2200935
6. Indian Medicine Dataset (second source): https://github.com/junioralive/Indian-Medicine-Dataset

Built with Python, pandas, Plotly and Streamlit, with AI assistance (Claude).

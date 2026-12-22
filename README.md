# Where wars send people

**When a war kills, when do refugee numbers peak, how far do people get, and does the number abroad ever come down?**

An interactive D3.js visualisation of fourteen refugee crises, 1989–2025, joining UNHCR refugee records with UCDP conflict deaths.

### [Open the live visualisation](https://nishantchetia.github.io/where-wars-send-people/)

![The fourteen crises draw themselves from 1989 to 2025, then line up on their deadliest year](docs/preview.gif)

## What it shows

- **Refugee numbers often peak late.** In 8 of 14 crises, the peak came after the deadliest year, by up to nine years.
- **Most people stay close.** At the peaks, 80% of refugees were in a neighbouring country.
- **Coming down is not guaranteed.** All five crises that peaked before 2010 halved within five years. South Sudan is still at 98% of its 2017 peak.

The first finding held under all nine combinations of low, best and high death estimates with 5-, 10- and 15-year windows ([results](data/robustness.csv)).

## How it works

Each row is one crisis. Refugees rise above the line, split into neighbouring countries (blue) and those further away (orange). Deaths hang below it. The white bar is the lag from the deadliest year to the refugee peak.

- **Click a crisis** to see its host countries by distance from home.
- **Play**, or the slider, moves through the years. Key moments jump to a year.
- **Align** all rows on their deadliest year, **sort** them five ways, or put them on **one scale**.
- **Show table** lists every host country with exact numbers.

The opening animation lasts about six seconds. Click anywhere to skip it.

![Full view with Syria selected in 2021](docs/screenshot.jpg)

## Data pipeline

1. `prepare.py` filters 145,098 UNHCR rows and 4,879 UCDP rows. It keeps every origin whose refugee total peaked above 600,000 after 1992.
2. It assigns multi-country death records with a documented rule, leaving out the 2.1% that cannot be placed.
3. It derives border sharing, distance between capitals, the lag, the time to fall to half, and the 2025 total as a share of the peak.
4. `build.py` puts the data, D3 and fonts into `template.html`, giving one `index.html` that works offline.

**Built with** D3.js 7, JavaScript, SVG, HTML, CSS, Python and pandas.

## Run it

Download the repository and double-click `index.html`. Nothing needs installing. It works best at 1280 px wide or more.

To rebuild it from the source data (Python 3.10+):

```
pip install -r requirements.txt
python prepare.py
python build.py
```

## Files

| Path | What it is |
|---|---|
| `index.html` | The finished visualisation |
| `template.html` | Its readable source: layout, styles and D3 code |
| `prepare.py`, `build.py` | Data pipeline and build |
| `data/` | Processed data and the robustness check |
| `data_raw/` | Source data as downloaded |
| `vendor/` | D3 7.9.0 and fonts |

## Limits

- The deadliest year is searched for only in the decade up to the refugee peak, so a lag cannot be negative.
- Sudan, DR Congo and Myanmar were at their highest in 2025, so their lags may still grow.
- Distances run between capitals, not actual routes.
- It shows timing, not cause.

## Sources and licences

- **Refugees:** UNHCR Refugee Population Statistics, via the [`refugees` R package](https://github.com/PopulationStatistics/refugees) 2026.6.1. CC BY 4.0.
- **Deaths:** [UCDP](https://ucdp.uu.se/downloads/) v26.1, via [datasets/battle-deaths](https://github.com/datasets/battle-deaths). Davies, Pettersson and Öberg (2026), *Journal of Peace Research* 63(4). CC BY 4.0.
- **Borders and names:** [`world-countries`](https://github.com/mledoze/countries) 5.1.0, ODbL. **Capitals:** Natural Earth, public domain.
- **D3:** ISC. **Inter and Spectral:** SIL Open Font Licence.
- **Code in this repository:** MIT. The data keeps its original licences.

---

Nishant Chetia. Made for CS7DS4 Data Visualization, Trinity College Dublin, 2026.

# 02 | Portugal Economic Intelligence

## Objective

Build a reproducible national-level macroeconomic time series for Portugal using the World Bank Indicators API. The project retrieves GDP growth, consumer-price inflation and unemployment, aligns annual observations, calculates changes and visualises each metric on its own scale.

## Source and attribution

World Bank Indicators API: https://datahelpdesk.worldbank.org/knowledgebase/articles/889392-about-the-indicators-api-documentation  
Country: Portugal (`PRT`). Indicators:
- `NY.GDP.MKTP.KD.ZG` — GDP growth (annual %).
- `FP.CPI.TOTL.ZG` — inflation, consumer prices (annual %).
- `SL.UEM.TOTL.ZS` — unemployment, total (% of total labour force, modelled ILO estimate).

The API can revise historical values. The script records retrieval time and indicator codes in a source metadata file.

## Run

```bash
python -m portugal_economy.analysis --start-year 2000
```

Outputs: `outputs/portugal_economic_intelligence/`. The chart uses separate panels because the series have different definitions even though all are percentages.

## Interpretation and limitations

These are national Portugal estimates, not Madeira-specific data. Correlation between annual indicators does not establish causality. World Bank data can be revised, and the unemployment series is modelled. Always inspect the API response metadata and latest source definitions before presenting the numbers.

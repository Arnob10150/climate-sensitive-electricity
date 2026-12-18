# Climate-Sensitive Electricity Consumption

Figure generation and archived experiment results for the global electricity and climate study covering 143 countries and economies, 1990–2024.

## Run

```powershell
python -m pip install -r requirements.txt
python scripts/plot_figures.py
```

Outputs are written to `outputs`. The script reproduces 19 data-derived figures and an Excel workbook using a shared Matplotlib style. Figure 1 is the supplied Draw.io pipeline. Figures 19 and 20 retain the archived validation and permutation-importance images and have no underlying plotting values in this repository.

## Research provenance

The CSV outputs match the manuscript version reporting a 21.0% HGB temperature-ablation improvement. Rolling-origin and model-specific scenario values in the plotting script are transcribed from the manuscript at its reported precision. Original model training, preprocessing, hyperparameter selection and bootstrap source code was unavailable. The included script reproduces figures from existing results. Refer to World Bank/IEA, Ember and Our World in Data/ERA5 terms for use of their underlying data. A redistribution license has not been assigned.

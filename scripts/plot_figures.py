from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
SUBMISSION = ROOT / 'outputs'
(SUBMISSION / 'LaTeX_Source' / 'figures').mkdir(parents=True, exist_ok=True)
(SUBMISSION / 'Editable_Artwork').mkdir(parents=True, exist_ok=True)
FIGURES = SUBMISSION / 'LaTeX_Source' / 'figures'
PANEL_DIR = ROOT / 'data'
V4 = ROOT / 'data'
panel = pd.read_csv(PANEL_DIR / 'Dataset_1_research_ready_panel.csv')
groups = ['Cold', 'Temperate', 'Warm', 'Hot']
colors = ['#165783', '#9A500C', '#177357', '#893C64']
blue = colors[0]
gray = '#4b5563'
plot_data = {}

plt.rcParams.update({
    'font.family': 'DejaVu Sans', 'font.size': 12, 'axes.labelsize': 13,
    'xtick.labelsize': 12, 'ytick.labelsize': 12, 'legend.fontsize': 11,
    'axes.spines.top': False, 'axes.spines.right': False,
    'axes.edgecolor': gray, 'axes.labelcolor': '#182536',
    'axes.axisbelow': True, 'text.color': '#182536', 'pdf.fonttype': 42,
    'xtick.color': '#27364a', 'ytick.color': '#27364a',
})


def create(height=3.4):
    return plt.subplots(figsize=(7.1, height), layout='constrained')


def save(number, figure, data):
    if number == 20:
        plt.close(figure)
        return
    number = number - 1 if number > 20 else number
    figure.savefig(FIGURES / f'Figure_{number}.pdf', bbox_inches='tight', pad_inches=.10,
                   metadata={'Title': f'Figure {number}', 'Creator': 'Matplotlib'})
    plt.close(figure)
    plot_data[number] = data


def year_axis(ax):
    ax.set_xlabel('Year')
    ax.xaxis.set_major_locator(ticker.MultipleLocator(5))
    ax.set_xlim(1989.5, 2024.5)
    ax.grid(axis='y', color='#dde4eb')


def zero(ax, horizontal=True):
    line = ax.axhline if horizontal else ax.axvline
    line(0, color=gray, lw=1, ls='--', zorder=1)


def boxes(ax, values, labels, show_fliers=False):
    parts = ax.boxplot(values, tick_labels=labels, showfliers=show_fliers,
                       widths=.51, patch_artist=True,
                       medianprops={'color': '#182536', 'linewidth': 1.7},
                       whiskerprops={'color': gray}, capprops={'color': gray})
    for box, color in zip(parts['boxes'], [*colors, blue]):
        box.set_facecolor(color + '30')
        box.set_edgecolor(color)
        box.set_linewidth(1.2)
    ax.grid(axis='y', color='#dde4eb')


years = panel.groupby('year')['iso3'].nunique()
fig, ax = create()
ax.plot(years.index, years, color=blue, lw=2, marker='o', markersize=3)
year_axis(ax)
ax.set_ylabel('Countries and economies')
save(2, fig, years.rename('Countries and economies').reset_index())

coverage = panel.groupby(['year', 'climate_group'])['iso3'].nunique().unstack()[groups]
fig, ax = create()
for group, color, style, mark in zip(groups, colors, ('-', '--', '-.', ':'), ('o', 's', '^', 'D')):
    ax.plot(coverage.index, coverage[group], color=color, lw=1.8,
            ls=style, marker=mark, markersize=4, markevery=4, label=group)
year_axis(ax)
ax.set_ylabel('Countries and economies')
ax.legend(ncols=2, loc='lower center')
save(3, fig, coverage.reset_index())

fig, ax = create()
hist, edges, _ = ax.hist(panel['log_elec'], bins=35, color=blue)
ax.set(xlabel='log(1 + electricity consumption in kWh per capita)', ylabel='Country-year observations')
ax.grid(axis='y', color='#dde4eb')
save(4, fig, pd.DataFrame({'Lower bin edge': edges[:-1], 'Upper bin edge': edges[1:], 'Count': hist.astype(int)}))

countries = panel.groupby('iso3').agg(Mean_temperature=('temp', 'mean'), Mean_consumption=('elec_kwh_pc', 'mean'))
countries['Log_mean_consumption'] = np.log1p(countries['Mean_consumption'])
fig, ax = create()
x, y = countries['Mean_temperature'], countries['Log_mean_consumption']
ax.scatter(x, y, color=blue, alpha=.72, s=22, linewidths=0)
fit = np.polyfit(x, y, 1)
endpoints = np.array([x.min(), x.max()])
ax.plot(endpoints, np.polyval(fit, endpoints), color=gray, ls='--')
ax.set(xlabel='Country mean annual temperature (°C)', ylabel='log(1 + mean kWh per capita)')
save(5, fig, countries.reset_index())

lengths = panel.groupby('iso3').size()
length_counts = lengths.value_counts().reindex(range(int(lengths.min()), int(lengths.max()) + 1), fill_value=0)
fig, ax = create()
ax.bar(length_counts.index, length_counts, color=blue, width=.78)
ax.set(xlabel='Annual observations per country or economy', ylabel='Countries and economies')
ax.set_xticks(range(int(lengths.min()), int(lengths.max()) + 1, 2))
ax.grid(axis='y', color='#dde4eb')
save(6, fig, length_counts.rename_axis('Observations').rename('Countries and economies').reset_index())

counts = panel.groupby('climate_group')['iso3'].nunique().reindex(groups)
assert counts.to_dict() == {'Cold': 31, 'Temperate': 37, 'Warm': 38, 'Hot': 37}
fig, ax = create(2.8)
pct = counts / counts.sum() * 100
wedges, _, percentage_text = ax.pie(counts, colors=colors, radius=1, center=(0, 0), startangle=90,
                                   autopct='%1.1f%%', pctdistance=.68,
                                   textprops={'fontsize': 16, 'fontweight': 'bold', 'color': 'white'},
                                   wedgeprops={'edgecolor': 'white', 'linewidth': 2})
ax.set(xlim=(-1.12, 1.12), ylim=(-1.10, 1.10))
ax.legend(wedges, [f'{group}  ({counts[group]})' for group in groups], frameon=False, fontsize=16,
          loc='center left', bbox_to_anchor=(1.02, .5), handletextpad=.55, labelspacing=.6)
save(7, fig, pd.DataFrame({'Climate regime': groups, 'Countries and economies': counts.values, 'Share (%)': pct.values}))

fig, ax = create()
consumption = panel.loc[panel['elec_kwh_pc'] > 0, ['iso3', 'year', 'climate_group', 'elec_kwh_pc']]
boxes(ax, [consumption.loc[consumption.climate_group == group, 'elec_kwh_pc'] for group in groups], groups)
ax.set(yscale='log', ylabel='Electricity use (kWh per capita)')
save(8, fig, consumption)

fig, ax = create()
boxes(ax, [panel.loc[panel.climate_group == group, 'temp_anomaly'] for group in groups], groups)
zero(ax)
ax.set_ylabel('Annual temperature anomaly (°C)')
save(9, fig, panel[['iso3', 'year', 'climate_group', 'temp_anomaly']])

annual = panel.groupby('year')['elec_kwh_pc'].agg(['median', 'mean'])
fig, ax = create()
ax.plot(annual.index, annual['median'], color=blue, label='Median', lw=2)
ax.plot(annual.index, annual['mean'], color=colors[1], label='Mean', lw=2, ls='--')
year_axis(ax)
ax.set_ylabel('Electricity use (kWh per capita)')
ax.legend(loc='upper left', frameon=False)
save(10, fig, annual.reset_index())

shares = ['renewable_share', 'fossil_share', 'clean_share', 'wind_solar_share', 'nuclear_share']
fig, ax = create()
boxes(ax, [panel[field].dropna() for field in shares], ['Renewables', 'Fossil', 'Clean', 'Wind + solar', 'Nuclear'])
ax.set_ylabel('Share of generation (%)')
save(11, fig, panel[['iso3', 'year', *shares]])

growth = panel[['iso3', 'year', 'climate_group', 'elec_growth_pct']].dropna().copy()
growth['Plotted growth (%)'] = growth['elec_growth_pct'].clip(*growth['elec_growth_pct'].quantile([.01, .99]))
fig, ax = create()
boxes(ax, [growth.loc[growth.climate_group == group, 'Plotted growth (%)'] for group in groups], groups)
zero(ax)
ax.set_ylabel('Annual consumption growth (%)')
save(12, fig, growth)

robust = pd.read_csv(V4 / 'temperature_robustness_checks.csv')
baseline = robust.iloc[0]
t = np.linspace(0, 30, 301)
minimum = baseline['Turning_point_C']
response = 100 * np.expm1(baseline['Temp_squared_coef'] * (t - minimum) ** 2)
fig, ax = create()
ax.plot(t, response, color=blue, lw=2.3)
ax.axvline(minimum, color=gray, ls='--')
ax.annotate(f'Minimum {minimum:.1f} °C', xy=(minimum, 3), xytext=(minimum, 50),
            ha='center', bbox={'facecolor': 'white', 'edgecolor': 'none', 'pad': 3})
ax.set(xlabel='Annual average surface temperature (°C)', ylabel='Change from fitted minimum (%)')
ax.grid(axis='y', color='#dde4eb')
save(13, fig, pd.DataFrame({'Temperature (°C)': t, 'Change relative to fitted minimum (%)': response}))

slopes = pd.read_csv(V4 / 'climate_group_temperature_marginal_effects.csv').set_index('Climate_Group').loc[groups]
estimate = slopes['Approx_pct_change_per_1C']
lower, upper = slopes['Approx_pct_CI95_low'], slopes['Approx_pct_CI95_high']
fig, ax = create(3.1)
estimates_ordered = list(zip(estimate, lower, upper, colors))
for pos, (point, low, high, color) in enumerate(estimates_ordered):
    ax.errorbar(point, pos, xerr=[[point - low], [high - point]], fmt='o', color=color,
                capsize=5, lw=2.4, ms=8, zorder=3)
zero(ax, horizontal=False)
ax.set_yticks(range(len(groups)), groups, fontsize=15)
ax.invert_yaxis()
ax.set_xlabel('Estimated change per +1 °C (%)', fontsize=15)
ax.tick_params(axis='x', labelsize=14)
ax.set_xlim(-15, 33)
ax.grid(axis='x', color='#dde4eb')
save(14, fig, slopes.reset_index())

alt = pd.concat([pd.read_csv(PANEL_DIR / f'climate_{partition}_slopes.csv')
                 for partition in ('tertile', 'quartile')], ignore_index=True)
fig, ax = create(3.5)
labels = ['T1 (coolest)', 'T2', 'T3 (warmest)', 'Q1 (coolest)', 'Q2', 'Q3', 'Q4 (warmest)']
ax.barh(labels, alt['Approx_pct_change_per_1C'], color=[blue] * 3 + [colors[2]] * 4)
zero(ax, horizontal=False)
ax.invert_yaxis()
ax.set_xlabel('Estimated change per +1 °C (%)')
ax.grid(axis='x', color='#dde4eb')
save(15, fig, alt[['Climate_Group', 'Approx_pct_change_per_1C']])

fig, ax = create(3.1)
turning_points = robust.iloc[[0, 2, 3, 4]].copy()
short_specs = ['Baseline', 'Exclude top 5% of observations', 'Exclude 10 highest-use countries', 'Lag temperature by one year']
ax.barh(short_specs, turning_points['Turning_point_C'], color=blue)
ax.invert_yaxis()
ax.set(xlabel='Fitted minimum (°C)', xlim=(0, 18.5))
ax.bar_label(ax.containers[0], fmt='%.2f', padding=4)
ax.grid(axis='x', color='#dde4eb')
save(16, fig, turning_points)

benchmark = pd.read_csv(V4 / 'locked_final_test_benchmark.csv').sort_values('MAE')
fig, ax = create(4.2)
labels = benchmark['Family'] + ' / ' + benchmark['Feature_Set']
ax.barh(labels, benchmark['MAE'], color=[colors[2], *([blue] * (len(labels) - 1))])
ax.invert_yaxis()
ax.set_xlabel('Mean absolute error (kWh per capita)')
ax.grid(axis='x', color='#dde4eb')
save(17, fig, benchmark)

rolling = pd.DataFrame({'Year': [2020, 2021, 2022, 2023, 2024],
                        'History': [215.5, 273.5, 221.8, 149.3, 209.9],
                        'Energy': [1676.6, 1236.8, 1355.8, 1286.0, 1865.8],
                        'Energy + temperature': [1226.6, 928.6, 1161.2, 1123.0, 1170.6]})
fig, ax = create()
for label, color, style, mark in zip(rolling.columns[1:], colors, ('-', '--', '-.'), ('o', 's', '^')):
    ax.plot(rolling['Year'], rolling[label], label=label, color=color, ls=style, marker=mark, lw=2)
ax.set(xlabel='Holdout year', ylabel='MAE (kWh per capita)', xticks=rolling['Year'])
ax.legend(loc='lower center', bbox_to_anchor=(.5, 1.02), ncols=3, frameon=False)
ax.grid(axis='y', color='#dde4eb')
save(18, fig, rolling)

ablation = pd.read_csv(V4 / 'locked_temperature_ablation_bootstrap.csv')
fig, ax = create(2.9)
for pos, row in ablation.iterrows():
    point = row['MAE_improvement_pct']
    ax.errorbar(point, pos, xerr=[[point - row['CI95_low']], [row['CI95_high'] - point]],
                fmt='o', color=colors[pos], capsize=5, lw=2.2, ms=8, zorder=3)
zero(ax, horizontal=False)
ax.set(yticks=range(len(ablation)), yticklabels=ablation['Family'], xlabel='MAE reduction after adding temperature (%)',
       xlim=(-10, 45), ylim=(1.5, -.5))
ax.grid(axis='x', color='#dde4eb')
save(20, fig, ablation)

scenario = pd.read_csv(V4 / 'locked_plus1C_climate_group_ensemble.csv').set_index('Climate_Group').loc[groups]
fig, ax = create(3.2)
ax.bar(groups, scenario['mean'], color=colors, width=.6)
zero(ax)
ax.set_ylabel('Mean response to +1 °C (%)')
ax.grid(axis='y', color='#dde4eb')
save(22, fig, scenario.reset_index())

models = pd.DataFrame({'Climate regime': groups,
                       'ExtraTrees': [-.24, -1.44, .30, .84],
                       'HGB': [-.83, -1.49, 4.57, 4.78]})
fig, ax = create(3.4)
positions = np.arange(len(groups))
ax.bar(positions - .18, models['ExtraTrees'], width=.36, color=blue, label='ExtraTrees')
ax.bar(positions + .18, models['HGB'], width=.36, color=colors[1], label='HGB')
zero(ax)
ax.set(xticks=positions, xticklabels=groups, ylabel='Mean response to +1 °C (%)')
ax.legend(frameon=False, loc='upper left')
ax.grid(axis='y', color='#dde4eb')
save(23, fig, models)

workbook = SUBMISSION / 'Editable_Artwork' / 'Figure_Data.xlsx'
with pd.ExcelWriter(workbook, engine='openpyxl') as writer:
    for figure_no, frame in plot_data.items():
        sheet = f'Figure {figure_no}'
        frame.to_excel(writer, sheet_name=sheet, index=False)
        ws = writer.sheets[sheet]
        ws.freeze_panes = 'A2'
        ws.auto_filter.ref = ws.dimensions
        for column in ws.columns:
            ws.column_dimensions[column[0].column_letter].width = min(60, max(15, len(str(column[0].value)) + 2))

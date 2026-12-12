# Gravity-Based Betweenness Centrality (GBC)

**Code and data for:**
Wang, L., Wang, G., Liu, Z., & Ma, R. (2025). *Exploring urban activity intensity with Gravity-Based Betweenness Centrality and social media evaluation: A case study of Beijing.* **Sustainable Cities and Society**, 134, 106898. [https://doi.org/10.1016/j.scs.2025.106898](https://doi.org/10.1016/j.scs.2025.106898)

[![DOI](https://img.shields.io/badge/DOI-10.1016%2Fj.scs.2025.106898-blue)](https://doi.org/10.1016/j.scs.2025.106898)
[![Code license: MIT](https://img.shields.io/badge/code%20license-MIT-green.svg)](LICENSE)
[![Data license: CC BY 4.0](https://img.shields.io/badge/data%20license-CC%20BY%204.0-lightgrey.svg)](LICENSE-DATA.md)
![Python 3.14](https://img.shields.io/badge/python-3.14-blue.svg)

---

## Contents

- [Overview](#overview)
- [Showcase](#showcase)
- [Repository structure](#repository-structure)
- [Environment](#environment)
- [Installation](#installation)
- [Data](#data)
- [Column dictionary of `BJ_All.gpkg` and `BJ_All_hourly.csv`](#column-dictionary-of-bj_allgpkg-and-bj_all_hourlycsv)
- [The GBC model and code API](#the-gbc-model-and-code-api)
- [Reproducing the analysis](#reproducing-the-analysis)
- [Citation](#citation)
- [License](#license)
- [Acknowledgments](#acknowledgments)

---

## Overview

Urban activity intensity is usually explained by the physical built environment: density, land use and street accessibility. Online reviews now add another factor, because people choose destinations partly by how other users rate them. This repository implements the **Gravity-Based Betweenness Centrality (GBC)** model. GBC adds three things to street-network betweenness centrality:

1. a **gravity term** that links origins (proximity to metro and bus stations) with destinations (social media attractiveness from Dianping review counts and ratings), discounted by network distance;
2. **two route-choice rules**: shortest *metric* paths (mGBC) or shortest *angular* paths (aGBC);
3. a **search radius** *r* (800 / 1600 / 2400 / 3200 m) that limits how far attractiveness spreads.

The study area is Beijing inside the 4th Ring Road: 14,539 street segments over 24 hours, giving 348,936 observations. Activity intensity comes from hourly Baidu heatmaps for a weekday (Thursday 16 May 2024) and a weekend day (Saturday 18 May 2024). Model performance is evaluated with Random Forest regression and interpreted with SHAP values and two-dimensional partial dependence plots.

**Key results**

- The best model on both days is **mGBC with a 1600 m radius**: R² = 0.859 on the weekday and 0.869 on the weekend (5-fold CV). The control-only baseline reaches 0.847 and 0.848.
- GBC beats all baselines (GBC-O, GBC-D, plain betweenness, attractiveness only) by 1.2–2.1%, and every difference is significant (Mann–Whitney U, *p* < 0.05).
- GBC variables correlate positively with activity intensity, and the effect changes through the day: business services matter most on weekdays, while cultural places, entertainment and sports matter most on weekends.
- Strong social media evaluations can **offset low street accessibility**, so less central streets can still attract activity.

---

## Showcase

### Conceptual framework
![Conceptual framework](figures/Fig_Conceptual_framework.jpg)

### Method framework
![Method framework](figures/Fig_Method_framework.jpg)

### How GBC is computed
OD weights, gravity, dual-graph construction, and metric vs. angular shortest paths within the search radius.

![GBC model illustration](figures/Fig_Model_explanation.jpg)

### Search-radius calibration
Random Forest R² (mean ± SD, 5-fold CV) for aGBC and mGBC at each radius, compared with the control-only baseline.

![Model calibration](figures/Fig_Model_calibration_beijing.jpg)

### Spatial distribution of mGBC variables (r = 1600 m)
![Independent variables](figures/Fig_Independent_variable.png)

### Model performance against baselines
R², MSE and MAE over 20 random train/test splits (Mann–Whitney U test, two-sided).

![R-square comparison](figures/Fig_Rsquare_compare_Beijing.jpg)

### SHAP dependence of GBC variables
**Weekday (16 May 2024)**
![SHAP dependence weekday](figures/Fig_SHAP_dependence_plots_BJ_0516.jpg)

**Weekend (18 May 2024)**
![SHAP dependence weekend](figures/Fig_SHAP_dependence_plots_BJ_0518.jpg)

### Hourly mean SHAP values
![Temporal SHAP](figures/Fig_Temporal_avgSHAP_BJ.jpg)

### Interaction between GBC and street depth (2D partial dependence)
**Weekday (16 May 2024)**
![PDP weekday](figures/Fig_PDP_BJ_mGBC1600_0516.jpg)

**Weekend (18 May 2024)**
![PDP weekend](figures/Fig_PDP_BJ_mGBC1600_0518.jpg)

### Planning implications
![Policy figure](figures/Fig_policy_figure.jpg)

---

## Repository structure

```
Gravity-Based-Betweenness-Centrality/
├── codes/
│   ├── construct_DualGraph_3.py                    # street GeoDataFrame -> dual graph (NetworkX)
│   ├── betweenness_centrality_DualMetric_new.py    # mGBC: metric shortest paths + search radius
│   ├── betweenness_centrality_DualAngular_new.py   # aGBC: angular shortest paths + search radius
│   ├── betweenness_centrality_DualMetric_N_new.py  # global variant without a search radius (not used in the paper)
│   ├── betweenness_centrality_DualAngular_N_new.py # global variant without a search radius (not used in the paper)
│   ├── Network_st_GBC.ipynb                        # compute GBC (origin x destination weights)
│   ├── Network_st_GBC-O_BJ.ipynb                   # baseline GBC-O (origin weights only)
│   ├── Network_st_GBC-D_BJ.ipynb                   # baseline GBC-D (destination weights only)
│   ├── Network_st_Btw.ipynb                        # baseline Btw (unweighted betweenness)
│   ├── Analysis_RF_BJ.ipynb                        # RF radius calibration + control-only baseline
│   ├── Analysis_RF_RsquareCompare_BJ.ipynb         # RF over 20 random seeds for each model
│   ├── Analysis_RF_SHAP_BJ.ipynb                   # SHAP values + summary plots
│   ├── Analysis_RF_SHAP_dependence_BJ.ipynb        # SHAP dependence plots (Figs. 10-11)
│   ├── Analysis_RF_SHAP_TimeAvg_BJ.ipynb           # hourly mean SHAP values (Fig. 12)
│   ├── Analysis_RF_PDP_BJ.ipynb                    # 2D partial dependence plots (Figs. 13-14)
│   ├── Visualization_RadiusCalibration_BJ.ipynb    # radius calibration figure (Fig. 5)
│   ├── Visualization_RsquaresCompare_BJ.ipynb      # model comparison figure (Fig. 8)
│   ├── ShapValues_AllSample_BJ_0516.zip            # SHAP values, weekday   (zipped CSV)
│   └── ShapValues_AllSample_BJ_0518.zip            # SHAP values, weekend   (zipped CSV)
├── data/
│   ├── BJ_street_cl.*                              # cleaned street network (shapefile)
│   ├── BJ_street_Attr&POI&BD&pop&dp&Trans.*        # street network + model inputs (shapefile)
│   ├── BJ_Btw.*                                    # unweighted betweenness output (shapefile)
│   ├── BJ_All.gpkg                                 # modelling table: static attributes, one row per segment
│   ├── BJ_All_hourly.csv                           # modelling table: hourly activity intensity (ID, time, y_0516, y_0518)
│   ├── BJ_All_GBC-D.gpkg / _hourly.csv             # same pair for the GBC-D baseline
│   ├── BJ_All_GBC-O&Btw.gpkg / _hourly.csv         # same pair for the GBC-O / Btw baselines
│   └── BJ_Rsquare_<model>_<date>.csv               # R2 / MSE / MAE over 20 random seeds
├── figures/                                        # figures shown in this README
├── requirements.txt
├── CITATION.cff
├── LICENSE                                         # MIT (code)
└── LICENSE-DATA.md                                 # CC BY 4.0 (data) + third-party notices
```

---

## Environment

### Software environment

The analysis was developed and run on **Windows (x64)** with **Python 3.14.4** in Jupyter notebooks (kernel "Python 3"). One notebook, `Network_st_GBC-O_BJ.ipynb`, was last run with Python 3.12.4. Package versions are the ones installed in the original environment and are pinned in [`requirements.txt`](requirements.txt).

| Package | Version | Used for |
|---|---|---|
| Python | 3.14.4 | runtime |
| numpy | 2.4.4 | arrays, numerical work |
| pandas | 3.0.2 | tabular data |
| geopandas | 1.1.3 | reading/writing shapefiles and GeoPackages |
| shapely | 2.1.2 | geometry backend of geopandas |
| pyogrio | 0.12.1 | vector I/O engine of geopandas |
| pyproj | 3.7.2 | coordinate reference systems |
| networkx | 3.6.1 | dual graph and Dijkstra helpers |
| libpysal | 4.14.1 | Queen contiguity for dual-graph construction |
| scikit-learn | 1.8.0 | Random Forest, scaling, CV, partial dependence |
| scipy | 1.16.3 | Mann–Whitney U test, statistics |
| shap | 0.52.0 | SHAP TreeExplainer |
| numba / llvmlite | 0.65.1 / 0.47.0 | dependencies of shap |
| statsmodels | 0.14.6 | LOWESS trend lines |
| matplotlib | 3.10.9 | plotting |
| seaborn | 0.13.2 | plot styling |
| tqdm | 4.67.3 | progress bars |
| ipykernel / jupyterlab | any recent | running the notebooks |

### Environment variables

**No operating-system environment variables are needed.** None of the scripts or notebooks read `os.environ`, and there are no API keys, tokens or service credentials. All file paths are relative to the `codes/` folder (for example `../data/BJ_All.gpkg`), so start Jupyter from the repository and open the notebooks from inside `codes/`.

### Configuration parameters

These are the settings hard-coded in the scripts and notebooks. To change them, edit the corresponding cells.

| Parameter | Value(s) | Where |
|---|---|---|
| Search radius *r* (metric, m) | 800, 1600, 2400, 3200; 1600 selected | `radius=` in `Network_st_*.ipynb` (uncomment the radius you need) |
| Route-choice rule | metric (`betweenness_dual_metric`) or angular (`betweenness_dual_angular`) | `Network_st_*.ipynb` |
| Origin weight attribute | `Source` (set `attribute_s=None` for uniform origins) | `Network_st_*.ipynb` |
| Destination weight attributes | `BS_weight_`, `CP_weight_`, `DR_weight_`, `EN_weight_`, `FD_weight_`, `SP_weight_` (set `attribute_t=None` for uniform destinations) | `Network_st_*.ipynb` |
| Dual-graph edge weights | `metric` (m) and `angular` (rad) | `construct_DualGraph_3.gdf_to_DualGraph` |
| Origin distance decay (Eq. 2) | β₁ = 0.005 (metro), β₂ = 0.05 (bus), W₁ = 0.9, W₂ = 0.1 | pre-computed in the `Source` field |
| Control variables | `depth`, `time`, `poi_den`, `poi_div`, `Pop`, `avg_FAR`, `avg_GCR` | `Analysis_RF_*.ipynb` |
| Random Forest | `n_estimators=100`, `random_state=42`, `n_jobs=-1`; other hyper-parameters left at scikit-learn defaults | `Analysis_RF_*.ipynb` |
| Validation | 5-fold CV (radius calibration); 20 random 80/20 splits with seeds 42–61 (model comparison); 75/25 split (control-only baseline) | `Analysis_RF_BJ.ipynb`, `Analysis_RF_RsquareCompare_BJ.ipynb` |
| Scaling | `StandardScaler` on GBC features (and on the target in the cross-validation notebooks) | `Analysis_RF_*.ipynb` |
| SHAP | `shap.TreeExplainer(rf)` with `approximate=True`, on all 348,936 samples | `Analysis_RF_SHAP_BJ.ipynb` |
| LOWESS | `frac=0.3` | `Analysis_RF_SHAP_dependence_BJ.ipynb` |
| SHAP outlier trimming (plots only) | extreme SHAP values removed per feature (dependence plots) or per feature and hour (hourly plots) before plotting | `Analysis_RF_SHAP_dependence_BJ.ipynb`, `Analysis_RF_SHAP_TimeAvg_BJ.ipynb` |
| PDP | `kind='average'`, `grid_resolution=30`, depth × GBC feature pairs | `Analysis_RF_PDP_BJ.ipynb` |

---

## Installation

All files are ordinary Git files (no Git LFS needed), so you can clone the repository or download it as a ZIP.

```bash
git clone <repository URL>   # copy it from the green "Code" button on this page
cd Gravity-Based-Betweenness-Centrality

# create an environment with Python 3.14 (venv shown; conda works too)
python -m venv .venv
# Windows: .venv\Scripts\activate    macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt

jupyter lab   # then open the notebooks inside codes/
```


---

## Data

All spatial data use **WGS 84 / UTM zone 50N (EPSG:32650)**, with units in metres. Date codes: `0516` = Thursday 16 May 2024 (weekday); `0518` = Saturday 18 May 2024 (weekend).

| File | Format | Rows | Description |
|---|---|---|---|
| `data/BJ_street_cl.*` | Shapefile (`.shp/.shx/.dbf/.prj/.cpg`) | 14,539 | Cleaned street centrelines inside the 4th Ring Road (OSM). Fields: `highway`, `ID`. Input of `Network_st_Btw.ipynb`. |
| `data/BJ_street_Attr&POI&BD&pop&dp&Trans.*` | Shapefile | 14,539 | Street segments with destination weights, control variables and origin-weight terms. Input of `Network_st_GBC*.ipynb`. Its fields are the per-segment columns described in the column dictionary below. |
| `data/BJ_Btw.*` | Shapefile | 14,539 | Unweighted betweenness output at r = 800 m: `aBtw800`, `mBtw800`. |
| `data/BJ_All.gpkg` | GeoPackage (LineString) | 14,539 | **Main modelling table, static part**: one row per street segment with geometry, destination and origin weights, every GBC variable (6 categories × 2 route rules × 4 radii) and the control variables. See the [column dictionary](#column-dictionary-of-bj_allgpkg-and-bj_all_hourlycsv). |
| `data/BJ_All_hourly.csv` | CSV | 348,936 | **Main modelling table, hourly part**: `ID`, `time`, `y_0516`, `y_0518` (one row per segment × hour, in modelling order). |
| `data/BJ_All_GBC-D.gpkg` + `data/BJ_All_GBC-D_hourly.csv` | GeoPackage + CSV | 14,539 + 348,936 | Same pair for the GBC-D baseline: destination-only GBC at 1600 m (`BSmGBC1600` … `SPmGBC1600`, origins weighted uniformly). |
| `data/BJ_All_GBC-O&Btw.gpkg` + `data/BJ_All_GBC-O&Btw_hourly.csv` | GeoPackage + CSV | 14,539 + 348,936 | Same pair for the GBC-O and Btw baselines: `mGBC1600_O` (origin-only GBC, destinations weighted uniformly) and `mBtw1600` (unweighted betweenness). |
| `data/BJ_Rsquare_<model>_<date>.csv` | CSV | 20 | Test-set `R2`, `MSE`, `MAE` for each `Random_Seed` (42–61). `<model>` ∈ `GBC`, `GBC-O`, `GBC-D`, `Btw`, `Weight` (the attractiveness-only baseline, labelled *Attr* in the paper). |
| `codes/ShapValues_AllSample_BJ_<date>.zip` | Zipped CSV | 348,936 | SHAP values of the mGBC1600 Random Forest for every sample. Columns: `global_index`, `time`, then `FEAT_<var>` (model input value; GBC variables standardized) and `SHAP_<var>` for the 6 GBC variables and 7 controls. |

The two SHAP tables are stored as zipped CSVs (72.8 MiB each, one CSV inside each zip) so that every file stays below GitHub's 100 MiB limit; the notebooks read the zips directly (`gpd.read_file` and `pd.read_csv` both accept them). The three `*_hourly.csv` files are identical copies, so that each GeoPackage has its own matching hourly table.

---

## Column dictionary of `BJ_All.gpkg` and `BJ_All_hourly.csv`

The modelling table is stored as two files joined by the street-segment `ID`:

- `BJ_All.gpkg`: one row per street segment (14,539 rows) with every attribute that does not change by hour (groups 1 and 3–6 below);
- `BJ_All_hourly.csv`: one row per segment × hour (14,539 × 24 = 348,936 rows) with `ID`, `time`, `y_0516` and `y_0518` (group 2).

The notebooks rebuild the full long-format table (348,936 rows) with one line right after reading the GeoPackage. It keeps the original row and column order, so the Random Forest results are reproduced exactly:

```python
final_merged = gpd.read_file(r'../data/BJ_All.gpkg')
final_merged = gpd.GeoDataFrame(pd.read_csv(r'../data/BJ_All_hourly.csv', float_precision='round_trip').merge(final_merged, on='ID', how='left'), geometry='geometry', crs=final_merged.crs)[list(final_merged.columns.drop('geometry')) + ['time', 'y_0518', 'y_0516', 'geometry']]
```

`float_precision='round_trip'` makes pandas read every floating-point value exactly as it was written. The baseline pairs (`BJ_All_GBC-D.*`, `BJ_All_GBC-O&Btw.*`) are merged the same way. The column groups are listed below.

### 1. Identifiers and geometry

| Column | Description |
|---|---|
| `fid` | GeoPackage feature ID (1 … 14,539). |
| `geom` | Street-segment centreline (LineString, EPSG:32650). |
| `ID` | Street-segment ID (0 … 14,538); the join key with the hourly table and the same across all data files. |
| `highway` | OSM road class: `residential`, `tertiary`, `secondary`, `trunk`, `primary`, `motorway`. |
| `Shape_Leng` | Segment length (m). |

### 2. Time and dependent variables (activity intensity), in `BJ_All_hourly.csv`

Activity intensity comes from Baidu heatmap points. Each segment is sampled at three evenly spaced points, each point takes an inverse-distance-weighted value from its three nearest heatmap points, and the segment value is the mean of the three.

| Column | Description |
|---|---|
| `ID` | Street-segment ID (join key with `BJ_All.gpkg`). |
| `time` | Hour of day (0–23); also used as a control variable (*Hour*). |
| `y_0516` | Activity intensity of the segment on **16 May 2024 (weekday)** at hour `time`. Target variable of the weekday models. |
| `y_0518` | Activity intensity of the segment on **18 May 2024 (weekend)** at hour `time`. Target variable of the weekend models. |

### 3. Destination weights: social media attractiveness, *D_k*

Street-level attractiveness for POI category *c* (Eq. 1 of the paper), from Dianping POIs within 175 m that are assigned to their nearest segment:

$$\mathrm{Attr}(k,c)=\frac{1}{|\psi(k,c)|}\sum_{p\in\psi(k,c)}\ln(r_p+1)\times s_p$$

where *r_p* is the review count and *s_p* the rating of POI *p*. The value is 0 when the segment has no POI of that category.

| Column | Category (abbreviation) | Dianping POI types |
|---|---|---|
| `BS_weight_` | Business services (BS) | financial services, banks, coworking spaces, commercial buildings, creative industry parks |
| `CP_weight_` | Cultural places (CP) | tourist attractions, museums, exhibition halls, art galleries, concert halls, theatres, parks, squares, natural landscapes, zoos, botanical gardens |
| `DR_weight_` | Drink (DR) | drink shops, cafés, tea houses, bars |
| `EN_weight_` | Entertainment (EN) | theme parks, antiques, parent–child activities, leisure workshops, board games, party houses, fine arts, dance, music, outdoor camping, cinemas |
| `FD_weight_` | Food (FD) | Chinese, Western and fast food, hot pot, barbecue, vegetarian, bakeries and desserts |
| `SP_weight_` | Sports (SP) | sports venues, sports training, gyms, yoga |

### 4. Origin weight: potential population, *O_j*

| Column | Description |
|---|---|
| `dist_metro` | Proximity term for metro stations (exponential distance decay, β₁ = 0.005). Despite its name it is **not** a distance: larger values mean closer to metro stations. |
| `dist_bus` | Proximity term for bus stops (exponential distance decay, β₂ = 0.05). Larger values mean closer to bus stops. |
| `Source` | Origin weight *O_j* used as `attribute_s` in GBC (Eq. 2). In this file `Source = 100 × dist_metro + 10 × dist_bus`. |

### 5. GBC variables (independent variables)

Column names follow **`<CAT><a|m>GBC<r>`**:

- `<CAT>` is the destination category: `BS`, `CP`, `DR`, `EN`, `FD` or `SP` (see group 3);
- `a` means angular shortest paths (aGBC, Eq. 7) and `m` means metric shortest paths (mGBC, Eq. 6);
- `<r>` is the search radius in metres: `800`, `1600`, `2400` or `3200`.

That gives 6 × 2 × 4 = **48 columns**, `BSaGBC800` … `SPmGBC3200`. For example, `FDmGBC1600` is the metric GBC of food destinations within 1600 m. The paper's main models use the **`mGBC1600`** set: `BSmGBC1600`, `CPmGBC1600`, `DRmGBC1600`, `ENmGBC1600`, `FDmGBC1600`, `SPmGBC1600`. Values are raw (unstandardized) and are standardized inside the notebooks before modelling.

### 6. Control variables

| Column | Paper name | Description | Source |
|---|---|---|---|
| `poi_count` | – | Number of POIs (all types) within a 175 m buffer of the segment (used to derive `poi_den`). | Amap, 2024 |
| `poi_den` | POI_den | POI density: `poi_count` ÷ `Shape_Leng` (POIs per metre). | Amap, 2024 |
| `poi_div` | POI_div | POI diversity: information entropy of POI types within the 175 m buffer. | Amap, 2024 |
| `avg_FAR` | FAR | Floor area ratio, averaged over the blocks next to the segment. | GABLE, 2023 |
| `avg_GCR` | GCR | Ground coverage ratio, averaged over the blocks next to the segment. | GABLE, 2023 |
| `Pop` | Pop | Average residential population within the 175 m buffer. | WorldPop, 2024 |
| `depth` | Depth | Street depth: topological steps from major roads (trunk, primary, secondary) in the street graph; lower means more accessible. | OSM, 2024 |
| `time` | Hour | Hour of day (see group 2). | Baidu heatmap |

### Extra columns in the baseline tables

| File | Column | Description |
|---|---|---|
| `BJ_All_GBC-D.gpkg` | `BSmGBC1600` … `SPmGBC1600` | **GBC-D**: metric GBC at 1600 m with destination weights only (`attribute_s=None`, so every origin has weight 1). These replace the 48 GBC columns. |
| `BJ_All_GBC-O&Btw.gpkg` | `mGBC1600_O` | **GBC-O**: metric GBC at 1600 m with origin weights only (`attribute_t=None`, so every destination has weight 1). |
| `BJ_All_GBC-O&Btw.gpkg` | `mBtw1600` | **Btw**: metric betweenness at 1600 m with no origin or destination weights. |

---

## The GBC model and code API

The street network is turned into a **dual graph**: each street segment is a node, and two nodes are linked when the segments share an endpoint. Each edge carries a metric weight (m) and an angular weight (rad, the turn angle between the two segments). For every node *i*:

$$mGBC_{(i,r)}=\sum_{\substack{j,k\in G-\{i\}\\ d^{m}_{jk}\le r}}\frac{n^{m}_{jk}(i)}{n^{m}_{jk}}\cdot\frac{O_j\cdot D_k}{d^{m}_{jk}}$$

Here *n*ᵐⱼₖ(*i*) is the number of shortest metric paths from *j* to *k* that pass through *i*, *n*ᵐⱼₖ is the total number of shortest metric paths from *j* to *k*, *O_j* is the origin weight (`Source`), *D_k* is the destination weight (`<CAT>_weight_`), and *d*ᵐⱼₖ is the metric distance. aGBC uses shortest **angular** paths instead (Eq. 7 of the paper); the OD pairs are still limited by the metric radius *r*. The algorithm extends Brandes' betweenness with bounded distances and node-weight accumulation.

| Function | File | Description |
|---|---|---|
| `gdf_to_DualGraph(gdf, length="st_len", angular="angular", metric="metric")` | `construct_DualGraph_3.py` | Builds an undirected `networkx.Graph` dual graph from a street-segment GeoDataFrame (Queen contiguity via libpysal). Every column of the GeoDataFrame becomes a node attribute. |
| `betweenness_dual_metric(G, weight_m, radius, attribute_s, attribute_t, sources, targets)` | `betweenness_centrality_DualMetric_new.py` | mGBC: Dijkstra on `weight_m` limited to `radius`; returns `{node: value}`. |
| `betweenness_dual_angular(G, weight_m, weight_a, radius, attribute_s, attribute_t, sources, targets)` | `betweenness_centrality_DualAngular_new.py` | aGBC: shortest paths on `weight_a`, with OD pairs limited by the metric `radius`; returns `{node: value}`. |
| `betweenness_dual_metric_N(...)`, `betweenness_dual_angular_N(...)` | `*_N_new.py` | Global variants without a search radius (not used in the paper). |

Setting `attribute_s=None` gives every origin a weight of 1 (GBC-D). Setting `attribute_t=None` gives every destination a weight of 1 (GBC-O). Setting both to `None` gives distance-weighted betweenness (Btw).

```python
import geopandas as gpd
import construct_DualGraph_3
from betweenness_centrality_DualMetric_new import betweenness_dual_metric

st = gpd.read_file("../data/BJ_street_Attr&POI&BD&pop&dp&Trans.shp")
G = construct_DualGraph_3.gdf_to_DualGraph(st, length="Shape_Leng", angular="angular", metric="metric")
nodes = list(G.nodes())
fd_mgbc1600 = betweenness_dual_metric(G, weight_m="metric", radius=1600,
                                      attribute_s="Source", attribute_t="FD_weight_",
                                      sources=nodes, targets=nodes)
st["FDmGBC1600"] = st.index.map(fd_mgbc1600)
```

> **Run time:** each call runs one bounded Dijkstra search from each of the 14,539 segments, so a full sweep over 6 categories × 2 route rules × 4 radii is computationally heavy. The results are already stored in `data/BJ_All.gpkg`, so you can skip step 1 below.

---

## Reproducing the analysis

Run the notebooks from inside `codes/`. Steps 2–6 only need the files in `data/` and `codes/`.

| Step | Notebook | Output | Paper |
|---|---|---|---|
| 1 | `Network_st_GBC.ipynb`, `Network_st_GBC-O_BJ.ipynb`, `Network_st_GBC-D_BJ.ipynb`, `Network_st_Btw.ipynb` | GBC / GBC-O / GBC-D / Btw values per segment (shapefiles in `data/`); merged into the `BJ_All*.gpkg` tables provided | Sect. 4.2, Fig. 7 |
| 2 | `Analysis_RF_BJ.ipynb` → `Visualization_RadiusCalibration_BJ.ipynb` | Radius and route-rule calibration (5-fold CV) and the control-only baseline | Sect. 5.1, Fig. 5 |
| 3 | `Analysis_RF_RsquareCompare_BJ.ipynb` → `Visualization_RsquaresCompare_BJ.ipynb` | `data/BJ_Rsquare_*.csv`, model comparison box plots | Sect. 5.3, Fig. 8 |
| 4 | `Analysis_RF_SHAP_BJ.ipynb` | `codes/ShapValues_AllSample_BJ_*.zip`, SHAP summary plots | Sect. 5.4, Fig. 9 |
| 5 | `Analysis_RF_SHAP_dependence_BJ.ipynb`, `Analysis_RF_SHAP_TimeAvg_BJ.ipynb` | SHAP dependence plots with LOWESS and linear trends; hourly mean SHAP | Sects. 5.4–5.5, Figs. 10–12 |
| 6 | `Analysis_RF_PDP_BJ.ipynb` | 2D partial dependence of GBC × street depth | Sect. 5.6, Figs. 13–14 |

---

## Citation

If you use this code or data, please cite:

```bibtex
@article{Wang2025GBC,
  title   = {Exploring urban activity intensity with Gravity-Based Betweenness Centrality and social media evaluation: A case study of Beijing},
  author  = {Wang, Linghao and Wang, Gaoyuan and Liu, Ziyu and Ma, Rui},
  journal = {Sustainable Cities and Society},
  volume  = {134},
  pages   = {106898},
  year    = {2025},
  doi     = {10.1016/j.scs.2025.106898}
}
```

GitHub also reads [`CITATION.cff`](CITATION.cff) and shows a "Cite this repository" button.

---

## License

- **Code** (`codes/*.py`, `codes/*.ipynb`): [MIT License](LICENSE).
- **Data** (`data/` and `codes/ShapValues_*.zip`): [CC BY 4.0](LICENSE-DATA.md). Some derived data carry third-party terms, for example OpenStreetMap street geometry under ODbL; see [`LICENSE-DATA.md`](LICENSE-DATA.md).
- **Figures** (`figures/`): from the published article and shown here for illustration only. They are not covered by either license.

---

## Acknowledgments

Linghao Wang gratefully acknowledges the support of the Tan Cheng Siong Research Scholarship. The dual-graph construction follows [momepy](https://github.com/pysal/momepy) (Fleischmann, 2019), and the angle helper is adapted from [cityseer](https://github.com/benchmark-urbanism/cityseer-api). The betweenness algorithm builds on Brandes (2001, 2008), the node-weight accumulation in Urban Network Analysis (Sevtsuk & Mekonnen, 2012), and helper functions from [NetworkX](https://networkx.org/).

**Contact:** Linghao Wang (Department of Architecture, National University of Singapore). Corresponding author: Rui Ma (School of Management, Zhengzhou University, ruima@zzu.edu.cn). Questions and bug reports are welcome through [GitHub Issues](../../issues).

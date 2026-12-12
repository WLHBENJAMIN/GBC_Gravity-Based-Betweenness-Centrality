<div align="center">

# GBC

### Exploring urban activity intensity with Gravity-Based Betweenness Centrality and social media evaluation: A case study of Beijing

Linghao Wang<sup>1</sup>, Gaoyuan Wang<sup>2</sup>, Ziyu Liu<sup>3</sup>, Rui Ma<sup>4,*</sup>

<sup>1</sup>Department of Architecture, National University of Singapore &nbsp;·&nbsp;
<sup>2</sup>School of Architecture and Planning, Hunan University &nbsp;·&nbsp;
<sup>3</sup>School of Architecture, Southeast University &nbsp;·&nbsp;
<sup>4</sup>School of Management, Zhengzhou University
<br><sup>*</sup>Corresponding author

*Sustainable Cities and Society* 134 (2025) 106898

[![Paper](https://img.shields.io/badge/Paper-Sustainable%20Cities%20and%20Society-1f6feb)](https://doi.org/10.1016/j.scs.2025.106898)
[![DOI](https://img.shields.io/badge/DOI-10.1016%2Fj.scs.2025.106898-blue)](https://doi.org/10.1016/j.scs.2025.106898)
[![Code license: MIT](https://img.shields.io/badge/Code%20license-MIT-green)](LICENSE)
[![Data license: CC BY 4.0](https://img.shields.io/badge/Data%20license-CC%20BY%204.0-lightgrey)](LICENSE-DATA.md)
<br>
[![Python 3.14.4](https://img.shields.io/badge/Python-3.14.4-3776AB)](#environment)
[![scikit-learn 1.8.0](https://img.shields.io/badge/scikit--learn-1.8.0-F7931E)](#environment)
[![GeoPandas 1.1.3](https://img.shields.io/badge/GeoPandas-1.1.3-139C5A)](#environment)
[![Environment variables: none required](https://img.shields.io/badge/Environment%20variables-none%20required-lightgrey)](#environment-variables)

</div>

---

## Overview

Urban activity intensity is usually explained by the physical built environment. Online reviews add another factor: people choose destinations partly by how other users rate them. **GBC** (**G**ravity-**B**ased Betweenness **C**entrality) brings these evaluations into street-network analysis:

1. Each street segment gets a **destination weight** from the review counts and ratings of nearby Dianping POIs (six categories), and an **origin weight** from its proximity to metro and bus stations.
2. A **gravity term** *O<sub>j</sub>·D<sub>k</sub>/d<sub>jk</sub>* is accumulated along the shortest paths between origin and destination segments, using **metric** (mGBC) or **angular** (aGBC) distance, within a **search radius** *r*.
3. A **Random Forest** predicts hourly activity intensity from Baidu heatmaps; **SHAP** values and **2D partial dependence plots** explain the correlations.

Applied to 14,539 street segments inside Beijing's 4th Ring Road (348,936 segment-hours on one weekday and one weekend day), **mGBC with r = 1600 m** performs best and significantly outperforms all baselines. GBC correlates positively with activity intensity, with clear daily rhythms, and **strong social media evaluations can offset low street accessibility**.

This repository contains the 12 notebooks and 5 Python modules, every shapefile, GeoPackage and CSV table of the study, and the full description of the software environment.

<p align="center">
  <img src="figures/Fig_Method_framework.jpg" width="100%" alt="Method framework: data preparation and GBC construction, model calibration and evaluation, model interpretation">
</p>
<p align="center"><em>Method framework (Fig. 3 in the paper).</em></p>

## Contents

- [Method](#method)
- [Variables](#variables)
- [Results](#results)
- [Environment](#environment): system, package versions, [environment variables](#environment-variables), random seeds
- [Getting started](#getting-started)
- [Data](#data)
- [Citation](#citation)

## Method

<p align="center">
  <img src="figures/Fig_Conceptual_framework.jpg" width="80%" alt="Conceptual framework: built forms, network centrality, urban function and social media information shape urban activity">
</p>
<p align="center"><em>Conceptual framework (Fig. 1).</em></p>

### 1. Origin and destination weights

The **destination weight** of segment *k* for POI category *c* averages the log review count *r<sub>p</sub>* times the rating *s<sub>p</sub>* of the POIs *ψ(k, c)* assigned to that segment (POIs within 175 m, each joined to its nearest segment):

```math
D_k=\mathrm{Attr}(k,c)=\frac{1}{|\psi(k,c)|}\sum_{p\in\psi(k,c)}\ln(r_p+1)\, s_p
```

The **origin weight** approximates the potential population of segment *j* by its distance to the nearest metro and bus stations, with *β*<sub>1</sub> = 0.005, *β*<sub>2</sub> = 0.05, *W*<sub>1</sub> = 0.9 and *W*<sub>2</sub> = 0.1:

```math
O_j = W_1\exp\left(-\beta_1\,\mathrm{dist}(\mathrm{metro},j)\right) + W_2\exp\left(-\beta_2\,\mathrm{dist}(\mathrm{bus},j)\right)
```

### 2. Dual graph and distances

Street segments become nodes and intersections become edges. Each edge carries a **metric** weight (half the summed length of the two segments, m) and an **angular** weight (the turn angle, rad). Shortest paths are found with Dijkstra's algorithm.

### 3. Gravity-based betweenness centrality

For node *i* and search radius *r*:

```math
mGBC_{(i,r)}=\sum_{\substack{j,k\in G-\{i\}\\ d^{m}_{jk}\le r}}\frac{n^{m}_{jk}(i)}{n^{m}_{jk}}\cdot\frac{O_j\, D_k}{d^{m}_{jk}}
```

where *n<sup>m</sup><sub>jk</sub>(i)* is the number of shortest metric paths from *j* to *k* through *i*, and *n<sup>m</sup><sub>jk</sub>* the total number. **aGBC** uses shortest angular paths instead; OD pairs are still limited by the metric radius. Radii of 800, 1600, 2400 and 3200 m are tested.

<p align="center">
  <img src="figures/Fig_Model_explanation.jpg" width="80%" alt="Steps of the GBC model: OD weights, gravity, dual graph, metric and angular shortest paths">
</p>
<p align="center"><em>OD weights and gravity (a–c), dual-graph construction (d–f), and metric versus angular shortest paths within the radius (g–i) (Fig. 4).</em></p>

### 4. Prediction, baselines and interpretation

A Random Forest (100 trees) predicts activity intensity from one set of GBC variables plus seven control variables. The radius and route rule are calibrated with 5-fold cross-validation; the calibrated model is then compared with five baselines over 20 random 80/20 splits:

| Model | Network variables |
|---|---|
| **GBC** | Origin × destination weights (proposed) |
| GBC-O | Origin weights only (destinations weighted 1) |
| GBC-D | Destination weights only (origins weighted 1) |
| Btw | Betweenness without OD weights |
| Attr | Social media attractiveness only, no network |
| Ctrl | Control variables only |

SHAP (TreeExplainer) measures each variable's contribution, and 2D partial dependence plots show how GBC interacts with street depth.

## Variables

**Dependent variable.** Hourly activity intensity of each segment from Baidu heatmaps on Thursday 16 May 2024 (`y_0516`) and Saturday 18 May 2024 (`y_0518`), interpolated to segments by inverse-distance weighting.

**Independent variables.** One GBC variable per POI category, named `<CAT><a|m>GBC<r>`; the main models use `<CAT>mGBC1600`.

| `<CAT>` | Category | Dianping POI types | POIs |
|---|---|---|---:|
| `BS` | Business services | Financial services, banks, coworking spaces, commercial buildings, creative industry parks | 8,649 |
| `CP` | Cultural places | Tourist attractions, museums, exhibition halls, galleries, concert halls, theatres, parks, squares, natural landscapes, zoos, botanical gardens | 3,375 |
| `DR` | Drink | Drink shops, cafés, tea houses, bars | 6,060 |
| `EN` | Entertainment | Theme parks, antiques, parent–child activities, workshops, board games, party houses, fine arts, dance, music, camping, cinemas | 5,246 |
| `FD` | Food | Chinese, Western and fast food, hot pot, barbecue, vegetarian, bakeries and desserts | 40,152 |
| `SP` | Sports | Sports venues, sports training, gyms, yoga | 4,828 |

**Control variables.**

| Variable | Column | Definition | Source |
|---|---|---|---|
| POI density | `poi_den` | POIs within 175 m ÷ segment length | Amap, 2024 |
| POI diversity | `poi_div` | Information entropy of POI types within 175 m | Amap, 2024 |
| Floor area ratio | `avg_FAR` | Mean FAR of the adjacent blocks | GABLE, 2023 |
| Ground coverage ratio | `avg_GCR` | Mean GCR of the adjacent blocks | GABLE, 2023 |
| Residential population | `Pop` | Mean population within 175 m | WorldPop, 2024 |
| Street depth | `depth` | Topological steps from major roads (trunk, primary, secondary) | OSM, 2024 |
| Time slot | `time` | Hour of day (0–23) | Baidu heatmap |

Every field of every data file, grouped by meaning, is described in [`data/README.md`](data/README.md).

## Results

### Search-radius calibration

<p align="center">
  <img src="figures/Fig_Model_calibration_beijing.jpg" width="60%" alt="R-squared of aGBC and mGBC at four search radii, weekday and weekend">
</p>
<p align="center"><em>R² (mean ± SD, 5-fold cross-validation) of aGBC and mGBC at four search radii (Fig. 5).</em></p>

| Model | Weekday R² | Weekend R² |
|---|---|---|
| Ctrl (control variables only) | 0.847 | 0.848 |
| **mGBC, r = 1600 m** | **0.859** | **0.869** |

Metric distance beats angular distance on both days, and 1600 m is the best radius: GBC acts at a local scale.

### Spatial patterns

<p align="center">
  <img src="figures/Fig_Independent_variable.png" width="100%" alt="Maps of the six mGBC1600 variables in Beijing">
</p>
<p align="center"><em>mGBC variables at r = 1600 m (Fig. 7).</em></p>

High values cluster in Beijing's sub-centres: business services in Dongdan, Guomao, Xidan and Zhongguancun; cultural places in the hutong districts (Qianmen, Xisi, Dongsi, Nanluoguxiang); drink, entertainment and food in both historic cores and commercial centres; sports around Gongti and the Olympic Sports Center.

### Comparison with baselines

| Model | Weekday R² | Weekday MSE | Weekday MAE | Weekend R² | Weekend MSE | Weekend MAE |
|---|---|---|---|---|---|---|
| **GBC** | **0.8584** | **43.79** | **4.065** | **0.8672** | **40.26** | **3.928** |
| GBC-O | 0.8525 | 45.59 | 4.157 | 0.8610 | 42.16 | 4.033 |
| GBC-D | 0.8563 | 44.43 | 4.094 | 0.8654 | 40.82 | 3.954 |
| Btw | 0.8508 | 46.12 | 4.179 | 0.8557 | 43.77 | 4.095 |
| Attr | 0.8488 | 46.73 | 4.206 | 0.8546 | 44.09 | 4.110 |

Means over 20 random 80/20 splits (seeds 42–61), from `data/BJ_Rsquare_*.csv`.

<p align="center">
  <img src="figures/Fig_Rsquare_compare_Beijing.jpg" width="100%" alt="Box plots of R-squared, MSE and MAE for GBC and four baselines">
</p>
<p align="center"><em>R², MSE and MAE over 20 splits. Two-sided Mann–Whitney U tests: * p &lt; 0.05, ** p &lt; 0.01, *** p &lt; 0.001 (Fig. 8).</em></p>

- **GBC is best on all three metrics** on both days, and every difference is significant.
- **Origins and destinations together matter.** GBC beats GBC-O, GBC-D and plain betweenness.
- **Attractiveness alone is not enough.** The network carries it to where activity happens.
- **Weekends are predicted more accurately** than weekdays.

### Correlation with activity intensity

<p align="center">
  <img src="figures/Fig_SHAP_dependence_plots_BJ_0516.jpg" width="100%" alt="SHAP dependence plots of the six GBC variables, weekday">
</p>
<p align="center"><em>SHAP dependence of mGBC1600 variables, weekday, with LOWESS and linear trends (Fig. 10).</em></p>

<p align="center">
  <img src="figures/Fig_SHAP_dependence_plots_BJ_0518.jpg" width="100%" alt="SHAP dependence plots of the six GBC variables, weekend">
</p>
<p align="center"><em>The same for the weekend (Fig. 11).</em></p>

- **Weekday:** sports rises strongly and cultural places follow a sharp J-shape; business services, drink and entertainment rise gently; food is flatter.
- **Weekend:** entertainment, cultural places and sports rise steeply; business services turn flat to slightly negative.

### Daily rhythms

<p align="center">
  <img src="figures/Fig_Temporal_avgSHAP_BJ.jpg" width="90%" alt="Hourly mean SHAP values of the six GBC variables, weekday and weekend">
</p>
<p align="center"><em>Hourly mean SHAP values, weekday (red) and weekend (blue) (Fig. 12).</em></p>

Effects peak in the morning and evening on both days. On weekdays the peaks are sharpest for business services; on weekends cultural places, entertainment and food are stronger and last longer.

### Social media evaluation and street accessibility

<p align="center">
  <img src="figures/Fig_PDP_BJ_mGBC1600_0516.jpg" width="100%" alt="2D partial dependence of GBC and street depth, weekday">
</p>
<p align="center"><em>Predicted activity intensity over street depth (x) and GBC (y), weekday (Fig. 13).</em></p>

<p align="center">
  <img src="figures/Fig_PDP_BJ_mGBC1600_0518.jpg" width="100%" alt="2D partial dependence of GBC and street depth, weekend">
</p>
<p align="center"><em>The same for the weekend (Fig. 14).</em></p>

Activity concentrates on the most accessible streets, but high GBC partly offsets greater street depth: on weekdays for business services, drink and entertainment, and on weekends for almost every category.

### Planning implications

<p align="center">
  <img src="figures/Fig_policy_figure.jpg" width="90%" alt="Three planning strategies with case areas in Beijing">
</p>
<p align="center"><em>Planning strategies informed by social media data (Fig. 15).</em></p>

1. **Historic areas:** introduce digitally attractive places while keeping cultural identity (Xisi versus Beihaibei).
2. **Commercial areas:** encourage temporal mixed use to sustain activity after office hours (Jianwai SOHO West versus Guanghua Road).
3. **Low-efficiency areas:** regenerate them with emerging, shareable functions (eastern versus western Dawang Road).

## Environment

All results were produced in one Python installation on Windows. [`requirements.txt`](requirements.txt) pins the versions below.

### System

| Item | Value |
|---|---|
| Operating system | Windows, 64-bit |
| Python | 3.14.4 (python.org installer, per-user installation); `Network_st_GBC-O_BJ.ipynb` was last run with 3.12.4 |
| Package manager | pip |
| Jupyter | Kernel "Python 3" |
| Devices | CPU only; Random Forests use all cores (`n_jobs=-1`) |

### Packages

| Package | Version | Used for |
|---|---|---|
| `numpy` | 2.4.4 | Arrays |
| `pandas` | 3.0.2 | Tables and CSV files |
| `geopandas` | 1.1.3 | Reading and writing shapefiles and GeoPackages |
| `shapely` | 2.1.2 | Geometry engine of GeoPandas |
| `pyogrio` | 0.12.1 | Vector file engine of GeoPandas |
| `pyproj` | 3.7.2 | Coordinate reference systems |
| `networkx` | 3.6.1 | Dual graph and Dijkstra helpers |
| `libpysal` | 4.14.1 | Queen contiguity for the dual graph |
| `scikit-learn` | 1.8.0 | Random Forest, scaling, splits, partial dependence |
| `scipy` | 1.16.3 | Mann–Whitney U tests |
| `shap` | 0.52.0 | TreeExplainer |
| `numba` / `llvmlite` | 0.65.1 / 0.47.0 | Dependencies of shap |
| `statsmodels` | 0.14.6 | LOWESS trends |
| `matplotlib` | 3.10.9 | Plots and maps |
| `seaborn` | 0.13.2 | Plot styling |
| `tqdm` | 4.67.3 | Progress bars |
| `ipykernel`, `jupyterlab` | any recent | Running the notebooks |

### Environment variables

**None need to be set.** No script or notebook reads or sets an environment variable (`os.environ` and `os.getenv` do not appear in the code), there are no API keys or credentials, and every path is relative to `codes/`. Variables that can still matter:

| Variable | Effect |
|---|---|
| `PATH` | Set by the Python installer so that `python` and `pip` point to Python 3.14. |
| `GDAL_DATA`, `PROJ_DATA`, `PROJ_LIB` | Not set by the project. pyogrio and pyproj use the data bundled in their wheels; if another GIS installation sets these system-wide and files fail to open or reproject, unset them. |
| `OMP_NUM_THREADS`, `LOKY_MAX_CPU_COUNT` | Not set by the project. They change only the number of threads (speed); predictions can differ in the last floating-point digits. |

### Random seeds and determinism

| Notebook | Settings |
|---|---|
| `Analysis_RF_BJ` | Radius calibration: `KFold(n_splits=5, shuffle=True, random_state=42)`; control-only baseline: `train_test_split(test_size=0.25, random_state=42)`; Random Forest `random_state=42` |
| `Analysis_RF_RsquareCompare_BJ` | 20 runs with seeds 42–61, used for both `train_test_split(test_size=0.2)` and the Random Forest |
| `Analysis_RF_SHAP_BJ` | Random Forest `random_state=42` on the full dataset; `shap.TreeExplainer(rf)` with `approximate=True` |
| `Analysis_RF_PDP_BJ` | `KFold(n_splits=5, shuffle=True, random_state=42)`; Random Forest `random_state=42`; PDP `grid_resolution=30` |

Other Random Forest hyper-parameters are scikit-learn defaults. Results can differ slightly across operating systems and library versions.

## Getting started

### Repository layout

```
Gravity-Based-Betweenness-Centrality/
├── codes/             12 notebooks, 5 Python modules and the SHAP tables (run notebooks from this folder)
├── data/              Shapefiles, GeoPackages and CSV tables (see data/README.md)
├── figures/           Figures of the paper shown in this README
├── requirements.txt   Pinned packages
├── CITATION.cff
├── LICENSE            MIT (code)
└── LICENSE-DATA.md    CC BY 4.0 (data) and third-party notices
```

### Installation

```bash
git clone https://github.com/WLHBENJAMIN/Gravity-Based-Betweenness-Centrality.git
cd Gravity-Based-Betweenness-Centrality
python -m venv .venv
.venv\Scripts\activate            # Linux and macOS: source .venv/bin/activate
pip install -r requirements.txt
jupyter lab                       # open the notebooks in codes/
```

### Running the notebooks

| Step | Notebook | What it does → output |
|:---:|---|---|
| 1 | [`Network_st_GBC`](codes/Network_st_GBC.ipynb) | GBC for the six categories → `data/BJ_st_GBC_<CAT>_weight_.shp` |
| 2 | [`Network_st_GBC-O_BJ`](codes/Network_st_GBC-O_BJ.ipynb), [`Network_st_GBC-D_BJ`](codes/Network_st_GBC-D_BJ.ipynb), [`Network_st_Btw`](codes/Network_st_Btw.ipynb) | Baselines GBC-O, GBC-D and Btw → `data/BJ_st_GBC-O.shp`, `data/BJ_st_GBC-D_<CAT>_weight_.shp`, `data/BJ_Btw.shp` |
| 3 | [`Analysis_RF_BJ`](codes/Analysis_RF_BJ.ipynb) | Radius and route-rule calibration; control-only baseline |
| 4 | [`Visualization_RadiusCalibration_BJ`](codes/Visualization_RadiusCalibration_BJ.ipynb) | Fig. 5 |
| 5 | [`Analysis_RF_RsquareCompare_BJ`](codes/Analysis_RF_RsquareCompare_BJ.ipynb) | 20-split comparison → `data/BJ_Rsquare_*.csv` |
| 6 | [`Visualization_RsquaresCompare_BJ`](codes/Visualization_RsquaresCompare_BJ.ipynb) | Fig. 8 with Mann–Whitney U tests |
| 7 | [`Analysis_RF_SHAP_BJ`](codes/Analysis_RF_SHAP_BJ.ipynb) | SHAP values → `codes/ShapValues_AllSample_BJ_*.zip`; summary plots |
| 8 | [`Analysis_RF_SHAP_dependence_BJ`](codes/Analysis_RF_SHAP_dependence_BJ.ipynb) | Figs. 10–11 |
| 9 | [`Analysis_RF_SHAP_TimeAvg_BJ`](codes/Analysis_RF_SHAP_TimeAvg_BJ.ipynb) | Fig. 12 |
| 10 | [`Analysis_RF_PDP_BJ`](codes/Analysis_RF_PDP_BJ.ipynb) | Figs. 13–14 |

- **Steps 1–2 can be skipped.** Each call runs one bounded Dijkstra search from all 14,539 segments, so the full sweep is slow; its results are already in `data/BJ_All*.gpkg`. Uncomment the radius you need in these notebooks.
- **Two-file modelling tables.** Each `BJ_All*.gpkg` holds one row per segment and is merged with its `*_hourly.csv` by one line right after it is read, which restores the original 348,936-row table in its original order.
- **Changes from the original notebooks.** Comments and printed text were translated into English, absolute Windows paths became relative paths, the merge line above was added, and the SHAP tables are written and read as zipped CSVs. The models themselves are unchanged.

### Code modules

| Function | File | Description |
|---|---|---|
| `gdf_to_DualGraph(gdf, length, angular, metric)` | `construct_DualGraph_3.py` | Street segments → NetworkX dual graph with metric and angular edge weights |
| `betweenness_dual_metric(G, weight_m, radius, attribute_s, attribute_t, ...)` | `betweenness_centrality_DualMetric_new.py` | mGBC |
| `betweenness_dual_angular(G, weight_m, weight_a, radius, attribute_s, attribute_t, ...)` | `betweenness_centrality_DualAngular_new.py` | aGBC |
| `betweenness_dual_metric_N`, `betweenness_dual_angular_N` | `*_N_new.py` | Global variants without a radius (not used in the paper) |

`attribute_s` is the origin weight field (`Source`) and `attribute_t` the destination weight field (`<CAT>_weight_`); `None` weights every node 1, which gives GBC-D, GBC-O or Btw.

## Data

- **Study area:** Beijing inside the 4th Ring Road (about 302 km²), 14,539 street segments.
- **Activity intensity:** Baidu heatmap, hourly, 16 May 2024 (weekday) and 18 May 2024 (weekend).
- **Social media evaluation:** Dianping review counts and ratings of 68,310 POIs in six categories.
- **Controls and origins:** Amap POIs, GABLE buildings (FAR, GCR), WorldPop population, OpenStreetMap streets (depth), and metro and bus station locations.

All spatial layers use WGS 84 / UTM zone 50N (EPSG:32650). The repository holds every shapefile (3 layers), GeoPackage (3), CSV table (13) and zipped SHAP table (2) of the study. [`data/README.md`](data/README.md) lists every file and its fields.

## Citation

If you find this work useful, please cite:

```bibtex
@article{wang2025gbc,
  title   = {Exploring urban activity intensity with Gravity-Based Betweenness Centrality and social media evaluation: A case study of Beijing},
  author  = {Wang, Linghao and Wang, Gaoyuan and Liu, Ziyu and Ma, Rui},
  journal = {Sustainable Cities and Society},
  volume  = {134},
  pages   = {106898},
  year    = {2025},
  doi     = {10.1016/j.scs.2025.106898}
}
```

## License

The code is released under the [MIT License](LICENSE). The data in `data/` and the SHAP tables are released under [CC BY 4.0](LICENSE-DATA.md); street geometry derived from OpenStreetMap remains under the ODbL, and the other sources keep their own terms. The figures in `figures/` appear in the paper (© 2025 Elsevier Ltd.) and are not covered by either license.

## Acknowledgements

Linghao Wang gratefully acknowledges the support of the Tan Cheng Siong Research Scholarship. The dual-graph construction follows [momepy](https://github.com/pysal/momepy), and the angle helper is adapted from [cityseer](https://github.com/benchmark-urbanism/cityseer-api).

## Contact

<<<<<<< HEAD
For questions about the paper, contact the corresponding author, Rui Ma (ruima@zzu.edu.cn), School of Management, Zhengzhou University. For questions about the code, please [open an issue](https://github.com/WLHBENJAMIN/Gravity-Based-Betweenness-Centrality/issues).
=======
**Contact:** Linghao Wang (Department of Architecture, National University of Singapore), e0998127@u.nus.edu.
>>>>>>> fac84e894a02e88789c695d0b67c27df549b84cf

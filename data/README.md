# Data

All spatial layers use **WGS 84 / UTM zone 50N (EPSG:32650)**, in metres. Date codes: `0516` = Thursday 16 May 2024 (weekday), `0518` = Saturday 18 May 2024 (weekend).

## Files

| File | Rows | Content |
|---|---:|---|
| `BJ_street_cl.*` (shapefile) | 14,539 | Cleaned street centrelines inside the 4th Ring Road. Fields: `highway`, `ID`. Input of `Network_st_Btw`. |
| `BJ_street_Attr&POI&BD&pop&dp&Trans.*` (shapefile) | 14,539 | Street segments with destination weights, origin weight and control variables. Input of `Network_st_GBC*`. |
| `BJ_Btw.*` (shapefile) | 14,539 | Betweenness without OD weights at r = 800 m: `aBtw800`, `mBtw800`. |
| `BJ_All.gpkg` | 14,539 | **Main modelling table, static part**: one row per segment (groups 1, 3–6 below). |
| `BJ_All_hourly.csv` | 348,936 | **Main modelling table, hourly part**: one row per segment × hour (group 2). |
| `BJ_All_GBC-D.gpkg` + `BJ_All_GBC-D_hourly.csv` | 14,539 + 348,936 | Same pair for the GBC-D baseline. |
| `BJ_All_GBC-O&Btw.gpkg` + `BJ_All_GBC-O&Btw_hourly.csv` | 14,539 + 348,936 | Same pair for the GBC-O and Btw baselines. |
| `BJ_Rsquare_<model>_<date>.csv` | 20 | Test-set `R2`, `MSE`, `MAE` for each `Random_Seed` (42–61). `<model>`: `GBC`, `GBC-O`, `GBC-D`, `Btw`, `Weight` (= *Attr* in the paper). |
| `../codes/ShapValues_AllSample_BJ_<date>.zip` | 348,936 | SHAP values of the mGBC1600 Random Forest for every sample (one CSV inside each zip). |

The three `*_hourly.csv` files are identical. Each GeoPackage is joined to its hourly table by `ID`; the notebooks do this in one line, which restores the original long table (348,936 rows) in its original row and column order:

```python
final_merged = gpd.read_file(r'../data/BJ_All.gpkg')
final_merged = gpd.GeoDataFrame(pd.read_csv(r'../data/BJ_All_hourly.csv', float_precision='round_trip').merge(final_merged, on='ID', how='left'), geometry='geometry', crs=final_merged.crs)[list(final_merged.columns.drop('geometry')) + ['time', 'y_0518', 'y_0516', 'geometry']]
```

## Fields of `BJ_All.gpkg` and `BJ_All_hourly.csv`

### 1. Identifiers and geometry

| Field | Description |
|---|---|
| `fid` | GeoPackage feature ID (1 … 14,539) |
| `geom` | Street-segment centreline (LineString) |
| `ID` | Street-segment ID (0 … 14,538); join key, the same in every file |
| `highway` | OSM road class: `residential`, `tertiary`, `secondary`, `trunk`, `primary`, `motorway` |
| `Shape_Leng` | Segment length (m) |

### 2. Time and activity intensity (`BJ_All_hourly.csv`)

Each segment is sampled at three evenly spaced points; each point takes an inverse-distance-weighted value from its three nearest Baidu heatmap points, and the segment value is their mean.

| Field | Description |
|---|---|
| `ID` | Street-segment ID |
| `time` | Hour of day (0–23); also a control variable |
| `y_0516` | Activity intensity on 16 May 2024 at hour `time` (weekday target) |
| `y_0518` | Activity intensity on 18 May 2024 at hour `time` (weekend target) |

### 3. Destination weights *D<sub>k</sub>* (social media attractiveness)

Mean of ln(review count + 1) × rating over the Dianping POIs of one category assigned to the segment (POIs within 175 m, joined to their nearest segment); 0 where the segment has none.

| Field | Category |
|---|---|
| `BS_weight_` | Business services |
| `CP_weight_` | Cultural places |
| `DR_weight_` | Drink |
| `EN_weight_` | Entertainment |
| `FD_weight_` | Food |
| `SP_weight_` | Sports |

### 4. Origin weight *O<sub>j</sub>* (potential population)

| Field | Description |
|---|---|
| `dist_metro` | Metro-station proximity term (exponential distance decay, β₁ = 0.005). Not a distance: larger means closer. |
| `dist_bus` | Bus-stop proximity term (exponential distance decay, β₂ = 0.05). Larger means closer. |
| `Source` | Origin weight used by GBC; in this file `Source = 100 × dist_metro + 10 × dist_bus` |

### 5. GBC variables

Named **`<CAT><a|m>GBC<r>`**: `<CAT>` is one of the six categories of group 3, `a` = angular and `m` = metric shortest paths, `<r>` = search radius in metres (800, 1600, 2400, 3200). That makes 48 fields, `BSaGBC800` … `SPmGBC3200`. The main models use `BSmGBC1600` … `SPmGBC1600`. Values are raw; the notebooks standardize them.

### 6. Control variables

| Field | Description | Source |
|---|---|---|
| `poi_count` | Number of POIs within 175 m (used for `poi_den`) | Amap, 2024 |
| `poi_den` | `poi_count` ÷ `Shape_Leng` (POIs per metre) | Amap, 2024 |
| `poi_div` | Information entropy of POI types within 175 m | Amap, 2024 |
| `avg_FAR` | Floor area ratio, mean of the adjacent blocks | GABLE, 2023 |
| `avg_GCR` | Ground coverage ratio, mean of the adjacent blocks | GABLE, 2023 |
| `Pop` | Mean residential population within 175 m | WorldPop, 2024 |
| `depth` | Street depth: topological steps from major roads (trunk, primary, secondary); lower is more accessible | OSM, 2024 |

## Baseline tables

`BJ_All_GBC-D.gpkg` and `BJ_All_GBC-O&Btw.gpkg` hold groups 1, 3, 4 and 6, with these network variables instead of group 5:

| File | Field | Description |
|---|---|---|
| `BJ_All_GBC-D.gpkg` | `BSmGBC1600` … `SPmGBC1600` | **GBC-D**: metric GBC at 1600 m with destination weights only (every origin weighted 1) |
| `BJ_All_GBC-O&Btw.gpkg` | `mGBC1600_O` | **GBC-O**: metric GBC at 1600 m with origin weights only (every destination weighted 1) |
| `BJ_All_GBC-O&Btw.gpkg` | `mBtw1600` | **Btw**: metric betweenness at 1600 m without OD weights |

## SHAP tables

`ShapValues_AllSample_BJ_<date>.zip` (in `codes/`) contains one CSV with `global_index` (row of the modelling table), `time`, and for each of the 6 mGBC1600 variables and 7 controls a pair of columns: `FEAT_<var>` (model input; GBC variables standardized) and `SHAP_<var>` (SHAP value).

## Sources

Baidu heatmap (activity intensity), Dianping (POI reviews and ratings), Amap (POIs), GABLE (Sun et al., 2024; buildings), WorldPop (population) and OpenStreetMap (streets). Terms of use are summarised in [`../LICENSE-DATA.md`](../LICENSE-DATA.md).

# Fog Validation Plotting Tool

Plots and compares lidar point-cloud validation data (clean, real-fog, synthetic-fog) across range bins.

## Prerequisites

```bash
pip install -r requirements.txt
```

## Input Data

The scripts accept two CSVs (passed via `--counts` and `--intensity`):

- **counts** — required columns: `Range_Min, Range_Max, Range_Center, Clean_Count, Real_Count, Synth_Count`
- **intensity** (optional) — required columns: `Range_Center, Clean_Intensity_Mean, Real_Intensity_Mean, Synth_Intensity_Mean`

These match the `range_binned_metrics.csv` and `intensity_ratio_by_distance.csv` produced by the `lidar-fault-localization` pipeline.

## Quick Start

If your CSVs are in `data/` as `counts.csv` and `intensity.csv`:

```bash
./run_all.sh            # default ref-range = 15 m
./run_all.sh 20         # override ref-range
```

## Pointing at External Data
You need to add the data you want to plot to the data folder as a csv file. This would be the output of the feature/mcap files. 

You can pass any CSV paths directly. For example, using validation results from the lidar project:

```bash
SRC="/path/to/lidar-fault-localization/results/validation/match3/match3_data_20260220_000507"

python3 raw_analysis.py \
    --counts "$SRC/range_binned_metrics.csv" \
    --intensity "$SRC/intensity_ratio_by_distance.csv" \
    --output-dir outputs/match3/raw

python3 normalized_analysis.py \
    --counts "$SRC/range_binned_metrics.csv" \
    --intensity "$SRC/intensity_ratio_by_distance.csv" \
    --ref-range 15 \
    --output-dir outputs/match3/normalized
```

## Running Individually

**Raw analysis** — survival ratios, decay rates, baseline, and intensity plots:

```bash
python3 raw_analysis.py --counts <counts.csv> --intensity <intensity.csv> --output-dir outputs/raw
```

**Normalized analysis** — self-normalized curves, fog-isolated signal, and alpha estimation:

```bash
python3 normalized_analysis.py --counts <counts.csv> --intensity <intensity.csv> \
    --ref-range 15 --output-dir outputs/normalized
```

## Validation Results — Match 1–5 (2026-02-23)

Data source: `/media/max/Linux Mint 21_3 Cinnamon 64-bit/Results_Final/Validation_ Results/`

### match1 (`match1_data_20260223_140608`)

```bash
python3 raw_analysis.py \
    --counts "/media/max/Linux Mint 21_3 Cinnamon 64-bit/Results_Final/Validation_ Results/match1_data_20260223_140608/range_binned_metrics.csv" \
    --intensity "/media/max/Linux Mint 21_3 Cinnamon 64-bit/Results_Final/Validation_ Results/match1_data_20260223_140608/intensity_ratio_by_distance.csv" \
    --output-dir outputs/match1/raw

python3 normalized_analysis.py \
    --counts "/media/max/Linux Mint 21_3 Cinnamon 64-bit/Results_Final/Validation_ Results/match1_data_20260223_140608/range_binned_metrics.csv" \
    --intensity "/media/max/Linux Mint 21_3 Cinnamon 64-bit/Results_Final/Validation_ Results/match1_data_20260223_140608/intensity_ratio_by_distance.csv" \
    --ref-range 15 \
    --output-dir outputs/match1/normalized
```

### match2 (`match2_data_20260223_140537`)

```bash
python3 raw_analysis.py \
    --counts "/media/max/Linux Mint 21_3 Cinnamon 64-bit/Results_Final/Validation_ Results/match2_data_20260223_140537/range_binned_metrics.csv" \
    --intensity "/media/max/Linux Mint 21_3 Cinnamon 64-bit/Results_Final/Validation_ Results/match2_data_20260223_140537/intensity_ratio_by_distance.csv" \
    --output-dir outputs/match2/raw

python3 normalized_analysis.py \
    --counts "/media/max/Linux Mint 21_3 Cinnamon 64-bit/Results_Final/Validation_ Results/match2_data_20260223_140537/range_binned_metrics.csv" \
    --intensity "/media/max/Linux Mint 21_3 Cinnamon 64-bit/Results_Final/Validation_ Results/match2_data_20260223_140537/intensity_ratio_by_distance.csv" \
    --ref-range 15 \
    --output-dir outputs/match2/normalized
```

### match3 (`match3_data_20260223_122352`)

```bash
python3 raw_analysis.py \
    --counts "/media/max/Linux Mint 21_3 Cinnamon 64-bit/Results_Final/Validation_ Results/match3_data_20260223_122352/range_binned_metrics.csv" \
    --intensity "/media/max/Linux Mint 21_3 Cinnamon 64-bit/Results_Final/Validation_ Results/match3_data_20260223_122352/intensity_ratio_by_distance.csv" \
    --output-dir outputs/match3/raw

python3 normalized_analysis.py \
    --counts "/media/max/Linux Mint 21_3 Cinnamon 64-bit/Results_Final/Validation_ Results/match3_data_20260223_122352/range_binned_metrics.csv" \
    --intensity "/media/max/Linux Mint 21_3 Cinnamon 64-bit/Results_Final/Validation_ Results/match3_data_20260223_122352/intensity_ratio_by_distance.csv" \
    --ref-range 15 \
    --output-dir outputs/match3/normalized
```

### match4 (`match4_data_20260223_135222`)

```bash
python3 raw_analysis.py \
    --counts "/media/max/Linux Mint 21_3 Cinnamon 64-bit/Results_Final/Validation_ Results/match4_data_20260223_135222/range_binned_metrics.csv" \
    --intensity "/media/max/Linux Mint 21_3 Cinnamon 64-bit/Results_Final/Validation_ Results/match4_data_20260223_135222/intensity_ratio_by_distance.csv" \
    --output-dir outputs/match4/raw

python3 normalized_analysis.py \
    --counts "/media/max/Linux Mint 21_3 Cinnamon 64-bit/Results_Final/Validation_ Results/match4_data_20260223_135222/range_binned_metrics.csv" \
    --intensity "/media/max/Linux Mint 21_3 Cinnamon 64-bit/Results_Final/Validation_ Results/match4_data_20260223_135222/intensity_ratio_by_distance.csv" \
    --ref-range 15 \
    --output-dir outputs/match4/normalized
```

### match5 (`match5_data_20260223_135809`)

```bash
python3 raw_analysis.py \
    --counts "/media/max/Linux Mint 21_3 Cinnamon 64-bit/Results_Final/Validation_ Results/match5_data_20260223_135809/range_binned_metrics.csv" \
    --intensity "/media/max/Linux Mint 21_3 Cinnamon 64-bit/Results_Final/Validation_ Results/match5_data_20260223_135809/intensity_ratio_by_distance.csv" \
    --output-dir outputs/match5/raw

python3 normalized_analysis.py \
    --counts "/media/max/Linux Mint 21_3 Cinnamon 64-bit/Results_Final/Validation_ Results/match5_data_20260223_135809/range_binned_metrics.csv" \
    --intensity "/media/max/Linux Mint 21_3 Cinnamon 64-bit/Results_Final/Validation_ Results/match5_data_20260223_135809/intensity_ratio_by_distance.csv" \
    --ref-range 15 \
    --output-dir outputs/match5/normalized
```

## Changing the Beer-Lambert Reference Visibility Curves

Several plots overlay theoretical Beer-Lambert attenuation curves to give a visual reference for what a given meteorological visibility looks like. The relationship used is:

```
survival(r) = exp(-2 * α * r)     where α = 3.0 / V
```

`V` is the meteorological visibility in metres and `α` is the extinction coefficient.

The curves are currently drawn at **V = 80 m, 100 m, and 150 m**. To change them, edit the list of `(V, linestyle, colour)` tuples that appear in the relevant plot functions. The same pattern is used in both scripts:

**`raw_analysis.py`** — appears in `plot_survival_ratios`, `plot_log_survival`, and `plot_intensity_ratio`:

```python
for V, ls, c in [(80, ':', '#e67e22'), (100, '-.', '#9b59b6'), (150, '--', '#1abc9c')]:
```

**`normalized_analysis.py`** — appears in `plot_fog_isolated`, `plot_alpha_estimation`, and `plot_normalized_intensity`:

```python
for V, ls, c in [(80, ':', '#e67e22'), (100, '-.', '#9b59b6'), (150, '--', '#1abc9c')]:
```

To add, remove, or change a curve just edit the list. For example, to show V = 50 m, 100 m, and 200 m:

```python
for V, ls, c in [(50, ':', '#e67e22'), (100, '-.', '#9b59b6'), (200, '--', '#1abc9c')]:
```

You can also change `--ref-range` (normalized script only) to shift the normalization anchor point — this affects which range bin is treated as the reference (default 15 m):

```bash
python3 normalized_analysis.py --counts ... --ref-range 25 --output-dir ...
```

## Outputs

Each analysis produces PDF plots and a `*_summary.csv` in its output directory.

| Script | Plots |
|---|---|
| `raw_analysis.py` | point counts (log + linear), survival ratios, log survival, decay rate, baseline, intensity absolute, intensity ratio, survival-vs-intensity scatter |
| `normalized_analysis.py` | self-normalized density, fog-isolated decay, alpha estimation, normalized intensity, intensity ratio |

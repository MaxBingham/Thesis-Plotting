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

## Outputs

Each analysis produces PDF plots and a `*_summary.csv` in its output directory.

| Script | Plots |
|---|---|
| `raw_analysis.py` | point counts (log + linear), survival ratios, log survival, decay rate, baseline, intensity absolute, intensity ratio, survival-vs-intensity scatter |
| `normalized_analysis.py` | self-normalized density, fog-isolated decay, alpha estimation, normalized intensity, intensity ratio |

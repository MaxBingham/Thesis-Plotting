# Localization Plotting Logic

Plot localization results (APE / RPE) for KITTI sequences 00–10 under various fog visibility conditions using the [evo](https://github.com/MichaelGrupp/evo) toolbox.

## Installation

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

`requirements.txt` includes: `evo`, `numpy`, `matplotlib`, `pandas`, `pyyaml`.

## Usage

```
python3 Plotting_Evo.py [OPTIONS]
```

### Options

| Flag | Description | Default |
|---|---|---|
| `--csv-file PATH` | CSV with localization metrics | built-in path |
| `--results-dir PATH` | Directory containing raw result directories (timestamp-named) | built-in path |
| `--output-dir PATH` | Root output folder for generated plots | `./plots` |
| `--sequences SEQ [SEQ ...]` | Filter by sequence (e.g. `00 01 07`) | all |
| `--visibility VIS [VIS ...]` | Filter by visibility in meters (e.g. `30 50 70`) | all |
| `--skip-maps` | Skip trajectory map plots (faster) | off |
| `--summary-only` | Only generate metrics-vs-visibility PDFs from the CSV (no raw trajectory data needed) | off |

### Examples

**Summary plots only** (recommended when you only have the CSV and no raw trajectory directories):

```bash
python3 Plotting_Evo.py \
    --csv-file "/path/to/THESIS_DATA_LOCALIZATION.csv" \
    --summary-only
```

**Full mode** (needs timestamp-named directories with trajectory files and `evo/ape.zip`, `evo/rpe.zip`):

```bash
python3 Plotting_Evo.py \
    --csv-file "/path/to/THESIS_DATA_LOCALIZATION.csv" \
    --results-dir "/path/to/results"
```

**Concrete example** (fog/distance experiment on external drive):

```bash
python3 Plotting_Evo.py \
    --csv-file \
    "/media/ubuntu/Linux Mint 21_3 Cinnamon 64-bit/Results_Final/Localization/localization_metrics_fog_distance_seq00_01_02_03_04_05_06_07_08_09_10_20260223_115616.csv" \
    --results-dir \
    "/media/ubuntu/Linux Mint 21_3 Cinnamon 64-bit/Results_Final/Localization/results"
```

**Filter by sequence and visibility:**

```bash
python3 Plotting_Evo.py \
    --csv-file "/path/to/metrics.csv" \
    --results-dir "/path/to/results" \
    --sequences 00 07 \
    --visibility 30 50 70
```

## Output

Plots are saved under `./plots/run_<timestamp>/`:

- **Full mode** — per-sequence PDFs for APE and RPE (trajectory + error-vs-frames).
- **Summary-only mode** — `seq_XX/summary/metrics_vs_visibility.pdf` for each sequence, showing APE and RPE mean ± std vs. visibility distance.

## Shell Tips

Paths containing **spaces or special characters** (parentheses, etc.) must be wrapped in double quotes. When splitting a long command across multiple lines, end each line with `\`:

```bash
python3 Plotting_Evo.py \
    --csv-file "/path/with spaces/data.csv" \
    --results-dir "/path/with (parens)/results"
```

Without `\`, the shell treats each line as a separate command — this is what causes `python3` to open an interactive REPL instead of running the script.

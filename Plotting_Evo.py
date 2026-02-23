#!/usr/bin/env python3
"""
Plot localization results using evo CLI.
Simple, reliable, publication-quality plots.
"""

import argparse
import subprocess
from pathlib import Path
from datetime import datetime
import pandas as pd
import numpy as np
import matplotlib
import matplotlib.pyplot as plt

# Headless matplotlib for summary plots only
matplotlib.use('Agg')
plt.rcParams.update({
    'font.family': 'serif',
    'font.size': 10,
    'axes.labelsize': 11,
    'axes.titlesize': 12,
    'legend.fontsize': 9,
    'figure.dpi': 150,
    'savefig.bbox': 'tight',
})


def find_result_directory(base_dir, csv_row):
    """Find the result directory corresponding to a CSV row."""
    base_path = Path(base_dir)
    sequence = csv_row['sequence']
    csv_timestamp = pd.to_datetime(csv_row['timestamp'])

    seq_str = f"{int(sequence):02d}" if isinstance(sequence, (int, float)) else str(sequence).zfill(2)
    time_window = pd.Timedelta(minutes=5)

    candidates = []
    for dir_path in sorted(base_path.glob("2026-*")):
        try:
            dir_timestamp = pd.to_datetime(dir_path.name, format='%Y-%m-%d_%H-%M-%S')
        except Exception:
            continue

        if abs(dir_timestamp - csv_timestamp) > time_window:
            continue

        traj_files = list(dir_path.glob(f"{seq_str}_poses_tum.txt")) + \
                     list(dir_path.glob(f"{seq_str}_poses_kitti.txt"))
        if not traj_files:
            continue

        evo_dir = dir_path / "evo"
        if not (evo_dir / "ape.zip").exists() or not (evo_dir / "rpe.zip").exists():
            continue

        candidates.append((abs(dir_timestamp - csv_timestamp), dir_path))

    if not candidates:
        return None

    candidates.sort(key=lambda x: x[0])
    return candidates[0][1]


def plot_metric_cli(result_dir, seq, visibility, metric_name, output_dir):
    """
    One CLI call → trajectory map + error vs frames (multi-page PDF).
    No GUI window opened.
    """
    seq_dir = output_dir / f"seq_{seq}"
    seq_dir.mkdir(exist_ok=True)

    seq_str = f"{int(seq):02d}" if isinstance(seq, (int, float)) else str(seq).zfill(2)
    metric_lower = metric_name.lower()

    # Try KITTI first, then TUM
    kitti_est = result_dir / f"{seq_str}_poses_kitti.txt"
    kitti_gt = result_dir / f"{seq_str}_gt_kitti.txt"
    tum_est = result_dir / f"{seq_str}_poses_tum.txt"
    tum_gt = result_dir / f"{seq_str}_gt_tum.txt"

    if kitti_est.exists() and kitti_gt.exists():
        fmt = "kitti"
        est_file = str(kitti_est)
        gt_file = str(kitti_gt)
        plot_mode = "xz"
    elif tum_est.exists() and tum_gt.exists():
        fmt = "tum"
        est_file = str(tum_est)
        gt_file = str(tum_gt)
        plot_mode = "xy"
    else:
        print(f"  ⚠ Skipping {metric_name}: no trajectory files found")
        return None

    output_path = seq_dir / f"vis{visibility}m_{metric_lower}.pdf"

    cmd = [
        f"evo_{metric_lower}", fmt,
        gt_file, est_file,
        "--plot_mode", plot_mode,
        "--save_plot", str(output_path),
    ]

    try:
        subprocess.run(cmd, check=True, capture_output=True, text=True)
        return output_path
    except subprocess.CalledProcessError as e:
        print(f"  ✗ evo CLI failed: {e.stderr.strip()}")
        return None


def plot_metrics_vs_visibility(df_seq, seq, output_dir):
    """Plot APE and RPE mean ± std vs visibility for a sequence."""
    seq_dir = output_dir / f"seq_{seq}" / "summary"
    seq_dir.mkdir(parents=True, exist_ok=True)

    df_sorted = df_seq.sort_values('visibility')
    visibility = df_sorted['visibility'].values
    ape_mean = df_sorted['ape_mean'].values
    ape_std  = df_sorted['ape_std'].values
    rpe_mean = df_sorted['rpe_mean'].values
    rpe_std  = df_sorted['rpe_std'].values

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4))

    ax1.plot(visibility, ape_mean, 'b-o',
             linewidth=2, markersize=6, markeredgecolor='darkblue', markeredgewidth=1,
             label='mean')
    ax1.fill_between(visibility, ape_mean - ape_std, ape_mean + ape_std,
                     alpha=0.2, color='blue', label='±1 std')
    ax1.set_xlabel('Visibility [m]')
    ax1.set_ylabel('APE [m]')
    ax1.set_title(f'APE vs Visibility - Seq {seq}', fontweight='bold')
    ax1.legend()
    ax1.grid(True, alpha=0.3)
    ax1.set_xlim(visibility.min() - 10, visibility.max() + 10)

    ax2.plot(visibility, rpe_mean, 'r-o',
             linewidth=2, markersize=6, markeredgecolor='darkred', markeredgewidth=1,
             label='mean')
    ax2.fill_between(visibility, rpe_mean - rpe_std, rpe_mean + rpe_std,
                     alpha=0.2, color='red', label='±1 std')
    ax2.set_xlabel('Visibility [m]')
    ax2.set_ylabel('RPE [m]')
    ax2.set_title(f'RPE vs Visibility - Seq {seq}', fontweight='bold')
    ax2.legend()
    ax2.grid(True, alpha=0.3)
    ax2.set_xlim(visibility.min() - 10, visibility.max() + 10)

    output_path = seq_dir / "metrics_vs_visibility.pdf"
    plt.tight_layout()
    plt.savefig(output_path, format='pdf')
    plt.close()

    return output_path


def main():
    parser = argparse.ArgumentParser(
        description="Plot localization results using evo CLI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python plot_cli.py
  python plot_cli.py --sequences 04 --visibility 190
  python plot_cli.py --sequences 00 01 07 --skip-maps
        """
    )
    parser.add_argument('--csv-file', type=Path,
        default=Path('/media/max/Linux Mint 21_3 Cinnamon 64-bit/Results/Localization(to be plotted)/Results_RangeBias/localization_metrics_fog_distance_seq00_01_02_03_04_05_06_07_08_09_10_20260205_180025.csv'))
    parser.add_argument('--results-dir', type=Path,
        default=Path('/media/max/Linux Mint 21_3 Cinnamon 64-bit/Results/Localization(to be plotted)/Results_RangeBias'))
    parser.add_argument('--output-dir', type=Path,
        default=Path('/home/max/Development/Localization Plotting Logic/plots'))
    parser.add_argument('--sequences', nargs='+', default=None)
    parser.add_argument('--visibility', nargs='+', type=int, default=None)
    parser.add_argument('--skip-maps', action='store_true', help='Skip trajectory map plots')
    parser.add_argument('--summary-only', action='store_true',
        help='Skip evo CLI plots; only generate summary metrics-vs-visibility plots from CSV')

    args = parser.parse_args()

    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    run_dir = args.output_dir / f"run_{timestamp}"
    run_dir.mkdir(parents=True, exist_ok=True)

    print("=" * 70)
    print("LOCALIZATION PLOTTING (evo CLI)")
    print("=" * 70)
    print(f"CSV file:    {args.csv_file}")
    if not args.summary_only:
        print(f"Results dir: {args.results_dir}")
    print(f"Output dir:  {run_dir}")
    print()

    # Read and filter CSV
    df = pd.read_csv(args.csv_file)
    df['sequence'] = df['sequence'].apply(
        lambda x: f"{int(x):02d}" if pd.notna(x) else "unknown"
    )

    print(f"Found {len(df)} entries")
    print(f"Sequences:  {sorted(df['sequence'].unique())}")
    print(f"Visibility: {sorted(df['visibility'].unique())}")
    print()

    if args.sequences:
        seqs = [f"{int(s):02d}" if s.isdigit() else s for s in args.sequences]
        df = df[df['sequence'].isin(seqs)]

    if args.visibility:
        df = df[df['visibility'].isin(args.visibility)]

    print(f"Processing {len(df)} entries")
    print()

    if args.summary_only:
        print("=" * 70)
        print("SUMMARY PLOTS ONLY (Metrics vs Visibility)")
        print("=" * 70)
        for seq in sorted(df['sequence'].unique()):
            df_seq = df[df['sequence'] == seq]
            try:
                path = plot_metrics_vs_visibility(df_seq, seq, run_dir)
                print(f"  ✓ Seq {seq}: {path.name}")
            except Exception as e:
                print(f"  ✗ Seq {seq}: {e}")
        print()
        print(f"Output: {run_dir}")
        print("=" * 70)
        return

    # Process each entry
    success = 0
    failed = 0
    processed_sequences = set()

    for idx, row in df.iterrows():
        seq = row['sequence']
        vis = int(row['visibility'])
        entry_num = sum(1 for _ in range(idx + 1))  # just for display

        print(f"[{success + failed + 1}/{len(df)}] Seq {seq}, Vis {vis}m")

        result_dir = find_result_directory(args.results_dir, row)
        if result_dir is None:
            print(f"  ✗ Result directory not found")
            failed += 1
            continue

        print(f"  Found: {result_dir.name}")

        try:
            # APE: trajectory map + error vs frames
            ape_path = plot_metric_cli(result_dir, seq, vis, 'APE', run_dir)
            if ape_path:
                print(f"  ✓ APE: {ape_path.name}")

            # RPE: trajectory map + error vs frames
            rpe_path = plot_metric_cli(result_dir, seq, vis, 'RPE', run_dir)
            if rpe_path:
                print(f"  ✓ RPE: {rpe_path.name}")

            success += 1
            processed_sequences.add(seq)

        except Exception as e:
            print(f"  ✗ Error: {e}")
            failed += 1

        print()

    # Summary plots (metrics vs visibility)
    print("=" * 70)
    print("SUMMARY PLOTS (Metrics vs Visibility)")
    print("=" * 70)

    df_full = pd.read_csv(args.csv_file)
    df_full['sequence'] = df_full['sequence'].apply(
        lambda x: f"{int(x):02d}" if pd.notna(x) else "unknown"
    )

    for seq in sorted(processed_sequences):
        df_seq = df_full[df_full['sequence'] == seq]
        try:
            path = plot_metrics_vs_visibility(df_seq, seq, run_dir)
            print(f"  ✓ Seq {seq}: {path.name}")
        except Exception as e:
            print(f"  ✗ Seq {seq}: {e}")

    print()
    print("=" * 70)
    print(f"✓ COMPLETE")
    print(f"  Success: {success}/{len(df)}")
    print(f"  Failed:  {failed}/{len(df)}")
    print(f"  Output:  {run_dir}")
    print("=" * 70)


if __name__ == "__main__":
    main()
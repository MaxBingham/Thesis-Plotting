#!/usr/bin/env python3
"""
Script 1: Raw (Non-Normalized) Fog Validation Analysis

Usage:
  python analyze_raw.py --counts counts.csv --intensity intensity.csv
"""

import argparse
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

plt.rcParams.update({
    'font.family': 'serif',
    'font.size': 11,
    'axes.labelsize': 12,
    'axes.titlesize': 13,
    'legend.fontsize': 10,
    'figure.dpi': 150,
    'savefig.bbox': 'tight',
})


def load_data(counts_csv, intensity_csv=None):
    df_counts = pd.read_csv(counts_csv, sep=None, engine='python')
    df_counts.columns = df_counts.columns.str.strip()

    data = {
        'bin_centers': df_counts['Range_Center'].values.astype(float),
        'clean_counts': df_counts['Clean_Count'].values.astype(float),
        'synth_counts': df_counts['Synth_Count'].values.astype(float),
        'real_counts': df_counts['Real_Count'].values.astype(float),
    }

    if 'Range_Min' in df_counts.columns and 'Range_Max' in df_counts.columns:
        data['bin_edges'] = np.append(
            df_counts['Range_Min'].values.astype(float),
            df_counts['Range_Max'].values[-1]
        )
    else:
        step = data['bin_centers'][1] - data['bin_centers'][0]
        data['bin_edges'] = np.append(
            data['bin_centers'] - step / 2,
            data['bin_centers'][-1] + step / 2
        )

    data['clean_mean_intensity'] = None
    data['synth_mean_intensity'] = None
    data['real_mean_intensity'] = None
    data['synth_intensity_ratio'] = None
    data['real_intensity_ratio'] = None

    if intensity_csv:
        df_int = pd.read_csv(intensity_csv, sep=None, engine='python')
        df_int.columns = df_int.columns.str.strip()
        data['clean_mean_intensity'] = df_int['Clean_Intensity_Mean'].values.astype(float)
        data['synth_mean_intensity'] = df_int['Synth_Intensity_Mean'].values.astype(float)
        data['real_mean_intensity'] = df_int['Real_Intensity_Mean'].values.astype(float)
        if 'Synth_Intensity_Ratio' in df_int.columns:
            data['synth_intensity_ratio'] = df_int['Synth_Intensity_Ratio'].values.astype(float)
        if 'Real_Intensity_Ratio' in df_int.columns:
            data['real_intensity_ratio'] = df_int['Real_Intensity_Ratio'].values.astype(float)

    return data


# ──────────────────────────────────────────────────────────
# PLOT 1: Point Counts
# ──────────────────────────────────────────────────────────
def plot_point_counts(data, output_dir):
    r = data['bin_centers']
    width = (r[1] - r[0]) * 0.25

    for scale, suffix in [('log', 'log'), ('linear', 'linear')]:
        fig, ax = plt.subplots(figsize=(12, 5))

        ax.bar(r - width, data['clean_counts'], width=width,
               label='Clean', color='#2ecc71', edgecolor='black', linewidth=0.5, alpha=0.85)
        ax.bar(r, data['real_counts'], width=width,
               label='Real Fog', color='#e74c3c', edgecolor='black', linewidth=0.5, alpha=0.85)
        ax.bar(r + width, data['synth_counts'], width=width,
               label='Synthetic Fog', color='#3498db', edgecolor='black', linewidth=0.5, alpha=0.85)

        if scale == 'log':
            ax.set_yscale('log')

        ax.set_xlabel('Range [m]')
        ax.set_ylabel('Point Count')
        ax.set_title(f'Point Counts per Range Bin')
        ax.legend()
        ax.grid(True, alpha=0.3)

        path = output_dir / f'raw_point_counts_{suffix}.pdf'
        plt.tight_layout()
        plt.savefig(path, format='pdf')
        plt.close()
        print(f"  ✓ {path.name}")


# ──────────────────────────────────────────────────────────
# PLOT 2: Survival Ratios
# ──────────────────────────────────────────────────────────
def plot_survival_ratios(data, output_dir):
    fig, ax = plt.subplots(figsize=(12, 6))

    r = data['bin_centers']
    safe_clean = np.where(data['clean_counts'] > 0, data['clean_counts'], 1)

    real_surv = data['real_counts'] / safe_clean
    synth_surv = data['synth_counts'] / safe_clean

    ax.plot(r, real_surv, 'o-', color='#e74c3c', linewidth=2.5, markersize=8,
            label='Real Fog / Clean', markeredgecolor='darkred', zorder=3)
    ax.plot(r, synth_surv, 's-', color='#3498db', linewidth=2.5, markersize=8,
            label='Synth Fog / Clean', markeredgecolor='darkblue', zorder=3)

    ax.axhline(y=1.0, color='gray', linestyle='--', linewidth=1, alpha=0.5)

    r_smooth = np.linspace(0, r.max(), 300)
    for V, ls, c in [(80, ':', '#e67e22'), (100, '-.', '#9b59b6'), (150, '--', '#1abc9c')]:
        alpha = 3.0 / V
        ax.plot(r_smooth, np.exp(-2 * alpha * r_smooth), ls, color=c,
                linewidth=2, alpha=0.7, label=f'Beer-Lambert V={V}m')

    ax.set_xlabel('Range [m]')
    ax.set_ylabel('Survival Ratio')
    ax.set_title('Survival Ratio')
    ax.legend(fontsize=9)
    ax.grid(True, alpha=0.3)
    ax.set_ylim(-0.05, max(1.5, real_surv.max() * 1.1))

    path = output_dir / 'raw_survival_ratios.pdf'
    plt.tight_layout()
    plt.savefig(path, format='pdf')
    plt.close()
    print(f"  ✓ {path.name}")


# ──────────────────────────────────────────────────────────
# PLOT 3: Log Survival
# ──────────────────────────────────────────────────────────
def plot_log_survival(data, output_dir):
    fig, ax = plt.subplots(figsize=(12, 6))

    r = data['bin_centers']
    safe_clean = np.where(data['clean_counts'] > 0, data['clean_counts'], 1)

    real_surv = data['real_counts'] / safe_clean
    synth_surv = data['synth_counts'] / safe_clean

    results = {}

    for surv, label, color, marker in [
        (real_surv, 'Real Fog', '#e74c3c', 'o'),
        (synth_surv, 'Synth Fog', '#3498db', 's'),
    ]:
        valid = (surv > 0) & (surv <= 1.05) & (r >= 10)
        surv_clipped = np.clip(surv, 1e-10, 1.0)

        if np.sum(valid) < 2:
            continue

        ax.plot(r[valid], np.log(surv_clipped[valid]), f'{marker}-', color=color,
                linewidth=2, markersize=8, label=label, markeredgecolor='black')

        coeffs = np.polyfit(r[valid], np.log(surv_clipped[valid]), 1)
        alpha_est = -coeffs[0] / 2
        V_est = 3.0 / alpha_est if alpha_est > 0 else float('inf')
        results[label] = {'alpha': alpha_est, 'V': V_est}

        r_fit = np.linspace(10, r.max(), 100)
        ax.plot(r_fit, np.polyval(coeffs, r_fit), '--', color=color,
                linewidth=1.5, alpha=0.6,
                label=f'  Fit: α={alpha_est:.5f} m⁻¹ → V≈{V_est:.0f}m')

    r_smooth = np.linspace(0, r.max(), 200)
    for V, ls, c in [(80, ':', '#e67e22'), (100, '-.', '#9b59b6'), (150, '--', '#1abc9c')]:
        alpha = 3.0 / V
        ax.plot(r_smooth, -2 * alpha * r_smooth, ls, color=c,
                linewidth=2, alpha=0.6, label=f'Theory V={V}m')

    ax.set_xlabel('Range [m]')
    ax.set_ylabel('ln(Survival Ratio)')
    ax.set_title('Log Survival Ratio')
    ax.legend(fontsize=9, loc='lower left')
    ax.grid(True, alpha=0.3)

    print("\n  α estimates (from raw survival):")
    print(f"  {'Source':<15} {'α [m⁻¹]':<12} {'V_est [m]':<12}")
    print(f"  {'-' * 39}")
    for label, v in results.items():
        print(f"  {label:<15} {v['alpha']:<12.5f} {v['V']:<12.1f}")

    path = output_dir / 'raw_log_survival.pdf'
    plt.tight_layout()
    plt.savefig(path, format='pdf')
    plt.close()
    print(f"  ✓ {path.name}")


# ──────────────────────────────────────────────────────────
# PLOT 4: Decay Rate
# ──────────────────────────────────────────────────────────
def plot_decay_rate(data, output_dir):
    fig, ax = plt.subplots(figsize=(12, 6))

    r = data['bin_centers']

    for counts, label, color, marker, ec in [
        (data['clean_counts'], 'Clean', '#2ecc71', 'o', 'darkgreen'),
        (data['real_counts'], 'Real Fog', '#e74c3c', 'o', 'darkred'),
        (data['synth_counts'], 'Synth Fog', '#3498db', 's', 'darkblue'),
    ]:
        ratios = np.zeros(len(counts) - 1)
        for i in range(1, len(counts)):
            if counts[i - 1] > 0:
                ratios[i - 1] = counts[i] / counts[i - 1]
            else:
                ratios[i - 1] = np.nan

        r_mid = (r[:-1] + r[1:]) / 2
        valid = ~np.isnan(ratios)
        ax.plot(r_mid[valid], ratios[valid], f'{marker}-', color=color,
                lw=2.5, ms=8, label=label, mec=ec)

    ax.axhline(y=1.0, color='gray', ls='--', lw=1, alpha=0.5)
    ax.set_xlabel('Range [m]')
    ax.set_ylabel('Bin-to-Bin Retention Ratio')
    ax.set_title('Decay Rate')
    ax.legend()
    ax.grid(True, alpha=0.3)

    all_ratios = []
    for counts in [data['clean_counts'], data['real_counts'], data['synth_counts']]:
        for i in range(1, len(counts)):
            if counts[i - 1] > 0:
                all_ratios.append(counts[i] / counts[i - 1])
    y_max = max(1.5, max(all_ratios) * 1.1) if all_ratios else 1.5
    ax.set_ylim(0, y_max)

    path = output_dir / 'raw_decay_rate.pdf'
    plt.tight_layout()
    plt.savefig(path, format='pdf')
    plt.close()
    print(f"  ✓ {path.name}")


# ──────────────────────────────────────────────────────────
# PLOT 5: Baseline
# ──────────────────────────────────────────────────────────
def plot_baseline(data, output_dir):
    fig, ax = plt.subplots(figsize=(12, 6))

    r = data['bin_centers']
    clean_ref_val = data['clean_counts'].max()

    clean_n = data['clean_counts'] / clean_ref_val
    real_n = data['real_counts'] / clean_ref_val
    synth_n = data['synth_counts'] / clean_ref_val

    ax.plot(r, clean_n, 'o-', color='#2ecc71', lw=2.5, ms=8,
            label='Clean', mec='darkgreen')
    ax.plot(r, real_n, 'o-', color='#e74c3c', lw=2.5, ms=8,
            label='Real Fog', mec='darkred')
    ax.plot(r, synth_n, 's-', color='#3498db', lw=2.5, ms=8,
            label='Synth Fog', mec='darkblue')

    ax.set_xlabel('Range [m]')
    ax.set_ylabel('Normalised Point Count')
    ax.set_title('Baseline')
    ax.legend(fontsize=9)
    ax.grid(True, alpha=0.3)
    ax.set_ylim(bottom=-0.05)

    path = output_dir / 'raw_baseline.pdf'
    plt.tight_layout()
    plt.savefig(path, format='pdf')
    plt.close()
    print(f"  ✓ {path.name}")


# ──────────────────────────────────────────────────────────
# PLOT 6: Intensity Absolute
# ──────────────────────────────────────────────────────────
def plot_intensity_absolute(data, output_dir):
    if data['clean_mean_intensity'] is None:
        print("  ⚠ No intensity data — skipping")
        return

    fig, ax = plt.subplots(figsize=(12, 6))

    r = data['bin_centers']

    ax.plot(r, data['clean_mean_intensity'], 'o-', color='#2ecc71', linewidth=2.5,
            markersize=8, label='Clean', markeredgecolor='darkgreen')
    ax.plot(r, data['real_mean_intensity'], 'o-', color='#e74c3c', linewidth=2.5,
            markersize=8, label='Real Fog', markeredgecolor='darkred')
    ax.plot(r, data['synth_mean_intensity'], 's-', color='#3498db', linewidth=2.5,
            markersize=8, label='Synth Fog', markeredgecolor='darkblue')

    ax.set_xlabel('Range [m]')
    ax.set_ylabel('Mean Intensity')
    ax.set_title('Mean Intensity per Range Bin')
    ax.legend()
    ax.grid(True, alpha=0.3)

    path = output_dir / 'raw_intensity_absolute.pdf'
    plt.tight_layout()
    plt.savefig(path, format='pdf')
    plt.close()
    print(f"  ✓ {path.name}")


# ──────────────────────────────────────────────────────────
# PLOT 7: Intensity Ratio
# ──────────────────────────────────────────────────────────
def plot_intensity_ratio(data, output_dir):
    if data['clean_mean_intensity'] is None:
        print("  ⚠ No intensity data — skipping")
        return

    fig, ax = plt.subplots(figsize=(12, 6))

    r = data['bin_centers']
    clean_i = data['clean_mean_intensity']
    safe_clean_i = np.where(clean_i > 0, clean_i, np.nan)

    if data['real_intensity_ratio'] is not None:
        real_ratio = data['real_intensity_ratio']
        synth_ratio = data['synth_intensity_ratio']
    else:
        real_ratio = data['real_mean_intensity'] / safe_clean_i
        synth_ratio = data['synth_mean_intensity'] / safe_clean_i

    ax.plot(r, real_ratio, 'o-', color='#e74c3c', linewidth=2.5, markersize=8,
            label='Real Fog / Clean', markeredgecolor='darkred')
    ax.plot(r, synth_ratio, 's-', color='#3498db', linewidth=2.5, markersize=8,
            label='Synth Fog / Clean', markeredgecolor='darkblue')

    ax.axhline(y=1.0, color='gray', linestyle='--', linewidth=1.5, alpha=0.6)

    r_smooth = np.linspace(0, r.max(), 300)
    for V, ls, c in [(80, ':', '#e67e22'), (100, '-.', '#9b59b6'), (150, '--', '#1abc9c')]:
        alpha = 3.0 / V
        ax.plot(r_smooth, np.exp(-2 * alpha * r_smooth), ls, color=c,
                linewidth=2, alpha=0.7, label=f'Beer-Lambert V={V}m')

    ax.set_xlabel('Range [m]')
    ax.set_ylabel('Intensity Ratio (Fog / Clean)')
    ax.set_title('Intensity Ratio')
    ax.legend(fontsize=9, loc='upper right')
    ax.grid(True, alpha=0.3)
    ax.set_ylim(-0.05, max(1.8, np.nanmax(real_ratio) * 1.1))

    path = output_dir / 'raw_intensity_ratio.pdf'
    plt.tight_layout()
    plt.savefig(path, format='pdf')
    plt.close()
    print(f"  ✓ {path.name}")


# ──────────────────────────────────────────────────────────
# PLOT 8: Survival vs Intensity Scatter
# ──────────────────────────────────────────────────────────
def plot_intensity_vs_survival(data, output_dir):
    if data['clean_mean_intensity'] is None:
        print("  ⚠ No intensity data — skipping scatter plot")
        return

    fig, ax = plt.subplots(figsize=(8, 8))

    r = data['bin_centers']
    safe_clean_c = np.where(data['clean_counts'] > 0, data['clean_counts'], 1)
    safe_clean_i = np.where(data['clean_mean_intensity'] > 0,
                            data['clean_mean_intensity'], np.nan)

    real_surv = data['real_counts'] / safe_clean_c
    real_int_ratio = data['real_mean_intensity'] / safe_clean_i
    synth_surv = data['synth_counts'] / safe_clean_c
    synth_int_ratio = data['synth_mean_intensity'] / safe_clean_i

    ax.scatter(real_surv, real_int_ratio, c=r, cmap='Reds',
               s=120, edgecolors='darkred', linewidth=1.5,
               marker='o', zorder=3, label='Real Fog')
    ax.scatter(synth_surv, synth_int_ratio, c=r, cmap='Blues',
               s=120, edgecolors='darkblue', linewidth=1.5,
               marker='s', zorder=3, label='Synth Fog')

    for i, rc in enumerate(r):
        if not np.isnan(real_int_ratio[i]):
            ax.annotate(f'{rc:.0f}m', (real_surv[i], real_int_ratio[i]),
                        fontsize=7, ha='left', va='bottom', color='darkred')
        if not np.isnan(synth_int_ratio[i]):
            ax.annotate(f'{rc:.0f}m', (synth_surv[i], synth_int_ratio[i]),
                        fontsize=7, ha='left', va='bottom', color='darkblue')

    ax.axhline(y=1.0, color='gray', linestyle='--', linewidth=1, alpha=0.5)
    ax.axvline(x=1.0, color='gray', linestyle='--', linewidth=1, alpha=0.5)
    ax.plot([0, 1.5], [0, 1.5], 'k:', linewidth=1, alpha=0.4)

    ax.set_xlabel('Point Survival Ratio')
    ax.set_ylabel('Intensity Ratio (Fog / Clean)')
    ax.set_title('Survival Ratio vs Intensity Ratio')
    ax.legend(fontsize=9)
    ax.grid(True, alpha=0.3)
    ax.set_aspect('equal', adjustable='box')
    ax.set_xlim(-0.05, 1.6)
    ax.set_ylim(-0.05, 1.8)

    path = output_dir / 'raw_survival_vs_intensity.pdf'
    plt.tight_layout()
    plt.savefig(path, format='pdf')
    plt.close()
    print(f"  ✓ {path.name}")


# ──────────────────────────────────────────────────────────
# Summary CSV
# ──────────────────────────────────────────────────────────
def generate_summary(data, output_dir):
    r = data['bin_centers']
    safe_clean = np.where(data['clean_counts'] > 0, data['clean_counts'], 1)
    real_surv = data['real_counts'] / safe_clean
    synth_surv = data['synth_counts'] / safe_clean

    rows = []
    for i in range(len(r)):
        row = {
            'Range [m]': f"{r[i]:.0f}",
            'Clean': f"{data['clean_counts'][i]:.0f}",
            'Real Fog': f"{data['real_counts'][i]:.0f}",
            'Synth Fog': f"{data['synth_counts'][i]:.0f}",
            'Real/Clean': f"{real_surv[i]:.3f}",
            'Synth/Clean': f"{synth_surv[i]:.3f}",
        }
        if data['clean_mean_intensity'] is not None:
            row['Clean I'] = f"{data['clean_mean_intensity'][i]:.4f}"
            row['Real I'] = f"{data['real_mean_intensity'][i]:.4f}"
            row['Synth I'] = f"{data['synth_mean_intensity'][i]:.4f}"
        rows.append(row)

    df = pd.DataFrame(rows)
    csv_path = output_dir / 'raw_summary.csv'
    df.to_csv(csv_path, index=False)
    print(f"  ✓ {csv_path.name}")


# ──────────────────────────────────────────────────────────
# Main
# ──────────────────────────────────────────────────────────
def main():
    parser = argparse.ArgumentParser(description="Raw fog validation analysis")
    parser.add_argument('--counts', type=Path, required=True)
    parser.add_argument('--intensity', type=Path, default=None)
    parser.add_argument('--output-dir', type=Path, default=Path('./fog_validation_raw'))

    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)

    print("=" * 60)
    print("RAW FOG VALIDATION ANALYSIS")
    print("=" * 60)

    data = load_data(args.counts, args.intensity)

    print(f"Range bins: {data['bin_centers']}")
    print(f"Intensity data: {'Yes' if data['clean_mean_intensity'] is not None else 'No'}")
    print(f"Output: {args.output_dir}")
    print()
    print("Generating plots...")

    plot_point_counts(data, args.output_dir)
    plot_survival_ratios(data, args.output_dir)
    plot_log_survival(data, args.output_dir)
    plot_decay_rate(data, args.output_dir)
    plot_baseline(data, args.output_dir)
    plot_intensity_absolute(data, args.output_dir)
    plot_intensity_ratio(data, args.output_dir)
    plot_intensity_vs_survival(data, args.output_dir)
    generate_summary(data, args.output_dir)

    print()
    print("=" * 60)
    print(f"✓ All plots saved to: {args.output_dir}")
    print("=" * 60)


if __name__ == "__main__":
    main()
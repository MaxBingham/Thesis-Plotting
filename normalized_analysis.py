#!/usr/bin/env python3
"""
Script 2: Normalized Fog Validation Analysis

Usage:
  python analyze_normalized.py --counts counts.csv --intensity intensity.csv
  python analyze_normalized.py --counts counts.csv --ref-range 15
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

    if 'Range_Min' in df_counts.columns:
        data['bin_edges'] = np.append(
            df_counts['Range_Min'].values.astype(float),
            df_counts['Range_Max'].values[-1]
        )

    data['clean_mean_intensity'] = None
    data['synth_mean_intensity'] = None
    data['real_mean_intensity'] = None

    if intensity_csv:
        df_int = pd.read_csv(intensity_csv, sep=None, engine='python')
        df_int.columns = df_int.columns.str.strip()
        data['clean_mean_intensity'] = df_int['Clean_Intensity_Mean'].values.astype(float)
        data['synth_mean_intensity'] = df_int['Synth_Intensity_Mean'].values.astype(float)
        data['real_mean_intensity'] = df_int['Real_Intensity_Mean'].values.astype(float)

    return data


def find_ref_idx(bin_centers, ref_range):
    return np.argmin(np.abs(bin_centers - ref_range))


def normalize(arr, ref_idx):
    ref = arr[ref_idx]
    if ref > 0:
        return arr / ref
    return np.full_like(arr, np.nan, dtype=float)


# ──────────────────────────────────────────────────────────
# PLOT 1: Self-Normalized Point Density
# ──────────────────────────────────────────────────────────
def plot_self_normalized(data, ref_range, output_dir):
    fig, axes = plt.subplots(1, 2, figsize=(16, 6))

    r = data['bin_centers']
    ref_idx = find_ref_idx(r, ref_range)
    ref_r = r[ref_idx]

    clean_n = normalize(data['clean_counts'], ref_idx)
    real_n = normalize(data['real_counts'], ref_idx)
    synth_n = normalize(data['synth_counts'], ref_idx)

    # Left: linear
    ax = axes[0]
    ax.plot(r, clean_n, 'o-', color='#2ecc71', lw=2.5, ms=8,
            label='Clean', mec='darkgreen')
    ax.plot(r, real_n, 'o-', color='#e74c3c', lw=2.5, ms=8,
            label='Real Fog', mec='darkred')
    ax.plot(r, synth_n, 's-', color='#3498db', lw=2.5, ms=8,
            label='Synth Fog', mec='darkblue')

    ax.axvline(x=ref_r, color='gray', ls='--', lw=1.5, alpha=0.6)
    ax.set_xlabel('Range [m]')
    ax.set_ylabel('Normalised Point Density')
    ax.set_title('Self-Normalised Point Density — Linear')
    ax.legend()
    ax.grid(True, alpha=0.3)
    ax.set_ylim(bottom=-0.05)

    # Right: log
    ax = axes[1]
    for arr, label, color, marker, ec in [
        (clean_n, 'Clean', '#2ecc71', 'o', 'darkgreen'),
        (real_n, 'Real Fog', '#e74c3c', 'o', 'darkred'),
        (synth_n, 'Synth Fog', '#3498db', 's', 'darkblue'),
    ]:
        valid = arr > 0
        ax.plot(r[valid], arr[valid], f'{marker}-', color=color, lw=2.5,
                ms=8, label=label, mec=ec)

    ax.axvline(x=ref_r, color='gray', ls='--', lw=1.5, alpha=0.6)
    ax.set_xlabel('Range [m]')
    ax.set_ylabel('Normalised Point Density')
    ax.set_title('Self-Normalised Point Density — Log')
    ax.set_yscale('log')
    ax.legend()
    ax.grid(True, alpha=0.3, which='both')

    path = output_dir / 'norm_self_shape.pdf'
    plt.tight_layout()
    plt.savefig(path, format='pdf')
    plt.close()
    print(f"  ✓ {path.name}")


# ──────────────────────────────────────────────────────────
# PLOT 2: Isolated Fog Decay
# ──────────────────────────────────────────────────────────
def plot_fog_isolated(data, ref_range, output_dir):
    fig, ax = plt.subplots(figsize=(12, 7))

    r = data['bin_centers']
    ref_idx = find_ref_idx(r, ref_range)
    ref_r = r[ref_idx]

    clean_n = normalize(data['clean_counts'], ref_idx)
    real_n = normalize(data['real_counts'], ref_idx)
    synth_n = normalize(data['synth_counts'], ref_idx)

    safe_clean = np.where(clean_n > 0, clean_n, np.nan)
    real_isolated = real_n / safe_clean
    synth_isolated = synth_n / safe_clean

    valid_real = ~np.isnan(real_isolated) & (r >= ref_r)
    valid_synth = ~np.isnan(synth_isolated) & (r >= ref_r)

    ax.plot(r[valid_real], real_isolated[valid_real], 'o-', color='#e74c3c',
            lw=2.5, ms=8, label='Real Fog', mec='darkred')
    ax.plot(r[valid_synth], synth_isolated[valid_synth], 's-', color='#3498db',
            lw=2.5, ms=8, label='Synth Fog', mec='darkblue')

    r_smooth = np.linspace(ref_r, r.max(), 200)
    for V, ls, c in [
        (80, ':', '#e67e22'),
        (100, '-.', '#9b59b6'),
        (150, '--', '#1abc9c'),
    ]:
        alpha = 3.0 / V
        ax.plot(r_smooth, np.exp(-2 * alpha * (r_smooth - ref_r)),
                ls, color=c, lw=2, alpha=0.7, label=f'Beer-Lambert V={V}m')

    ax.axhline(y=1.0, color='gray', ls='--', lw=1, alpha=0.5)
    ax.axvline(x=ref_r, color='gray', ls='--', lw=1.5, alpha=0.6,
               label=f'Reference ({ref_r:.0f}m)')

    ax.set_xlabel('Range [m]')
    ax.set_ylabel('Isolated Fog Decay Factor')
    ax.set_title('Isolated Fog Decay')
    ax.legend(fontsize=9, loc='upper right')
    ax.grid(True, alpha=0.3)
    ax.set_ylim(-0.1, 1.5)

    path = output_dir / 'norm_fog_isolated.pdf'
    plt.tight_layout()
    plt.savefig(path, format='pdf')
    plt.close()
    print(f"  ✓ {path.name}")


# ──────────────────────────────────────────────────────────
# PLOT 3: Extinction Coefficient
# ──────────────────────────────────────────────────────────
def plot_alpha_estimation(data, ref_range, output_dir):
    fig, ax = plt.subplots(figsize=(12, 7))

    r = data['bin_centers']
    ref_idx = find_ref_idx(r, ref_range)
    ref_r = r[ref_idx]

    clean_n = normalize(data['clean_counts'], ref_idx)
    real_n = normalize(data['real_counts'], ref_idx)
    synth_n = normalize(data['synth_counts'], ref_idx)

    safe_clean = np.where(clean_n > 0, clean_n, np.nan)
    real_isolated = real_n / safe_clean
    synth_isolated = synth_n / safe_clean

    results = {}

    for isolated, label, color, marker in [
        (real_isolated, 'Real Fog', '#e74c3c', 'o'),
        (synth_isolated, 'Synth Fog', '#3498db', 's'),
    ]:
        valid = (~np.isnan(isolated)) & (isolated > 0) & (isolated <= 1.2) & (r >= ref_r)

        if np.sum(valid) < 2:
            print(f"  ⚠ Not enough valid bins for {label}")
            continue

        r_shifted = r[valid] - ref_r
        log_decay = np.log(np.clip(isolated[valid], 1e-10, 1.0))

        ax.plot(r[valid], log_decay, f'{marker}-', color=color, lw=2,
                ms=8, label=label, mec='black')

        coeffs = np.polyfit(r_shifted, log_decay, 1)
        alpha_est = -coeffs[0] / 2
        V_est = 3.0 / alpha_est if alpha_est > 0 else float('inf')

        predicted = np.polyval(coeffs, r_shifted)
        ss_res = np.sum((log_decay - predicted) ** 2)
        ss_tot = np.sum((log_decay - np.mean(log_decay)) ** 2)
        r_squared = 1 - ss_res / ss_tot if ss_tot > 0 else 0

        results[label] = {
            'alpha': alpha_est,
            'V': V_est,
            'R2': r_squared,
            'slope': coeffs[0],
            'intercept': coeffs[1],
        }

        r_fit = np.linspace(r[valid].min(), r[valid].max(), 100)
        ax.plot(r_fit, np.polyval(coeffs, r_fit - ref_r), '--', color=color,
                lw=2, alpha=0.6,
                label=f'  α={alpha_est:.5f} m⁻¹, V≈{V_est:.0f}m (R²={r_squared:.3f})')

    r_smooth = np.linspace(ref_r, r.max(), 200)
    for V, ls, c in [(80, ':', '#e67e22'), (100, '-.', '#9b59b6'), (150, '--', '#1abc9c')]:
        alpha = 3.0 / V
        ax.plot(r_smooth, -2 * alpha * (r_smooth - ref_r), ls, color=c,
                lw=2, alpha=0.6, label=f'Theory V={V}m')

    ax.axhline(y=0.0, color='gray', ls='--', lw=1, alpha=0.5)
    ax.set_xlabel('Range [m]')
    ax.set_ylabel('ln(Isolated Fog Decay)')
    ax.set_title('Extinction Coefficient')
    ax.legend(fontsize=9, loc='lower left')
    ax.grid(True, alpha=0.3)

    path = output_dir / 'norm_alpha_estimation.pdf'
    plt.tight_layout()
    plt.savefig(path, format='pdf')
    plt.close()
    print(f"  ✓ {path.name}")

    print()
    print("  ┌─────────────────────────────────────────────────────┐")
    print("  │         EXTINCTION COEFFICIENT ESTIMATES            │")
    print("  ├─────────────┬──────────────┬───────────┬────────────┤")
    print("  │ Source      │ α [m⁻¹]      │ V_est [m] │ R²         │")
    print("  ├─────────────┼──────────────┼───────────┼────────────┤")
    for label, v in results.items():
        print(f"  │ {label:<11} │ {v['alpha']:<12.5f} │ {v['V']:<9.1f} │ {v['R2']:<10.4f} │")
    print(f"  │ {'V=80':<11} │ {3/80:<12.5f} │ {80:<9.1f} │ {'—':<10} │")
    print(f"  │ {'V=100':<11}│ {3/100:<12.5f} │ {100:<9.1f} │ {'—':<10} │")
    print(f"  │ {'V=150':<11}│ {3/150:<12.5f} │ {150:<9.1f} │ {'—':<10} │")
    print("  └─────────────┴──────────────┴───────────┴────────────┘")

    return results


# ──────────────────────────────────────────────────────────
# PLOT 4: Normalised Intensity
# PLOT 5: Intensity Ratio
# ──────────────────────────────────────────────────────────
def plot_normalized_intensity(data, ref_range, output_dir):
    if data['clean_mean_intensity'] is None:
        print("  ⚠ No intensity data — skipping")
        return

    r = data['bin_centers']
    ref_idx = find_ref_idx(r, ref_range)
    ref_r = r[ref_idx]

    clean_i = data['clean_mean_intensity']
    real_i = data['real_mean_intensity']
    synth_i = data['synth_mean_intensity']

    # ── Plot 4: Normalised Intensity ──
    fig, ax = plt.subplots(figsize=(12, 6))

    for arr, label, color, marker, ec in [
        (clean_i, 'Clean', '#2ecc71', 'o', 'darkgreen'),
        (real_i, 'Real Fog', '#e74c3c', 'o', 'darkred'),
        (synth_i, 'Synth Fog', '#3498db', 's', 'darkblue'),
    ]:
        normed = normalize(arr, ref_idx)
        valid = ~np.isnan(normed) & (normed > 0)
        ax.plot(r[valid], normed[valid], f'{marker}-', color=color, lw=2.5,
                ms=8, label=label, mec=ec)

    ax.axvline(x=ref_r, color='gray', ls='--', lw=1.5, alpha=0.6)
    ax.axhline(y=1.0, color='gray', ls='--', lw=1, alpha=0.5)
    ax.set_xlabel('Range [m]')
    ax.set_ylabel('Normalised Intensity')
    ax.set_title('Normalised Intensity')
    ax.legend()
    ax.grid(True, alpha=0.3)

    path = output_dir / 'norm_intensity_normalised.pdf'
    plt.tight_layout()
    plt.savefig(path, format='pdf')
    plt.close()
    print(f"  ✓ {path.name}")

    # ── Plot 5: Intensity Ratio ──
    fig, ax = plt.subplots(figsize=(12, 6))

    safe_clean_i = np.where(clean_i > 0, clean_i, np.nan)
    real_ratio = real_i / safe_clean_i
    synth_ratio = synth_i / safe_clean_i

    ax.plot(r, real_ratio, 'o-', color='#e74c3c', lw=2.5, ms=8,
            label='Real Fog / Clean', mec='darkred')
    ax.plot(r, synth_ratio, 's-', color='#3498db', lw=2.5, ms=8,
            label='Synth Fog / Clean', mec='darkblue')

    r_smooth = np.linspace(0, r.max(), 200)
    for V, ls, c in [(80, ':', '#e67e22'), (100, '-.', '#9b59b6'), (150, '--', '#1abc9c')]:
        alpha = 3.0 / V
        ax.plot(r_smooth, np.exp(-2 * alpha * r_smooth), ls, color=c,
                lw=2, alpha=0.7, label=f'V={V}m')

    ax.axhline(y=1.0, color='gray', ls='--', lw=1, alpha=0.5)
    ax.set_xlabel('Range [m]')
    ax.set_ylabel('Intensity Ratio (Fog / Clean)')
    ax.set_title('Intensity Ratio')
    ax.legend(fontsize=9)
    ax.grid(True, alpha=0.3)

    path = output_dir / 'norm_intensity_ratio.pdf'
    plt.tight_layout()
    plt.savefig(path, format='pdf')
    plt.close()
    print(f"  ✓ {path.name}")


# ──────────────────────────────────────────────────────────
# Summary CSV
# ──────────────────────────────────────────────────────────
def generate_summary(data, ref_range, output_dir):
    r = data['bin_centers']
    ref_idx = find_ref_idx(r, ref_range)

    clean_n = normalize(data['clean_counts'], ref_idx)
    real_n = normalize(data['real_counts'], ref_idx)
    synth_n = normalize(data['synth_counts'], ref_idx)

    safe_clean = np.where(clean_n > 0, clean_n, np.nan)
    real_isolated = real_n / safe_clean
    synth_isolated = synth_n / safe_clean

    df = pd.DataFrame({
        'Range_Center': r,
        'Clean_SelfNorm': clean_n,
        'Real_SelfNorm': real_n,
        'Synth_SelfNorm': synth_n,
        'Real_Isolated_Decay': real_isolated,
        'Synth_Isolated_Decay': synth_isolated,
    })

    path = output_dir / 'normalized_summary.csv'
    df.to_csv(path, index=False, float_format='%.6f')
    print(f"  ✓ {path.name}")


# ──────────────────────────────────────────────────────────
# Main
# ──────────────────────────────────────────────────────────
def main():
    parser = argparse.ArgumentParser(description="Normalized fog validation analysis")
    parser.add_argument('--counts', type=Path, required=True)
    parser.add_argument('--intensity', type=Path, default=None)
    parser.add_argument('--ref-range', type=float, default=15.0)
    parser.add_argument('--output-dir', type=Path,
                        default=Path('./fog_validation_normalized'))

    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)

    print("=" * 60)
    print("NORMALIZED FOG VALIDATION ANALYSIS")
    print(f"Reference range: {args.ref_range}m")
    print("=" * 60)

    data = load_data(args.counts, args.intensity)

    print(f"Range bins: {data['bin_centers']}")
    print(f"Intensity: {'Yes' if data['clean_mean_intensity'] is not None else 'No'}")
    print(f"Output: {args.output_dir}")
    print()
    print("Generating normalized plots...")

    plot_self_normalized(data, args.ref_range, args.output_dir)
    plot_fog_isolated(data, args.ref_range, args.output_dir)
    alpha_results = plot_alpha_estimation(data, args.ref_range, args.output_dir)
    plot_normalized_intensity(data, args.ref_range, args.output_dir)
    generate_summary(data, args.ref_range, args.output_dir)

    print()
    print("=" * 60)
    print(f"✓ All plots saved to: {args.output_dir}")
    print("=" * 60)


if __name__ == "__main__":
    main()
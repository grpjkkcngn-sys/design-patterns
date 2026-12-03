from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


def save_evaluation_plots(y_true, y_pred, output_dir: Path) -> None:
    """Будує та зберігає графіки 'прогноз — фактична ціна' та гістограму залишків."""
    output_dir.mkdir(parents=True, exist_ok=True)
    y_true_arr = np.asarray(y_true, dtype=float)
    y_pred_arr = np.asarray(y_pred, dtype=float)

    # 1. Прогноз — фактична ціна
    plt.figure(figsize=(6, 5))
    plt.scatter(y_true_arr, y_pred_arr, alpha=0.6)
    min_val = min(y_true_arr.min(), y_pred_arr.min())
    max_val = max(y_true_arr.max(), y_pred_arr.max())
    plt.plot([min_val, max_val], [min_val, max_val], "r--")
    plt.xlabel("Фактична ціна (USD)")
    plt.ylabel("Прогнозована ціна (USD)")
    plt.title("Прогноз vs Фактична ціна")
    plt.tight_layout()
    plt.savefig(output_dir / "pred_vs_actual.png")
    plt.close()

    # 2. Гістограма залишків y_i - y_hat_i
    residuals = y_true_arr - y_pred_arr
    plt.figure(figsize=(6, 4))
    plt.hist(residuals, bins=30, edgecolor="black")
    plt.axvline(0.0, color="r", linestyle="--")
    plt.xlabel("Залишок (y - y_hat, USD)")
    plt.ylabel("Кількість")
    plt.title("Гістограма залишків")
    plt.tight_layout()
    plt.savefig(output_dir / "residuals_hist.png")
    plt.close()

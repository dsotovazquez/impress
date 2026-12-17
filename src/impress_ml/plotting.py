"""Visualiztion Functions."""
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


def plot_model_errors(
    results_df: pd.DataFrame,
    output_dir: str | Path,
    filename: str = "lr_model_errors",
) -> None:
    """Plot train and validation MAE/RMSE and save as PNG and SVG."""
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    fig, axes = plt.subplots(1, 2, figsize=(10, 4), sharey=True)

    try:
        for ax, metric in zip(axes, ("MAE", "RMSE")):
            results_df[
                [f"train_{metric}", f"validation_{metric}"]
            ].plot(
                kind="bar",
                ax=ax,
                title=metric,
            )

        axes[0].set_ylabel("Error")
        fig.tight_layout()

        fig.savefig(
            output_dir / f"{filename}.png",
            dpi=300,
            bbox_inches="tight",
        )
        fig.savefig(
            output_dir / f"{filename}.svg",
            bbox_inches="tight",
        )
    finally:
        plt.close(fig)

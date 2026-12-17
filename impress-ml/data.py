"""Carga y validación de datos."""

from pathlib import Path

import pandas as pd


def cargar_csv(ruta: str | Path, **kwargs) -> pd.DataFrame:
    """Carga un CSV desde una ruta proporcionada por quien llama."""
    return pd.read_csv(ruta, **kwargs)

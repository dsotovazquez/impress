"""Data Loading from DataSources."""

from pathlib import Path
from typing import Any

import logging
import pandas as pd
import seaborn as sns

logger = logging.getLogger(__name__)

def load_csv(
    path: str | Path,
    **kwargs: Any,
) -> pd.DataFrame:
    """Loads a CSV in a DataFrame.

    The additional arguments are passed to pandas.read_csv.
    """
    logger.info("Loading CSV: %s", path)

    try:
        df = pd.read_csv(path, **kwargs)
    except Exception:
        logger.exception("Error loading CSV: %s", path)
        raise

    logger.info(
        "CSV loaded: %d rows and %d columns",
        *df.shape,
    )
    return df

def load_parquet(
    path: str | Path,
    **kwargs: Any,
) -> pd.DataFrame:
    raise NotImplementedError("Carga de Parquet pendiente de implementar")


def load_from_api(
    url: str,
    *,
    params: dict[str, Any] | None = None,
    headers: dict[str, str] | None = None,
    timeout: float = 30.0,
) -> pd.DataFrame:
    raise NotImplementedError("Carga desde API pendiente de implementar")


def load_from_sql(
    query: str,
    connection: Any,
    *,
    params: dict[str, Any] | None = None,
) -> pd.DataFrame:
    raise NotImplementedError("Carga desde SQL pendiente de implementar")


def load_from_s3(
    bucket: str,
    key: str,
    *,
    file_format: str = "csv",
    session: Any = None,
    **kwargs: Any,
) -> pd.DataFrame:
    """Carga un objeto de S3 usando una sesión de boto3 opcional."""
    raise NotImplementedError("Carga desde S3 pendiente de implementar")

def load_from_athena(
    query: str,
    *,
    database: str,
    catalog: str = "AwsDataCatalog",
    workgroup: str = "primary",
    s3_output: str | None = None,
    session: Any = None,
    timeout: float = 300.0,
    poll_interval: float = 1.0,
) -> pd.DataFrame:
    """Ejecuta una consulta en Athena y devuelve un DataFrame.

    Args:
        query: Consulta SQL.
        database: Base de datos sobre la que ejecutar la consulta.
        catalog: Catálogo de datos.
        workgroup: Grupo de trabajo de Athena.
        s3_output: URI de S3 para los resultados. Puede omitirse si
            el grupo de trabajo ya tiene configurada su ubicación.
        session: Sesión opcional de boto3.
        timeout: Tiempo máximo de espera, en segundos.
        poll_interval: Intervalo entre consultas de estado, en segundos.
    """
    raise NotImplementedError(
        "Carga desde Athena pendiente de implementar"
    )

def load_xml(
    path: str | Path,
    *,
    xpath: str = "./*",
    **kwargs: Any,
) -> pd.DataFrame:
    """Carga un XML en un DataFrame.

    xpath selecciona los elementos que se convertirán en filas.
    kwargs se pasa a pandas.read_xml.
    """
    raise NotImplementedError("Carga de XML pendiente de implementar")


def load_json(
    path: str | Path,
    *,
    lines: bool = False,
    **kwargs: Any,
) -> pd.DataFrame:
    """Carga un JSON en un DataFrame.

    lines=True indica un archivo JSON Lines: un objeto por línea.
    kwargs se pasa a pandas.read_json.
    """
    raise NotImplementedError("Carga de JSON pendiente de implementar")

def load_seaborn_dataset(
    name: str,
    **kwargs: Any,
) -> pd.DataFrame:
    """Loads a sample dataset from arga seaborn."""
    logger.info("Loading seaborn '%s' dataset", name)

    try:
        df = sns.load_dataset(name, **kwargs)
    except Exception:
        logger.exception(
            "Error loading the '%s' dataset from seaborn", name
        )
        raise

    logger.info(
        "Dataset '%s' loaded: %d rows and %d columns",
        name,
        *df.shape,
    )
    return df

from __future__ import annotations

from pathlib import Path
from typing import Optional

import pandas as pd


def fetch_mock_data(csv_path: Optional[str] = None) -> pd.DataFrame:
    """Load local sample data for a fully free dashboard experience."""
    if csv_path:
        path = Path(csv_path)
    else:
        path = Path(__file__).resolve().parents[1] / "data" / "sample_resources.csv"

    if not path.exists():
        raise FileNotFoundError(f"Arquivo de dados nao encontrado: {path}")

    return pd.read_csv(path)


def fetch_aws_cost_explorer_data() -> pd.DataFrame:
    """Optional AWS integration. If unavailable, raises RuntimeError with guidance."""
    try:
        import boto3
    except ImportError as exc:
        raise RuntimeError("boto3 nao instalado. Rode: pip install boto3") from exc

    try:
        ce = boto3.client("ce")
        result = ce.get_cost_and_usage(
            TimePeriod={"Start": "2026-03-01", "End": "2026-03-11"},
            Granularity="DAILY",
            Metrics=["UnblendedCost"],
            GroupBy=[{"Type": "DIMENSION", "Key": "SERVICE"}],
        )
    except Exception as exc:
        raise RuntimeError(
            "Nao foi possivel acessar a AWS Cost Explorer API. "
            "Verifique credenciais AWS e permissao ce:GetCostAndUsage."
        ) from exc

    rows = []
    for day in result.get("ResultsByTime", []):
        for group in day.get("Groups", []):
            rows.append(
                {
                    "resource_id": f"aws-svc-{group['Keys'][0]}",
                    "provider": "AWS",
                    "resource_type": "Service",
                    "region": "global",
                    "cpu_utilization_pct": 0,
                    "memory_utilization_pct": 0,
                    "storage_utilization_pct": 0,
                    "provisioned_cpu": 0,
                    "used_cpu": 0,
                    "storage_gb": 0,
                    "used_storage_gb": 0,
                    "hourly_cost_usd": float(group["Metrics"]["UnblendedCost"]["Amount"]) / 24,
                    "hours_in_month": 24,
                }
            )

    return pd.DataFrame(rows)

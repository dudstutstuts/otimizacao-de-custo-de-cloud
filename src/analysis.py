from __future__ import annotations

import sqlite3
from typing import Dict, Tuple

import pandas as pd


EXPECTED_COLUMNS = [
    "resource_id",
    "provider",
    "resource_type",
    "region",
    "cpu_utilization_pct",
    "memory_utilization_pct",
    "storage_utilization_pct",
    "provisioned_cpu",
    "used_cpu",
    "storage_gb",
    "used_storage_gb",
    "hourly_cost_usd",
    "hours_in_month",
]


def validate_and_prepare(df: pd.DataFrame) -> pd.DataFrame:
    missing = [c for c in EXPECTED_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(f"Colunas faltando no dataset: {missing}")

    prepared = df.copy()
    prepared["monthly_cost_usd"] = prepared["hourly_cost_usd"] * prepared["hours_in_month"]
    prepared["cpu_gap"] = (prepared["provisioned_cpu"] - prepared["used_cpu"]).clip(lower=0)
    prepared["storage_gap_gb"] = (prepared["storage_gb"] - prepared["used_storage_gb"]).clip(lower=0)
    return prepared


def run_sql_analysis(df: pd.DataFrame) -> Dict[str, pd.DataFrame]:
    conn = sqlite3.connect(":memory:")
    df.to_sql("resources", conn, index=False, if_exists="replace")

    underutilized_vms = pd.read_sql_query(
        """
        SELECT *
        FROM resources
        WHERE resource_type = 'VM'
          AND cpu_utilization_pct < 20
          AND memory_utilization_pct < 30
        """,
        conn,
    )

    idle_storage = pd.read_sql_query(
        """
        SELECT *
        FROM resources
        WHERE resource_type = 'Storage'
          AND storage_utilization_pct < 20
        """,
        conn,
    )

    oversized_resources = pd.read_sql_query(
        """
        SELECT *
        FROM resources
        WHERE cpu_gap >= 2
           OR storage_gap_gb >= 100
        """,
        conn,
    )

    by_type = pd.read_sql_query(
        """
        SELECT resource_type, ROUND(SUM(monthly_cost_usd), 2) AS monthly_cost_usd
        FROM resources
        GROUP BY resource_type
        ORDER BY monthly_cost_usd DESC
        """,
        conn,
    )

    by_region = pd.read_sql_query(
        """
        SELECT region, ROUND(SUM(monthly_cost_usd), 2) AS monthly_cost_usd
        FROM resources
        GROUP BY region
        ORDER BY monthly_cost_usd DESC
        """,
        conn,
    )

    conn.close()

    return {
        "underutilized_vms": underutilized_vms,
        "idle_storage": idle_storage,
        "oversized_resources": oversized_resources,
        "by_type": by_type,
        "by_region": by_region,
    }


def generate_recommendations(analysis: Dict[str, pd.DataFrame]) -> pd.DataFrame:
    recommendations = []

    for _, row in analysis["underutilized_vms"].iterrows():
        recommendations.append(
            {
                "resource_id": row["resource_id"],
                "provider": row["provider"],
                "recommendation": "Reduzir tamanho da VM ou migrar para instancias spot/reservadas",
                "estimated_monthly_savings_usd": round(row["monthly_cost_usd"] * 0.40, 2),
                "priority": "Alta",
            }
        )

    for _, row in analysis["idle_storage"].iterrows():
        recommendations.append(
            {
                "resource_id": row["resource_id"],
                "provider": row["provider"],
                "recommendation": "Mover para tier frio (archive/cold) ou remover armazenamento ocioso",
                "estimated_monthly_savings_usd": round(row["monthly_cost_usd"] * 0.60, 2),
                "priority": "Alta",
            }
        )

    for _, row in analysis["oversized_resources"].iterrows():
        recommendations.append(
            {
                "resource_id": row["resource_id"],
                "provider": row["provider"],
                "recommendation": "Rightsize do recurso para capacidade proxima do uso real",
                "estimated_monthly_savings_usd": round(row["monthly_cost_usd"] * 0.30, 2),
                "priority": "Media",
            }
        )

    rec_df = pd.DataFrame(recommendations)
    if rec_df.empty:
        return rec_df

    rec_df = (
        rec_df.sort_values("estimated_monthly_savings_usd", ascending=False)
        .drop_duplicates(subset=["resource_id"], keep="first")
        .reset_index(drop=True)
    )
    return rec_df


def build_cost_summary(df: pd.DataFrame, recommendations_df: pd.DataFrame) -> Tuple[float, float, float]:
    total_cost = float(df["monthly_cost_usd"].sum())
    potential_savings = (
        float(recommendations_df["estimated_monthly_savings_usd"].sum())
        if not recommendations_df.empty
        else 0.0
    )
    optimized_cost = max(total_cost - potential_savings, 0.0)
    return round(total_cost, 2), round(potential_savings, 2), round(optimized_cost, 2)

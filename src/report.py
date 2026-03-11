from __future__ import annotations

from datetime import datetime

import pandas as pd


def build_markdown_report(
    total_cost: float,
    potential_savings: float,
    optimized_cost: float,
    recommendations: pd.DataFrame,
) -> str:
    date = datetime.now().strftime("%Y-%m-%d %H:%M")

    header = (
        "# Cloud Cost Optimization Report\n\n"
        f"Gerado em: {date}\n\n"
        f"- Custo mensal atual (USD): {total_cost:.2f}\n"
        f"- Economia potencial (USD): {potential_savings:.2f}\n"
        f"- Custo otimizado estimado (USD): {optimized_cost:.2f}\n\n"
    )

    if recommendations.empty:
        return header + "Nenhuma recomendacao encontrada para os criterios atuais.\n"

    lines = [header, "## Recomendacoes\n"]
    for _, row in recommendations.iterrows():
        lines.append(
            "- "
            f"{row['resource_id']} ({row['provider']}): {row['recommendation']} "
            f"| economia estimada USD {row['estimated_monthly_savings_usd']:.2f} "
            f"| prioridade {row['priority']}\n"
        )

    return "".join(lines)

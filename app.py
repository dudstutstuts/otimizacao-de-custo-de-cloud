from __future__ import annotations

import streamlit as st

from src.analysis import (
    build_cost_summary,
    generate_recommendations,
    run_sql_analysis,
    validate_and_prepare,
)
from src.cloud_api import fetch_aws_cost_explorer_data, fetch_mock_data
from src.report import build_markdown_report


st.set_page_config(page_title="Cloud Cost Optimization Dashboard", layout="wide")

st.title("Cloud Cost Optimization Dashboard")
st.caption("Projeto de portifolio: cloud computing + analise de dados + otimizacao de custos")

with st.sidebar:
    st.header("Fonte dos dados")
    source = st.selectbox(
        "Escolha a origem",
        ["Mock (Gratuito, pronto para demo)", "AWS Cost Explorer API (Opcional)"],
    )

    st.markdown(
        """
        Use **Mock** para uma demo 100% gratuita.

        Use **AWS API** se ja tiver credenciais configuradas localmente.
        """
    )

    load_data = st.button("Carregar e analisar dados", type="primary")

if load_data:
    try:
        if source.startswith("AWS"):
            raw_df = fetch_aws_cost_explorer_data()
        else:
            raw_df = fetch_mock_data()

        df = validate_and_prepare(raw_df)
        analysis = run_sql_analysis(df)
        recommendations = generate_recommendations(analysis)
        total_cost, potential_savings, optimized_cost = build_cost_summary(df, recommendations)

        st.success("Analise concluida")

        col1, col2, col3 = st.columns(3)
        col1.metric("Custo mensal atual (USD)", f"$ {total_cost:,.2f}")
        col2.metric("Economia potencial (USD)", f"$ {potential_savings:,.2f}")
        col3.metric("Custo otimizado estimado (USD)", f"$ {optimized_cost:,.2f}")

        st.subheader("Grafico de custo por tipo de recurso")
        st.bar_chart(analysis["by_type"], x="resource_type", y="monthly_cost_usd")

        st.subheader("Grafico de custo por regiao")
        st.bar_chart(analysis["by_region"], x="region", y="monthly_cost_usd")

        st.subheader("Recomendacoes automaticas")
        if recommendations.empty:
            st.info("Nenhuma recomendacao encontrada para os criterios atuais")
        else:
            st.dataframe(recommendations, use_container_width=True)

        st.subheader("Relatorio de custos")
        report_md = build_markdown_report(
            total_cost=total_cost,
            potential_savings=potential_savings,
            optimized_cost=optimized_cost,
            recommendations=recommendations,
        )
        st.markdown(report_md)

        st.download_button(
            label="Baixar recomendacoes em CSV",
            data=recommendations.to_csv(index=False).encode("utf-8"),
            file_name="cloud_cost_recommendations.csv",
            mime="text/csv",
        )

        st.download_button(
            label="Baixar relatorio em Markdown",
            data=report_md.encode("utf-8"),
            file_name="cloud_cost_report.md",
            mime="text/markdown",
        )

    except Exception as exc:
        st.error(f"Erro ao processar dados: {exc}")
else:
    st.info("Clique em 'Carregar e analisar dados' para iniciar")

# Cloud Cost Optimization Dashboard

Projeto de portifolio (gratis) para demonstrar competencias em:

- Cloud computing
- Analise de dados
- Otimizacao de custos

## Stack

- Python
- SQL (SQLite)
- Streamlit
- API cloud (AWS opcional via boto3)

## Funcionalidades

- Grafico de uso/custo de recursos por tipo
- Grafico de custo por regiao
- Recomendacoes automaticas de economia
- Relatorio de custos exportavel

## Regras de recomendacao

- VMs pouco utilizadas: CPU < 20% e memoria < 30%
- Armazenamento ocioso: utilizacao de storage < 20%
- Recursos superdimensionados: diferenca alta entre provisionado e usado

## Como rodar localmente

1. Crie e ative ambiente virtual:

### PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2. Instale as dependencias:

```powershell
pip install -r requirements.txt
```

3. Rode o dashboard:

```powershell
streamlit run app.py
```

4. Abra no navegador: `http://localhost:8501`

## Modo gratuito (recomendado)

- Escolha "Mock (Gratuito, pronto para demo)" no sidebar.
- O projeto usa o arquivo `data/sample_resources.csv` e funciona sem conta cloud.

## Modo AWS (opcional)

- Escolha "AWS Cost Explorer API (Opcional)".
- Configure credenciais AWS localmente.
- Permissao minima: `ce:GetCostAndUsage`.

## Deploy no Streamlit Community Cloud

- Este projeto fixa a versao do Python em `3.12` via arquivo `runtime.txt`.
- Se o log do deploy mostrar Python `3.14.x`, faca um novo deploy apos o commit desse arquivo.
- No Streamlit Cloud, configure:
	- Repository: `otimizacao-de-custo-de-cloud`
	- Branch: `main`
	- Main file path: `app.py`

## Ideias para evoluir (nivel recrutador)

- Adicionar autenticacao e multi-tenant
- Conectar com exportacao real de billing da AWS/GCP/OCI
- Criar historico mensal em banco PostgreSQL
- Publicar em Streamlit Community Cloud

## Estrutura

```text
.
├── app.py
├── data/
│   └── sample_resources.csv
├── src/
│   ├── analysis.py
│   ├── cloud_api.py
│   └── report.py
└── requirements.txt
```

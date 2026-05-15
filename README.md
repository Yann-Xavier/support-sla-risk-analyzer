# Support SLA Risk Analyzer

Analisador de risco de SLA para operacoes de suporte. O projeto le chamados em CSV, calcula criticidade, identifica gargalos e gera um relatorio executivo.

## Objetivo

Demonstrar habilidades em:

- Python para analise operacional;
- leitura e consolidacao de CSV;
- regras de negocio para suporte;
- priorizacao por SLA, criticidade e impacto;
- relatorio Markdown para lideranca;
- testes unitarios para regras centrais.

## Estrutura

```text
support-sla-risk-analyzer/
├── data/
│   └── tickets.csv
├── src/
│   └── support_sla_risk_analyzer.py
├── tests/
│   └── test_support_sla_risk_analyzer.py
├── .gitignore
└── README.md
```

## Como executar

```bash
python src/support_sla_risk_analyzer.py --input data/tickets.csv --output reports/sla_report.md
```

## Como testar

```bash
python -m unittest discover -s tests
```

## Indicadores gerados

- total de chamados;
- chamados vencidos;
- percentual de SLA vencido;
- risco por categoria;
- ranking de clientes impactados;
- fila prioritaria de atendimento.

## Possiveis evolucoes

- Conectar com ferramenta real de tickets.
- Criar dashboard web.
- Adicionar previsao de vencimento de SLA.
- Enviar alertas para lideranca operacional.

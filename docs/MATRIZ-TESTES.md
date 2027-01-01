# Matriz de testes: ipva-a-vista-dados

Todas as camadas aplicáveis com ferramenta real e comando no CI. N/A somente por superfície inexistente, com motivo escrito.

| Camada | Evidência executável |
|---|---|
| Unidade | juros implícito, faixas, vereditos e entradas inválidas em `tests/test_calculo.py` |
| Validação | manifesto, frescor e ausência nunca virando número |
| Contrato de dados | forma, volume e domínio em `tests/test_a132_qualidade.py` |
| Ingestão | esquema, domínio, UF duplicada e sem calendário com desconto reprovando |
| Integração | construção completa com DuckDB e Polars conferindo agregados |
| Diferencial e golden | dois motores, mesmo resultado; métricas commitadas conferidas |
| Fuzz | desconto crescente aumenta o juros; absurdo reprova |
| Mutação | mutantes dirigidos em `scripts/mutation_check.py` |
| Cobertura | coverage com fail_under 90 |
| Interface e estados | carregando, vazio e erro, sem innerHTML e sem console |
| Visual 3 viewports | screenshot desktop, tablet e mobile contra baseline |
| Console zero | `scripts/check_console.py` nos 3 viewports |
| Acessibilidade | axe sem critical nem serious |
| Performance | orçamento em `scripts/perf-budget.mjs` |
| Frescor | validade até 2027-01-31 com workflow que falha ao vencer |
| Workflows e supply chain | actions por SHA, actions.lock, Gitleaks, TruffleHog, Socket, ZAP, Trivy, Semgrep, CodeQL, SBOM e zizmor |
| Lint e tipos | ruff e mypy no CI |
| API e rede | N/A por superfície inexistente: painel estático sem fetch |
| Fuso e timezone | datas ISO sem hora, validade por data |
| Concorrência | pipeline determinístico de processo único |

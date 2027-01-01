# Especialistas por disciplina: ipva-a-vista-dados (ESP-01 a ESP-21)

Veredito em 01/01/2027: PASSA com evidência ou N/A por superfície inexistente com motivo.

| Especialista | Disciplina | Veredito | Evidência ou motivo |
|---|---|---|---|
| ESP-01 | Produto e requisitos | PASSA | dor da decisão à vista contra parcelado, `docs/PRODUTO.md`, fonte e data |
| ESP-02 | Arquitetura de software | PASSA | cálculo, ingestão, construção e relatório em módulos, `docs/architecture.md` |
| ESP-03 | UX, UI e design system | PASSA | identidade de placa Mercosul, tokens em `docs/styles.css`, `docs/DESIGN.md` |
| ESP-04 | Front-end | PASSA | sem innerHTML, CSP restritiva, estados completos, console zero |
| ESP-05 | Back-end e API | N/A | sem servidor nem API pública: superfície inexistente |
| ESP-06 | Dados e BI | PASSA | DuckDB e Polars conferindo, dicionário, contrato de dados, frescor até 2027-01-31 |
| ESP-07 | Mobile e PWA | PASSA | responsivo desktop, tablet e mobile, toque de 44px |
| ESP-08 | Desktop | N/A | sem aplicativo desktop empacotado |
| ESP-09 | IoT e embarcados | N/A | sem firmware nem hardware |
| ESP-10 | Cloud, DevOps e SRE | PASSA | workflows por SHA com actions.lock, SLO, rollback, uptime |
| ESP-11 | Segurança ofensiva | PASSA | ingestão adversarial, fuzz, canário A49 plantado sem acesso |
| ESP-12 | Segurança defensiva e AppSec | PASSA | CSP, frame-buster, ZAP, Socket, Trivy, Semgrep, CodeQL |
| ESP-13 | Privacidade, LGPD e governança de IA Aplicada | PASSA | sem dado pessoal, sem telemetria, `PRIVACY.md` |
| ESP-14 | QA e testes | PASSA | unidade, integração, fuzz, mutação dirigida, coverage, visual e axe |
| ESP-15 | Performance | PASSA | orçamento em `scripts/perf-budget.mjs`, sem fonte externa |
| ESP-16 | Acessibilidade | PASSA | axe, skip link, foco visível, aria-live, alvo de 44px |
| ESP-17 | Código limpo e higiene | PASSA | ruff e mypy no CI, módulos pequenos |
| ESP-18 | Documentação e DX | PASSA | README, matriz, design, dicionário, dataset card e runbook |
| ESP-19 | Release e supply chain | PASSA | pins por versão e SHA, SBOM, Dependabot com cooldown |
| ESP-20 | Observabilidade e incidente | PASSA | `INCIDENT-RESPONSE.md`, runbook, uptime e frescor |
| ESP-21 | Dados, ML e IA Aplicada | PASSA | premissas declaradas, dataset card, humano decide o pagamento |

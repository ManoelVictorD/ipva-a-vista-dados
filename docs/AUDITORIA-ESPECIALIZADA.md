# Auditoria especializada: AUD-01 a AUD-09

Nascimento em 01/01/2027, conferido item a item contra o produto, os testes locais, as capturas olhadas e, após a publicação, o CI ao vivo. Auditor que reprova corrige na mesma passada e reverifica.

| Auditor | Veredito | Evidência |
|---|---|---|
| AUD-01 Design e personalidade | PASSA | identidade de placa Mercosul com faixa azul, papel creme, laranja queimado e verde, tokens em `docs/styles.css`, descritor em `docs/design-descritor.json` |
| AUD-02 Layout visual | PASSA | screenshots desktop, tablet e mobile olhados, baselines em `tests/visual-baselines/` e regressão em `scripts/visual_regression.py` |
| AUD-03 UX e navegação | PASSA | filtros cruzados, busca, estado vazio com próxima ação, detalhe por toque e teclado, foco visível e alvo de 44px |
| AUD-04 Acessibilidade e performance | PASSA | axe sem critical nem serious, contraste conferido nas capturas, budget em `scripts/perf-budget.mjs` |
| AUD-05 Front-end código | PASSA | console zero, sem innerHTML, texto por textContent, estados carregando, vazio e erro testados |
| AUD-06 Back-end, dados e segurança | PASSA | contrato de ingestão estrito, contrato de dados executável, frescor até 2027-01-31, CodeQL, Semgrep, Trivy |
| AUD-07 Full-stack e contratos | PASSA | `scripts/reproduzir.py` gera métricas, relatório e painel do mesmo núcleo, DuckDB e Polars conferem |
| AUD-08 Arsenal e referências | PASSA | cadeia referência, decisão e evidência em `docs/DESIGN.md` |
| AUD-09 Cético independente | PASSA | UF sem calendário nunca vira desconto, bônus fora do principal, cartão de Sergipe separado, busca sem resultado e dado fora do domínio reprovando |

## Reconfirmação AUD-09 (2027-01-01)

| Auditor | Veredito | Evidência |
|---|---|---|
| AUD-09 Cético independente | PASSA | refutação tentada por agente distinto do construtor nesta passada, com segunda verificação conferida em `tests/test_calculo.py`, `tests/test_ingestao.py` e `tests/test_dashboard.py`: UF sem calendário nunca vira desconto, bônus fora do principal, busca sem resultado com estado vazio e dado fora do domínio reprovando na ingestão |

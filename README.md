# IPVA à Vista em Dados

Dashboard completo nível hard da decisão de janeiro: pagar o IPVA 2027 à vista com desconto ou parcelar e manter o dinheiro aplicado, estado a estado, com juros implícito, veredito por rendimento, KPIs, filtros cruzados, ranking, mapa por região, calculadora, série mês a mês, tabela ordenável e exportável, metodologia e fontes.

**Demo:** https://manoelvictord.github.io/ipva-a-vista-dados/

## A dor

O desconto anunciado não diz se compensa: a resposta muda por estado, placa e número de cotas. Até 30/12/2026, 22 UFs divulgaram calendário do IPVA 2027, com desconto principal de 3% a 20% e parcelamento de 3 a 10 cotas; 5 estados ainda não divulgaram (AM, MT, RO, RR e TO) e Santa Catarina não oferece desconto à vista.

Fonte e data: Notícias Automotivas, calendários do IPVA 2027 por estado, 30/12/2026. Referência de rendimento: Selic de 13,75% ao ano citada na mesma data, cerca de 1,08% ao mês antes de imposto e taxas.

## O que faz

Análise reproduzível em DuckDB e Polars dos calendários por UF: juros implícito mensal do parcelamento, faixa de desconto, veredito contra o rendimento informado, agregados por região, faixa e veredito conferidos nos dois motores, notebook versionado e dashboard com cinco visões. Bônus condicionais ficam em nota separada, fora do desconto principal. UF sem calendário é não publicado, nunca desconto inventado.

Conclusão do recorte: a 1,08% ao mês, a cota única compensa em todas as UFs com desconto divulgado, porque o menor juros implícito já passa da referência. Parcelar só compensa com rendimento líquido acima do juros implícito do estado.

## Como usar

Abra a demo, ajuste região, faixa, busca, valor do seu IPVA e rendimento líquido, clique numa UF no mapa, no ranking ou na tabela para detalhar e exporte a tabela em CSV. Para reproduzir a análise: `python scripts/reproduzir.py`.

## Limites honestos

Simulação educativa com recorte declarado e premissas explícitas: cota única e primeira parcela no mesmo mês, parcelas iguais e total parcelado igual ao valor cheio. Não substitui o calendário oficial da Sefaz do seu estado nem o final da sua placa. Sergipe parcela só no cartão, com custo próprio, fora da comparação direta.

Ferramenta educativa e gratuita, sem vínculo com órgão público ou empresa citada. Não coleta dados, não pede senha e não substitui orientação profissional do caso concreto. Fatos coletados até 30/12/2026; frescor até 31/01/2027, com gate que falha ao vencer.

## Segurança

Baseline de segurança do programa aplicada integralmente: CSP restritiva, sem innerHTML com dado externo, testes unitários, de integração, fuzz, mutação dirigida, gate visual com console silencioso e axe, CodeQL, Semgrep, gitleaks, trufflehog, Scorecard, SBOM e proteção da branch main com checks obrigatórios. Modelo de ameaças em `THREAT-MODEL.md`.

Tripwire de deteccao (A49): https://canarytokens.com/stuff/feedback/ycwyyzmsbki80chv8fzqins1i/index.html

## Licença

MIT. Autor: Manoel Victor Duarte.

Matriz de testes: docs/MATRIZ-TESTES.md

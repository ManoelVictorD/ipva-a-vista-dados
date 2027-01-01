# Arquitetura

Pipeline em Python: `data/raw/calendarios.csv` e `manifest.json` entram por ingestão com contrato estrito, o núcleo em `src/ipva_a_vista_dados/calculo.py` define juros implícito e veredito, `build.py` calcula agregados em DuckDB e Polars e reprova divergência, `report.py` gera relatório estático e `docs/data.js` do painel. O dashboard em `docs/` é estático, sem backend, sem coleta e com CSP restritiva.

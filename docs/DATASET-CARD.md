# Dataset card

- Fonte: Notícias Automotivas, calendários do IPVA 2027 por estado, 30/12/2026.
- Recorte: 27 UFs, 22 divulgadas e 5 sem calendário (AM, MT, RO, RR, TO).
- Desconto principal sem bônus condicionais; bônus em nota separada.
- UF sem calendário: desconto e parcelas vazios, nunca zero inventado.
- Santa Catarina: desconto zero publicado.
- Sergipe: parcelamento só no cartão, sinalizado.
- Validade: até 31/01/2027, com gate de frescor.
- Arquivos: `data/raw/calendarios.csv`, `data/raw/manifest.json`, `data/processed/estados.csv`, `data/processed/estados.parquet`, `data/processed/metricas.json`.

# Design: IPVA à Vista em Dados

Identidade própria: placa de veículo Mercosul como metáfora, faixa azul de placa no topo, papel creme, tinta verde escura, laranja queimado e verde de sinal aberto. Georgia nos títulos e Verdana no corpo. Diferente do modelo (mesa do contador) e do irmão do lote (sala de controle hídrica verde rio): aqui a capa é uma placa com faixa, o mapa é por região com botões de UF e a calculadora é o centro da decisão.

Dor: desconto anunciado não diz se compensa; muda por estado, placa e cotas. Fonte: Notícias Automotivas, 30/12/2026.

## Arsenal aplicado

- duckdb/duckdb: análise local reproduzível lendo os calendários versionados. Evidência: `src/ipva_a_vista_dados/build.py` calcula agregados em DuckDB e confere contra Polars, divergência reprova.
- pola-rs/polars: DataFrame do pipeline e exportação Parquet. Evidência: mesmos agregados via Polars em `build.py` e `data/processed/estados.parquet`.
- apache/superset: exploração com filtros cruzando todas as visões. Evidência: região, faixa, busca, valor e rendimento recalculam KPIs, distribuição, mapa, ranking, calculadora, série e tabela.
- c3js/c3: gráfico como componente com escala declarada e alternativa textual. Evidência: barras de distribuição e ranking com largura proporcional ao máximo declarado e valores em texto ao lado.
- spiculedata/saiku: uma definição de métrica para todas as superfícies. Evidência: juros implícito e veredito definidos em `src/ipva_a_vista_dados/calculo.py` e reusados em pipeline, notebook, relatório, painel e CSV.
- bruin-data/dac: painel como código com qualidade e frescor. Evidência: `docs/data.js` gerado do pipeline por `scripts/reproduzir.py`, validade até 31/01/2027 com gate de frescor.

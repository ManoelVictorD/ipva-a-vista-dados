# Runbook

## Nova coleta
Atualizar `data/raw/calendarios.csv` e `data/raw/manifest.json` com fonte e data novas, rodar `python scripts/reproduzir.py`, conferir métricas e notebook, rodar a suíte completa e os gates visuais antes de publicar.

## Frescor vencido
O gate `scripts/check_frescor.py` falha após 31/01/2027. Não republicar número velho como atual: coletar calendários novos ou declarar o recorte encerrado.

## Rollback
Reverter o commit pelo GitHub e conferir Pages e CI no HEAD restaurado.

## Saúde e sinais
Saúde é conferida pela suíte em `tests/`, pelo gate de frescor
`scripts/check_frescor.py`, pelo console silencioso e pelas baselines
visuais em `tests/visual-baselines/`. Sinal de problema: métrica de
`data/processed/metricas.json` muda sem nova coleta registrada, UF sem
calendário passa a mostrar desconto, ou o uptime do Pages acusa queda
no workflow `uptime.yml`. Disponibilidade e orçamento de erro estão em
`docs/SLO.md`.

## Diagnóstico de incidente
Número errado relatado se reproduz a partir de `data/raw/calendarios.csv`
com `python scripts/reproduzir.py`, comparando métricas, relatório e
painel gerados do mesmo núcleo. Se a fonte oficial mudou, é nova coleta
com fonte e data, nunca edição manual do número publicado.

## Escalação e contatos
Responsável pela operação é o mantenedor do repositório, acionado por
issue de alerta para calendário divergente da fonte oficial e por relato
privado para qualquer exposição indevida, conforme `SECURITY.md`. Quem
chamar primeiro é o mantenedor, que decide entre nova coleta, correção
do cálculo em `src/ipva_a_vista_dados/calculo.py` ou declaração de
recorte encerrado. Papéis e prazo de primeira resposta estão em
`INCIDENT-RESPONSE.md`.

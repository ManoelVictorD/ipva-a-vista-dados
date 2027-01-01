# Runbook

## Nova coleta
Atualizar `data/raw/calendarios.csv` e `data/raw/manifest.json` com fonte e data novas, rodar `python scripts/reproduzir.py`, conferir métricas e notebook, rodar a suíte completa e os gates visuais antes de publicar.

## Frescor vencido
O gate `scripts/check_frescor.py` falha após 31/01/2027. Não republicar número velho como atual: coletar calendários novos ou declarar o recorte encerrado.

## Rollback
Reverter o commit pelo GitHub e conferir Pages e CI no HEAD restaurado.

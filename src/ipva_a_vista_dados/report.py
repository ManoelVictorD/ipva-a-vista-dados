"""Relatório estático sem JavaScript e dados do painel do IPVA."""

from __future__ import annotations

import html
import json
from pathlib import Path

from .build import RAIZ
from .estados import enriquecer
from .ingestao import ler_calendarios
from .validate import validar_manifesto


def _pct(valor: float | None) -> str:
    if valor is None:
        return "não publicado"
    return f"{valor:.2f}".replace(".", ",") + "%"


def _estados(raiz: Path) -> tuple[dict, list[dict]]:
    manifesto = validar_manifesto(raiz / "data" / "raw" / "manifest.json")
    linhas = ler_calendarios(raiz / "data" / "raw" / "calendarios.csv")
    return manifesto, enriquecer(linhas, float(manifesto["rendimento_referencia_mensal_pct"]))


def renderizar_relatorio(metricas: dict, raiz: Path = RAIZ) -> Path:
    manifesto, estados = _estados(raiz)
    linhas = "".join(
        "<tr>"
        f"<td>{html.escape(e['uf'])}</td><td>{html.escape(e['estado'])}</td>"
        f"<td>{_pct(e['desconto_pct'])}</td>"
        f"<td>{e['parcelas_max'] if e['parcelas_max'] is not None else 'não publicado'}</td>"
        f"<td>{_pct(e['juros_implicito_mensal_pct'])}</td>"
        f"<td>{html.escape(e['veredito'])}</td>"
        "</tr>"
        for e in estados
    )
    pagina = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; img-src data:; base-uri 'none'; form-action 'none'">
<title>IPVA à Vista em Dados: relatório</title>
<style>
body{{font-family:Verdana,Geneva,sans-serif;background:#f3efe4;color:#22301f;margin:0;padding:2rem 1rem}}
main{{max-width:62rem;margin:0 auto}}h1{{color:#7a2e0e;font-size:2.2rem}}
table{{border-collapse:collapse;width:100%;background:#ffffff;margin:1rem 0}}
th,td{{border:1px solid #d8cbb2;padding:.5rem;text-align:left}}
.aviso{{border-left:.4rem solid #b45309;padding:.5rem 1rem;background:#ffffff}}
</style>
</head>
<body>
<main>
<h1>À vista ou parcelado, estado a estado</h1>
<p>Calendários do IPVA 2027 divulgados até 30/12/2026: <strong>22 UFs</strong>
com desconto e parcelamento publicados e <strong>5 sem calendário</strong>
(AM, MT, RO, RR e TO). O desconto principal vai de 3% a 20% entre quem
oferece desconto, com parcelamento de 3 a 10 cotas. Santa Catarina não
oferece desconto à vista. Fonte: Notícias Automotivas, 30/12/2026.</p>
<p class="aviso">Juros implícito calculado com cota única e primeira parcela
no mesmo mês, parcelas iguais e total parcelado igual ao valor cheio.
Veredito contra rendimento de referência de 1,08% ao mês, editável no painel.
Simulação educativa: confira o calendário oficial da Sefaz do seu estado.</p>
<h2>Ranking de juros implícito</h2>
<table><thead><tr><th>UF</th><th>Estado</th><th>Desconto</th><th>Parcelas</th><th>Juros implícito ao mês</th><th>Veredito</th></tr></thead>
<tbody>{linhas}</tbody></table>
<p>Frescor: calendários coletados até 30/12/2026, validade até
{html.escape(manifesto['validade_ate'])}. Pipeline reproduzível com DuckDB e
Polars conferindo os mesmos agregados.</p>
</main>
</body>
</html>
"""
    destino = raiz / "report" / "index.html"
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(pagina, encoding="utf-8")
    return destino


def renderizar_dados_painel(metricas: dict, estados: list[dict], raiz: Path = RAIZ) -> Path:
    manifesto, calculados = _estados(raiz)
    dados = {
        "estados": calculados,
        "metricas": metricas,
        "validade_ate": manifesto["validade_ate"],
        "rendimento_referencia_mensal_pct": manifesto["rendimento_referencia_mensal_pct"],
        "fonte": "Notícias Automotivas, calendários IPVA 2027, 30/12/2026",
    }
    destino = raiz / "docs" / "data.js"
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(
        "window.DADOS_IPVA = "
        + json.dumps(dados, ensure_ascii=False, sort_keys=True)
        + ";\n",
        encoding="utf-8",
    )
    return destino

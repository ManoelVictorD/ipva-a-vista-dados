"""Ingestão dos calendários do IPVA por UF, com contrato estrito.

Uma linha por UF: uf, estado, regiao, status, desconto_pct,
parcelas_max, prazo_nota, bonus_nota, parcelamento_cartao, fonte,
data_fonte. UF sem calendário entra com desconto e parcelas vazios,
que viram None, nunca zero. UF desconhecida, duplicada, desconto fora
de 0 a 100 ou fato sem fonte e data reprova o arquivo inteiro.
"""

from __future__ import annotations

import csv
from datetime import date
from pathlib import Path

from .calculo import REGIOES, UFS_BRASIL

COLUNAS = (
    "uf", "estado", "regiao", "status", "desconto_pct", "parcelas_max",
    "prazo_nota", "bonus_nota", "parcelamento_cartao", "fonte", "data_fonte",
)
STATUS = frozenset({"divulgado", "sem_calendario"})


def _texto_seguro(valor: str, campo: str, numero: int) -> str:
    texto = valor.strip()
    if len(texto) > 300 or (texto and texto[0] in "=+-@\t\r"):
        raise ValueError(f"linha {numero}: {campo} fora do domínio seguro")
    if any(ord(c) < 32 for c in texto):
        raise ValueError(f"linha {numero}: {campo} com controle")
    return texto


def ler_calendarios(caminho: Path) -> list[dict]:
    texto = caminho.read_text(encoding="utf-8-sig")
    linhas_brutas = texto.splitlines()
    primeira = linhas_brutas[0] if linhas_brutas else ""
    delimitador = ";" if primeira.count(";") > primeira.count(",") else ","
    linhas = list(csv.DictReader(linhas_brutas, delimiter=delimitador))
    if not linhas:
        raise ValueError("arquivo de calendários vazio")
    cabecalho = set(linhas[0].keys())
    faltantes = [c for c in COLUNAS if c not in cabecalho]
    if faltantes:
        raise ValueError(f"colunas obrigatórias ausentes: {', '.join(faltantes)}")
    resultado: list[dict] = []
    vistas: set[str] = set()
    for numero, linha in enumerate(linhas, start=2):
        uf = linha["uf"].strip().upper()
        if uf not in UFS_BRASIL:
            raise ValueError(f"linha {numero}: UF desconhecida {uf!r}")
        if uf in vistas:
            raise ValueError(f"linha {numero}: UF duplicada {uf}")
        vistas.add(uf)
        regiao = linha["regiao"].strip()
        if regiao not in REGIOES:
            raise ValueError(f"linha {numero}: região desconhecida {regiao!r}")
        status = linha["status"].strip()
        if status not in STATUS:
            raise ValueError(f"linha {numero}: status desconhecido {status!r}")
        desconto_bruto = linha["desconto_pct"].strip().replace(",", ".")
        parcelas_bruto = linha["parcelas_max"].strip()
        if status == "sem_calendario":
            if desconto_bruto or parcelas_bruto:
                raise ValueError(
                    f"linha {numero}: UF sem calendário não carrega desconto nem parcelas"
                )
            desconto, parcelas = None, None
        else:
            try:
                desconto = float(desconto_bruto)
                parcelas = int(parcelas_bruto)
            except ValueError as erro:
                raise ValueError(f"linha {numero}: desconto ou parcelas inválidos") from erro
            if not 0 <= desconto <= 100 or not 1 <= parcelas <= 24:
                raise ValueError(f"linha {numero}: desconto ou parcelas fora do intervalo")
        cartao = linha["parcelamento_cartao"].strip().lower()
        if cartao not in {"sim", "nao", "não"}:
            raise ValueError(f"linha {numero}: parcelamento_cartao fora do domínio")
        fonte = _texto_seguro(linha["fonte"], "fonte", numero)
        if not fonte:
            raise ValueError(f"linha {numero}: fato sem fonte")
        try:
            data_fonte = date.fromisoformat(linha["data_fonte"].strip()).isoformat()
        except ValueError as erro:
            raise ValueError(f"linha {numero}: data_fonte inválida") from erro
        resultado.append(
            {
                "uf": uf,
                "estado": _texto_seguro(linha["estado"], "estado", numero),
                "regiao": regiao,
                "status": status,
                "desconto_pct": desconto,
                "parcelas_max": parcelas,
                "prazo_nota": _texto_seguro(linha["prazo_nota"], "prazo_nota", numero),
                "bonus_nota": _texto_seguro(linha["bonus_nota"], "bonus_nota", numero),
                "parcelamento_cartao": cartao == "sim",
                "fonte": fonte,
                "data_fonte": data_fonte,
            }
        )
    if vistas != set(UFS_BRASIL):
        raise ValueError(f"calendários incompletos: faltam {sorted(set(UFS_BRASIL) - vistas)}")
    return resultado

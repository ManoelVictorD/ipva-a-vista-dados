"""Validação do manifesto de fontes e do frescor do recorte.

Regra central: fato sem fonte e data não entra; UF sem calendário é
status declarado, nunca desconto zero inventado.
"""

from __future__ import annotations

import json
import math
from datetime import date
from pathlib import Path


def validar_manifesto(caminho: Path) -> dict:
    dados = json.loads(caminho.read_text(encoding="utf-8"))
    for chave in ("fontes", "recorte_declarado", "validade_ate",
                  "rendimento_referencia_mensal_pct"):
        if chave not in dados:
            raise ValueError(f"manifest.json sem a chave {chave}")
    if not dados["fontes"]:
        raise ValueError("manifest.json sem fontes")
    for fonte in dados["fontes"]:
        for chave in ("nome", "data", "descricao"):
            if not str(fonte.get(chave, "")).strip():
                raise ValueError(f"fonte sem {chave}: {fonte!r}")
        date.fromisoformat(fonte["data"])
    date.fromisoformat(dados["validade_ate"])
    rendimento = dados["rendimento_referencia_mensal_pct"]
    if not isinstance(rendimento, (int, float)) or not math.isfinite(rendimento) \
            or rendimento < 0:
        raise ValueError("rendimento de referência inválido")
    return dados


def frescor_vencido(validade_ate: str, hoje: date | None = None) -> bool:
    """True quando o recorte passou da validade e pede nova coleta."""
    return (hoje or date.today()) > date.fromisoformat(validade_ate)

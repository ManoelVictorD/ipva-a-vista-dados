#!/usr/bin/env python3
"""Gera o notebook reproduzível com saídas calculadas do pipeline."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from ipva_a_vista_dados.build import construir

if __name__ == "__main__":
    raiz = Path(__file__).resolve().parents[1]
    metricas = construir(raiz)
    celulas = [
        {"cell_type": "markdown", "metadata": {}, "source": [
            "# IPVA à Vista em Dados\n",
            "Calendários do IPVA 2027 até 30/12/2026: 22 UFs divulgadas, "
            "5 sem calendário (AM, MT, RO, RR, TO), desconto principal de "
            "3% a 20% e parcelamento de 3 a 10 cotas. Fonte: Notícias "
            "Automotivas, 30/12/2026."]},
        {"cell_type": "code", "metadata": {}, "execution_count": 1,
         "source": ["from ipva_a_vista_dados.build import construir\n", "\n",
                    "metricas = construir()\n", "metricas['divulgadas']"],
         "outputs": [{"output_type": "execute_result", "execution_count": 1,
                      "metadata": {}, "data": {"text/plain": [repr(metricas["divulgadas"])]}}]},
        {"cell_type": "markdown", "metadata": {}, "source": [
            "O juros implícito assume cota única e primeira parcela no "
            "mesmo mês, parcelas iguais e total parcelado igual ao valor "
            "cheio. Bônus condicionais ficam fora do desconto principal."]},
        {"cell_type": "code", "metadata": {}, "execution_count": 2,
         "source": ["metricas['topo_juros']"],
         "outputs": [{"output_type": "execute_result", "execution_count": 2,
                      "metadata": {}, "data": {
                          "text/plain": [repr(metricas["topo_juros"])]}}]},
        {"cell_type": "markdown", "metadata": {}, "source": [
            "Conclusão: a 1,08% ao mês de rendimento de referência, a cota "
            "única compensa em todas as UFs com desconto divulgado, porque "
            "o menor juros implícito (São Paulo, cerca de 1,55% ao mês) já "
            "passa da referência. Parcelar só compensa com rendimento "
            "líquido acima do juros implícito do estado."]},
    ]
    notebook = {"cells": celulas, "metadata": {"kernelspec": {
        "display_name": "Python 3", "language": "python", "name": "python3"},
        "language_info": {"name": "python", "version": "3.12"}},
        "nbformat": 4, "nbformat_minor": 5}
    destino = raiz / "notebooks" / "ipva-a-vista-dados.ipynb"
    destino.write_text(json.dumps(notebook, ensure_ascii=False, indent=1) + "\n",
                       encoding="utf-8")
    print(destino)

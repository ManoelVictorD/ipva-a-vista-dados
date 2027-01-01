"""Estados da interface: carregando, vazio, erro e interacao.

Loading sem salto de layout (mesma linha de estado), empty com
proxima acao escrita, error com recuperacao, foco visivel, hover,
active, desabilitado e dados extremos sem quebrar a tabela.
"""

from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
HTML = (RAIZ / "docs" / "index.html").read_text(encoding="utf-8")
JS = (RAIZ / "docs" / "app.js").read_text(encoding="utf-8")
CSS = (RAIZ / "docs" / "styles.css").read_text(encoding="utf-8")


def test_estado_carregando_loading_sem_salto():
    assert 'class="carregando"' in HTML
    assert "Carregando calendários" in HTML
    assert 'aria-busy="true"' in HTML
    assert "#estado.carregando" in CSS
    assert 'estado.removeAttribute("aria-busy")' in JS


def test_estado_vazio_empty_com_proxima_acao():
    assert 'id="vazio"' in HTML
    assert "Nenhum estado passa nesse filtro" in HTML
    assert "Afrouxe a região, a faixa ou a busca." in HTML
    assert "Nenhum estado passa nesse filtro" in HTML


def test_estado_erro_error_com_recuperacao():
    assert "Erro: os calendários do IPVA não carregaram." in JS
    assert "Recarregue a página para tentar de novo." in JS
    assert 'estado.className = "erro"' in JS
    assert "#estado.erro" in CSS


def test_foco_hover_active_e_desabilitado():
    assert ":focus-visible" in CSS
    assert ":hover" in CSS
    assert ":active" in CSS
    assert ":disabled" in CSS
    assert "min-height:44px" in CSS


def test_dados_extremos_sem_quebrar_layout():
    assert "overflow-x:auto" in CSS
    assert "overflow-wrap:anywhere" in CSS
    assert "min-width:0" in CSS
    assert "prefers-reduced-motion" in CSS
    assert 'aria-live="polite"' in HTML


def test_cores_forcadas_esp16():
    assert "@media (forced-colors: active)" in CSS
    bloco = CSS.split("@media (forced-colors: active)", 1)[1]
    for cor in ("Canvas", "CanvasText", "Highlight", "HighlightText",
                "ButtonText", "ButtonFace", "FieldText", "GrayText",
                "LinkText"):
        assert cor in bloco, cor
    # Faixa e aba ativa nao dependem so da cor propria.
    assert ".aba.ativa" in bloco
    assert ".barra-parcial" in bloco and "dashed" in bloco
    assert ".barra-sem" in bloco and "double" in bloco
    assert ":focus-visible" in bloco

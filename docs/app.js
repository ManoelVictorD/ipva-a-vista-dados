"use strict";
if (window.top !== window.self) { document.body.textContent = ""; }
const $ = (id) => document.getElementById(id);
const dados = window.DADOS_IPVA || { estados: [] };
const ESTADOS = dados.estados || [];
let ordenacao = { coluna: "juros", crescente: false };
let destaqueUF = "SP";

function el(tag, classe, texto) {
  const no = document.createElement(tag);
  if (classe) no.className = classe;
  if (texto !== undefined) no.textContent = texto;
  return no;
}
function pct(valor, casas = 2) {
  if (valor === null || valor === undefined) return "não publicado";
  return valor.toFixed(casas).replace(".", ",") + "%";
}
function reais(valor) {
  return valor.toLocaleString("pt-BR", { style: "currency", currency: "BRL" });
}
function numero(id, padrao) {
  const valor = Number.parseFloat($(id).value.replace(",", "."));
  return Number.isFinite(valor) && valor >= 0 ? valor : padrao;
}
function jurosImplicito(desconto, parcelas) {
  if (!desconto || parcelas <= 1) return 0;
  const alvo = 1 - desconto / 100;
  let baixo = 0, alto = 2;
  for (let i = 0; i < 120; i += 1) {
    const meio = (baixo + alto) / 2;
    let soma = 0;
    for (let k = 0; k < parcelas; k += 1) soma += (1 + meio) ** -k;
    if (soma / parcelas > alvo) baixo = meio; else alto = meio;
  }
  return ((baixo + alto) / 2) * 100;
}
function veredito(e, rendimento) {
  if (e.status === "sem_calendario") return "aguardar calendário";
  if (e.desconto_pct === 0) return "sem desconto: parcelar";
  if (e.parcelamento_cartao) return "comparar com custo do cartão";
  const juros = jurosImplicito(e.desconto_pct, e.parcelas_max);
  if (juros > rendimento) return "à vista compensa";
  if (juros < rendimento) return "parcelar compensa";
  return "empate técnico";
}
function filtrados() {
  const regiao = $("filtro-regiao").value;
  const faixa = $("filtro-faixa").value;
  const busca = $("busca").value.trim().toLowerCase();
  return ESTADOS.filter((e) =>
    (regiao === "todas" || e.regiao === regiao) &&
    (faixa === "todas" || e.faixa_desconto === faixa) &&
    (!busca || e.estado.toLowerCase().includes(busca) || e.uf.toLowerCase() === busca));
}
function detalhar(e) {
  destaqueUF = e.uf;
  const valor = numero("valor-ipva", 3200);
  const rendimento = numero("rendimento", 1.08);
  const ficha = $("ficha-detalhe");
  ficha.hidden = false;
  if (e.status === "sem_calendario") {
    ficha.textContent = `${e.estado} (${e.uf}): sem calendário divulgado até 30/12/2026. ` +
      "Desconto e parcelas não publicados, nunca inventados. Aguarde a Sefaz estadual.";
  } else {
    const juros = jurosImplicito(e.desconto_pct, e.parcelas_max);
    const economia = valor * e.desconto_pct / 100;
    ficha.textContent = `${e.estado} (${e.uf}): desconto de ${pct(e.desconto_pct, 0)}, ` +
      `até ${e.parcelas_max} parcelas, juros implícito de ${pct(juros)} ao mês. ` +
      `No seu IPVA de ${reais(valor)}, a cota única economiza ${reais(economia)}. ` +
      `Veredito a ${pct(rendimento)} ao mês: ${veredito(e, rendimento)}. ` +
      `${e.prazo_nota}. ${e.bonus_nota} Fonte: ${e.fonte}, ${e.data_fonte}.`;
  }
  renderCalculadora();
}
function renderKpis(lista, rendimento) {
  const divulgadas = lista.filter((e) => e.status === "divulgado");
  const comDesconto = divulgadas.filter((e) => e.desconto_pct > 0);
  const aVista = lista.filter((e) => veredito(e, rendimento) === "à vista compensa").length;
  const maior = comDesconto.reduce((a, e) => (!a || e.desconto_pct > a.desconto_pct ? e : a), null);
  const kpis = [
    ["UFs divulgadas", `${divulgadas.length} de ${lista.length}`, "calendários até 30/12/2026"],
    ["Sem calendário", `${lista.length - divulgadas.length}`, "AM, MT, RO, RR e TO no recorte completo"],
    ["Maior desconto", maior ? pct(maior.desconto_pct, 0) : "não publicado",
      maior ? `${maior.estado} (${maior.uf})` : "sem UF com desconto no filtro"],
    ["À vista compensa", `${aVista} UFs`, `a ${pct(rendimento)} ao mês de rendimento`],
  ];
  const caixa = $("kpis");
  caixa.textContent = "";
  for (const [rotulo, valor, contexto] of kpis) {
    const card = el("article", "kpi card");
    card.append(el("span", "", rotulo), el("strong", "", valor), el("span", "", contexto));
    caixa.append(card);
  }
}
function barras(caixaId, pares) {
  const caixa = $(caixaId);
  caixa.textContent = "";
  const maximo = Math.max(1, ...pares.map((p) => p[1]));
  for (const [rotulo, valor] of pares) {
    const linha = el("div", "dist-linha");
    const barra = el("div", "barra");
    const preenchimento = el("i");
    preenchimento.style.width = `${(valor / maximo) * 100}%`;
    barra.append(preenchimento);
    linha.append(el("span", "", rotulo), barra, el("strong", "", `${valor} UFs`));
    caixa.append(linha);
  }
}
function renderDistribuicao(lista, rendimento) {
  const faixas = ["até 3%", "4% a 7%", "8% a 10%", "acima de 10%", "sem desconto", "sem calendário"];
  barras("distribuicao", faixas.map((f) => [f, lista.filter((e) => e.faixa_desconto === f).length]));
  const vereditos = ["à vista compensa", "parcelar compensa", "sem desconto: parcelar",
    "comparar com custo do cartão", "aguardar calendário"];
  barras("vereditos", vereditos.map((v) => [v, lista.filter((e) => veredito(e, rendimento) === v).length]));
}
function renderMapa(lista) {
  const mapa = $("mapa");
  mapa.textContent = "";
  for (const regiao of ["Norte", "Nordeste", "Centro-Oeste", "Sudeste", "Sul"]) {
    const bloco = el("div", "regiao");
    bloco.append(el("h3", "", regiao));
    for (const e of lista.filter((x) => x.regiao === regiao)) {
      const botao = el("button", e.status === "sem_calendario" ? "uf sem" : "uf",
        `${e.uf} ${e.desconto_pct === null ? "sem calendário" : pct(e.desconto_pct, 0)}`);
      botao.type = "button";
      botao.addEventListener("click", () => detalhar(e));
      bloco.append(botao);
    }
    mapa.append(bloco);
  }
}
function renderRanking(lista, rendimento) {
  const caixa = $("ranking");
  caixa.textContent = "";
  const ordenada = [...lista].sort((a, b) =>
    (b.juros_implicito_mensal_pct ?? -1) - (a.juros_implicito_mensal_pct ?? -1));
  const maximo = Math.max(1, ...ordenada.map((e) => e.juros_implicito_mensal_pct || 0));
  for (const e of ordenada) {
    const linha = el("div", "rank-linha");
    const botao = el("button", "", `${e.uf} · ${e.estado}`);
    botao.type = "button";
    botao.addEventListener("click", () => detalhar(e));
    const barra = el("div", "barra");
    const preenchimento = el("i");
    preenchimento.style.width = `${((e.juros_implicito_mensal_pct || 0) / maximo) * 100}%`;
    barra.append(preenchimento);
    linha.append(botao, barra, el("strong", "",
      e.juros_implicito_mensal_pct === null ? "não publicado"
        : `${pct(e.juros_implicito_mensal_pct)} ao mês · ${veredito(e, rendimento)}`));
    caixa.append(linha);
  }
}
function renderCalculadora() {
  const valor = numero("valor-ipva", 3200);
  const rendimento = numero("rendimento", 1.08);
  const e = ESTADOS.find((x) => x.uf === destaqueUF) || ESTADOS[0];
  const caixa = $("calculadora");
  caixa.textContent = "";
  if (!e || e.status === "sem_calendario") {
    caixa.append(el("p", "", "Estado em destaque sem calendário: escolha uma UF divulgada no mapa ou na tabela."));
    $("serie").textContent = "";
    return;
  }
  const juros = jurosImplicito(e.desconto_pct, e.parcelas_max);
  const aVista = valor * (1 - e.desconto_pct / 100);
  const parcela = valor / e.parcelas_max;
  caixa.append(el("p", "",
    `${e.estado} (${e.uf}): IPVA de ${reais(valor)}, cota única de ${reais(aVista)} ` +
    `(economia de ${reais(valor - aVista)}) ou ${e.parcelas_max} parcelas de ${reais(parcela)}. ` +
    `Juros implícito de ${pct(juros)} ao mês contra rendimento de ${pct(rendimento)} ao mês: ` +
    `${veredito(e, rendimento)}. Parcelar só compensa se o seu rendimento líquido passar de ${pct(juros)} ao mês.`));
  const serie = $("serie");
  serie.textContent = "";
  let saldo = valor;
  let pago = 0;
  for (let mes = 0; mes < e.parcelas_max; mes += 1) {
    if (mes > 0) saldo *= 1 + rendimento / 100;
    saldo -= parcela;
    pago += parcela;
    const linha = el("div", "serie-linha");
    const barra = el("div", "barra");
    const preenchimento = el("i");
    preenchimento.style.width = `${Math.max(0, Math.min(100, (saldo / valor) * 100))}%`;
    barra.append(preenchimento);
    linha.append(el("span", "", `Mês ${mes + 1}`), barra,
      el("strong", "", `saldo aplicado ${reais(Math.max(0, saldo))} · pago ${reais(pago)}`));
    serie.append(linha);
  }
}
function valorColuna(e, coluna) {
  if (coluna === "juros") return e.juros_implicito_mensal_pct;
  return e[coluna];
}
function renderTabela(lista, rendimento) {
  const ordenada = [...lista].sort((a, b) => {
    const va = valorColuna(a, ordenacao.coluna);
    const vb = valorColuna(b, ordenacao.coluna);
    if (va === null || va === undefined) return 1;
    if (vb === null || vb === undefined) return -1;
    const cmp = typeof va === "string" ? va.localeCompare(vb, "pt-BR") : va - vb;
    return ordenacao.crescente ? cmp : -cmp;
  });
  const corpo = $("corpo-tabela");
  corpo.textContent = "";
  for (const e of ordenada) {
    const tr = el("tr");
    tr.tabIndex = 0;
    tr.append(
      el("td", "", e.uf), el("td", "", e.estado),
      el("td", "", pct(e.desconto_pct, 0)),
      el("td", "", e.parcelas_max === null ? "não publicado" : String(e.parcelas_max)),
      el("td", "", e.juros_implicito_mensal_pct === null ? "não publicado"
        : `${pct(e.juros_implicito_mensal_pct)} ao mês`),
      el("td", "", veredito(e, rendimento)),
      el("td", "", [e.prazo_nota, e.bonus_nota].filter(Boolean).join(". ") || "sem calendário"),
    );
    tr.addEventListener("click", () => detalhar(e));
    tr.addEventListener("keydown", (ev) => { if (ev.key === "Enter") detalhar(e); });
    corpo.append(tr);
  }
  $("vazio").hidden = ordenada.length > 0;
}
function exportarCsv() {
  const rendimento = numero("rendimento", 1.08);
  const linhas = [["uf", "estado", "regiao", "desconto_pct", "parcelas_max",
    "juros_implicito_mensal_pct", "veredito", "fonte", "data_fonte"].join(";")];
  for (const e of filtrados()) {
    linhas.push([e.uf, e.estado, e.regiao,
      e.desconto_pct === null ? "" : String(e.desconto_pct).replace(".", ","),
      e.parcelas_max ?? "",
      e.juros_implicito_mensal_pct === null ? ""
        : String(e.juros_implicito_mensal_pct).replace(".", ","),
      veredito(e, rendimento), e.fonte, e.data_fonte].join(";"));
  }
  const blob = new Blob([linhas.join("\n") + "\n"], { type: "text/csv;charset=utf-8" });
  const link = document.createElement("a");
  link.href = URL.createObjectURL(blob);
  link.download = "ipva-a-vista-estados.csv";
  link.click();
  URL.revokeObjectURL(link.href);
}
function render() {
  if (!ESTADOS.length) {
    const estado = $("estado");
    estado.className = "erro";
    estado.removeAttribute("aria-busy");
    estado.textContent = "Erro: os calendários do IPVA não carregaram. Recarregue a página para tentar de novo.";
    return;
  }
  const rendimento = numero("rendimento", 1.08);
  const lista = filtrados();
  renderKpis(lista, rendimento);
  renderDistribuicao(lista, rendimento);
  renderMapa(lista);
  renderRanking(lista, rendimento);
  renderCalculadora();
  renderTabela(lista, rendimento);
  const estado = $("estado");
  estado.classList.remove("carregando");
  estado.removeAttribute("aria-busy");
  estado.textContent = `Painel atualizado: ${lista.length} UF(s) exibida(s), rendimento de ` +
    `${pct(rendimento)} ao mês. Calendários até 30/12/2026 (Notícias Automotivas), ` +
    "validade até 31/01/2027. Confira a Sefaz do seu estado antes de pagar.";
}
for (const id of ["filtro-regiao", "filtro-faixa", "busca", "valor-ipva", "rendimento"]) {
  $(id).addEventListener("input", render);
  $(id).addEventListener("change", render);
}
document.querySelectorAll("[data-aba]").forEach((botao) => {
  botao.addEventListener("click", () => {
    document.querySelectorAll("[data-aba]").forEach((b) => b.classList.toggle("ativa", b === botao));
    for (const nome of ["panorama", "ranking", "calculadora", "tabela", "metodologia"]) {
      $("quadro-" + nome).hidden = nome !== botao.dataset.aba;
    }
  });
});
document.querySelectorAll(".ordenar").forEach((botao) => {
  botao.addEventListener("click", () => {
    if (ordenacao.coluna === botao.dataset.coluna) ordenacao.crescente = !ordenacao.crescente;
    else ordenacao = { coluna: botao.dataset.coluna, crescente: true };
    render();
  });
});
$("exportar-csv").addEventListener("click", exportarCsv);
render();

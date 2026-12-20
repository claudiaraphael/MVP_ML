"use strict";

// Rótulos em português de cada campo. As categorias, faixas e o exemplo vêm da API (/metadados).
const ROTULOS = {
  content_type: "Tipo de conteúdo",
  genre: "Gênero",
  country_of_origin: "País de origem",
  maturity_rating: "Classificação indicativa",
  is_original: "Original da plataforma",
  is_franchise: "Parte de uma franquia ou sequência",
  based_on_book: "Adaptado de um livro",
  release_month: "Mês de lançamento",
  runtime_min: "Duração (minutos)",
  star_power: "Fama do elenco (0 a 10)",
  budget_musd: "Orçamento (US$ milhões)",
  marketing_musd: "Marketing (US$ milhões)",
  social_buzz_k: "Menções nas redes no lançamento (milhares)",
};

const formatoPorcentagem = new Intl.NumberFormat("pt-BR", { style: "percent", maximumFractionDigits: 1 });

const elementos = {
  formulario: document.getElementById("formulario"),
  grupoCategoricas: document.getElementById("grupo-categoricas"),
  grupoNumericas: document.getElementById("grupo-numericas"),
  botaoPrever: document.getElementById("botao-prever"),
  botaoExemplo: document.getElementById("botao-exemplo"),
  mensagemGeral: document.getElementById("mensagem-geral"),
  resultado: document.getElementById("resultado"),
  resultadoRotulo: document.getElementById("resultado-rotulo"),
  resultadoPontuacao: document.getElementById("resultado-pontuacao"),
};

let metadados = null;

// ---------------------------------------------------------------- construção do formulário
function criarCampo(coluna, controle, dica) {
  const bloco = document.createElement("div");
  bloco.className = "campo";

  const rotulo = document.createElement("label");
  rotulo.htmlFor = `campo-${coluna}`;
  rotulo.textContent = ROTULOS[coluna] || coluna;
  bloco.append(rotulo, controle);

  if (dica) {
    const textoDica = document.createElement("span");
    textoDica.className = "dica";
    textoDica.textContent = dica;
    bloco.append(textoDica);
  }

  const erro = document.createElement("span");
  erro.className = "erro-campo";
  erro.id = `erro-${coluna}`;
  bloco.append(erro);
  controle.setAttribute("aria-describedby", erro.id);
  return bloco;
}

function criarSelect(coluna, opcoes) {
  const select = document.createElement("select");
  select.id = `campo-${coluna}`;
  select.name = coluna;
  select.required = true;
  for (const [valor, texto] of opcoes) {
    const opcao = document.createElement("option");
    opcao.value = valor;
    opcao.textContent = texto;
    select.append(opcao);
  }
  return select;
}

function criarInputNumerico(coluna, meta) {
  const input = document.createElement("input");
  input.type = "number";
  input.id = `campo-${coluna}`;
  input.name = coluna;
  input.required = true;
  input.min = meta.minimo;
  input.max = meta.maximo;
  input.step = meta.tipo === "inteiro" ? "1" : "any";
  return input;
}

function construirFormulario() {
  for (const coluna of metadados.colunas) {
    if (coluna in metadados.categoricas) {
      const opcoes = metadados.categoricas[coluna].map((valor) => [valor, valor]);
      elementos.grupoCategoricas.append(criarCampo(coluna, criarSelect(coluna, opcoes)));
    } else if (metadados.binarias.includes(coluna)) {
      const select = criarSelect(coluna, [["0", "Não"], ["1", "Sim"]]);
      elementos.grupoCategoricas.append(criarCampo(coluna, select));
    } else if (coluna in metadados.numericas) {
      const meta = metadados.numericas[coluna];
      const dica = `Entre ${meta.minimo} e ${meta.maximo}`;
      elementos.grupoNumericas.append(criarCampo(coluna, criarInputNumerico(coluna, meta), dica));
    }
  }
}

function preencherExemplo() {
  for (const coluna of metadados.colunas) {
    document.getElementById(`campo-${coluna}`).value = metadados.exemplo[coluna];
  }
  limparMensagens();
}

// ---------------------------------------------------------------- leitura e envio
function lerFormulario() {
  const dados = {};
  for (const coluna of metadados.colunas) {
    const valor = document.getElementById(`campo-${coluna}`).value;
    const ehTexto = coluna in metadados.categoricas;
    dados[coluna] = ehTexto ? valor : Number(valor);
  }
  return dados;
}

async function enviarPredicao(dados) {
  const resposta = await fetch("/predicao", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(dados),
  });
  const corpo = await resposta.json().catch(() => ({}));
  return { ok: resposta.ok, status: resposta.status, corpo };
}

// ---------------------------------------------------------------- exibição
function limparMensagens() {
  elementos.mensagemGeral.hidden = true;
  elementos.mensagemGeral.textContent = "";
  elementos.resultado.hidden = true;
  for (const erro of document.querySelectorAll(".erro-campo")) {
    erro.textContent = "";
  }
  for (const controle of document.querySelectorAll("[aria-invalid]")) {
    controle.removeAttribute("aria-invalid");
  }
}

function mostrarMensagemGeral(texto) {
  elementos.mensagemGeral.textContent = texto;
  elementos.mensagemGeral.hidden = false;
}

function mostrarErrosDeValidacao(detalhes) {
  const semCampo = [];
  for (const { campo, mensagem } of detalhes) {
    const controle = document.getElementById(`campo-${campo}`);
    if (controle) {
      controle.setAttribute("aria-invalid", "true");
      document.getElementById(`erro-${campo}`).textContent = mensagem;
    } else {
      semCampo.push(mensagem);
    }
  }
  mostrarMensagemGeral(semCampo.length ? semCampo.join(" ") : "Corrija os campos destacados e tente de novo.");
}

function mostrarResultado(predicao) {
  const ehHit = predicao.classe_prevista === 1;
  elementos.resultado.className = `resultado ${ehHit ? "hit" : "nao-hit"}`;
  elementos.resultadoRotulo.textContent = ehHit ? "Provável hit" : "Improvável que seja um hit";
  elementos.resultadoPontuacao.textContent =
    `Pontuação do modelo para hit: ${formatoPorcentagem.format(predicao.probabilidade_hit)}`;
  elementos.resultado.hidden = false;
}

async function aoEnviar(evento) {
  evento.preventDefault();
  limparMensagens();
  if (!elementos.formulario.reportValidity()) {
    return;
  }

  elementos.botaoPrever.disabled = true;
  try {
    const { ok, status, corpo } = await enviarPredicao(lerFormulario());
    if (ok) {
      mostrarResultado(corpo);
    } else if (status === 422 && Array.isArray(corpo.detalhes)) {
      mostrarErrosDeValidacao(corpo.detalhes);
    } else {
      mostrarMensagemGeral("Não foi possível obter a previsão. Tente novamente em instantes.");
    }
  } catch (erro) {
    mostrarMensagemGeral("Não foi possível falar com a API. Verifique se o servidor está no ar.");
  } finally {
    elementos.botaoPrever.disabled = false;
  }
}

// ---------------------------------------------------------------- inicialização
async function iniciar() {
  try {
    const resposta = await fetch("/metadados");
    if (!resposta.ok) {
      throw new Error("resposta inválida");
    }
    metadados = await resposta.json();
  } catch (erro) {
    mostrarMensagemGeral("Não foi possível carregar o formulário. Verifique se a API está no ar e recarregue a página.");
    return;
  }

  construirFormulario();
  elementos.formulario.addEventListener("submit", aoEnviar);
  elementos.botaoExemplo.addEventListener("click", preencherExemplo);
  elementos.botaoPrever.disabled = false;
  elementos.botaoExemplo.disabled = false;
}

iniciar();

"""Back-end Flask que serve o modelo de classificação de hits de streaming.

Executar a partir da raiz do repositório:
    python backend/app.py

Documentação interativa (Swagger): http://127.0.0.1:5000/openapi/swagger
"""
import json
import logging
from pathlib import Path
from typing import Literal

import joblib
import pandas as pd
import sklearn
from flask import jsonify, send_from_directory
from flask_openapi3 import Info, OpenAPI, Tag
from pydantic import BaseModel, ConfigDict, Field, ValidationError, create_model
from werkzeug.exceptions import HTTPException

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
logger = logging.getLogger("backend")

RAIZ = Path(__file__).resolve().parent.parent
PASTA_MODELO = RAIZ / "model"
PASTA_FRONTEND = RAIZ / "frontend"

COLUNAS_INTEIRAS = {"release_month", "runtime_min"}

DESCRICOES = {
    "content_type": "Tipo de conteúdo.",
    "genre": "Gênero principal.",
    "country_of_origin": "País de produção.",
    "maturity_rating": "Classificação indicativa.",
    "is_original": "1 se for um original da plataforma, 0 caso contrário.",
    "is_franchise": "1 se fizer parte de uma franquia ou for sequência, 0 caso contrário.",
    "based_on_book": "1 se for adaptação de um livro, 0 caso contrário.",
    "release_month": "Mês de lançamento (1 a 12).",
    "runtime_min": "Duração em minutos (por episódio, no caso de séries).",
    "star_power": "Nota de fama do elenco (escala de 0 a 10).",
    "budget_musd": "Orçamento de produção, em milhões de dólares.",
    "marketing_musd": "Gasto com marketing, em milhões de dólares.",
    "social_buzz_k": "Menções em redes sociais no lançamento, em milhares.",
}

EXEMPLO_ENTRADA = {
    "content_type": "Series",
    "genre": "Drama",
    "country_of_origin": "United States",
    "maturity_rating": "TV-MA",
    "is_original": 1,
    "is_franchise": 0,
    "based_on_book": 0,
    "release_month": 6,
    "runtime_min": 55,
    "star_power": 5.0,
    "budget_musd": 15.0,
    "marketing_musd": 3.0,
    "social_buzz_k": 80.0,
}

MENSAGENS_ERRO = {
    "missing": "Campo obrigatório.",
    "extra_forbidden": "Campo não reconhecido.",
    "int_parsing": "Deve ser um número inteiro.",
    "int_from_float": "Deve ser um número inteiro.",
    "float_parsing": "Deve ser um número.",
    "model_type": "O corpo da requisição deve ser um objeto JSON com os campos do título.",
}

MENSAGENS_HTTP = {
    404: "Recurso não encontrado.",
    405: "Método não permitido para este endereço.",
}


# ----------------------------------------------------------------- carga do modelo
def carregar_modelo(pasta):
    """Carrega o pipeline e os metadados uma única vez e confere a versão do scikit-learn."""
    metadata = json.loads((pasta / "metadata.json").read_text(encoding="utf-8"))
    pipeline = joblib.load(pasta / "pipeline.joblib")

    if not hasattr(pipeline, "predict_proba"):
        raise RuntimeError("O modelo exportado não fornece probabilidades (predict_proba).")
    if metadata["versao_scikit_learn"] != sklearn.__version__:
        logger.warning("scikit-learn %s instalado, mas o modelo foi treinado com %s. "
                       "As previsões podem ser incorretas.", sklearn.__version__, metadata["versao_scikit_learn"])
    return pipeline, metadata


def campo(descricao, exemplo, **restricoes):
    """Campo Pydantic com descrição e exemplo (a chave `example` é a que o Swagger exibe)."""
    return Field(description=descricao, json_schema_extra={"example": exemplo}, **restricoes)


def construir_modelo_entrada(metadata):
    """Cria o modelo Pydantic de entrada a partir do metadata.json (fonte única das categorias e faixas)."""
    campos = {}
    for coluna, categorias in metadata["categoricas"].items():
        campos[coluna] = (Literal[tuple(categorias)], campo(DESCRICOES[coluna], EXEMPLO_ENTRADA[coluna]))
    for coluna in metadata["binarias"]:
        campos[coluna] = (Literal[0, 1], campo(DESCRICOES[coluna], EXEMPLO_ENTRADA[coluna]))
    for coluna, faixa in metadata["numericas"].items():
        if coluna in COLUNAS_INTEIRAS:
            tipo, minimo, maximo = int, int(faixa["min"]), int(faixa["max"])
        else:
            tipo, minimo, maximo = float, faixa["min"], faixa["max"]
        descricao = f"{DESCRICOES[coluna]} Faixa aceita: {minimo} a {maximo}."
        campos[coluna] = (tipo, campo(descricao, EXEMPLO_ENTRADA[coluna], ge=minimo, le=maximo))

    modelo = create_model("EntradaPredicao", __config__=ConfigDict(extra="forbid"), **campos)
    modelo.model_validate(EXEMPLO_ENTRADA)  # falha na inicialização se o exemplo divergir do modelo
    return modelo


PIPELINE, METADATA = carregar_modelo(PASTA_MODELO)
EntradaPredicao = construir_modelo_entrada(METADATA)
COLUNAS_ENTRADA = METADATA["colunas_entrada"]
INDICE_CLASSE_POSITIVA = list(PIPELINE.classes_).index(METADATA["classe_positiva"])


# ----------------------------------------------------------------- modelos de resposta
class RespostaPredicao(BaseModel):
    classe_prevista: Literal[0, 1] = campo(
        "1 se o modelo prevê um hit (4 semanas ou mais no Top 10), 0 caso contrário.", 1)
    rotulo: Literal["hit", "nao_hit"] = campo("Rótulo da classe prevista.", "hit")
    probabilidade_hit: float = campo(
        "Probabilidade estimada de hit. Funciona como uma pontuação: a classe é decidida pelo modelo (com peso "
        "maior para a classe hit), e por isso um título pode ser classificado como hit com probabilidade abaixo "
        "de 0,5.", 0.42, ge=0, le=1)
    modelo: str = campo("Algoritmo do modelo em uso.", "SVM")


class RespostaSaude(BaseModel):
    status: Literal["ok"] = Field(description="Indica que a API está no ar e o modelo foi carregado.")
    modelo: str = Field(description="Algoritmo do modelo carregado.")
    versao_scikit_learn_treino: str = Field(description="Versão do scikit-learn usada no treino.")
    versao_scikit_learn_atual: str = Field(description="Versão do scikit-learn instalada no servidor.")
    versoes_compativeis: bool = Field(description="False se as duas versões forem diferentes.")


class CampoNumerico(BaseModel):
    tipo: Literal["inteiro", "decimal"] = Field(description="Tipo do número aceito pelo campo.")
    minimo: float = Field(description="Menor valor aceito (mínimo observado no treino).")
    maximo: float = Field(description="Maior valor aceito (máximo observado no treino).")


class RespostaMetadados(BaseModel):
    modelo: str = Field(description="Algoritmo do modelo em uso.")
    colunas: list[str] = Field(description="Campos da predição, na ordem usada no treino.")
    categoricas: dict[str, list[str]] = Field(description="Categorias válidas de cada campo categórico.")
    binarias: list[str] = Field(description="Campos que aceitam 0 ou 1.")
    numericas: dict[str, CampoNumerico] = Field(description="Faixa e tipo de cada campo numérico.")
    exemplo: dict[str, str | int | float] = Field(description="Exemplo de entrada válida.")


class DetalheErro(BaseModel):
    campo: str = Field(description="Nome do campo com problema.")
    mensagem: str = Field(description="Descrição do problema, em português.")


class ErroValidacao(BaseModel):
    erro: str
    detalhes: list[DetalheErro]


# ----------------------------------------------------------------- tratamento de erros
def traduzir_erro(erro):
    """Converte um erro do Pydantic em (campo, mensagem em português), sem repetir o valor enviado."""
    campo = ".".join(str(parte) for parte in erro["loc"]) or "corpo"
    tipo, contexto = erro["type"], erro.get("ctx", {})
    if tipo == "literal_error":
        aceitos = contexto.get("expected", "").replace(", or ", " ou ").replace(" or ", " ou ")
        mensagem = f"Valor não permitido. Valores aceitos: {aceitos}."
    elif tipo in ("greater_than_equal", "less_than_equal"):
        limite = contexto.get("ge", contexto.get("le"))
        mensagem = f"Deve ser {'maior' if tipo == 'greater_than_equal' else 'menor'} ou igual a {limite}."
    else:
        mensagem = MENSAGENS_ERRO.get(tipo, "Valor inválido.")
    return {"campo": campo, "mensagem": mensagem}


def resposta_erro_validacao(erro: ValidationError):
    """Resposta 422 enxuta: lista de campos com problema, sem devolver os valores enviados."""
    corpo = {"erro": "Dados de entrada inválidos.", "detalhes": [traduzir_erro(e) for e in erro.errors()]}
    resposta = jsonify(corpo)
    resposta.status_code = 422
    return resposta


# ----------------------------------------------------------------- aplicação
info = Info(
    title="API de previsão de hits de streaming",
    version="1.0.0",
    description=("Prevê se um título de streaming ficará 4 semanas ou mais no Top 10, a partir de "
                 "características conhecidas no lançamento. **O modelo foi treinado com dados sintéticos** "
                 "(dataset *What Makes a Netflix Show a Hit? 6,000 Titles*, CC0), portanto os resultados "
                 "não valem para títulos reais."),
)
app = OpenAPI(
    __name__,
    info=info,
    validation_error_status=422,
    validation_error_model=ErroValidacao,
    validation_error_callback=resposta_erro_validacao,
    static_folder=str(PASTA_FRONTEND),
    static_url_path="/static",
)

def montar_metadados(metadata):
    """Descreve os campos da predição (categorias, faixas e exemplo) para o front montar o formulário."""
    numericas = {
        coluna: CampoNumerico(tipo="inteiro" if coluna in COLUNAS_INTEIRAS else "decimal",
                              minimo=faixa["min"], maximo=faixa["max"])
        for coluna, faixa in metadata["numericas"].items()
    }
    return RespostaMetadados(
        modelo=metadata["modelo"],
        colunas=metadata["colunas_entrada"],
        categoricas=metadata["categoricas"],
        binarias=metadata["binarias"],
        numericas=numericas,
        exemplo=EXEMPLO_ENTRADA,
    ).model_dump()


METADADOS_FORMULARIO = montar_metadados(METADATA)

tag_saude = Tag(name="Saúde", description="Verificação do funcionamento da API.")
tag_metadados = Tag(name="Metadados", description="Descrição dos campos aceitos pela predição.")
tag_predicao = Tag(name="Predição", description="Previsão de sucesso de um título com o modelo treinado.")


@app.get("/saude", tags=[tag_saude], summary="Verifica se a API está no ar",
         responses={"200": RespostaSaude})
def saude():
    """Confirma que o modelo foi carregado e mostra a compatibilidade de versões do scikit-learn."""
    return RespostaSaude(
        status="ok",
        modelo=METADATA["modelo"],
        versao_scikit_learn_treino=METADATA["versao_scikit_learn"],
        versao_scikit_learn_atual=sklearn.__version__,
        versoes_compativeis=METADATA["versao_scikit_learn"] == sklearn.__version__,
    ).model_dump()


@app.get("/metadados", tags=[tag_metadados], summary="Lista os campos, categorias e faixas aceitos",
         responses={"200": RespostaMetadados})
def metadados():
    """Fornece ao front-end as categorias válidas, as faixas numéricas e um exemplo, lidos do metadata.json."""
    return METADADOS_FORMULARIO


@app.post("/predicao", tags=[tag_predicao], summary="Prevê se um título será um hit",
          responses={"200": RespostaPredicao, "422": ErroValidacao})
def prever(body: EntradaPredicao):
    """Recebe as 13 características do título e devolve a classe prevista e a probabilidade de hit.

    Todos os campos são obrigatórios. Categorias e faixas numéricas são as observadas no treino do modelo;
    valores fora delas são rejeitados com erro 422.
    """
    entrada = pd.DataFrame([body.model_dump()], columns=COLUNAS_ENTRADA)
    classe = int(PIPELINE.predict(entrada)[0])
    probabilidade = float(PIPELINE.predict_proba(entrada)[0, INDICE_CLASSE_POSITIVA])
    return RespostaPredicao(
        classe_prevista=classe,
        rotulo="hit" if classe == 1 else "nao_hit",
        probabilidade_hit=round(probabilidade, 4),
        modelo=METADATA["modelo"],
    ).model_dump()


@app.route("/", methods=["GET"])
def pagina_inicial():
    """Serve o front-end estático (pasta frontend/)."""
    return send_from_directory(PASTA_FRONTEND, "index.html")


@app.errorhandler(Exception)
def tratar_erro_inesperado(erro):
    """Nunca expõe detalhes internos: registra só o tipo do erro, sem dados da requisição."""
    if isinstance(erro, HTTPException):
        resposta = jsonify({"erro": MENSAGENS_HTTP.get(erro.code, "Requisição inválida.")})
        resposta.status_code = erro.code
        return resposta
    logger.error("Erro inesperado (%s).", type(erro).__name__)
    resposta = jsonify({"erro": "Erro interno ao processar a requisição."})
    resposta.status_code = 500
    return resposta


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)

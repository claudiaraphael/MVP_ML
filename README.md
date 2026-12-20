# Previsão de hits de streaming (MVP)

MVP da pós-graduação em Engenharia de Sistemas de Software Inteligentes (PUC): um modelo de classificação em
Scikit-Learn, treinado em um notebook do Google Colab, servido por uma aplicação full stack
(Flask + HTML/CSS/JavaScript) e protegido por um teste automatizado de desempenho (PyTest).

## Objetivo

Prever se um título de streaming (série, filme ou documentário) vai ficar **4 semanas ou mais no Top 10**
(`top10_hit = 1`), usando apenas características conhecidas **antes do lançamento**: tipo de conteúdo, gênero, país,
classificação indicativa, mês de lançamento, duração, orçamento, marketing, fama do elenco, buzz social e três
indicadores (original da plataforma, franquia, adaptação de livro).

## Dataset

*What Makes a Netflix Show a Hit? 6,000 Titles*, usuário Kaggle `vedauv`, licença **CC0** (domínio público).
Fonte: https://www.kaggle.com/datasets/vedauv/what-makes-a-netflix-show-a-hit-6000-titles (acessado em
[PREENCHER: DD/MM/AAAA]).

> **Os dados são sintéticos:** foram gerados por código e não contêm títulos reais nem dados pessoais. O modelo
> aprende as regras do gerador, então os resultados **não valem para títulos reais**.

São 6.000 linhas, sem valores ausentes, com 26,2% de positivos. O arquivo está em `data/streaming_show_hits.csv`
(documentação original em `data/README.md` e `data/datasheet.md`). Das 21 colunas, o modelo usa 13. Foram
descartados os identificadores (`title_id`, `title`), os resultados (`views_28d_m` e `weeks_in_top10`, que reescreve o
alvo) e três colunas por decisão de projeto (`imdb_rating`, `num_seasons`, `release_year`). Os motivos estão na seção 4
do notebook.

## Notebook (Google Colab)

[Abrir no Colab](https://colab.research.google.com/github/claudiaraphael/MVP_ML/blob/master/notebook/MVP_Classificacao_Streaming_Hits.ipynb)
(arquivo: `notebook/MVP_Classificacao_Streaming_Hits.ipynb`).

Ele carrega o CSV pela URL do GitHub, faz o holdout estratificado 80/20, compara normalização e padronização, avalia
KNN, árvore, Naive Bayes e SVM com validação cruzada, otimiza hiperparâmetros com `GridSearchCV` e exporta o modelo.
Para executar: `Ambiente de execução > Executar tudo`, em uma sessão nova, sem ajustes. Ao final, baixe do painel de
arquivos os três arquivos gerados em `model/` (`pipeline.joblib`, `metadata.json` e `test_set.csv`) e coloque-os na
pasta `model/` do repositório.

**Resultado de referência** (execução local, semente 42): o modelo escolhido pela validação cruzada foi o SVM com
padronização. No holdout: F1 0,523, recall 0,597, precisão 0,465 e PR-AUC 0,486 (a classe positiva é o "hit"). A
árvore de classificação empata tecnicamente. Os valores podem variar um pouco no Colab.

## Como rodar a aplicação

Requer Python 3.12 ou mais novo (testado com 3.13). Na raiz do repositório:

```powershell
# PowerShell (Windows)
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python backend/app.py
```

```bash
# bash (Linux, macOS ou Git Bash)
python -m venv .venv
source .venv/bin/activate        # no Git Bash do Windows: source .venv/Scripts/activate
pip install -r requirements.txt
python backend/app.py
```

- **Aplicação (formulário):** http://127.0.0.1:5000
- **Documentação Swagger:** http://127.0.0.1:5000/openapi/swagger

O back-end carrega o modelo uma vez ao iniciar e serve o front-end. Se a versão do scikit-learn instalada for
diferente da usada no treino, ele avisa no console.

### API

| Rota | Descrição |
|---|---|
| `GET /saude` | Status da API e compatibilidade de versões do scikit-learn. |
| `GET /metadados` | Campos, categorias válidas e faixas numéricas (usada para montar o formulário). |
| `POST /predicao` | Recebe os 13 campos em JSON e devolve a classe prevista e a probabilidade de hit. |

Exemplo (bash):

```bash
curl -X POST http://127.0.0.1:5000/predicao -H "Content-Type: application/json" \
  -d '{"content_type":"Series","genre":"Drama","country_of_origin":"United States","maturity_rating":"TV-MA","is_original":1,"is_franchise":0,"based_on_book":0,"release_month":6,"runtime_min":55,"star_power":5.0,"budget_musd":15.0,"marketing_musd":3.0,"social_buzz_k":80.0}'
```

Resposta: `{"classe_prevista":0,"modelo":"SVM","probabilidade_hit":0.2756,"rotulo":"nao_hit"}`

No PowerShell, o mais simples é usar o Swagger ou `Invoke-RestMethod` com o corpo montado por
`ConvertTo-Json`. Entradas inválidas (categoria desconhecida, valor fora da faixa, campo ausente ou extra) voltam
com status 422 e uma lista de campos e mensagens em português.

A `probabilidade_hit` é uma **pontuação**: a classe é decidida pelo modelo (que dá peso extra à classe "hit") e, por
isso, um título pode ser classificado como hit com pontuação abaixo de 0,5.

## Testes

```bash
pytest
```

`tests/test_model.py` avalia o modelo exportado apenas no holdout salvo pelo notebook (`model/test_set.csv`) e
verifica a carga dos arquivos, o formato das saídas e o desempenho mínimo: **recall >= 0,55 e F1 >= 0,48** da classe
hit. Os limites ficam no topo do arquivo, com o critério.

Para avaliar um modelo candidato antes de substituir o atual, informe o caminho dele:

```bash
MODELO_PIPELINE=caminho/do/candidato.joblib pytest                # bash
$env:MODELO_PIPELINE="caminho\do\candidato.joblib"; pytest       # PowerShell
```

Para ver o teste reprovar, `python tests/gerar_modelo_dummy.py` gera um modelo ruim (sempre responde "não hit") fora
do repositório e imprime o comando para testá-lo.

## Estrutura do repositório

```
MVP_ML/
├── README.md
├── CLAUDE.md                 # instruções de trabalho do projeto
├── requisitos_puc.md         # enunciado do MVP
├── requirements.txt          # dependências com versão fixada
├── data/                     # dataset e documentação original
├── notebook/                 # notebook do Colab (relatório do modelo)
├── model/                    # pipeline.joblib, metadata.json e test_set.csv
├── backend/app.py            # API Flask com Swagger (Flask-OpenAPI3)
├── frontend/                 # index.html, style.css e script.js
└── tests/                    # teste PyTest e gerador do modelo ruim
```

## Segurança e anonimização

Versão completa na seção 12 do notebook (`notebook/MVP_Classificacao_Streaming_Hits.ipynb`).

Esta seção aplica ao problema as boas práticas de desenvolvimento seguro: o que seria sensível, o que a LGPD pede, que técnicas de anonimização caberiam e o que o projeto já faz (e não faz).

### Ponto de partida: este dataset não tem dados pessoais

Os títulos, os nomes e todos os números são **sintéticos**. Nenhuma coluna descreve uma pessoa real, então a **LGPD (Lei nº 13.709/2018) não incide sobre estes dados** e não há o que anonimizar neste projeto. O restante da seção trata do que **mudaria num caso real** e das práticas que já foram aplicadas.

### O que seria sensível num caso real

| Grupo | Colunas | Tratamento num caso real |
|---|---|---|
| Identificadores | `title_id`, `title` | Descartados do modelo. Identificam um título, não uma pessoa, mas colunas de ID são o tipo de dado que identificaria pessoas em outro problema. Também permitem ao modelo memorizar linhas. |
| Características do título | `content_type`, `genre`, `country_of_origin`, `maturity_rating`, `is_original`, `is_franchise`, `based_on_book`, `release_month`, `runtime_min` | Não são dados pessoais. |
| Elenco | `star_power` | É uma nota sobre pessoas. Seria dado pessoal se estivesse ligada a atores identificados. Aqui é um número sem identificação. |
| Dados comerciais | `budget_musd`, `marketing_musd` | Não são dados pessoais, mas seriam **sigilo comercial**: confidenciais e restritos a quem precisa deles. |
| Audiência agregada | `social_buzz_k` (e `views_28d_m`, descartada) | Contagens agregadas, que não identificam espectadores. Agregar já é uma forma de anonimização, desde que os grupos sejam grandes. |
| Dados de espectador (**não existem aqui**) | histórico de visualização, perfil, dispositivo, endereço IP | São dados pessoais. Só poderiam ser usados com base legal e não deveriam entrar num modelo como este. |

### Princípios da LGPD aplicados ao projeto

- **Finalidade:** o modelo serve para estimar o sucesso de um título, e não para traçar o perfil de pessoas.
- **Necessidade (minimização):** o modelo usa 13 das 21 colunas, e a aplicação pede só essas 13, sem nenhum identificador. O descarte de `title_id`, `title`, `views_28d_m` e `weeks_in_top10` é minimização na prática.
- **Segurança e prevenção:** medidas técnicas contra acesso indevido e vazamento, listadas em "O que a aplicação já faz", abaixo.

### Técnicas de anonimização, se houvesse dados de espectadores

- **Agregação:** modelar sobre contagens por título (como já é feito) e não sobre eventos de cada pessoa.
- **Pseudonimização:** trocar identificadores por pseudônimos (por exemplo, um hash com chave guardada em separado). Continua sendo dado pessoal, porque quem tem a chave consegue reidentificar. A **anonimização** exige que a reversão não seja possível por meios razoáveis.
- **Generalização:** trocar valores exatos por faixas (idade em faixas etárias, orçamento ou buzz em bandas), o que reduz o risco de reidentificação.
- **k-anonimato:** garantir que cada combinação de atributos quase identificadores (por exemplo, idade em faixa, cidade e perfil) apareça em pelo menos *k* registros.
- **Ruído (privacidade diferencial):** somar ruído controlado a contagens agregadas antes de divulgá-las.
- **Retenção:** guardar os dados só pelo tempo necessário à finalidade.

### O modelo exportado também carrega dados

Um arquivo de modelo é um dado **derivado do treino**. Alguns algoritmos guardam registros: o KNN guarda o treino inteiro e o SVM guarda os seus vetores de suporte. No modelo exportado nesta execução, o SVM guardava 3.516 vetores de suporte, de 4.800 registros de treino (73%). O notebook imprime esse número a cada execução.
Aqui os registros são sintéticos, então isso não é um problema. Com dados pessoais, o arquivo `pipeline.joblib` também seria dado pessoal e teria de ser protegido como tal (acesso restrito, não publicar em repositório aberto).

### O que a aplicação já faz

- **Validação de entrada por lista de permissão:** só são aceitas as categorias e as faixas do treino, e campos extras são rejeitados (Pydantic).
- **Erros que não repetem o valor enviado**, sem *stack trace* e com o modo `debug` desligado.
- **Sem registro dos dados do usuário:** os logs da aplicação guardam só avisos de inicialização e o tipo de um erro inesperado.
- **Dependências com versão fixada** em `requirements.txt`, e conferência, na inicialização, da versão do scikit-learn usada no treino.
- **Sem recursos externos:** o front-end e a página Swagger são servidos pelo próprio Flask, na mesma origem, sem CDN e sem CORS aberto. O texto vindo da API entra na página com `textContent` (nunca `innerHTML`), o que evita injeção de código.
- **Teste de desempenho como portão** (`tests/test_model.py`): um modelo que não cumpra os limites não deve ser implantado.

### Limites assumidos

- **`joblib` usa `pickle`:** carregar um arquivo de origem desconhecida pode executar código arbitrário. O modelo só deve ser carregado de fonte confiável.
- **Não há verificação de integridade do arquivo do modelo.** Uma melhoria simples seria gravar um hash (SHA-256) no `metadata.json` e conferi-lo na inicialização. Isso não foi implementado.
- **Não há HTTPS, autenticação nem limite de requisições**, e o servidor é o de desenvolvimento do Flask. Isso é aceitável para um MVP local, mas não para produção.
- **O log de acesso do servidor registra o endereço IP do cliente** (que pode ser dado pessoal) junto com o método e a rota. Os dados enviados não são registrados.
- **Não foi feita auditoria de vulnerabilidades das dependências.**

### Vazamento de alvo como risco de engenharia

Usar `weeks_in_top10` como entrada (seção 4 do notebook) produziria um modelo "perfeito" em teste e inútil na prática, porque a informação só existe depois do resultado. Decidir quais colunas estariam disponíveis na hora da predição é uma decisão de engenharia tão importante quanto proteger os dados.

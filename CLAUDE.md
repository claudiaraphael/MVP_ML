# CLAUDE.md — MVP PUC: Classificação de sucesso de títulos de streaming (Netflix)

Repositório: https://github.com/claudiaraphael/MVP_ML.git
Idioma: tudo em português (código, comentários, textos do notebook, README). Nomes de variáveis e funções em inglês ou português, mas consistentes. Os nomes das colunas do dataset ficam como estão (inglês).

Fonte dos requisitos: `requisitos_puc.md` (enunciado da PUC). Em caso de conflito entre este arquivo e o enunciado, vale o enunciado, e você me avisa.

---

## 1. Regras de trabalho (valem para todas as fases)

1. **Não escreva código antes de eu aprovar o plano da fase.** Em cada fase: primeiro apresente o que pretende fazer, quais arquivos vai criar ou alterar e quais decisões estão em aberto. Só depois de eu dizer "aprovado" você escreve.
2. **Uma fase por vez.** Ao terminar uma fase, pare, resuma o que mudou e espere minha revisão. Não avance sozinho.
3. **Nenhum commit, push, merge ou alteração de histórico git.** Os commits são meus. Você pode rodar `git status` e `git diff` para olhar, e pode sugerir mensagens de commit no texto da resposta.
4. **Explique cada decisão técnica em poucas linhas.** Se houver alternativa razoável, diga qual escolheu e por quê.
5. **Seja honesto sobre incerteza.** Se não verificou algo, diga que não verificou. Não invente métricas, nomes de colunas, valores ou resultados: leia os arquivos e rode o código antes de afirmar.
6. **Respostas concisas, sem emojis, sem suavizar problemas.** Aponte erros meus e seus de forma direta.
7. **Escopo fechado.** Não adicione bibliotecas, frameworks, banco de dados, autenticação ou funcionalidades que não estejam neste plano sem perguntar. É um MVP.
8. **Pergunte antes de baixar arquivos ou instalar pacotes.** Informe nome, origem e tamanho.
9. **Não mexa em nada fora deste repositório.**
10. **Reprodutibilidade:** seeds fixas, versões de bibliotecas fixadas em `requirements.txt`.
11. **Não confie na documentação do dataset sem conferir nos dados.** O `data/README.md` tem erros conhecidos (ver seção 2).

---

## Estado atual (atualizado após a Fase 2)

- **Fases 0, 1 e 2 concluídas.** Próxima: Fase 3 (back-end), junto com a 4.
- **Ambiente:** Python 3.13, `.venv` na raiz (ignorado pelo git). Versões em `requirements.txt` alinhadas ao `pip-freeze.txt` do repositório googlecolab/backend-info (conferido em 20/12/2026): scikit-learn 1.6.1, pandas 2.2.3, numpy 2.4.6, joblib 1.6.0, flask 3.1.3, flask-openapi3 4.3.2, pydantic 2.14.4, pytest 9.2.0, matplotlib 3.10.0. A versão do Python do Colab não foi confirmada (fontes divergentes: 3.12 ou 3.13). O `matplotlib` entrou só por causa do notebook.
- **Dataset:** confirmado por mim que não foi usado na disciplina.
- **Fase 1, decisões aprovadas (13 features + alvo):**
  - Categóricas (4): `content_type`, `genre`, `country_of_origin`, `maturity_rating`.
  - Binárias (3): `is_original`, `is_franchise`, `based_on_book`.
  - Numéricas (6): `release_month`, `runtime_min`, `star_power`, `budget_musd`, `marketing_musd`, `social_buzz_k`.
  - Alvo: `top10_hit`.
  - Descartadas: `title_id`, `title` (identificadores); `views_28d_m`, `weeks_in_top10` (vazamento: `top10_hit` == `weeks_in_top10` >= 4); `imdb_rating` (nota só existe depois do lançamento; decisão de projeto: prever antes do lançamento); `num_seasons` (consequência do sucesso); `release_year` (sem tendência e fora do intervalo na predição real).
- **Fase 2, resultado de referência** (semente 42, execução local; `notebook/MVP_Classificacao_Streaming_Hits.ipynb`): escolhido pelo F1 de validação cruzada, SVM com `StandardScaler`, `class_weight="balanced"`, `C=0.5`, `gamma=0.1`. F1 (CV) 0,528. No holdout: precisão 0,465, recall 0,597, F1 0,523, PR-AUC 0,486, ROC-AUC 0,722. A árvore empata tecnicamente (F1 de CV 0,518; holdout 0,532). KNN e Naive Bayes ficam em torno de 0,39.
- **O modelo exportado pode ser outro** na execução do Colab. O back-end e o teste não devem assumir o algoritmo: tudo vem de `model/metadata.json` e do pipeline.
- **Contrato de `model/metadata.json`** (chaves geradas pelo notebook): `versao_scikit_learn`, `versao_python`, `semente`, `modelo`, `hiperparametros`, `alvo`, `classe_positiva`, `criterio_classe` (texto: a classe vem de `predict()`; a probabilidade do SVM com `class_weight` balanceado não tem limiar em 0,5), `colunas_entrada` (ordem do treino), `categoricas` (dicionário coluna -> lista de categorias), `binarias` (lista), `numericas` (dicionário coluna -> `min`/`max` observados no treino), `metricas_validacao_cruzada`, `metricas_holdout`, `dataset`.
- **`model/test_set.csv`:** as 13 features + `top10_hit` (1.200 linhas, 20% estratificado).
- **Fase 3, estado:** `backend/app.py` escrito e testado por mim (cliente de teste do Flask e `curl`); aguarda minha revisão. Pacote extra aprovado: `flask-openapi3-swagger==5.31.0` (a interface Swagger não vem no flask-openapi3 4.x). Swagger em `/openapi/swagger`, especificação em `/openapi/openapi.json`. Rotas: `GET /saude`, `POST /predicao`. O Flask serve `frontend/` (`GET /` devolve `index.html`; arquivos em `/static/`). Modelo Pydantic de entrada gerado de `metadata.json` (faixas observadas no treino; campos extras rejeitados). Classe vem de `predict()`; `probabilidade_hit` é só uma pontuação (no SVM local, 242 de 1.200 linhas do holdout têm classe hit com probabilidade < 0,5).
- **Fase 3 aprovada.** Rota extra aprovada na Fase 4: `GET /metadados` (categorias, faixas, tipo inteiro/decimal e exemplo, lidos do `metadata.json`).
- **Fase 4, estado:** `frontend/index.html`, `style.css` e `script.js` escritos; o formulário é montado em JS a partir de `/metadados`; categorias mostradas com os valores originais (em inglês), rótulos e interface em português. Verificado por mim: sintaxe do JS (`node --check`), ids do JS presentes no HTML, rotas `/`, `/static/*`, `/metadados` respondendo e 42 combinações extremas aceitas pela API. **Não verificado:** renderização e comportamento no navegador (sem acesso a navegador); aguarda meu teste de ponta a ponta.
- **Fase 4 aprovada.**
- **Fase 5, estado:** `tests/test_model.py` (10 testes) e `tests/gerar_modelo_dummy.py` escritos. Limites aprovados por mim: recall >= 0,55 e F1 >= 0,48 (classe hit, holdout). Modelo candidato via variável de ambiente `MODELO_PIPELINE`. Verificado: modelo real passa 10/10; `DummyClassifier` falha recall, F1 e consistência com o metadata (3 falhas); modelo que chama tudo de hit passa no recall e falha no F1 (0,416) e na consistência.
- **Fase 5 aprovada.**
- **Fase 6, estado:** seção 12 do notebook reescrita (editada só essa célula do `.ipynb`; uma célula de código nova imprime quantos vetores de suporte o modelo guarda) e `README.md` criado na raiz só com título e a seção de segurança; a Fase 7 completa o README. Decisões minhas: citar só a Lei 13.709/2018 e os princípios (sem números de artigos); hash do modelo só descrito, não implementado. Verificado: notebook roda inteiro com a célula nova; afirmações sobre o front (sem `innerHTML`, sem URL externa, sem `localStorage`) e sobre CORS conferidas no código. Não verificado: o texto da lei; auditoria de dependências não foi feita.
- **Fase 6 aprovada.**
- **Fase 7, estado:** `README.md` completo (objetivo, dataset e citação, Colab, execução, API, testes, estrutura, segurança); `bank.csv` e `bank-names.txt` removidos do disco. Verificado por mim: comandos `curl` (bash) e `Invoke-RestMethod` (PowerShell) do README respondem; clone limpo do HEAD instala `requirements.txt` e passa 10/10 no `pytest`, e o app sobe dele; URL raw do CSV no GitHub responde 200. **Placeholder para eu preencher no README:** data de acesso do dataset.
- **Pendências minhas para a entrega (nenhuma depende do Claude):**
  1. Commitar (README, seção 12 do notebook, remoção dos bancos, CLAUDE.md) e dar push. **Obrigatório.**
  2. Deixar o repositório público e testar o link do repositório e o do Colab em aba anônima. **Obrigatório.**
  3. Rodar o notebook em sessão nova do Colab e salvar uma cópia no GitHub, para guardar as saídas. **Muito recomendado:** o notebook nunca foi executado no Colab (só localmente) e o bloco do notebook vale 4 pontos.
  4. Baixar `pipeline.joblib`, `metadata.json` e `test_set.csv` do Colab, substituir os de `model/` e rodar `pytest`. **Opcional:** os arquivos locais usam o mesmo scikit-learn 1.6.1 e funcionam; os do Colab só garantem que o modelo entregue é o do notebook que o professor vê.
  5. Preencher a data de acesso do dataset no README (`[PREENCHER: DD/MM/AAAA]`) ou remover o trecho.
  6. Conferir no navegador a página Swagger (corpo de exemplo) e o formulário do front, que o Claude não conseguiu abrir.
- **Artefatos em `model/`:** os arquivos atuais foram gerados localmente (Python 3.13, scikit-learn 1.6.1), com autorização minha, só para desenvolver. Substituir pelos do Colab quando eu os baixar.
- **Seção 12 do notebook** (segurança) é um esboço; refinar na Fase 6.

---

## 2. Dataset

**Arquivo:** `data/streaming_show_hits.csv` ("What Makes a Netflix Show a Hit? 6,000 Titles", Kaggle, autor `vedauv`). Documentação em `data/README.md` e `data/datasheet.md`.

**Natureza:** dataset **sintético**, gerado em Python (seed 1601). Sem títulos reais e sem dados pessoais. Licença CC0. Isso precisa aparecer no notebook e no README: as conclusões descrevem o gerador, não o mundo real.

**Verificado nos dados (rodado, não copiado da documentação):**
- 6.000 linhas, 21 colunas, separador `,`, sem valores ausentes, sem linhas duplicadas.
- Alvo `top10_hit`: 1.574 positivos (26,2%) e 4.426 negativos. Desbalanceamento moderado, não extremo.
- `top10_hit` = 1 se e somente se `weeks_in_top10` >= 4 (mínimo entre positivos = 4, máximo entre negativos = 3). Ou seja, `weeks_in_top10` é o alvo reescrito e **vaza o alvo por completo**.
- Categóricas: `content_type` (3), `genre` (11), `country_of_origin` (12), `maturity_rating` (4).
- Numéricas e binárias: `release_year` (2015-2025), `release_month`, `is_original`, `is_franchise`, `based_on_book`, `runtime_min` (20-163), `num_seasons` (1-6), `star_power` (0-9,6), `budget_musd` (0,1-217,6), `marketing_musd` (0-58), `imdb_rating` (3,3-9,3), `social_buzz_k` (1,5-1751,9).

**Erros conhecidos da documentação:** a tabela de colunas do `data/README.md` marca quase todas como `int`, inclusive as de texto e as float. Não use essa tabela como fonte de tipos. Use o resultado de `df.dtypes`.

**Colunas fora das features (certas):**
- `title_id` e `title`: identificadores, sem poder preditivo legítimo e permitiriam memorização. Descartar.
- `views_28d_m`, `weeks_in_top10`: resultados medidos depois do lançamento. Vazamento de alvo. Descartar.
- `top10_hit`: é o alvo `y`.

**Colunas que estavam em dúvida (RESOLVIDO na Fase 1: as quatro foram descartadas, ver "Estado atual"; o texto abaixo fica como registro do motivo):**
- `imdb_rating`: nota de audiência só existe depois que o público assiste. Pode não estar disponível "no momento do lançamento". O `data/README.md` a lista entre as features, mas a pergunta é se ela existiria na hora de uma predição real.
- `social_buzz_k`: o dicionário diz "menções no lançamento", então é plausível como feature, mas confirmar o critério de tempo.
- `num_seasons`: para séries, temporadas lançadas dependem do sucesso. Verificar se há vazamento (correlação com o alvo, e se é 1 para não-séries).
- `release_year`: tem uso preditivo defensável, mas verificar se há mudança de distribuição do alvo ao longo dos anos.

A decisão sobre cada uma é minha, com base nos números que você mostrar. Registrar a decisão e o motivo no notebook.

**Fonte e citação:** https://www.kaggle.com/datasets/vedauv/what-makes-a-netflix-show-a-hit-6000-titles (URL informada por mim; o sufixo `?resource=download` é irrelevante e fica de fora). O autor aparece apenas como o usuário Kaggle `vedauv`; o nome real não foi confirmado, então cite o usuário e não invente nome nem ano. Data de acesso: preencher com a data real do download. No README e no notebook vão a fonte, a licença CC0 e o aviso de que o dataset é sintético.

**Resolvido na Fase 7:** `bank.csv` e `bank-names.txt` (projeto anterior) foram removidos do disco por pedido meu; a remoção ainda precisa ser commitada por mim.

**URL raw usada no notebook (só funciona depois que eu commitar e der push do CSV):**
`https://raw.githubusercontent.com/claudiaraphael/MVP_ML/master/data/streaming_show_hits.csv`
Confirme a branch (`master`) antes de fixar a URL.

---

## 3. Requisitos do enunciado (resumo para conferência)

Disciplina: Engenharia de Sistemas de Software Inteligentes (PUC, pós-graduação).

**Pontuação:**

| Item | Pontos |
|---|---|
| Notebook roda sem erros no Colab, do início ao fim | 1,0 |
| Processo de criação do modelo e documentação (texto explicando cada etapa e decisão, "contando uma história completa") | 2,0 |
| Análise de resultados e conclusão no fim do notebook | 1,0 |
| Integração do modelo com a aplicação full stack | 2,0 |
| Teste automatizado PyTest de desempenho do modelo | 1,0 |
| Código limpo, capricho e qualidade (boas práticas de Python) | 1,0 |

**Dataset:** precisa ser de classificação e **diferente dos datasets vistos na disciplina**. Eu confirmo isso com o professor ou o material; você não consegue verificar, e deve me lembrar disso na Fase 1. Deve ser carregado por URL dentro do notebook, sem configuração manual.

**Notebook (Google Colab, Python + Scikit-Learn):**
- Funciona como relatório: células de texto explicando contexto e cada operação.
- Carga dos dados e separação treino/teste (holdout).
- Transformação: normalização e padronização (comparar as duas).
- Modelagem com KNN, Árvore de Classificação, Naive Bayes e SVM.
- Otimização de hiperparâmetros com validação cruzada.
- Avaliação e comparação dos modelos, e exportação do modelo final.
- Usar pipelines do Scikit-Learn.
- Boas práticas de código, sem necessidade de criar classes.
- Entrega obrigatoriamente como notebook aberto no Colab (Arquivo > Salvar uma cópia no GitHub).

**Aplicação full stack:** back-end carrega o arquivo do modelo (modelo embarcado), front-end permite entrada de novos dados e exibe a predição. Nada além disso.

**Teste PyTest:** métricas e limiares escolhidos por mim; o teste deve impedir a implantação de um modelo que não cumpra o desempenho.

**Item 6:** reflexão sobre desenvolvimento de software seguro (ex.: anonimização) aplicada a este problema.

**Entrega:** link do repositório público no GitHub contendo notebook, código completo (incluindo o teste) e arquivos auxiliares. O link precisa funcionar na hora da entrega.

**Stack definida:** Python, Scikit-Learn, Flask com **Flask-OpenAPI3 (documentação Swagger/OpenAPI)** no back-end, HTML + CSS + JavaScript puro (front-end), PyTest.

---

## 4. Estrutura do repositório

```
MVP_ML/
├── CLAUDE.md
├── README.md
├── requirements.txt
├── requisitos_puc.md
├── data/
│   ├── streaming_show_hits.csv
│   ├── README.md              # documentação original do dataset
│   └── datasheet.md
├── notebook/
│   └── MVP_Classificacao_Streaming_Hits.ipynb
├── model/
│   ├── pipeline.joblib        # pipeline completo (pré-processamento + modelo)
│   ├── metadata.json          # versão do scikit-learn, métricas, colunas, categorias
│   └── test_set.csv           # holdout salvo pelo notebook, usado pelo PyTest
├── backend/
│   └── app.py
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── script.js
└── tests/
    └── test_model.py
```

As pastas já existem (vazias). O back-end usa Swagger (via Flask-OpenAPI3). Se a sprint "Desenvolvimento Full Stack Básico" tiver outras convenções de estrutura de pastas ou de nomes de rotas, **me avise na Fase 3 antes de implementar** e adapte-se a elas.

---

## 5. Fases

Cada fase termina com um **ponto de parada**: resumo do que foi feito e espera pela minha aprovação.

### Fase 0 — Preparação (concluída)
- Já existem: `.gitignore`, `requirements.txt` (numpy, pandas, scikit-learn, joblib, flask, flask-openapi3, pydantic, pytest, com versões fixadas) e as pastas vazias.
- Feito: `requirements.txt` revisado (as versões antigas não instalavam em Python 3.13) e `.venv` criado e instalado com minha aprovação.
- **Critério de saída:** ambiente instalável, sem código de modelo.

### Fase 1 — Inspeção dos dados (sem modelagem)
- Confirmar tipos reais, separador, categorias, faixas, duplicatas e nulos (os números da seção 2 já foram checados, mas refaça no ambiente do projeto).
- Reportar o balanceamento real do alvo (já medido: 26,2% positivos).
- Para cada coluna em dúvida (`imdb_rating`, `social_buzz_k`, `num_seasons`, `release_year`): mostrar evidência (correlação ou taxa de positivos por faixa) e a pergunta "essa informação existiria na hora da predição?". Apresentar recomendação, sem decidir por mim.
- Checar se as features têm relação com o alvo de forma que sugira vazamento oculto (ex.: uma feature que separa as classes quase perfeitamente).
- Me lembrar de confirmar que o dataset não foi usado na disciplina.
- **Entrega:** resumo curto + lista de colunas finais (features e alvo). Nada de treino.
- **Parada:** eu aprovo as colunas e decisões.

### Fase 2 — Notebook no Colab (4 pontos)
Seções, cada uma com célula de texto antes do código:
1. Contexto do problema e objetivo. Dizer explicitamente que os dados são sintéticos.
2. Carga do dataset por URL raw do GitHub (`data/streaming_show_hits.csv`).
3. Análise exploratória enxuta (balanceamento, distribuições, categorias, relação das features com o alvo).
4. Decisão sobre colunas: descarte de identificadores e de colunas de resultado, com a justificativa de vazamento. Mostrar que `weeks_in_top10` reescreve o alvo.
5. Separação holdout estratificada (80/20, `random_state` fixo). **Salvar o conjunto de teste em `model/test_set.csv`.**
6. Pré-processamento em `ColumnTransformer` dentro de `Pipeline`: OneHotEncoder nas categóricas e escala nas numéricas. Comparar **normalização (MinMaxScaler)** e **padronização (StandardScaler)**. Tratar `handle_unknown` do encoder de forma consciente.
7. Modelagem: KNN, DecisionTree, Naive Bayes (variante justificada) e SVM, cada um em pipeline.
8. Baseline com validação cruzada estratificada (k=5), todos os modelos, com e sem escala.
9. Otimização de hiperparâmetros (`GridSearchCV` ou `RandomizedSearchCV`) com grids **pequenos** para o SVM não travar o Colab.
10. Métrica de seleção: **não usar acurácia como critério principal** (26% de positivos; um modelo que sempre diz "não" acerta 73,8%). Usar F1 ou recall da classe positiva, e reportar também precisão, PR-AUC e matriz de confusão. Justificar a escolha no texto.
11. Avaliação final no holdout e comparação dos 4 modelos.
12. Exportação do pipeline completo em `model/pipeline.joblib` e de `model/metadata.json` (versão do scikit-learn, nomes e ordem das colunas, categorias válidas de cada categórica, faixas das numéricas, métricas finais).
13. Análise de resultados, pontos de atenção e conclusão. Incluir a ressalva de que o dataset é sintético e que um bom desempenho mostra que o modelo recuperou o gerador, não que preveria sucesso real.
14. Seção de reflexão sobre segurança e anonimização (item 6, ver Fase 6).

**Regras do notebook:**
- Escalonador e encoder são ajustados **apenas no treino** (por isso ficam dentro do pipeline). Nada de `fit` no dataset inteiro.
- Notebook roda do início ao fim em sessão nova do Colab, sem erros e sem ajuste manual.
- Código organizado em funções onde fizer sentido, nomes claros, sem células repetidas.
- Texto conta uma história contínua: cada etapa explica o que faz, por que, e o que se concluiu.
- **Parada:** eu rodo em uma sessão nova do Colab e aprovo.

### Fase 3 — Back-end Flask (2 pontos, junto com a Fase 4)
- Carregar `pipeline.joblib` **uma vez** na inicialização.
- Verificar na inicialização que a versão do scikit-learn instalada bate com a de `metadata.json`, e avisar se não bater.
- Usar **Flask-OpenAPI3**: rotas declaradas com modelos Pydantic para entrada e saída, de modo que a documentação Swagger seja gerada a partir do código. Confirmar na documentação da biblioteca a versão a fixar, a URL em que a interface Swagger é servida e a sintaxe atual antes de escrever, sem assumir de memória.
- Endpoint de predição (POST) que recebe JSON, **valida** campos obrigatórios, tipos, faixas numéricas e categorias permitidas (via modelo Pydantic, consistente com `metadata.json`), e devolve a classe prevista e a probabilidade. Incluir exemplo de requisição e de resposta na documentação do endpoint.
- Endpoint de saúde (GET) simples.
- Tags e descrições em português nas rotas, para a página Swagger servir de documentação da API.
- Erros de validação devolvem 400 ou 422 com mensagem clara. Nunca expor stack trace.
- **Não registrar em log os dados enviados pelo usuário.**
- Decidir com a sprint: servir o front pelo próprio Flask (evita CORS) ou separado com `flask-cors`. Recomendação inicial: o Flask serve a pasta `frontend/`.
- **Parada:** eu testo pela interface Swagger, com `curl` ou pelo front.

### Fase 4 — Front-end (HTML, CSS, JS puro)
- Formulário gerado a partir das colunas finais: dropdowns para as categóricas (com exatamente as categorias do treino), inputs numéricos com mínimo e máximo, e checkbox ou seleção para as binárias (`is_original`, `is_franchise`, `based_on_book`).
- `fetch` para o endpoint de predição, exibição do resultado (classe e probabilidade, em linguagem como "provável hit" / "improvável") e tratamento de erro.
- Visual simples e limpo, sem framework. Deixar visível que o modelo foi treinado com dados sintéticos.
- **Parada:** eu uso a aplicação de ponta a ponta.

### Fase 5 — Teste PyTest (1 ponto)
- `tests/test_model.py` carrega `model/pipeline.joblib` e `model/test_set.csv`.
- Testes: (a) o arquivo do modelo carrega; (b) a saída tem o formato esperado; (c) recall e F1 da classe positiva no holdout ficam **acima de limites** definidos por mim com base no resultado do notebook, com margem pequena; (d) o teste usa só o holdout nunca visto no tuning.
- Os limites ficam em constantes no topo do arquivo, com comentário explicando o critério.
- **Prova de que o teste funciona:** rodar uma vez com um modelo propositalmente ruim (ex.: `DummyClassifier`) e mostrar que falha.
- **Parada:** eu aprovo os limites antes de fixá-los.

### Fase 6 — Item 6: segurança e anonimização
Escrever, no final do notebook e no README, uma reflexão curta e específica deste problema. O dataset é sintético e não tem dados pessoais, então o texto precisa dizer isso com clareza e tratar o resto como "o que mudaria num caso real". Não fingir que há dados pessoais onde não há.
- Neste dataset: nenhum dado pessoal. `title_id` e `title` são identificadores sintéticos; mesmo assim, são descartados por não terem valor preditivo e por permitirem memorização.
- Num cenário real de plataforma de streaming: separar dados do **título** (orçamento, gênero, elenco) de dados do **espectador** (histórico de visualização, perfil, dispositivo). Os dados de espectador são pessoais sob a LGPD e não deveriam entrar neste tipo de modelo sem base legal. As métricas de audiência (`views_28d_m`) são agregadas, o que já é uma forma de anonimização por agregação.
- Minimização de dados: usar só o necessário; o próprio descarte de colunas de resultado é um exemplo. Se houvesse dados agregados de poucos espectadores, risco de reidentificação (k-anonimato, ruído).
- Pseudonimização e anonimização, caso houvesse identificadores.
- Dados confidenciais de negócio: `budget_musd` e `marketing_musd` seriam sigilo comercial num caso real, mesmo sem serem dados pessoais.
- Não registrar entradas dos usuários em log; validação de entrada; integridade do arquivo do modelo (hash); dependências com versão fixada; cuidado com `joblib` (carregar só arquivos de fonte confiável).
- O vazamento de alvo com `weeks_in_top10` e `views_28d_m` como exemplo de cuidado de engenharia.
- **Parada:** eu reviso o texto.

### Fase 7 — README e entrega
- README: objetivo, dataset (sintético, CC0, fonte), como abrir o notebook no Colab, como rodar o back-end e o front, endereço da documentação Swagger, como rodar o PyTest, estrutura do repo.
- Checklist final: repositório público, CSV commitado e URL raw funcionando, notebook abre no Colab pela URL do GitHub e roda sem erros em sessão nova, link funciona em aba anônima, `requirements.txt` instalável. Decidido: `requisitos_puc.md` fica no repo; sem licença de código declarada.

---

## 6. Armadilhas conhecidas (verificar sempre)

- **Vazamento de alvo:** `weeks_in_top10` reescreve `top10_hit` (>= 4 semanas). `views_28d_m` também é resultado. Nenhum dos dois pode estar em `X`.
- Vazamento por identificadores: `title_id` e `title` em `X`.
- Vazamento por pré-processamento: scaler ou encoder ajustado fora do pipeline ou no dataset inteiro.
- Features que não existiriam na hora da predição (`imdb_rating`, possivelmente `num_seasons`).
- Avaliar por acurácia com 73,8% de uma classe.
- Dataset sintético: desempenho alto não prova utilidade real. Não escrever conclusões sobre "o que faz um título de sucesso no mundo".
- Grid de SVM grande demais, que trava o Colab (6.000 linhas e muitas dummies de `country_of_origin` e `genre`).
- Versão do scikit-learn diferente entre Colab e back-end, o que quebra o `joblib`.
- Categorias do front diferentes das do treino, o que gera erro na predição.
- Notebook que depende de arquivo local, e não da URL raw. A URL só funciona depois do push do CSV.
- Esquecer de salvar o holdout antes de qualquer tuning.
- Confiar nos tipos do `data/README.md`, que estão errados.

---

## 7. Decisões em aberto (resolver nas fases indicadas)

| Decisão | Fase |
|---|---|
| Formato final da citação (usuário `vedauv`, URL do Kaggle, data de acesso) | 1 |
| Convenções da sprint de full stack (estrutura de pastas, nomes de rotas) | 3 |
| Categorias no Pydantic: fixas no código (Literal/Enum) ou geradas de `metadata.json` | 3 |
| Flask serve o front ou front separado | 3 |
| Limites numéricos do PyTest | 5 |

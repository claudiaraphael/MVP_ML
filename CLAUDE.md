# CLAUDE.md — MVP PUC: Classificação com Bank Marketing

Repositório: https://github.com/claudiaraphael/MVP_ML.git
Idioma: tudo em português (código, comentários, textos do notebook, README). Nomes de variáveis e funções em inglês ou português, mas consistentes.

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

---

## 2. Contexto e requisitos do enunciado

Trabalho de MVP da pós-graduação (PUC), disciplina de Engenharia de Sistemas de Software Inteligentes.

**Stack definida:** Python, Scikit-Learn, Flask com **Flask-OpenAPI3 (documentação Swagger/OpenAPI)** no back-end, HTML + CSS + JavaScript puro (front-end), PyTest.

**Dataset:** Bank Marketing (UCI), licença CC BY 4.0. Alvo: `y` (o cliente assinou um depósito a prazo: yes/no). Citar: Moro, S., Rita, P., Cortez, P. (2014). Bank Marketing. UCI Machine Learning Repository. https://doi.org/10.24432/C5K306

**Entregáveis (nota):**

| Item | Pontos |
|---|---|
| Notebook roda sem erros no Colab, do início ao fim | 1,0 |
| Processo de criação do modelo e documentação (texto explicando cada etapa) | 2,0 |
| Análise de resultados e conclusão no fim do notebook | 1,0 |
| Integração do modelo com a aplicação full stack | 2,0 |
| Teste automatizado PyTest de desempenho do modelo | 1,0 |
| Código limpo e organizado | 1,0 |
| Vídeo de até 3 minutos | 2,0 |

Além disso, o item 6 do enunciado exige uma reflexão sobre boas práticas de desenvolvimento seguro (ex.: anonimização) aplicadas a este problema.

**O notebook deve:**
- Carregar o dataset por URL (raw do GitHub), sem configuração manual.
- Separar treino e teste (holdout).
- Aplicar normalização e padronização (comparar as duas).
- Treinar KNN, Árvore de Classificação, Naive Bayes e SVM.
- Otimizar hiperparâmetros com validação cruzada.
- Comparar os modelos e exportar o modelo final.
- Usar pipelines do Scikit-Learn.
- Ter células de texto explicando contexto e cada operação.
- Seguir boas práticas de código (sem necessidade de criar classes).

**A aplicação deve:** carregar o modelo no back-end, permitir entrada de novos dados no front-end e exibir o resultado da predição.

---

## 3. Estrutura do repositório

```
MVP_ML/
├── CLAUDE.md
├── README.md
├── requirements.txt
├── data/
│   └── bank.csv               # versão escolhida na Fase 1
├── notebook/
│   └── MVP_Classificacao_Bank_Marketing.ipynb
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

O back-end usa Swagger (via Flask-OpenAPI3). Se a sprint "Desenvolvimento Full Stack Básico" tiver outras convenções de estrutura de pastas ou de nomes de rotas, **me avise na Fase 3 antes de implementar** e adapte-se a elas.

---

## 4. Fases

Cada fase termina com um **ponto de parada**: resumo do que foi feito e espera pela minha aprovação.

### Fase 0 — Preparação
- Criar `.gitignore` (Python, venv, `__pycache__`, `.ipynb_checkpoints`) e `requirements.txt` inicial.
- Criar ambiente virtual local (me avise o comando, não faça sem eu aprovar).
- **Critério de saída:** estrutura de pastas criada, sem código de modelo.

### Fase 1 — Inspeção dos dados (sem modelagem)
- Obter o dataset (UCI, arquivo `bank.zip`, ~565 KB). Se não houver acesso à rede, me peça o arquivo.
- Decidir qual arquivo usar. A recomendação inicial é o recorte de ~4.521 linhas (`bank.csv`), que o próprio UCI indica para algoritmos pesados como SVM. Verificar: separador (suspeito que seja `;`, **confirmar**), tipos, colunas, valores `unknown`, duplicatas.
- Medir o balanceamento do alvo `y` e **reportar o número real**.
- Decidir sobre a coluna `duration`: ela só é conhecida depois da ligação, então não existiria na hora da predição real. Recomendação: descartar e documentar o motivo. **Confirmar com os dados e a documentação da UCI antes de afirmar.**
- Decidir como tratar `unknown` (manter como categoria própria é o padrão mais simples).
- **Entrega:** resumo curto + lista de colunas finais (features e alvo). Nada de treino.
- **Parada:** eu aprovo as colunas e decisões.

### Fase 2 — Notebook no Colab (4 pontos)
Seções, cada uma com célula de texto antes do código:
1. Contexto do problema e objetivo.
2. Carga do dataset por URL raw do GitHub (`data/bank.csv` neste repo).
3. Análise exploratória enxuta (balanceamento, distribuições, categorias).
4. Separação holdout estratificada (80/20, `random_state` fixo). **Salvar o conjunto de teste em `model/test_set.csv`.**
5. Pré-processamento em `ColumnTransformer` dentro de `Pipeline`: OneHotEncoder nas categóricas e escala nas numéricas. Comparar **normalização (MinMaxScaler)** e **padronização (StandardScaler)**.
6. Modelagem: KNN, DecisionTree, GaussianNB (ou variante justificada) e SVM, cada um em pipeline.
7. Baseline com validação cruzada estratificada (k=5), todos os modelos, com e sem escala.
8. Otimização de hiperparâmetros (`GridSearchCV` ou `RandomizedSearchCV`) com grids **pequenos** para o SVM não travar o Colab.
9. Métrica de seleção: **não usar acurácia como critério principal** (base desbalanceada). Usar F1 ou recall da classe positiva, e reportar também precisão, PR-AUC e matriz de confusão. Justificar a escolha no texto.
10. Avaliação final no holdout e comparação dos 4 modelos.
11. Exportação do pipeline completo em `model/pipeline.joblib` e de `model/metadata.json` (versão do scikit-learn, nomes e ordem das colunas, categorias válidas de cada variável categórica, métricas finais).
12. Análise de resultados, pontos de atenção e conclusão.
13. Seção de reflexão sobre segurança e anonimização (item 6, ver Fase 6).

**Regras do notebook:**
- Escalonador e encoder são ajustados **apenas no treino** (por isso ficam dentro do pipeline). Nada de `fit` no dataset inteiro.
- Notebook roda do início ao fim em sessão nova do Colab, sem erros e sem ajuste manual.
- Código organizado em funções onde fizer sentido, nomes claros, sem células repetidas.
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
- Formulário gerado a partir das colunas finais: dropdowns para as categóricas (com exatamente as categorias do treino) e inputs numéricos para as numéricas, com mínimo e máximo.
- `fetch` para o endpoint de predição, exibição do resultado (classe e probabilidade) e tratamento de erro.
- Visual simples e limpo, sem framework.
- **Parada:** eu uso a aplicação de ponta a ponta.

### Fase 5 — Teste PyTest (1 ponto)
- `tests/test_model.py` carrega `model/pipeline.joblib` e `model/test_set.csv`.
- Testes: (a) o arquivo do modelo carrega; (b) a saída tem o formato esperado; (c) recall e F1 da classe positiva no holdout ficam **acima de limites** definidos por mim com base no resultado do notebook, com margem pequena; (d) o teste usa só o holdout nunca visto no tuning.
- Os limites ficam em constantes no topo do arquivo, com comentário explicando o critério.
- **Prova de que o teste funciona:** rodar uma vez com um modelo propositalmente ruim (ex.: `DummyClassifier`) e mostrar que falha.
- **Parada:** eu aprovo os limites antes de fixá-los.

### Fase 6 — Item 6: segurança e anonimização
Escrever, no final do notebook e no README, uma reflexão curta e específica deste problema:
- Quais colunas são dados pessoais ou sensíveis (idade, profissão, estado civil, escolaridade, saldo) e o que a LGPD implica.
- Minimização de dados: coletar só o necessário. Generalizar idade em faixas.
- Pseudonimização e anonimização, caso houvesse identificadores.
- Não registrar entradas dos usuários em log; validação de entrada; integridade do arquivo do modelo (hash); dependências com versão fixada; cuidado com `joblib` (carregar só arquivos de fonte confiável).
- O vazamento de alvo com `duration` como exemplo de cuidado de engenharia.
- **Parada:** eu reviso o texto.

### Fase 7 — README, vídeo e entrega
- README: objetivo, dataset e citação, como abrir o notebook no Colab, como rodar o back-end e o front, endereço da documentação Swagger, como rodar o PyTest, estrutura do repo, link do vídeo.
- Roteiro do vídeo (até 3 min): notebook (30 s), aplicação em uso (1 min), PyTest passando e falhando (30 s), análise e conclusão (30 s). Você escreve o roteiro, eu gravo.
- Checklist final: repositório público, notebook abre no Colab pela URL do GitHub e roda sem erros, o link funciona em aba anônima, `requirements.txt` instalável.

---

## 5. Armadilhas conhecidas (verificar sempre)

- Vazamento: scaler ou encoder ajustado fora do pipeline ou no dataset inteiro.
- Avaliar por acurácia numa base com ~88% de uma classe.
- Grid de SVM grande demais, que trava o Colab.
- Versão do scikit-learn diferente entre Colab e back-end, o que quebra o `joblib`.
- Categorias do front diferentes das do treino, o que gera erro na predição.
- Coluna `duration` usada como feature.
- Notebook que depende de arquivo local, e não da URL raw.
- Esquecer de salvar o holdout antes de qualquer tuning.

---

## 6. Decisões em aberto (resolver nas fases indicadas)

| Decisão | Fase |
|---|---|
| Qual arquivo do dataset (recorte de ~4,5 mil ou completo) | 1 |
| Tratamento de `unknown` e descarte de `duration` | 1 |
| Métrica principal de seleção (F1 ou recall da classe positiva) | 2 |
| Tipo de Naive Bayes e grids de hiperparâmetros | 2 |
| Convenções da sprint de full stack (estrutura de pastas, nomes de rotas) | 3 |
| Categorias no Pydantic: fixas no código (Literal/Enum) ou geradas de `metadata.json` | 3 |
| Flask serve o front ou front separado | 3 |
| Limites numéricos do PyTest | 5 |

# Análise técnica do TeP_01 — notebooks e relatório

Estado analisado: commit `f601a09` (7/12/2026), sem alterações desde então. Âmbito: correção técnica dos
notebooks 00–03, de `sns_models.py`, de `02_deployed_predictors.py` e das afirmações técnicas do
relatório. A escrita foi avaliada à parte.

Esta análise não se limitou a ler os outputs guardados: **recalculei de forma independente** o dataset
analítico a partir dos CSV crus e **voltei a correr** os modelos escolhidos com o vosso `sns_models.py`, nos
mesmos folds (scikit-learn 1.9.1; o vosso venv tem a 1.9.0). Os scripts estão em
`_skill_amd_prep/tep_checks/` e podem ser corridos no vosso venv.

## 1. Síntese

O trabalho está tecnicamente correto no que é essencial:
- o dataset analítico é reproduzido exatamente;
- as métricas são reproduzidas exatamente;
- não há fuga de informação;
- o 1R cumpre o enunciado;
- o preditor é autónomo.

Encontrei **um erro de interpretação com peso** e **dois compromissos não discutidos**, todos com evidência e
correção possível no relatório sem mexer nos modelos:

| # | Gravidade | Problema | Onde |
|---|---|---|---|
| P1 | **Alta** | A explicação da queda no fold de 2026 é contrariada pelos dados: não é sazonalidade nem consolidação, é uma degradação progressiva dos dados mais recentes | R09, notebook 02 (interpretação R09) |
| P2 | **Média-alta** | O `log1p` reduz a MAE mas faz o modelo **subestimar o total de dias em ~16 %**; o relatório não refere este efeito | R08, R09, notebook 00 (discussão de extremos) |
| P3 | Média | Afirmação errada no R10 sobre as proporções previstas; o modelo com pesos de classe prevê sistematicamente menos `high` | R10 |
| P4 | Média | Seleção de modelos e hiperparâmetros nos mesmos folds que se reportam: estimativas ligeiramente otimistas, sem o dizer | R07–R09 |
| P5–P8 | Baixa | Limiar 0,5 no `has_death`, assimetria do target encoding, ids não determinísticos, desempates | ver §4 |

## 2. Verificações independentes

### 2.1 Dataset analítico (notebook 01)
Recalculei com pandas, sem usar o vosso código:
- leitura de A e B, correção do nome do Hospital de Cascais;
- consolidação worst-case (`num_death`, `num_inpatient_day`, `num_inpatient_admission`,
  `num_ambulatory_episode`, todas descendentes);
- `has_death = num_death > 0`;
- `inpatient_level` pelos limiares da BD (low [0; 0,2[, medium [0,2; 0,8[, high [0,8; 1]).

**Resultado: 428 272 unidades, as mesmas chaves e zero diferenças nos três alvos** face a
`sns_analytical_dataset.csv`.

O SQL está correto e cumpre o enunciado:
- as correspondências exigem região + instituição e código + descrição;
- a integração confere o número de registos;
- a consolidação preserva um registo original;
- o LEFT JOIN aos níveis trata o caso `ratio = 1`.

Os dados não têm nulos nem contagens negativas. `sex` tem três valores (F, I, M) e o código trata o "I" como
qualquer outra categoria.

### 2.2 Métricas (notebook 02)
Os modelos escolhidos, reexecutados fold a fold, dão os mesmos valores do notebook:

| Problema | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|
| `has_death` RF R3 (macro-F1) | 0,8474 | 0,8465 | 0,8411 | 0,8393 | 0,8168 |
| `inpatient_level` RF R3 balanced (macro-F1) | 0,7572 | 0,7604 | 0,7682 | 0,7609 | 0,7258 |
| `num_inpatient_day` RF R3 log (MAE) | 29,96 | 32,16 | 31,76 | 33,38 | 42,21 |

Os números do relatório (Tabelas 1–10) foram conferidos ontem contra `sns_cv_results.csv` e os outputs.

## 3. Problemas principais

### P1 — A queda de 2026 não é sazonalidade nem consolidação (Alta)
**O que o relatório diz (R09, p. 7):** o fold de 2026 é pior porque "só tem seis meses, é o mais afastado do
início do treino e pertence ao dataset B, que é o mais afetado pela consolidação". O notebook 02 fala também
de "a different seasonal mix".

**O que os dados mostram:**
1. **Não há sazonalidade semestral.** A taxa de óbitos e a % de `high` no 1.º e no 2.º semestre são
   praticamente iguais em todos os anos (2021: 19,4 % / 18,6 %; 2024: 17,9 % / 17,9 %; 2025: 17,7 % / 17,5 %).
2. **A consolidação não explica.** 2025 também é do dataset B e não piora (macro-F1 0,839). A worst-case
   até *aumenta* os óbitos em B, e mesmo assim 2026 tem a taxa mais baixa.
3. **"Mais afastado do início do treino" não é um mecanismo**: o treino termina sempre imediatamente antes
   do ano de teste.
4. **Dentro de 2026 há uma degradação mês a mês**, em todos os indicadores:

| Mês | Unidades | Óbitos (real) | Óbitos (previsto) | Média de dias | macro-F1 `has_death` |
|---|---|---|---|---|---|
| 2025-06 (referência) | 6 446 | 17,8 % | — | 77,1 | — |
| 2026-01 | 5 968 | 16,8 % | 17,0 % | 75,8 | 0,844 |
| 2026-02 | 5 807 | 15,6 % | 16,0 % | 66,2 | 0,828 |
| 2026-03 | 5 814 | 15,2 % | 16,3 % | 67,9 | 0,822 |
| 2026-04 | 5 626 | 14,1 % | 16,2 % | 62,9 | 0,809 |
| 2026-05 | 5 370 | 13,2 % | 17,0 % | 56,5 | 0,799 |
| 2026-06 | 5 033 | 13,1 % | 17,0 % | 54,7 | 0,788 |

Em janeiro de 2026 o modelo está ao nível dos outros anos (0,844). Depois, quanto mais recente o mês, menos
unidades publicadas, menos óbitos e menos dias. Este padrão é o de **dados ainda não consolidados pela
fonte**: internamentos ainda em curso ou registos tardios. As 43 instituições estão presentes em todos os
meses, mas faltam combinações (só 4 438 das 6 446 unidades de junho de 2025 reaparecem em junho de 2026). Uma
mudança real de tendência também é possível, mas não explicaria uma queda tão regular em 6 meses. O próprio
notebook do docente avisa que o último ano "may contain only partially integrated data".

**Implicações:**
- O fold de 2026 mede sobretudo o desajuste entre modelo e dados incompletos, não a capacidade de prever.
  Chamar-lhe "a estimativa mais realista para o dataset C" só é defensável se os alvos de C forem medidos com
  o mesmo atraso. Se forem, o desempenho em C (julho–setembro) deverá ser ainda pior; se forem medidos com
  dados completos, o fold de 2026 é pessimista.
- O modelo final foi treinado incluindo os meses incompletos de 2026. O efeito é pequeno (33 618 de 428 272
  linhas), mas é uma decisão a mencionar.
- As previsões para C (19,6 % de óbitos) ficam acima da taxa observada nos últimos meses (13 %). É coerente
  com o histórico, não com os dados mais recentes.

**O que fazer:** reescrever o parágrafo do R09 com esta evidência (a tabela mensal ou a figura equivalente
cabe em meia página). Opcionalmente, mostrar o fold de 2026 só com janeiro–março, ou excluir os últimos meses
do treino final, e justificar. O argumento da consolidação deve sair, ou ficar como fator secundário.

### P2 — O `log1p` troca MAE por um viés nos totais (Média-alta)
**O que o relatório diz:** o `log(1 + dias)` "baixou o MAE de 35,7 para 33,9 e reduziu a variação entre
folds", e teve "o menor RMSE".

**O que falta:** com o alvo em log, a floresta aproxima a **média geométrica** dos dias, o que puxa as
previsões para a mediana. Por isso a MAE desce, mas as previsões ficam **sistematicamente baixas**:

| Fold | Soma prevista ÷ soma real (log) | (sem log) | Mediana prevista (log / sem log) / real |
|---|---|---|---|
| 2022 | 0,835 | 0,976 | 11,6 / 19,9 / 15,0 |
| 2023 | 0,839 | 0,967 | 11,2 / 19,6 / 15,0 |
| 2024 | 0,835 | 0,965 | 10,9 / 18,9 / 15,0 |
| 2025 | 0,919 | 1,058 | 11,8 / 19,8 / 13,0 |
| 2026 | 1,224 | 1,413 | 13,2 / 22,3 / 10,0 |

Nos anos com dados completos, o modelo escolhido **prevê cerca de 16 % menos dias de internamento no total**;
sem log, o desvio fica entre −3,5 % e +6 %. A diferença de RMSE entre os dois é pequena (93,2 vs 93,9 em média) e muda de
sinal de fold para fold. Se o objetivo for planear camas ou dias de internamento, o viés nos totais importa
mais do que 1,8 dias de MAE.

**O que fazer:** discutir este compromisso no R08/R09 (MAE e mediana vs total) e justificar a escolha
pelo uso pretendido. Alternativas: manter o log e corrigir o viés (multiplicar pela razão média dos folds,
ou o "smearing estimator" de Duan), ou escolher o modelo sem log se a soma for o que interessa. O fold de 2026
volta a mostrar P1: ali os dois modelos sobrestimam (1,22 e 1,41).

### P3 — Distribuição prevista do `inpatient_level` (Média)
O relatório (R10, p. 7) diz que "as previsões seguem as proporções do histórico", com 42,4 % `high`. O
histórico tem 53,5 %. O modelo escolhido (com `class_weight="balanced"`) **prevê menos `high` em todos os
folds**: 50,5 vs 55,6 % (2022), 49,6 vs 54,1 % (2023), 49,0 vs 52,7 % (2024), 47,7 vs 50,9 % (2025), 44,0 vs
48,3 % (2026). É o efeito esperado dos pesos, que trocam acerto na classe maioritária por recall nas outras.
Junta-se a tendência descendente real da % de `high` (56,6 % em 2021 → 48,3 % em 2026). Os 42,4 % previstos
para C são consistentes com as duas coisas. A frase deve ser corrigida e explicada assim.

### P4 — Seleção e avaliação nos mesmos folds (Média)
Os 37 candidatos, os hiperparâmetros (`max_depth` 12/15/20, `k` 10/25/50, `min_samples_leaf`) e a escolha
final foram decididos com os mesmos 5 folds usados para reportar o desempenho. Não há conjunto de teste
"intocado". Com 11 a 13 candidatos por problema e diferenças entre os melhores abaixo do desvio entre folds, o
otimismo deve ser pequeno, mas o relatório não o diz e a pergunta é previsível.

**O que fazer:** uma frase de limitação e saberem dizer como foram escolhidos os hiperparâmetros (se foi por
tentativa nos mesmos folds, assumi-lo). Alternativa metodológica para referir: escolher com os folds 2022–2025
e reportar 2026 à parte, ou validação aninhada.

## 4. Problemas menores

- **P5 — Limiar 0,5 no `has_death`.** Com o limiar por omissão, o modelo prevê menos óbitos do que existem
  nos anos completos (≈15 % previstos vs ≈18 % reais), o que explica o recall de 0,68. Escolher o limiar no
  fold anterior (≈0,40–0,425) melhora o macro-F1 em +0,004 a +0,006 de 2023 a 2025, mas piora 0,001 em 2026.
  O ganho é pequeno; vale mais como argumento na discussão (custo de falhar um óbito) do que como mudança.
- **P6 — Assimetria do target encoding.** O `TargetEncoder` faz validação cruzada interna com
  `KFold(shuffle=True)`. Dentro do treino, a codificação de uma linha usa também meses *posteriores* dessa
  unidade; no teste, só o passado. **Não é fuga de informação para o teste**, mas as features de treino são
  um pouco "melhores" do que as de teste. Uma divisão interna por tempo eliminaria a diferença. Basta saberem
  explicá-lo se perguntarem.
- **P7 — Ids das instituições não determinísticos.** Os ids vêm de `GENERATED ALWAYS AS IDENTITY` sobre um
  `INSERT … SELECT … JOIN region`, cuja ordem não é garantida: os ids **não** seguem a ordem da lista do
  script SQL (confirmei-o ao recalcular). O preditor está protegido, porque o mapa nome → id vai dentro do
  joblib. Mas uma reconstrução da BD pode renumerar as instituições, mudar a ordenação das linhas e alterar
  ligeiramente os resultados (a amostragem `max_samples` depende da ordem). Para reprodutibilidade estrita,
  usar o nome da instituição como chave nos datasets, ou ordenar por nome antes de amostrar.
- **P8 — Pormenores do código.**
  - `import_to_staging` devolve um tuplo (`fetchone()`), não um inteiro; funciona, mas o tipo anunciado está
    errado.
  - O 1R da Tabela 5 é ajustado em A+B (descritivo), enquanto as métricas vêm dos folds. Está certo, mas
    convém dizê-lo na legenda (já está: "erro calculado em A+B").
  - O preditor arredonda `num_inpatient_day` e limita-o a ≥ 0; a MAE reportada é sem arredondamento.
    A diferença é desprezável, mas deve ficar dita.

## 5. Notebooks e código, ponto a ponto

| Ficheiro | Avaliação técnica |
|---|---|
| `00_sns_selected_solutions.ipynb` | TODO resolvidos com checkpoints certos. A discussão de extremos (célula 25) está correta nos números, mas a decisão do log deve referir o viés (P2) |
| `01_sns_build_modelling_datasets.ipynb` | Correto e reprodutível (§2.1). Integração idempotente (DELETE por período antes do INSERT), asserts de contagem, R04 com duas regras alternativas. Ids: P7 |
| `sns_models.py` | Bem desenhado: features sem estado, `Pipeline` por fold, 1R com DuckDB PIVOT e desempates conformes ao enunciado, `TransformedTargetRegressor` para o log, `TrainingSubsample` só no kNN *one-hot*. P6 sobre o target encoding |
| `02_sns_modelling_and_evaluation.ipynb` | Folds temporais com `assert` de separação; mesmas partições para todos os modelos; métricas certas (macro-F1, balanced accuracy, MAE, RMSE); análises por classe, por ano e por faixa de valores. Problemas: P1 (interpretação), P2, P4 |
| `03_sns_final_models.ipynb` | Retreino com A+B, joblib único com pipelines, mapa de nomes, correções e valores conhecidos; teste de recarga. Depende da BD ligada (o README diz) |
| `02_deployed_predictors.py` | Autónomo, sem `fit`, valida a estrutura, preserva texto e ordem, trata valores novos, `assert` de linhas e colunas. Saída verificada: 11 580 linhas, as 5 colunas idênticas |

## 6. Afirmações técnicas do relatório

| Secção | Afirmação | Verificação |
|---|---|---|
| R01 | Risco principal no target encoding; transformações dentro do `Pipeline`; validação interna do encoder | Correto. Pode acrescentar o horizonte: na avaliação, teste 1–12 meses após o treino; em C, 1–3 meses |
| R02 | ER e cardinalidades | Correto |
| R03 | Contagens e distribuições | Correto (recalculado) |
| R04 | Impacto da worst-case concentrado em B | Correto. Mas "com a nossa regra a taxa de B fica mais próxima da de A" não é, por si, um argumento: a diferença B–A pode ser real (tendência descendente desde 2021) e não um defeito da regra |
| R05 | R1 ≈ R2; R3 melhor | Correto |
| R06 | 1R: `age_group` / `id_diagnosis`, erros e macro-F1 | Correto |
| R07 | Folds de janela crescente, sem futuro | Correto |
| R08 | Accuracy engana; pesos de classe; log reduz MAE | Correto, mas falta o viés do log (P2) |
| R09 | Queda de 2026 por sazonalidade/afastamento/consolidação | **Incorreto na causa** (P1); falta a limitação da seleção (P4) |
| R10 | Previsões "seguem as proporções do histórico" | **Incorreto** para `inpatient_level` (P3); o resto está certo |

## 7. Prioridades

1. **R09:** substituir a explicação da queda de 2026 pela evidência mensal (P1).
2. **R08/R09:** discutir o viés do log nos totais e justificar a escolha (P2).
3. **R10:** corrigir a frase das proporções (P3).
4. **R09:** uma frase sobre seleção nos mesmos folds (P4).
5. Para a discussão: P5 (limiar e custo de falhar óbitos), P6 (target encoding), P7 (ids).

Os pontos 1–4 só mexem no relatório e não obrigam a voltar a treinar nada. Lembrem-se de citar o uso de IA
também nestas alterações, se a usarem para as escrever.

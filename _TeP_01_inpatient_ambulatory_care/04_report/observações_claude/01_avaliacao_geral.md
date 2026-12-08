# Avaliação geral do TeP_01 — Grupo 3 (Jessé Alencar, Rafael Santos)

Estado avaliado: commit `f601a09` "TeP_01 - Part 2" (7/12/2026), revisto a 8/12/2026, contra o handout
`TeP_01_handout.pdf`, o ficheiro de requisitos `_rev01` e as regras da UC.

## 1. Veredicto

O trabalho está completo e tecnicamente forte. Os 10 requisitos do relatório estão respondidos pela ordem,
com evidência, e todos os números que conferi batem com os outputs. O código respeita as restrições do
enunciado (sem fuga de informação, folds temporais, 1R com DuckDB PIVOT, preditor autónomo). Antes de
submeter faltam quatro coisas, nenhuma de fundo (§2). Para a discussão, as perguntas mais prováveis estão na §5.

## 2. A fazer antes de submeter

| # | Prioridade | O quê | Porquê |
|---|---|---|---|
| 1 | **Alta** | Declarar o uso de IA generativa no relatório (secção curta ou nota final), com os links para as conversas, se usaram | Regra da UC (`a00en`, p9). Não há nenhuma menção no relatório, no README nem no código |
| 2 | **Alta** | Gerar o ZIP: `python _mLDm_xx_build_submission_zip_rev01.py 3` a partir de `02_code`, confirmar `STATUS: OK` em `04_report/submission_check.txt` e o ZIP criado na raiz do workspace | Ainda não foi gerado; é o que o docente recebe |
| 3 | Média | Explicar a alteração ao script do docente: uma linha no README (e, idealmente, avisar o docente) | O `_mLDm_xx_build_submission_zip_rev01.py` original **não corre**: `from __future__ import annotations` vem depois de `BANNER = …` e dá `SyntaxError: from __future__ imports must occur at the beginning of the file` (linha 39). O grupo removeu a linha, o que é a correção certa, mas é uma alteração a um ficheiro `_mLDm_` e convém que fique dito |
| 4 | Média | Corrigir a frase do R10 "as previsões seguem as proporções do histórico" | Para o `inpatient_level` não seguem: o histórico é 53,5 / 26,3 / 20,1 % (high/medium/low) e as previsões para C são 42,4 / 33,5 / 24,2 %. A diferença vem sobretudo dos pesos de classe (`balanced`), que puxam previsões para as classes minoritárias. Sugestão: "as previsões de `has_death` (19,6 %) ficam próximas do histórico (17,9 %); no `inpatient_level` há menos `high` do que no histórico, efeito esperado dos pesos de classe" |
| 5 | Baixa | Tirar `02_code/__pycache__/` do repositório (e pôr `__pycache__/` no `.gitignore`) | A ferramenta de ZIP já exclui `__pycache__` e `*.pyc`, por isso não afeta a entrega |
| 6 | Baixa | Confirmar o curso na capa ("Mestrado em Engenharia Informática e Multimédia") | Se algum membro for de MEIC, indicar os dois cursos |

O ZIP vai ter cerca de 38 MB, quase todo do `sns_deployed_models.joblib` (37,3 MB). Se o Moodle tiver limite
de tamanho, confirmem antes do prazo. O `report.docx` e os CSV de modelação não entram no ZIP (não estão em
`[TO_ZIP]`), e está certo que assim seja.

## 3. Avaliação por requisito

| Req. | Estado | Evidência | Observação |
|---|---|---|---|
| R01 fuga de informação | Cumprido | Relatório §1.1; `sns_models.ObservationUnitFeatures` sem estado; transformações dentro de `Pipeline` | Bom: identifica um risco concreto e real do próprio trabalho (target encoding) e não um genérico. Ver §5.1 para reforçar |
| R02 ER | Cumprido | Figura 1 + texto (PK, FK, NOT NULL, cardinalidade e opcionalidade, `inpatient_level` sem FK) | Correto e bem explicado |
| R03 contagens e distribuições | Cumprido | Tabelas 1 e 2; notebook 01 células 17–22 | 326 692 / 154 014 registos → 317 239 / 111 033 unidades; 25 % das unidades de B repetidas, todas com valores em conflito |
| R04 worst-case vs alternativa | Cumprido, acima do pedido | Tabela 3; notebook 01 células 27–31 | Compara com duas regras (first-record e best-case) e mostra que o impacto se concentra em B (955 unidades mudam `has_death`) |
| R05 representações | Cumprido | §3.1, Tabela 4 | Três representações bem definidas e comparadas; conclusão (R3 melhor, R1 ≈ R2) suportada pelos números |
| R06 1R | Cumprido | Tabelas 5–6; notebook 02 célula 17; `OneRClassifier` com DuckDB PIVOT | Desempates determinísticos e valores novos → classe global. Feature escolhida estável em todos os folds |
| R07 partições temporais | Cumprido | Tabela 7; `sns_cv_folds.csv`; `assert` de separação no notebook | 5 folds de janela crescente, mesmos para todos os modelos e problemas |
| R08 vs baselines e métricas | Cumprido | Tabelas 8–9 | Explica bem porque a accuracy engana (0,826 da baseline) e o RMSE vs MAE (P99 = 46 % do erro quadrático) |
| R09 variação e escolha | Cumprido | Figura 2, Tabela 10 | Reconhece que os 3–5 melhores do `has_death` são equivalentes; justificação RF vs kNN razoável. Ver §5.2 sobre a explicação da queda em 2026 |
| R10 deployment | Cumprido | §5; `02_deployed_predictors.py`; previsões validadas | Ver correção 4 em §2 |

**Outros entregáveis**: `00_sns_selected_solutions.ipynb` completo, incluindo a discussão de valores extremos;
`sns_integration_check.csv`; `sns_analytical_dataset.csv`; README com dependências, base de dados, ordem de
execução, tempos e comando do preditor. Relatório com 7 páginas mais capa (limite: 10).

## 4. Pontos fortes (a realçar na discussão)

- **Arquitetura limpa**: um só módulo `sns_models.py` partilhado por avaliação, treino final e preditor, o que
  também resolve o problema de o joblib precisar das classes para carregar.
- **Sem fuga de informação por construção**: as features derivam só dos 5 atributos da unidade (transformação
  sem estado), e tudo o que aprende com dados está dentro do `Pipeline`, ajustado por fold.
- **Experiência controlada**: 37 candidatos × 5 folds (185 linhas em `sns_cv_results.csv`), métricas e tempos
  guardados, com opção de não repetir as experiências (`RUN_EXPERIMENTS`).
- **Análise além do pedido**: duas regras alternativas no R04, recall por classe e por ano, erro por faixa de
  valores na regressão, transformação `log1p` justificada pelos dados.
- **Preditor robusto e testado**: valida colunas, formato `AAAA-MM` e diagnóstico inteiro; mapa
  nome → id dentro do joblib (sem depender da BD); id −1 para instituições novas; `assert` de ordem e
  número de linhas; testes com valores inválidos e novos descritos no relatório.

## 5. Fragilidades e perguntas prováveis na discussão

### 5.1 Fuga de informação e horizonte temporal (R01)
- *"O TargetEncoder usa KFold com `shuffle=True`. Não mistura meses futuros?"* Só dentro do treino de cada
  fold, para codificar as linhas de treino sem usar o próprio alvo. O teste é codificado com as médias de todo
  o treino, que é anterior. Não há informação do período de teste no treino.
- *"No deployment, as médias do target encoding vão até 2026-06 e C é 2026-07 a 09. É legítimo?"* Sim: é a
  informação disponível no momento da previsão. Reforço possível para o relatório: na validação, o horizonte
  vai de 1 a 12 meses depois do fim do treino, mais exigente do que o de C (1 a 3 meses), por isso a
  estimativa não é otimista nesse aspeto.

### 5.2 Explicação da queda no fold de 2026 (R09)
O relatório atribui-a a três causas: fold com só seis meses, mais afastado do início do treino, e pertencente
a B (o mais afetado pela consolidação). O argumento da consolidação é fraco: o **fold de 2025 também é B** e
não piora (macro-F1 do `has_death` 0,839 vs 0,841–0,847). Sugestão: dar mais peso à composição sazonal
(janeiro–junho apenas) e a uma possível integração ainda parcial dos dados mais recentes (o próprio notebook
do docente avisa que o último ano pode estar parcialmente integrado), e manter a consolidação como fator
secundário.

### 5.3 Seleção de modelos com os mesmos folds
Os hiperparâmetros (por exemplo `max_depth` 12/15/20, `k` 10/50) e a escolha final foram decididos com os
mesmos 5 folds usados para reportar o desempenho. A métrica do modelo escolhido é, por isso, ligeiramente
otimista. O risco é pequeno, porque as diferenças entre os melhores estão dentro do desvio entre folds. Mas
vale uma frase de limitação, e saberem responder a *"como escolheram os hiperparâmetros?"*. Alternativa
para referir: reservar 2026 como teste final nunca usado na seleção.

### 5.4 Escolha do critério para `has_death`
O modelo escolhido falha cerca de 1/3 das unidades com óbitos (recall 0,68). Com `class_weight="balanced"`, a
balanced accuracy sobe para 0,874, ao custo de mais falsos positivos. Pergunta provável: *"Num contexto
hospitalar, falhar um óbito custa mais do que um falso alarme. Porque não escolheram a versão
balanceada?"* A resposta honesta é que a métrica principal fixada foi o macro-F1. A decisão depende dos
custos, e a matriz de custos (MLDM_07 p49) seria a forma de a formalizar.

### 5.5 Outras perguntas possíveis
- *Distribuição prevista em C vs histórico* (correção 4 acima): efeito dos pesos de classe e/ou mudança real.
- *`year` numérico na R2 com árvores*: as árvores não extrapolam para anos novos (2026 fica no ramo do último
  limiar), o que ajuda a explicar porque R2 ≈ R1.
- *1R ajustado em A+B na Tabela 5 vs avaliação por fold*: a tabela é descritiva (contingência no conjunto
  final); as métricas vêm da validação temporal, com o 1R ajustado no treino de cada fold.
- *Arredondamento no preditor*: `num_inpatient_day` é arredondado e limitado a ≥ 0. A MAE reportada foi
  calculada sem arredondamento (diferença desprezável, mas convém saber).
- *kNN com one-hot só com 40 000 amostras*: decisão de custo computacional, documentada no código; foi o pior
  kNN, por isso não afeta a escolha.

## 6. O que foi verificado

- Verificador automático (`mop_check.py`): sem marcadores por preencher, todas as células executadas, sem
  erros, ordem sequencial; todos os artefactos de `[TO_ADAPT]`, `[TO_EXIST]` e `[TO_ZIP]` presentes.
- `_mLDm_00_sns_data_C_prediction.csv`: 11 580 linhas = input; as 5 colunas de entrada idênticas e pela
  mesma ordem; colunas de saída na ordem `inpatient_level, num_inpatient_day, has_death`; valores válidos.
- Números do relatório contra `sns_cv_results.csv` e outputs dos notebooks: Tabelas 1–10 conferidas (ex.:
  RF R3 log MAE 33,894 / RMSE 93,234; 1R `inpatient_level` 0,639 / 0,574 / 0,583).
- Código: `sns_models.py`, `02_deployed_predictors.py`, notebooks 01, 02 e 03 lidos célula a célula nas
  partes de avaliação, seleção, treino final e persistência.
- Script de submissão: o original `_rev01` não compila (confirmado); a versão do grupo difere só nessa linha.

Não foi possível executar os notebooks nem o preditor neste ambiente (sem duckdb/scikit-learn do venv); a
verificação baseou-se nos outputs guardados e nos ficheiros gerados.

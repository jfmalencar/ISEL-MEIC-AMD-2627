# Plano de correção do TeP_01 — Prioridades 1 a 4

Base: `analise_tecnica_TeP_01.md` (8/12/2026), commit `f601a09`. As quatro correções mexem no relatório e em
células de interpretação. **Nenhuma obriga a voltar a treinar os modelos finais nem a regenerar as previsões
de C**, desde que se sigam as opções recomendadas nas decisões D1 e D2.

| Prioridade | Problema | Onde muda | Evidência nova |
|---|---|---|---|
| P1 | Explicação errada da queda de 2026 | Relatório §4.3 (R09); notebook 02, células 24 e 29 | Análise mensal do fold de 2026 |
| P2 | Viés do `log1p` nos totais por discutir | Relatório §4.2 (R08) e §4.3; notebook 02, células 21 e 29; notebook 00, célula 25 | Soma prevista ÷ soma real, com e sem log |
| P3 | Frase errada sobre as proporções em C | Relatório §5 (R10) | Distribuição prevista vs real por fold |
| P4 | Seleção e avaliação nos mesmos folds | Relatório §4.3 (R09); notebook 02, célula 29 | Nenhuma (só texto) |

## 1. Decisões a tomar primeiro

**D1 — O que fazer com o log na regressão (P2)**

| Opção | O que implica | Custo |
|---|---|---|
| **a) Manter o modelo e discutir o viés (recomendada)** | Justificar a escolha pelo critério definido (MAE por unidade) e assumir que os totais ficam ~16 % abaixo | Só texto + 1 célula |
| b) Manter o log e corrigir o viés (fator multiplicativo ou estimador de Duan) | Novo wrapper em `sns_models.py`, reavaliar, retreinar no notebook 03, regenerar o joblib e as previsões de C, atualizar as Tabelas 9–10 e o README | Alto; risco de inconsistências |
| c) Trocar para o modelo sem log | Retreinar e regenerar como em b); o MAE sobe de 33,9 para 35,7 | Médio-alto |

A opção a) é coerente com o que já escreveram: a métrica principal da regressão é a MAE. A b) ou a c) só se
justificam se considerarem que o objetivo é estimar totais (planeamento de camas). Nesse caso a escolha deve
ser explicada com esse argumento.

**D2 — Como tratar 2026 (P1)**

| Opção | O que implica |
|---|---|
| **a) Reinterpretar (recomendada)** | Mostrar a degradação mês a mês e dizer o que significa para C; manter folds e modelos |
| b) Também retirar os meses incompletos do treino final | Retreinar no notebook 03 sem 2026-04..06 (por exemplo), regenerar joblib e previsões, justificar o corte. Pode ficar só referido como melhoria futura |

## 2. Passos

### Passo 1 — Evidência nova no notebook 02 (~1 h, mais ~35 min de execução)
Acrescentar uma secção **depois da célula 28** (precisa de `selected_predictions`, criado nas células 27–28),
por exemplo "10b. Additional analyses (R08–R10)", com três células de código.

1. **2026 mês a mês (P1).** Juntar a `period` às previsões do `has_death`. As previsões estão pela ordem dos
   folds, por isso a coluna é `pd.concat([data["period"].iloc[f["test_idx"]] for f in folds])`. Por mês de 2026,
   calcular: número de unidades, taxa real e prevista de `has_death`, macro-F1. Juntar uma linha de referência
   (por exemplo 2025-06) e, se quiserem, a média de `num_inpatient_day` real.
   Valores esperados (da reexecução independente): unidades 5 968 → 5 033; óbitos reais 16,8 % → 13,1 %;
   previstos ≈ 16–17 % em todos os meses; macro-F1 0,844 → 0,788.
   Acrescentar a tabela por semestre de 2021–2025 (taxa de óbitos e % `high` no 1.º e no 2.º semestre),
   que mostra a ausência de sazonalidade.
2. **Totais na regressão (P2).** Avaliar também o candidato `RF | R3` (sem log) com
   `evaluate(..., keep_predictions=True)`; são 5 treinos, ~1–2 min. Por ano de teste e para os dois modelos:
   soma prevista ÷ soma real e mediana prevista vs real.
   Valores esperados: com log 0,835 / 0,839 / 0,835 / 0,919 / 1,224; sem log 0,976 / 0,967 / 0,965 / 1,058 / 1,413.
3. **Distribuição prevista do `inpatient_level` (P3).** Por ano de teste: % real e % prevista de cada classe.
   Esperado: `high` previsto 4–5 pp abaixo do real em todos os folds (ex.: 2026, 44,0 vs 48,3 %).

**Execução:** deixar `RUN_EXPERIMENTS = True` e correr o notebook todo (~31 min + ~3 min das células novas).
Assim os outputs ficam sequenciais e o registo das experiências mantém-se visível. Se não houver tempo, pôr
`False` também é válido (o notebook recarrega `sns_cv_results.csv`), mas a célula 14 deixa de mostrar o
registo dos 37 candidatos.

**Verificação:** os números das células novas batem com os valores esperados acima; o `mop_check.py` não
assinala células por executar nem ordem trocada.

### Passo 2 — Interpretações nos notebooks (~30 min)
Manter a língua dos notebooks (inglês) e o formato atual. Se quiserem aproveitar a revisão de escrita, passem
estes blocos a prosa, sem rótulos a negrito.
- **Notebook 02, célula 24 (R09):** trocar "different seasonal mix / furthest from the start" pela leitura
  mensal (célula nova 1): degradação progressiva, padrão de dados ainda incompletos; consolidação no máximo
  como fator secundário.
- **Notebook 02, célula 21 (R08):** acrescentar o compromisso do log: menor MAE e totais ~16 % abaixo.
- **Notebook 02, célula 29 (justificação):** no ponto `num_inpatient_day`, a razão da escolha segundo D1; uma
  frase sobre seleção nos mesmos folds (P4).
- **Notebook 00, célula 25 (extremos):** no ponto do log, acrescentar o efeito nos totais.

### Passo 3 — Relatório (~1 h 30)
O texto é vosso; abaixo está **o que cada parte tem de dizer** e os números a usar. Página atual: 7 + capa;
estas alterações acrescentam cerca de 1 página (limite: 10).

**§4.3 (R09) — P1 e P4**
- Retirar: "Este fold só tem seis meses, é o mais afastado do início do treino e pertence ao dataset B, que é o
  mais afetado pela consolidação (R04). Por isso achamos que é a estimativa mais realista para o dataset C".
- Dizer, por esta ordem:
  1. a queda não é sazonal (semestres iguais de 2021 a 2025) nem da consolidação (2025 também é B e não cai);
  2. dentro de 2026 há degradação mensal (nova **Tabela 11**: mês, unidades, óbitos reais, óbitos previstos,
     macro-F1). Janeiro está ao nível dos outros anos (0,844), junho fica em 0,788;
  3. a interpretação: dados mais recentes provavelmente incompletos na fonte (menos unidades, menos óbitos,
     menos dias), possivelmente com alguma tendência real;
  4. a consequência para C: se os alvos de C forem medidos com o mesmo atraso, o desempenho deverá ser pior
     do que o do fold de 2026; com dados completos, o fold de 2026 é pessimista. O modelo final inclui estes
     meses (33 618 de 428 272 linhas), o que é aceitável mas fica dito (D2).
- **P4**, uma ou duas frases: as configurações foram escolhidas com os mesmos folds com que se reporta o
  desempenho, por isso as métricas são ligeiramente otimistas. Como as diferenças entre os melhores
  candidatos estão abaixo do desvio entre folds, o efeito deve ser pequeno. Uma alternativa seria escolher
  com 2022–2025 e reportar 2026 à parte. Se os hiperparâmetros foram ajustados por tentativa, dizê-lo.

**§4.2 (R08) e Tabela 9 — P2**
- Acrescentar à Tabela 9 uma coluna "Total previsto ÷ total real" (média dos folds 2022–2025, ou por fold)
  para `RF (R3, log)` e `RF (R3, sem log)`.
- Dizer: o log puxa as previsões para a mediana (aproxima a média geométrica). A MAE desce (35,7 → 33,9) e a
  variação entre folds também, mas os totais ficam ~16 % abaixo do real nos anos completos (sem log, entre
  −3,5 % e +6 %). Depois, a justificação de D1: a escolha segue o critério definido (MAE), e se o uso fosse
  estimar totais seria preferível o modelo sem log ou uma correção do viés.
- Rever também a frase do §4.3: "o menor MAE, o menor RMSE e a menor variação entre folds". O RMSE médio
  é menor (93,2 vs 93,9), mas por pouco e não em todos os folds.

**§5 (R10) — P3**
- Substituir "as previsões seguem as proporções do histórico: 19.6% de unidades com óbitos, 42.4% high…" por
  duas ideias: a taxa de óbitos prevista (19,6 %) está próxima do histórico (17,9 %), mas acima dos últimos
  meses observados (~13 %), coerente com P1; no `inpatient_level` o modelo prevê menos `high` do que o
  histórico (42,4 vs 53,5 %), efeito dos pesos de classe (em todos os folds, 4–5 pp abaixo do real) somado à
  descida real da proporção de `high` desde 2021 (56,6 % → 48,3 %).

**Opcional, ligado a P1 — §2.3 (R04):** a frase "Com a nossa regra, a taxa de óbitos de B fica mais próxima da
de A" sugere que aproximar B de A é uma vantagem. Com a tendência descendente desde 2021, a diferença B–A pode
ser real; reformular ou retirar esse argumento.

**Verificação:** reler as Tabelas 9–11 contra os outputs das células novas; reexportar o PDF a partir do
`.docx` e confirmar o número de páginas (≤ 10 + capa); confirmar que todas as referências a notebooks e
células ainda estão certas.

### Passo 4 — Fecho (~20 min)
1. Se aceitarem as correções de escrita do outro documento, aplicá-las no mesmo passo (decimais, *fold*/partição).
2. Atualizar o README só se surgirem ficheiros novos em `03_output` (por exemplo uma figura nova).
3. `python ../_skill_amd_prep/mop_check.py _TeP_01_inpatient_ambulatory_care` sem pontos a rever.
4. Gerar o ZIP e confirmar `STATUS: OK`; acrescentar a declaração de uso de IA, se aplicável.
5. Commit e push.

## 3. Resumo de esforço

| Passo | Tempo | Retreino? |
|---|---|---|
| 1. Evidência no notebook 02 | ~1 h + ~35 min de execução | Não (só 5 treinos de comparação, ~2 min) |
| 2. Interpretações nos notebooks | ~30 min | Não |
| 3. Relatório | ~1 h 30 | Não |
| 4. Fecho | ~20 min | Não |
| **Total (opções recomendadas)** | **~3 h 30 – 4 h** | — |
| Se D1 = b ou c | +2 a 3 h (retreino, joblib, previsões de C, Tabelas 9–10, README) | Sim |

## 4. Critérios de "feito"

- [ ] R09 explica 2026 com a evidência mensal e sem o argumento da sazonalidade
- [ ] R08 apresenta o viés do log nos totais e a escolha está justificada segundo D1
- [ ] R10 descreve corretamente a distribuição prevista em C
- [ ] R09 assume a seleção nos mesmos folds
- [ ] Notebooks 00 e 02 dizem o mesmo que o relatório e estão executados por ordem
- [ ] PDF ≤ 10 páginas + capa; números das tabelas conferidos
- [ ] `mop_check` limpo, ZIP com `STATUS: OK`, uso de IA declarado

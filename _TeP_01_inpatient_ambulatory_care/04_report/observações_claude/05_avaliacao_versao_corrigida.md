# Avaliação da versão corrigida do TeP_01

Estado avaliado: commit `a0e0acd` "Fixes based on the Observations" (8/12/2026, 23:05), já no GitHub.
Comparado com `f601a09` e com o plano `04_plano_correcao.md`.

## 1. Veredicto

As quatro prioridades estão resolvidas, com a evidência certa e os números corretos. Todos conferem com a
minha reexecução independente. Também ficaram resolvidas quase todas as observações das outras avaliações:
- a escrita (decimais, *fold*, frases);
- a declaração de uso de IA;
- a nota sobre o script de submissão;
- o `__pycache__`;
- o ponto opcional do R04.

Faltam **três coisas antes de entregar**: os links na declaração de IA, gerar o ZIP e atualizar a data da capa.

## 2. Checklist do plano

| Critério | Estado | Evidência |
|---|---|---|
| R09 explica 2026 com a evidência mensal, sem sazonalidade | ✅ | Relatório §4.3 + Tabela 11; notebook 02, células 24 e 30 (semestres e meses) |
| R08 apresenta o viés do log e justifica a escolha (D1 = a) | ✅ | Relatório §4.2 + Tabela 10; notebook 02, células 21, 31 e 33; notebook 00, célula 25 |
| R10 descreve corretamente a distribuição prevista em C | ✅ | Relatório §5, último parágrafo; notebook 02, célula 32 |
| R09 assume a seleção nos mesmos folds | ✅ | Relatório §4.3, último parágrafo; notebook 02, célula 33 |
| Notebooks dizem o mesmo que o relatório e estão executados por ordem | ✅ | Notebook 02: 35 células, 20/20 executadas por ordem, sem erros; 00 e 01 só mudaram em texto |
| PDF ≤ 10 páginas + capa | ✅ | 8 páginas + capa |
| Números conferidos | ✅ | Ver §3 |
| `mop_check` limpo | ✅ | Sem pontos a rever; requisitos `[TO_ADAPT]`, `[TO_EXIST]` e `[TO_ZIP]` presentes |
| ZIP com `STATUS: OK` | ❌ | Ainda não há `04_report/submission_check.txt` nem ZIP |
| Uso de IA declarado | ⚠️ | Secção nova "Declaração de uso de IA", mas **sem os links para as conversas** (ver §4) |

## 3. Verificação dos números

- **`sns_cv_results.csv`** foi regenerado com `RUN_EXPERIMENTS = True`: as 185 linhas são iguais às de
  `f601a09` (diferença máxima 1,4 × 10⁻¹⁴). A experiência é reprodutível.
- **Tabela 10** (total previsto ÷ real): 0,835 / 0,839 / 0,835 / 0,919 / 1,224 com log; 0,976 / 0,967 /
  0,965 / 1,058 / 1,413 sem log. São iguais à reexecução independente.
- **Tabela 11** (2026 por mês): unidades, óbitos reais e previstos, média de dias e macro-F1 iguais à
  reexecução (ex.: 2026-06: 5 033; 13,1 %; 17,0 %; 54,7; 0,788).
- **R10**: 19,6 % de óbitos previstos e 42,4 / 33,5 / 24,2 % no `inpatient_level` conferem com o CSV de
  previsões; a % de `high` por ano (56,6 % → 48,3 %) e a distribuição por fold conferem com a célula 32.
- **R08**: "entre 8,1 % e 16,5 % menos dias" e "entre 3,5 % abaixo e 5,8 % acima" estão certos.
- **Pormenor**: "a percentagem de high varia no máximo 2 pontos" (relatório §4.3 e notebook 02, célula 24).
  Em 2021 a diferença é 2,1 pontos (55,5 vs 57,6 %). Basta escrever "cerca de 2 pontos".

## 4. O que falta

| # | Prioridade | O quê | Porquê |
|---|---|---|---|
| 1 | **Alta** | Acrescentar à declaração de IA **os links para as conversas** usadas, e o que foi feito em cada uma. Exemplos: análise do enunciado, revisão técnica, plano de correção, revisão de escrita | A regra da UC pede explicitamente "the link(s) to the supporting chats" (`a00en`, p. 9). Sem os links, a declaração fica incompleta |
| 2 | **Alta** | Gerar o ZIP: `python _mLDm_xx_build_submission_zip_rev01.py 3` a partir de `02_code` e confirmar `STATUS: OK` | Ainda não foi feito |
| 3 | Média | Atualizar a data da capa ("7 de dezembro de 2026") para a data de entrega | A versão mudou depois dessa data |
| 4 | Baixa | "no máximo 2 pontos" → "cerca de 2 pontos" (§3) | Rigor |
| 5 | Baixa | Confirmar o curso na capa ("Mestrado em Engenharia Informática e Multimédia") | Se algum membro for de MEIC, indicar os dois |
| 6 | Baixa | Restam tópicos com rótulo a negrito nas células de apresentação dos notebooks 01 (7) e 02 (6) | Só estética; as interpretações já estão em prosa |
| 7 | Decisão | A pasta `04_report/observações_claude/` está no GitHub | Não entra no ZIP (a ferramenta só leva `report.pdf` e `README.txt` de `04_report`). Se não quiserem estes documentos visíveis no repositório, retirem-nos do git e ponham a pasta no `.gitignore`. O nome com acentos pode dar problemas em alguns sistemas |

Sobre o ponto 1: a declaração atual ("usámos de forma significativa […] no desenvolvimento do código, na
análise dos resultados e na redação e revisão do relatório") é honesta e cobre o essencial. O que falta são
os links e, idealmente, uma frase por conversa a dizer para que serviu. Isso também ajuda na discussão.

## 5. Para a discussão

As fragilidades técnicas que identifiquei estão agora assumidas no relatório: dados de 2026 incompletos, viés
do log, distribuição prevista, seleção nos mesmos folds. Os pontos que podem ainda ser perguntados sem estarem
escritos estão em `03_analise_tecnica.md` §4:
- o limiar 0,5 no `has_death` e o custo de falhar óbitos;
- a assimetria do target encoding dentro do treino;
- os ids das instituições não determinísticos entre reconstruções da base de dados.

Convém que os dois membros do grupo saibam explicar a Tabela 11 e a Tabela 10 sem ajuda: são as análises
novas e as mais prováveis de ser discutidas.

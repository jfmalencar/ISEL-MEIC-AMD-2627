# Avaliação final do TeP_01 — Grupo 3

Estado avaliado (8/12/2026, 23:47): notebooks e código do commit `a0e0acd`, e a versão local do relatório
(`report.pdf` / `report.docx` gravados às 23:47, ainda por commitar). O uso de IA no código ficou fora
desta avaliação, a pedido do grupo.

## 1. Veredicto

**O trabalho está pronto para entrega.** Cumpre o enunciado e responde aos 10 requisitos do relatório pela
ordem. Os números do relatório conferem com os outputs e com uma reexecução independente. Todas as
correções propostas nas avaliações 01–06 foram feitas. Falta só o procedimento de entrega (§4).

## 2. Resumo por componente

| Componente | Estado | Base da avaliação |
|---|---|---|
| Integração e consolidação (notebook 01) | ✅ Correto | Dataset analítico recalculado só com pandas: 428 272 unidades, 0 diferenças nos 3 alvos |
| Modelação e avaliação (notebook 02, `sns_models.py`) | ✅ Correto | Folds temporais verificados; métricas dos modelos escolhidos reproduzidas fold a fold; `sns_cv_results.csv` regenerado igual (dif. < 10⁻¹³) |
| Análises acrescentadas (notebook 02, células 30–32) | ✅ Correto | Iguais à reexecução independente (2026 mês a mês, totais com e sem log, distribuição prevista) |
| Modelos finais e deployment (notebook 03, preditor) | ✅ Correto | 11 580 previsões, as 5 colunas de entrada iguais e pela mesma ordem, sem retreino, valores novos tratados |
| `00_sns_selected_solutions.ipynb` | ✅ Completo | Verificador sem pontos a rever; discussão dos extremos feita |
| Relatório (R01–R10) | ✅ Completo | 8 páginas + capa (limite 10); requisitos pela ordem; tabelas conferidas |
| Interpretação de 2026, viés do log, distribuição em C, seleção nos mesmos folds | ✅ Corrigidos | Relatório §4.2, §4.3, §5; notebook 02, células 21, 24, 33 |
| Escrita | ✅ Boa | Analisador sem ocorrências em atenção ou ALTO; decimais com vírgula; *fold* consistente; frases revistas |
| Declaração de uso de IA | ✅ Feita | Com link clicável e com a origem das duas análises novas |
| README | ✅ Completo | Reprodução, ordem de execução e nota sobre o script de submissão |
| Capa | ✅ | "MEIC \| MEIM", 8 de dezembro de 2026 |

## 3. Verificação das últimas correções

| Ponto | Estado |
|---|---|
| "no máximo 2 pontos" / "no cerca de 2 pontos" (§4.3) | ✅ Agora "varia cerca de 2 pontos" |
| "Nesta revisão" sem antecedente | ✅ "Na revisão técnica, o assistente recalculou…" |
| Link partido entre linhas | ✅ Numa linha própria e clicável |

Afinações opcionais, sem impacto na avaliação:
- "o assistente recalculou de forma independente o analytical-dataset **e foram reexecutados** os modelos"
  mistura voz ativa e passiva; "**e reexecutou** os modelos escolhidos" deixa claro quem o fez.
- O ponto final logo a seguir ao link pode ser retirado (o link clicável já está certo).

## 4. Para entregar

1. **Fechar o Word** (há um `~$report.docx` em `04_report`, que não deve ir para o git).
2. **Commit e push** do `report.docx` e do `report.pdf`. As avaliações 05–07 em `observações_claude/` só
   entram se o quiserem no repositório; não entram no ZIP.
3. **Gerar o ZIP**: em `02_code`, `python _mLDm_xx_build_submission_zip_rev01.py 3`, e confirmar
   `STATUS: OK` em `04_report/submission_check.txt`. O ZIP fica com ~38 MB por causa do joblib.
4. **Opcional:** voltar a partilhar a conversa para o link mostrar também estas últimas avaliações (as
   análises citadas na declaração já lá estão).
5. **Preparar a discussão:** os dois membros devem saber explicar sem apoio as Tabelas 10 e 11, a escolha do
   log pela MAE, o target encoding dentro do pipeline (R01) e os pontos de `03_analise_tecnica.md` §4:
   limiar do `has_death`, assimetria do target encoding e ids das instituições.

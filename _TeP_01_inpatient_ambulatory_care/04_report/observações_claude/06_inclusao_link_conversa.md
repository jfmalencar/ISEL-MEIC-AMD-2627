# Inclusão da conversa partilhada na declaração de uso de IA

Link: https://claude.ai/share/a51f877d-607d-49e8-a9a9-6fc0d778249b (partilhado por Jessé, 8/12/2026)

## 1. O que o link mostra

É um instantâneo **desta conversa** com o Claude, com os 10 pedidos feitos até à avaliação da versão
corrigida (a última resposta incluída é a de 8/12, ~23:10):

| # | Pedido | Relação com o TeP_01 |
|---|---|---|
| 1–2 | Mapear a pasta `contexto` e criar a skill `amd-mldm-isel` | Indireta (ferramenta de estudo) |
| 3–4 | Analisar os MoP e o TeP; atualizar a skill com a parte prática | Inclui a revisão das respostas dos MoP_01–04 já entregues |
| 5 | Avaliação geral do TeP_01 (commit `f601a09`) | Direta |
| 6 | Avaliação da escrita do relatório e traços de IA | Direta |
| 7 | Análise técnica com recálculo independente | Direta: origem das análises de 2026 e do viés do log |
| 8 | Plano de correção das prioridades 1–4 | Direta |
| 9 | Exportar as avaliações para `04_report` | Direta (arrumação) |
| 10 | Avaliação da versão corrigida (`a0e0acd`) | Direta |

Os detalhes das ferramentas aparecem fechados, e o que se lê são sobretudo as respostas. Não aparecem
números de aluno nem emails. Aparecem o primeiro nome de quem partilhou, nomes de pastas do workspace e os
erros encontrados nas respostas dos MoP.

## 2. Avaliação: incluir ou não

**Recomendação: incluir.** A regra da UC (`a00en`, p. 9) pede que o uso de IA seja citado e explicado com
os links para as conversas. A declaração atual não tem nenhum link, e esta conversa é precisamente a que
documenta a revisão do trabalho.

| A favor | Cuidados |
|---|---|
| Cumpre a regra (link + explicação) | **Mostra a origem de duas análises do relatório**: a degradação mensal de 2026 (R09, Tabela 11) e o viés do log (R08, Tabela 10) foram identificadas aqui, e o relatório apresenta-as como "Fomos ver a que se deve esta queda". A declaração deve dizê-lo (§3) |
| Mostra que o código e os números foram verificados de forma independente e que as correções foram feitas e reexecutadas pelo grupo | Mostra os erros encontrados nos MoP já entregues. Não altera nada, mas o docente vai lê-los |
| Mostra que o texto do relatório foi escrito pelo grupo: o plano dá conteúdos e números, não parágrafos | **Não cobre o desenvolvimento do código.** A declaração diz que a IA foi usada "no desenvolvimento do código", mas o `sns_models.py`, os notebooks 01–03 e o preditor não foram feitos nesta conversa. Se houve outras conversas ou sessões, também têm de constar |
| Não expõe dados pessoais sensíveis | É um instantâneo: as mensagens posteriores à partilha (incluindo esta) podem não aparecer. Confirmem antes de entregar (§4, passo 4) |

## 3. Como introduzir

### 3.1 Onde
Na secção "Declaração de uso de IA" do relatório (última página). Não conta para o conteúdo técnico e cabe
na mesma página. Não é preciso mexer nos notebooks. Opcionalmente, uma linha no README a remeter para a
declaração.

### 3.2 O que a declaração deve ter
1. **Ferramenta**: Claude (Anthropic) e, se for o caso, outras (por exemplo Claude Code, Copilot).
2. **Uma linha por conversa ou sessão**, com link e para que serviu. Para sessões sem link partilhável
   (por exemplo uma ferramenta local), dizê-lo e descrever o uso.
3. **O que veio da IA e o que fez o grupo**, com honestidade sobre as duas análises do R08/R09: o grupo
   implementou-as no notebook 02 (células 30–32), voltou a correr as experiências e escreveu o texto.
4. **Responsabilidade**: o grupo reviu, executou e é responsável pelo conteúdo (já está na versão atual).

### 3.3 Proposta de texto (adaptar; é um rascunho)

> **Declaração de uso de IA**
>
> Usámos o assistente de IA generativa Claude (Anthropic) nas seguintes conversas:
>
> - [conversa(s) de desenvolvimento — link] — apoio ao desenvolvimento do código de integração, modelação e
>   deployment (`01_sns_build_modelling_datasets.ipynb`, `sns_models.py`, `02_sns_modelling_and_evaluation.ipynb`,
>   `03_sns_final_models.ipynb`, `02_deployed_predictors.py`).
> - https://claude.ai/share/a51f877d-607d-49e8-a9a9-6fc0d778249b — análise do enunciado e dos materiais da UC,
>   revisão técnica e de escrita do relatório e do código, e plano de correção. Nesta revisão foi
>   recalculado de forma independente o analytical-dataset e foram reexecutados os modelos escolhidos. Foi
>   também nesta revisão que surgiram duas análises que acrescentámos depois: a degradação mês a mês do fold
>   de 2026 (secção 4.3, Tabela 11) e o desvio nos totais causado pelo log na regressão (secção 4.2,
>   Tabela 10). Implementámo-las no notebook 02 (células 30 a 32), voltámos a correr as experiências e
>   escrevemos o texto do relatório.
>
> Os resultados foram revistos e verificados pelo grupo, que é responsável pelo conteúdo entregue.

Se não houver outras conversas para o código, retirem o primeiro ponto e ajustem a frase sobre
"desenvolvimento do código" para descrever o que de facto foi feito com IA.

## 4. Passos

1. **Listar todas as conversas ou sessões de IA usadas no TeP** (ambos os membros) e o uso de cada uma.
2. **Partilhar as que faltam** e testar cada link numa janela privada, sem sessão iniciada, para confirmar
   que o docente as consegue abrir.
3. **Reescrever a declaração** segundo §3, no `.docx`, com os links clicáveis, e reexportar o PDF.
   Confirmar que continua em 8 páginas + capa.
4. **No fim de tudo, voltar a partilhar esta conversa** (ou confirmar que o link mostra as últimas
   mensagens), para que o instantâneo inclua também esta avaliação. Se o link mudar, atualizar o relatório.
5. Gerar o ZIP e confirmar `STATUS: OK` (os passos 1–4 mexem no `report.pdf`).
6. Preparar a discussão: os dois membros devem saber explicar as Tabelas 10 e 11 e dizer o que veio da
   revisão por IA, sem hesitar. É isso que a declaração torna visível.

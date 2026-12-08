# Avaliação da escrita do relatório do TeP_01

Fonte: `04_report/report.docx` (commit `f601a09`, igual ao `report.pdf`), 7 páginas, ~2 050 palavras de prosa
em 101 frases. Só escrita e estilo; a parte técnica não foi avaliada aqui. As referências são
"p. N" (página do PDF) e "§N" (número do parágrafo no `.docx`).

## 1. Diagnóstico

O texto está bem escrito: concreto, cheio de números verificáveis, na primeira pessoa do plural, em português
europeu com o AO90, sem chavões e sem a formatação típica de chatbot. O analisador automático
(`escrita-natural-pt`) encontra **uma** ocorrência em 16 categorias (um "Além disso", §25), e o ritmo das
frases é variado (coeficiente de variação 0,83).

Os problemas que restam são de convenção e de polimento. Por ordem de peso:
1. separador decimal inglês (ponto) num texto em português;
2. termos ingleses sem critério e com alternância entre *fold* e "partição";
3. uma cadência muito regular de "facto → *por isso* / *porque* conclusão", com muitos parênteses;
4. algumas frases a afinar.

## 2. Traços de IA

**Nenhum padrão isolado prova autoria, e os detetores comerciais erram muito com texto formal.** Com essa
ressalva, o que se pode dizer:

- **No relatório, os indícios clássicos estão ausentes**: não há "é importante referir", gerúndios pendurados,
  tríades, "não é X, é Y", fechos do tipo "Em suma", negrito em rótulos, travessões nem formas do Brasil.
- **O que pode soar a texto gerado** não é vocabulário, é regularidade:
  - quase todos os parágrafos seguem o mesmo molde, número → consequência com *por isso*/*porque*
    (16 das 101 frases);
  - uma em cada três frases tem um parêntese (41 no total);
  - não há nenhuma marca pessoal: nenhuma dificuldade, hesitação ou decisão revista ao longo do trabalho.
    Esta uniformidade é o que um leitor atento estranha.
- **O indício mais visível está fora do relatório, nos notebooks**, que vão inteiros no ZIP. As células de
  interpretação dos notebooks 01, 02 e 00 estão em inglês e usam o formato típico de chatbot:
  - **28 tópicos com rótulo a negrito** ("**Leakage prevention**", "**Class weighting is a trade-off.**",
    "**Accuracy masks poor minority-class performance.**") e travessões (—);
  - o relatório é, em vários pontos, a **tradução quase frase a frase** desses textos. Por exemplo, §356 ("O
    desvio entre folds dos melhores modelos (0.01 a 0.02 de F1) é maior do que a diferença entre os 3 a 5
    melhores candidatos… na prática são equivalentes") corresponde à interpretação R09 do notebook 02.

  Um docente que abra os notebooks e o relatório lado a lado vê o mesmo texto em duas línguas, uma delas com
  formatação de assistente.

**O que isto implica.** A regra da UC é declarar o uso de IA generativa, com links para as conversas
(`a00en`, p. 9). Se usaram IA, a declaração é o que protege o trabalho. Tornar o texto "menos parecido com
IA" não substitui essa declaração e não deve ser o objetivo. Nos notebooks, se quiserem uniformizar, basta
escrever as interpretações em prosa simples, sem rótulos a negrito, e na mesma língua do relatório.

## 3. Correções propostas

### 3.1 Separador decimal (49 ocorrências)
Em português europeu a vírgula é o separador decimal. O relatório usa o ponto (0.826, 18.36%, 37.3 MB), mas
separa os milhares com espaço à portuguesa (428 272). A mistura é a incoerência mais visível do texto.
- p. 3, Tabela 2: "18.36%" → **18,36 %**
- p. 6 §316: "a baseline já tem 0.826 de accuracy" → "a baseline já tem **0,826** de *accuracy*"
- Aplicar a todo o texto **e às tabelas**. Se preferirem manter o ponto por coerência com os outputs do
  Python, digam-no uma vez numa nota. O que não convém é misturar as convenções sem o dizer.

### 3.2 Termos ingleses
- *accuracy* aparece 12 vezes e "exatidão" nunca. É defensável manter os nomes das métricas como no
  scikit-learn, mas então em itálico e sempre iguais: *accuracy*, *balanced accuracy*, *macro-F1*, *recall*,
  MAE, RMSE.
- **fold** (9 vezes) e **partição** (§25 e o título da secção 4.1, "Partições de treino e teste"). Escolher um:
  - p. 5, título 4.1: "Partições de treino e teste (R07)" → "Folds temporais de treino e teste (R07)",
    ou passar a usar "partição" em todo o texto.
- Anglicismos fáceis de evitar:
  - p. 7 §362: "verifica o **input**" → "valida a **entrada**";
  - p. 2 §25: "estão dentro de um **Pipeline**" → "estão dentro de um *pipeline*";
  - "features", "deployment", "baseline", "dataset": manter (são termos da UC), em itálico na primeira ocorrência.

### 3.3 Cadência "por isso / porque" e parênteses
Não é preciso eliminar, só variar. Três exemplos:
- p. 3 §70: "Todas as unidades repetidas têm valores diferentes entre os seus registos, **por isso** a regra de
  consolidação tem sempre impacto."
  → "Nenhuma unidade repetida tem registos iguais: a regra de consolidação decide sempre o valor final."
- p. 5 §237: "…por isso o treino é sempre anterior ao teste **(verificámos isto no código)** e nunca se usa
  informação do futuro."
  → "…e o treino é sempre anterior ao teste. Há uma verificação no código que falha se não for."
- p. 7 §356: "**Por isso achamos** que é a estimativa mais realista para o dataset C"
  → "É, a nosso ver, a estimativa mais realista para o dataset C". Além de variar, tira o "achamos",
  coloquial num relatório.

### 3.4 Frases a afinar
- p. 3 §30: "Os nomes das regiões, instituições e diagnósticos são únicos, também na forma canónica, porque
  existem índices únicos para isso."
  → "Os nomes das regiões, instituições e diagnósticos são únicos, também na forma canónica: o esquema define
  índices únicos sobre eles."
- p. 4 §93: "a mediana é 14 dias mas o máximo chega a 14 832" → "a mediana é 14 dias**,** mas o máximo chega a
  14 832" (vírgula antes de "mas").
- p. 4 §119: "Com a nossa regra, a taxa de óbitos de B fica mais próxima da de A (16.7% contra 18.4%, enquanto
  com first-record seria 15.9% contra 18.3%)."
  O leitor vê duas taxas diferentes para A sem perceber porquê. Proposta: "Com a nossa regra, a taxa de
  óbitos de B (16,7 %) fica mais perto da de A (18,4 %); com *first-record* seria 15,9 %."
- p. 6 §316: "Os melhores modelos **ganham** só 0.085 de accuracy, mas **ganham** 0.32 de balanced accuracy…"
  → "Os melhores modelos ganham só 0,085 de *accuracy*, contra 0,32 de *balanced accuracy* e 0,39 de *macro-F1*."
- p. 7 §357: "que teve o melhor macro-F1 e a melhor accuracy médios"
  → "com o melhor *macro-F1* e a melhor *accuracy* médios entre os candidatos". Alternativa sem concordância
  dupla: "com os melhores valores médios de *macro-F1* e *accuracy*".
- p. 7 §365: "a faixa [120-150[ e os sexos X e vazio" → "a faixa [120-150[ e os valores X e vazio em `sex`".
- p. 2 §24: "O modelo acabaria por "ver" a resposta e os resultados pareceriam melhores do que são na
  realidade." É a frase mais genérica do relatório (serviria para qualquer trabalho). Pode cair, porque a frase
  anterior já diz o essencial.
- Aspas: o texto usa aspas retas ("ver", "sem óbito", "Hosp. de Cascais…"). Em PT-PT usa-se « » ou “ ”. Basta
  ser coerente.

### 3.5 Estrutura
- **O relatório acaba numa lista** (p. 7, testes do preditor), sem uma frase de fecho. Não é preciso uma
  conclusão formal (o handout fixa 5 secções), mas uma frase concreta no fim do R10 ajuda. Evitem o "Em suma".
  Exemplo: "O preditor corre sem notebooks nem base de dados e produz uma previsão por linha de C, também
  quando os valores são novos."
- **Voz do grupo.** Há uma decisão tomada a partir dos dados (passar a `log(1 + dias)` depois de ver o peso do
  P99, §318), e é o tipo de frase que dá autoria ao texto. Uma ou duas mais do mesmo género, sobre algo que
  correu mal ou que mudaram, tornam o relatório mais vosso e preparam a discussão. Por exemplo: o kNN com
  *one-hot* lento demais, que obrigou a amostrar 40 000 linhas.

## 4. Prioridades

1. Declaração de uso de IA (regra da UC, se aplicável).
2. Separador decimal coerente (texto e tabelas).
3. *fold* / partição e itálico nos termos ingleses.
4. Frases de §3.4 e uma frase de fecho no R10.
5. Opcional: reescrever em prosa simples, sem rótulos a negrito, as interpretações dos notebooks que vão no ZIP.

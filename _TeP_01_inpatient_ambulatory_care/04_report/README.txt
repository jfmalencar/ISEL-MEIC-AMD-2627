TeP_01 - Inpatient and Ambulatory Care Prediction
Grupo 3: Jessé Alencar (A51745), Rafael Santos (A54977)

Como correr o trabalho. Os caminhos são relativos à pasta
_TeP_01_inpatient_ambulatory_care.


1. O que é preciso
------------------
- Python 3.14 com o ambiente virtual do workspace (__venv)
- Pacotes que usámos: duckdb 1.5.4, pandas 3.0.3, numpy 2.5.1,
  scikit-learn 1.9.0, joblib 1.6.0, matplotlib 3.11.0 e jupyterlab
- Docker Desktop com o container PostgreSQL do workspace
  (mldm_postgres, utilizador mldm, password mldm, porta 5432)
- Internet na primeira vez, porque o DuckDB instala a extensão postgres

O ficheiro sns_deployed_models.joblib deve ser aberto com as mesmas
versões do scikit-learn e do pandas.


2. Base de dados
----------------
Arrancar o PostgreSQL na pasta __container/postgres do workspace:

    docker compose up -d

A base de dados mldm_tep é criada pelo script 02_code/00_sns_db_boot.py.
O notebook 01 já o corre logo no início, mas também se pode correr à
mão:

    cd 02_code
    python 00_sns_db_boot.py

(se usarem podman em vez de docker, mudem RUNTIME no script)


3. Ordem de execução (na pasta 02_code)
---------------------------------------
1) 01_sns_build_modelling_datasets.ipynb (cerca de 3 minutos)
   Junta os datasets A e B, corrige os nomes, consolida as repetições
   e cria o analytical-dataset e os modelling-datasets. No fim tem a
   análise do critério de consolidação (R04).

2) 02_sns_modelling_and_evaluation.ipynb (cerca de 31 minutos)
   Avalia a baseline, o 1R, árvores de decisão, kNN e Random Forest
   com as três representações e 5 folds temporais, e escolhe o melhor
   modelo para cada alvo. Com RUN_EXPERIMENTS = False (segunda célula)
   não repete os testes e usa os resultados já guardados.

3) 03_sns_final_models.ipynb (cerca de 2 minutos)
   Treina os três modelos escolhidos com os dados todos (A e B) e
   grava-os em 03_output/sns_deployed_models.joblib. Precisa do
   PostgreSQL ligado.

4) 02_deployed_predictors.py (ver ponto 4)

O notebook 00_sns_selected_solutions.ipynb é o notebook fornecido com
os TODO resolvidos. Não é preciso para chegar aos resultados finais.

O ficheiro sns_models.py tem o código usado pelos notebooks 02 e 03 e
pelo script de previsão. Tem de estar na mesma pasta que o
02_deployed_predictors.py.


4. Previsões para o dataset C
-----------------------------
    python 02_code/02_deployed_predictors.py

O script pode ser corrido a partir de qualquer pasta. Não treina nada,
só carrega o ficheiro joblib. Lê 01_input/_mLDm_00_sns_data_C.csv,
verifica o formato dos dados e grava as previsões em
03_output/_mLDm_00_sns_data_C_prediction.csv.

Se aparecerem valores que não existiam no treino (por exemplo uma
instituição nova), o script avisa e faz a previsão na mesma. Se o
ficheiro tiver erros de formato (por exemplo um período que não está
em AAAA-MM), o script pára com uma mensagem de erro.

Para usar outro ficheiro:

    python 02_code/02_deployed_predictors.py entrada.csv saida.csv


5. Ficheiros gerados (pasta 03_output)
--------------------------------------
sns_integration_check.csv           correções feitas aos dados
sns_analytical_dataset.csv          analytical-dataset (A e B)
sns_modelling_*.csv                 modelling-datasets (um por alvo)
sns_cv_folds.csv                    partições de treino e teste
sns_cv_results.csv                  resultados de cada modelo por fold
sns_selected_models.csv             modelo escolhido para cada alvo
figures/                            gráficos usados no relatório
sns_deployed_models.joblib          os três modelos finais
_mLDm_00_sns_data_C_prediction.csv  previsões para o dataset C


6. Alteração ao script de submissão
-----------------------------------
O script 02_code/_mLDm_xx_build_submission_zip_rev01.py fornecido não
corria: a linha "from __future__ import annotations" vinha depois de
BANNER = ..., o que dá SyntaxError. Apagámos só essa linha (no Python
3.14 não faz falta). O resto do ficheiro está igual ao original.

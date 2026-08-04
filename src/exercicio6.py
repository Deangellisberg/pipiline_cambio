"""
Exercicio 06 - Pipeline completo: extract, transform, load (Aula 6)

O que este script faz (quando VOCE completar os TODOs):
    Um pipeline de ponta a ponta em um unico script:
    API -> camada raw -> transformacao -> PostgreSQL.

    O esqueleto esta pronto: as funcoes, a ordem, o logging. Os corpos
    sao seus. Use o que voce ja escreveu nos exercicios 03, 04 e 05 -
    reaproveitar codigo bom e virtude de engenheiro, nao preguica.

Como rodar (com o venv ativo):
    python 06_pipeline_completo.py

Este script e o ensaio geral do desafio final. Capriche nele.
"""

import logging
import pandas as pd
import requests
import json
from pathlib import Path
from sqlalchemy import create_engine
from datetime import datetime

# ---------------------------------------------------------------------------
# Configuracao
# ---------------------------------------------------------------------------


# TODO 0: escolha a API do seu pipeline. Sugestoes que voce ja conhece:
#   estados do IBGE:  https://servicodados.ibge.gov.br/api/v1/localidades/estados
#   cambio USD-BRL:   https://economia.awesomeapi.com.br/json/last/USD-BRL
URL_IBGE_ESTADOS = "https://servicodados.ibge.gov.br/api/v1/localidades/estados"

# Preencha com os seus dados (e lembre: senha real nao vai para o GitHub).
STRING_CONEXAO = "postgresql+psycopg2://postgres:root@localhost:5432/pipeline_dados"

PASTA_RAW = Path(__file__).parent.parent / "data" / "raw"

MODO_CARGA = "replace"

NOME_TABELA = "estados"

# ---------------------------------------------------------------------------
# Logging: a caixa-preta do pipeline
# ---------------------------------------------------------------------------
# Em vez de print, usamos logging: cada mensagem sai com data, hora e
# nivel (INFO, WARNING, ERROR). Quando o pipeline rodar sem voce
# olhando, o log e quem conta a historia.
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger(__name__)


def extract():
    """Coleta os dados da API e devolve o JSON ja convertido em Python.

    Responsabilidades desta funcao (e SO desta funcao):
    coletar com seguranca e preservar o dado bruto.
    """
    logger.info("Extracao iniciada: %s", URL_IBGE_ESTADOS)

    # TODO 1: faca a requisicao com os cintos de seguranca de sempre
    # (timeout + raise_for_status) e converta a resposta com .json().
    resposta = requests.get(URL_IBGE_ESTADOS, timeout=10)
    resposta.raise_for_status()
    dados = resposta.json()

    # TODO 2: salve a copia bruta em raw/AAAA-MM-DD_HHMM_nome.json
    # ANTES de retornar - e a camada raw do exercicio 03, tal e qual.
    PASTA_RAW.mkdir(exist_ok=True, parents=True)
    timestamp = datetime.now().strftime("%Y-%m-%d_%H%M")
    caminho = PASTA_RAW / f"{timestamp}_estados.json"

    with open(caminho, "w", encoding="utf-8") as arquivo:
        json.dump(dados, arquivo, ensure_ascii=False, indent=2)
    logger.info("Copia bruta salva em %s", caminho.name)
    logger.info("Extracao concluida: %d registros.", len(dados))
    return dados

    dados = None  # substitua pelo resultado real
    logger.info("Extracao concluida.")
    return dados


def transform(dados):
    """Transforma o JSON cru em um DataFrame limpo e validado."""
    logger.info("Transformacao iniciada.")

    # TODO 3: achate o JSON com pd.json_normalize(dados, sep="_").
    df = pd.json_normalize(dados, sep="_")

    # TODO 4: renomeie as colunas para nomes claros (exercicio 04).
    df = df.rename(columns={
    "id": "id_estado",
    "nome": "nome_estado",
    "sigla": "sigla_estado",
    "regiao_id": "id_regiao",
    "regiao_sigla": "sigla_regiao",
    "regiao_nome": "nome_regiao",
 })

    # TODO 5: valide antes de entregar: numero de linhas esperado?]
    # nulos onde nao podia? Use assert com mensagens suas.
    nulos = df.isna().sum().sum()
    logger.info("Nulos encontrados: %d", nulos)

    assert len(df) == 27, f"esperava 27 estados, mas vieram {len(df)}"
    assert df["sigla_estado"].str.len().eq(2).all(), "sigla com tamanho != 2"
    assert nulos == 0, f"apareceram {nulos} nulos onde nao podia"
    logger.info("Transformacao concluida: %d linhas, %d colunas.",len(df), len(df.columns))
    return df

    df = None  # substitua pelo DataFrame real
    logger.info("Transformacao concluida.")
    return df


def load(df):
    """Carrega o DataFrame no PostgreSQL de forma idempotente."""
    logger.info("Carga iniciada na tabela '%s'.", NOME_TABELA)

    # TODO 6: crie o engine e carregue com to_sql. Escolha o if_exists
    # pensando na pergunta da aula 6: "e se rodar de novo?"
    engine = create_engine(STRING_CONEXAO)
    df.to_sql(NOME_TABELA, engine, if_exists=MODO_CARGA, index=False)

    # TODO 7 (bonus): leia a contagem de volta com read_sql e registre
    # no log quantas linhas a tabela tem apos a carga.
    
    total = pd.read_sql(f"SELECT COUNT(*) AS n FROM {NOME_TABELA}", engine)
    logger.info("Tabela '%s' tem agora %d linhas.",
        NOME_TABELA, total["n"][0])
    logger.info("Carga concluida.")


def main():
    """Rege a orquestra: extract -> transform -> load, nessa ordem."""
    logger.info("Pipeline iniciado.")
    dados = extract()
    df = transform(dados)
    load(df)
    logger.info("Pipeline concluido com sucesso.")


if __name__ == "__main__":
    main()

# Checklist antes de dar por pronto (o mesmo do desafio):
# [ ] Rodou de ponta a ponta sem erro?
# [ ] Rodou DUAS vezes e o banco ficou no mesmo estado (idempotencia)?
# [ ] A pasta raw/ ganhou um arquivo novo a cada execucao?
# [ ] O log conta a historia inteira, com comeco, meio e fim?
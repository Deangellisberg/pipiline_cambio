"""
Exercicio 02 - Coleta com tratamento de erros (Aulas 3 e 4)

O que este script faz:
    Partes 1 e 2 (PRONTAS): mostram status codes e timeout na pratica.
    Partes 3 e 4 (COM TODOs): voce completa a consulta defensiva
    (tratando o 404) e evolui o retry simples para um retry com backoff.

Como rodar (com o venv ativo):
    python 02_coleta_com_erros.py

As partes 1 e 2 usam o httpbin.org, um servico publico feito para
treinar HTTP: ele devolve o status code ou a demora que voce pedir.
"""

import time

import requests


# ---------------------------------------------------------------------------
# PARTE 1 (PRONTA) - Status codes na pratica
# ---------------------------------------------------------------------------
# O httpbin devolve exatamente o status que pedimos na URL. Perfeito
# para ver as tres familias da aula 3 sem depender de erro "de verdade".

def parte_1_status_codes():
    print("--- Parte 1: status codes ---")
    for codigo in [200, 404, 500]:
        url = f"https://httpbin.org/status/{codigo}"
        resposta = requests.get(url, timeout=10)
        # .status_code guarda o codigo que o servidor devolveu.
        if resposta.status_code == 200:
            situacao = "sucesso (familia 2xx)"
        elif 400 <= resposta.status_code < 500:
            situacao = "erro do CLIENTE - revise o SEU pedido (familia 4xx)"
        else:
            situacao = "erro do SERVIDOR - espere e tente de novo (familia 5xx)"
        print(f"status {resposta.status_code}: {situacao}")
    print()


# ---------------------------------------------------------------------------
# PARTE 2 (PRONTA) - Timeout na pratica
# ---------------------------------------------------------------------------
# Pedimos ao httpbin uma resposta que demora 5 segundos, mas so
# aceitamos esperar 2. O requests desiste e levanta a excecao Timeout -
# que capturamos com try/except para o script NAO morrer.

def parte_2_timeout():
    print("--- Parte 2: timeout ---")
    url = "https://httpbin.org/delay/5"  # o servidor demora 5s de proposito
    try:
        requests.get(url, timeout=2)  # so toleramos 2s
        print("Resposta chegou a tempo (nao deve acontecer neste teste).")
    except requests.exceptions.Timeout:
        print("Timeout! O servidor demorou mais que o limite de 2s.")
        print("O script continua vivo - isso e coleta defensiva.\n")


# ---------------------------------------------------------------------------
# PARTE 3 (COMPLETE) - Consulta defensiva ao ViaCEP
# ---------------------------------------------------------------------------
# Objetivo: uma funcao que consulta um CEP e NUNCA derruba o programa,
# aconteca o que acontecer. Lembre das pegadinhas da aula 3:
# - CEP com formato invalido -> o ViaCEP devolve status 400
# - CEP com formato valido mas inexistente -> devolve 200 com {"erro": true}

def parte_3_consulta_defensiva(cep):
    print(f"--- Parte 3: consultando CEP {cep} ---")
    url = f"https://viacep.com.br/ws/{cep}/json/"
    try:
        resposta = requests.get(url, timeout=10)

        # TODO 1: trate os status de erro (como o 404 e o 400).
        # Dica: raise_for_status() levanta requests.exceptions.HTTPError
        # quando o status e 4xx ou 5xx - e o except ali embaixo captura.

        dados = resposta.json()

        # TODO 2: trate a pegadinha do 200 enganoso.
        # Se o dicionario 'dados' tiver a chave "erro", o CEP nao existe:
        # imprima um aviso e encerre a funcao com return.

        print(f'CEP {cep}: {dados["logradouro"]}, {dados["localidade"]}-{dados["uf"]}\n')

    except requests.exceptions.Timeout:
        print("O ViaCEP demorou demais para responder.\n")
    except requests.exceptions.HTTPError as erro:
        print(f"O servidor devolveu um status de erro: {erro}\n")
    except requests.exceptions.RequestException as erro:
        # RequestException e a "mae" de todos os erros do requests:
        # se nada acima capturou, este e o ultimo cinto de seguranca.
        print(f"A requisicao falhou: {erro}\n")


# ---------------------------------------------------------------------------
# PARTE 4 (COMPLETE) - Retry simples -> retry com backoff
# ---------------------------------------------------------------------------
# O loop abaixo ja tenta ate 3 vezes com espera FIXA de 2 segundos.
# Ele funciona - mas insiste rapido demais, o que e ma educacao com o
# servidor (e piora rate limits, como o 429 da aula 4).

def parte_4_retry(url, tentativas=3):
    print(f"--- Parte 4: retry em {url} ---")
    for tentativa in range(1, tentativas + 1):
        try:
            resposta = requests.get(url, timeout=10)

            # TODO 3: retry so faz sentido para erros do SERVIDOR (5xx).
            # Se o status for da familia 4xx (por exemplo, 404), o erro e
            # NOSSO - tentar de novo nao resolve. Detecte esse caso,
            # imprima um aviso e saia da funcao com return.

            resposta.raise_for_status()
            print(f"Sucesso na tentativa {tentativa}!\n")
            return resposta

        except requests.exceptions.RequestException as erro:
            print(f"Tentativa {tentativa} falhou: {erro}")
            if tentativa < tentativas:
                espera = 2  # segundos - espera fixa

                # TODO 4: transforme a espera fixa em BACKOFF (crescente):
                # 2s na primeira falha, 4s na segunda, 8s na terceira...
                # Dica: 2 ** tentativa cresce exatamente assim.

                print(f"Esperando {espera}s antes de tentar de novo...")
                time.sleep(espera)

    print("Todas as tentativas falharam. Desistindo com elegancia.\n")
    return None


if __name__ == "__main__":
    parte_1_status_codes()
    parte_2_timeout()

    # Teste a parte 3 com um CEP real, um inexistente e um invalido:
    parte_3_consulta_defensiva("50030230")   # existe (Recife)
    parte_3_consulta_defensiva("99999999")   # formato valido, mas nao existe
    parte_3_consulta_defensiva("123")        # formato invalido -> status 400

    # A parte 4 contra um servidor que SEMPRE devolve 500 (para ver o
    # retry inteiro) e depois contra um 404 (para testar o seu TODO 3):
    parte_4_retry("https://httpbin.org/status/500")
    parte_4_retry("https://httpbin.org/status/404")
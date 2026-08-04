import requests

URL = "https://servicodados.ibge.gov.br/api/v1/localidades/estados"

resposta = requests.get(URL, timeout=10)
resposta.raise_for_status()
estados = resposta.json()

print(f"A API retornou {len(estados)} estados.\n")

for estado in estados:
    print(f'{estado["sigla"]} - {estado["nome"]}')
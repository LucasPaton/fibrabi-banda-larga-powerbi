"""Configurações compartilhadas do pipeline."""

from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
BRUTO = RAIZ / "dados" / "bruto"
AMOSTRA = RAIZ / "dados" / "amostra"
MODELO = RAIZ / "dados" / "modelo"

URL_ANATEL = "https://www.anatel.gov.br/dadosabertos/paineis_de_dados/acessos/acessos_banda_larga_fixa.zip"
# Arquivos "_Colunas": uma linha por combinação e uma coluna por mês (formato largo), um por ano.
# O recorte usa os ANOS_ANATEL anos mais recentes do ZIP; a janela anda sozinha quando sai um ano novo.
PADRAO_ARQUIVO_ANATEL = r"Acessos_Banda_Larga_Fixa_(\d{4})_Colunas\.csv"
ANOS_ANATEL = 3
URL_IBGE_POPULACAO = (
    "https://servicodados.ibge.gov.br/api/v3/agregados/6579/periodos/-1/"
    "variaveis/9324?localidades=N6%5BN3%5B32%5D%5D"
)
URL_IBGE_MUNICIPIOS = "https://servicodados.ibge.gov.br/api/v1/localidades/estados/32/municipios"

UF_RECORTE = "ES"

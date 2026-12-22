"""Baixa os dados abertos da Anatel e do IBGE para dados/bruto/.

O ZIP da Anatel tem ~1 GB, mas só precisamos de 3 arquivos dele. Em vez de baixar tudo,
lemos o ZIP por requisições HTTP com "Range" e extraímos só esses arquivos.

Os arquivos baixados são dados não confiáveis: aqui eles só são gravados em disco,
nunca executados.
"""

import io
import json
import re
import urllib.request
import zipfile
from datetime import date

from etl.config import (
    ANOS_ANATEL,
    BRUTO,
    PADRAO_ARQUIVO_ANATEL,
    URL_ANATEL,
    URL_IBGE_MUNICIPIOS,
    URL_IBGE_POPULACAO,
)


class ArquivoRemoto(io.RawIOBase):
    """Arquivo somente leitura sobre HTTP, para o zipfile ler só o que precisa."""

    def __init__(self, url: str):
        self.url = url
        req = urllib.request.Request(url, method="HEAD")
        with urllib.request.urlopen(req, timeout=60) as r:
            self.tamanho = int(r.headers["Content-Length"])
            self.atualizado_em = r.headers.get("Last-Modified", "")
        self.pos = 0

    def seekable(self):
        return True

    def readable(self):
        return True

    def tell(self):
        return self.pos

    def seek(self, deslocamento, origem=0):
        base = {0: 0, 1: self.pos, 2: self.tamanho}[origem]
        self.pos = base + deslocamento
        return self.pos

    def readinto(self, destino):
        if self.pos >= self.tamanho:
            return 0
        fim = min(self.pos + max(len(destino), 1 << 20), self.tamanho) - 1  # pede ao menos 1 MiB
        req = urllib.request.Request(self.url, headers={"Range": f"bytes={self.pos}-{fim}"})
        with urllib.request.urlopen(req, timeout=120) as r:
            dados = r.read()[: len(destino)]
        destino[: len(dados)] = dados
        self.pos += len(dados)
        return len(dados)


def baixar_json(url: str) -> bytes:
    with urllib.request.urlopen(url, timeout=60) as r:
        return r.read()


def main() -> None:
    BRUTO.mkdir(parents=True, exist_ok=True)
    remoto = ArquivoRemoto(URL_ANATEL)
    with zipfile.ZipFile(remoto) as z:
        arquivos = sorted(n for n in z.namelist() if re.fullmatch(PADRAO_ARQUIVO_ANATEL, n))[-ANOS_ANATEL:]
        for nome in arquivos:
            print(f"baixando {nome} ...")
            with z.open(nome) as origem, open(BRUTO / nome, "wb") as destino:
                while bloco := origem.read(1 << 20):
                    destino.write(bloco)

    (BRUTO / "ibge_populacao.json").write_bytes(baixar_json(URL_IBGE_POPULACAO))
    (BRUTO / "ibge_municipios.json").write_bytes(baixar_json(URL_IBGE_MUNICIPIOS))

    fonte = {
        "baixado_em": date.today().isoformat(),
        "anatel_url": URL_ANATEL,
        "anatel_zip_atualizado_em": remoto.atualizado_em,
        "anatel_arquivos": arquivos,
        "ibge_populacao_url": URL_IBGE_POPULACAO,
        "ibge_municipios_url": URL_IBGE_MUNICIPIOS,
    }
    (BRUTO / "fonte.json").write_text(json.dumps(fonte, indent=2, ensure_ascii=False), encoding="utf-8")
    print("pronto:", BRUTO)


if __name__ == "__main__":
    main()

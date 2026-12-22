import json

import pytest

from etl.config import AMOSTRA

# Os valores fixos dos testes marcados com @pytest.mark.referencia (e os do README) são deste
# arquivo da Anatel. Depois da atualização mensal automática eles deixam de valer e são pulados.
SNAPSHOT_ANATEL = "Wed, 02 Dec 2026 10:34:50 GMT"


def pytest_collection_modifyitems(items):
    fonte = json.loads((AMOSTRA / "fonte.json").read_text(encoding="utf-8"))
    if fonte["anatel_zip_atualizado_em"] == SNAPSHOT_ANATEL:
        return
    pular = pytest.mark.skip(reason=f"dados atualizados depois do snapshot de referência ({SNAPSHOT_ANATEL})")
    for item in items:
        if "referencia" in item.keywords:
            item.add_marker(pular)

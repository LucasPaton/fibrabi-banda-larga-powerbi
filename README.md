# FibraBI

**Painel de banda larga fixa no Espírito Santo (Power BI, Streamlit e Python)**

Análise de **dados abertos da Anatel** sobre acessos de banda larga fixa no Espírito Santo, cobrindo o ciclo completo de BI: obtenção e limpeza dos dados em Python, **modelo em estrela**, consultas em **Power Query (M)**, medidas em **DAX** e um painel de três páginas, em duas versões: **Power BI** e **Streamlit** (web, em Python).

[![CI](https://github.com/LucasPaton/fibrabi-banda-larga-powerbi/actions/workflows/ci.yml/badge.svg)](https://github.com/LucasPaton/fibrabi-banda-larga-powerbi/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![Power BI](https://img.shields.io/badge/Power%20BI-DAX%20%2B%20M-F2C811?logo=powerbi&logoColor=black)
[![Abrir no Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://fibrabi.streamlit.app)
![pandas](https://img.shields.io/badge/pandas-3.x-150458?logo=pandas&logoColor=white)

> **Painel no ar:** [fibrabi.streamlit.app](https://fibrabi.streamlit.app). Se estiver dormindo, clique em acordar e aguarde uns 30 segundos.

> **Estado:** pipeline, modelo, testes, consultas M, medidas DAX e **painel em Streamlit** prontos. O arquivo `.pbix` é montado seguindo [`docs/montagem.md`](docs/montagem.md), porque só pode ser criado no Power BI Desktop; o painel em Streamlit mostra as mesmas três páginas com os mesmos números.

## Sobre

Quantos acessos de internet fixa existem no ES? Quem domina o mercado? A fibra já é maioria? Quais municípios têm mais acesso por habitante? O projeto responde a essas perguntas com dados oficiais, de forma reproduzível: qualquer pessoa roda o pipeline e chega ao mesmo modelo.

![Painel em Streamlit: visão geral](docs/capturas/streamlit-geral.png)

Gráficos estáticos gerados pelo `etl.analise` (os mesmos números):

![Evolução dos acessos](docs/grafico_evolucao.png)

| Participação por empresa | Maiores municípios |
|---|---|
| ![Participação](docs/grafico_participacao.png) | ![Municípios](docs/grafico_municipios.png) |

## Fonte dos dados

| Dado | Origem | Detalhe |
|---|---|---|
| Acessos de banda larga fixa | [Anatel, Dados Abertos: Painel de Acessos](https://www.anatel.gov.br/dadosabertos/paineis_de_dados/acessos/acessos_banda_larga_fixa.zip) | CSV por empresa, município, tecnologia, faixa de velocidade e mês. Licença: dados abertos do governo federal (Lei de Acesso à Informação, Decreto 8.777/2016); cite a fonte |
| População estimada | [IBGE, API de agregados (tabela 6579)](https://servicodados.ibge.gov.br/api/v3/agregados/6579/periodos/-1/variaveis/9324?localidades=N6%5BN3%5B32%5D%5D) | estimativa de 2026 por município do ES |
| Municípios | [IBGE, API de localidades](https://servicodados.ibge.gov.br/api/v1/localidades/estados/32/municipios) | micro e mesorregião |
| Malha dos municípios | [IBGE, API de malhas](https://servicodados.ibge.gov.br/api/v3/malhas/estados/32?formato=application/vnd.geo%2Bjson&qualidade=intermediaria&intrarregiao=municipio) | contornos em GeoJSON para o mapa do painel em Streamlit |

- **Recorte:** Espírito Santo (78 municípios), **janeiro/2024 a outubro/2026** (34 meses), mais o total nacional por UF para comparação.
- **Tamanho original:** o ZIP da Anatel tem cerca de 1 GB. O `etl/baixar.py` lê só os 3 arquivos necessários (cerca de 40 MB compactados) por requisições HTTP parciais.
- Data do download e atualização do arquivo na Anatel ficam registradas em [`dados/amostra/fonte.json`](dados/amostra/fonte.json).
- A amostra versionada (`dados/amostra/`, menos de 1 MB) já é o recorte do ES completo; por isso o CI e quem clonar o projeto rodam o pipeline sem baixar nada.

## Pipeline

```mermaid
flowchart LR
    A[("Anatel<br/>ZIP ~1 GB")] -->|"baixar.py<br/>HTTP Range"| B["dados/bruto<br/>3 CSV (não versionado)"]
    I[("IBGE<br/>API")] --> B
    B -->|"extrair.py<br/>filtra ES"| C["dados/amostra<br/>CSV.gz (versionado)"]
    C -->|"modelo.py<br/>limpa e modela"| D["dados/modelo<br/>estrela em CSV"]
    D -->|"analise.py"| E["indicadores<br/>+ gráficos PNG"]
    D -->|"powerbi/consultas/*.pq"| F["Power BI Desktop<br/>modelo + DAX"]
    F --> G["Painel<br/>3 páginas"]
```

## Modelo estrela

```mermaid
erDiagram
    dim_calendario ||--o{ fato_acessos : "data_mes"
    dim_municipio ||--o{ fato_acessos : "codigo_ibge"
    dim_empresa ||--o{ fato_acessos : "cnpj"
    dim_tecnologia ||--o{ fato_acessos : "id_tecnologia"
    dim_faixa_velocidade ||--o{ fato_acessos : "id_faixa"
    dim_perfil ||--o{ fato_acessos : "id_perfil"
    dim_calendario ||--o{ fato_brasil_uf : "data_mes"
```

| Tabela | Linhas | Conteúdo |
|---|---|---|
| `fato_acessos` | cerca de 199 mil | acessos e acessos x Mbps por mês, município, empresa, tecnologia, faixa e perfil |
| `fato_brasil_uf` | 918 | acessos por UF e mês (total e fibra), para comparar ES com o Brasil |
| `dim_calendario` | 1.035 | calendário diário em português |
| `dim_municipio` | 78 | município, micro e mesorregião, população |
| `dim_empresa` | 560 | uma linha por CNPJ, com grupo econômico e porte |
| `dim_tecnologia` | 45 | tecnologia e meio de acesso (`eh_fibra`) |
| `dim_faixa_velocidade` | 5 | faixas da Anatel, com ordem |
| `dim_perfil` | 8 | pessoa física/jurídica e tipo de produto |

## Como rodar

Requisitos: Python 3.12.

```bash
git clone https://github.com/LucasPaton/fibrabi-banda-larga-powerbi.git
cd fibrabi-banda-larga-powerbi
python -m venv .venv && .venv\Scripts\activate      # Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt

python -m etl.modelo      # gera dados/modelo/*.csv a partir da amostra versionada
python -m etl.analise     # imprime os indicadores e gera os gráficos em docs/
pytest -q                 # testes
```

Para atualizar com os dados mais novos da Anatel: `python -m etl.baixar && python -m etl.extrair && python -m etl.modelo`.

Depois, monte o painel seguindo [`docs/montagem.md`](docs/montagem.md).

### Painel em Streamlit

Versão publicada: **[fibrabi.streamlit.app](https://fibrabi.streamlit.app)** (atualiza sozinha a cada push na `main`). Para rodar localmente:

```bash
streamlit run app/painel.py     # abre em http://localhost:8501
```

O painel monta o modelo direto da amostra versionada (não precisa rodar o `etl.modelo` antes) e tem as mesmas três páginas do Power BI:

- **Visão geral:** indicadores com variação e minigráfico, evolução mensal (total e fibra) e fibra do recorte comparada com a do Brasil.
- **Mercado e empresas:** participação das 10 maiores, porte das prestadoras, concentração do mercado (índice HHI) e evolução das 5 líderes.
- **Municípios e tecnologia:** mapa dos 78 municípios (cor por % de fibra, acessos por 100 habitantes ou velocidade média), meio de acesso, faixas de velocidade e ranking ordenável.

Filtros de mês, tipo de cliente e municípios. Cada aba abre direto pelo link: `?aba=geral`, `?aba=mercado` ou `?aba=mapa`. Os cálculos ficam em `app/calculos.py`, separados da interface, e os testes conferem que batem com os indicadores de referência abaixo. O visual segue uma escala fixa de espaçamento e tipografia (fonte Inter) e uma paleta curta: azul-marinho, verde-água para fibra e cinzas azulados.

| Mercado e empresas | Municípios e tecnologia |
|---|---|
| ![Mercado](docs/capturas/streamlit-mercado.png) | ![Mapa](docs/capturas/streamlit-mapa.png) |

## Indicadores de referência (outubro/2026, ES)

Valores calculados em Python por `etl.analise`, para conferir o painel:

| Indicador | Valor |
|---|---|
| Total de acessos | 1.114.283 |
| Variação mês a mês / ano a ano | -3,68% / +3,82% |
| % fibra óptica | 82,11% |
| Velocidade média ponderada | 520,4 Mbps |
| Acessos por 100 habitantes | 26,8 |
| Maior empresa | VIVO (21,85%) |

> **Atenção ao último mês:** em outubro/2026 informaram 320 empresas, contra 354 em setembro. A Anatel publica o mês mais recente antes de todas enviarem os dados, então a queda de -3,68% é, em boa parte, efeito de mês incompleto. O painel traz a medida `Alerta Mês Incompleto` para sinalizar isso.

## Medidas DAX principais

Todas em [`powerbi/medidas.dax`](powerbi/medidas.dax), comentadas.

| Medida | O que faz |
|---|---|
| `Acessos` | base do último mês do filtro (acessos são um estoque, nunca se soma meses) |
| `Variação Mês a Mês %`, `Variação Ano a Ano %` | `DATEADD` sobre o calendário |
| `Adições Líquidas no Ano` | crescimento da base desde dezembro do ano anterior |
| `Participação de Mercado %` | `DIVIDE` com `ALL(dim_empresa)` |
| `Ranking Empresas`, `Ranking Municípios` | `RANKX` sobre `ALLSELECTED` |
| `Fibra %` | acessos em fibra sobre o total |
| `Velocidade Média Ponderada (Mbps)` | soma(acessos x Mbps) / soma(acessos) |
| `Acessos por 100 Habitantes` | penetração com a população do IBGE |
| `Participação do ES no Brasil %` | usa `fato_brasil_uf` |

## Decisões

- **Formato largo da Anatel:** os arquivos `_Colunas` (um mês por coluna) são bem menores que os longos e batem com o total nacional publicado pela Anatel, que conferi mês a mês. Há diferença pequena (cerca de 0,05%) em janeiro a março/2026, porque o arquivo de totais traz dados reprocessados.
- **Acessos são estoque:** a medida base pega o último mês do contexto, evitando o erro clássico de somar meses.
- **Média de velocidade ponderada:** a fato guarda `acessos_x_mbps`, o que permite calcular a média correta em qualquer agrupamento.
- **Tecnologia + meio de acesso** formam a dimensão, pois a mesma tecnologia (por exemplo Ethernet) aparece em meios diferentes na base da Anatel.
- **Atributos da empresa** (nome, grupo) mudam ao longo do tempo; a dimensão guarda os valores mais recentes por CNPJ.
- **Município pelo código IBGE**, não pelo nome (a base tem variações de grafia).
- **Calendário gerado no ETL**, testado junto com o resto, em vez de criado em DAX.
- **Grupo econômico:** a base agrupa muitas prestadoras pequenas em "OUTROS" (cerca de 47% dos acessos), então a participação de mercado usa a empresa.
- A base completa (1 GB, Brasil inteiro, desde 2007) não foi usada para manter o projeto leve e rodável por qualquer pessoa; o ES e 34 meses bastam para provar o ciclo.

## Testes

`pytest` (7 testes) roda o ETL sobre a amostra versionada e verifica:

- chaves únicas em todas as dimensões e grão único na fato;
- nenhuma linha da fato sem dimensão correspondente;
- totais por mês do modelo iguais aos da origem;
- total do ES na fato igual ao agregado do Brasil por UF;
- calendário contínuo e limpeza (sem espaços, sem acessos zerados).

O CI (`.github/workflows/ci.yml`) executa `ruff`, o pipeline e o `pytest` a cada push.

## Estrutura

```
etl/            baixar.py, extrair.py, modelo.py, analise.py
dados/amostra/  recorte do ES versionado (< 1 MB)
dados/modelo/   CSV do modelo estrela (gerado, não versionado)
powerbi/        consultas/*.pq (Power Query) e medidas.dax
app/            painel em Streamlit (painel.py) e cálculos testados (calculos.py)
docs/           montagem.md, gráficos e capturas do painel
tests/          testes do modelo e dos indicadores do painel
```

## Capturas do painel

- Streamlit: [visão geral](docs/capturas/streamlit-geral.png), [mercado](docs/capturas/streamlit-mercado.png) e [municípios](docs/capturas/streamlit-mapa.png)
- Power BI: serão adicionadas em `docs/capturas/` quando o `.pbix` for montado.

## Próximos passos

- [x] Escolha da base pública
- [x] Script de download e limpeza
- [x] Modelo em estrela (fatos e dimensões)
- [x] Medidas DAX: totais, variações, acumulados e rankings
- [x] Painel em Streamlit com as 3 páginas
- [ ] Publicar o painel em Streamlit no Streamlit Community Cloud
- [ ] Montar as 3 páginas do painel e publicar o `.pbix`
- [ ] Capturas de tela no README
- [x] Mapa coroplético dos municípios (malha do IBGE em `dados/amostra/`)
- [ ] Atualização mensal automática dos dados
- [x] Dar um nome próprio ao projeto

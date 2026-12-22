# FibraBI

**Painel de banda larga fixa no Espírito Santo (Power BI, Streamlit e Python)**

Análise de **dados abertos da Anatel** sobre acessos de banda larga fixa no Espírito Santo, cobrindo o ciclo completo de análise de dados: obtenção e limpeza em Python, **modelo em estrela**, **consultas SQL** de negócio (DuckDB), consultas em **Power Query (M)**, medidas em **DAX**, **achados com recomendações**, um **índice de oportunidade** por município e um painel em duas versões: **Power BI** e **Streamlit** (web, em Python), com **atualização mensal automática**.

[![CI](https://github.com/LucasPaton/fibrabi-banda-larga-powerbi/actions/workflows/ci.yml/badge.svg)](https://github.com/LucasPaton/fibrabi-banda-larga-powerbi/actions/workflows/ci.yml)
[![Atualização mensal](https://github.com/LucasPaton/fibrabi-banda-larga-powerbi/actions/workflows/atualizar-dados.yml/badge.svg)](https://github.com/LucasPaton/fibrabi-banda-larga-powerbi/actions/workflows/atualizar-dados.yml)
![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![SQL](https://img.shields.io/badge/SQL-DuckDB-FFF000?logo=duckdb&logoColor=black)
![Power BI](https://img.shields.io/badge/Power%20BI-DAX%20%2B%20M-F2C811?logo=powerbi&logoColor=black)
[![Abrir no Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://fibrabi.streamlit.app)
![pandas](https://img.shields.io/badge/pandas-3.x-150458?logo=pandas&logoColor=white)

> **Painel no ar:** [fibrabi.streamlit.app](https://fibrabi.streamlit.app). Se estiver dormindo, clique em acordar e aguarde uns 30 segundos.

> **Estado:** pipeline, modelo, testes, consultas SQL e M, medidas DAX, achados, índice de oportunidade, atualização automática e **painel em Streamlit** prontos. O arquivo `.pbix` é montado seguindo [`docs/montagem.md`](docs/montagem.md), porque só pode ser criado no Power BI Desktop; o painel em Streamlit mostra as mesmas três páginas com os mesmos números.

## Sobre

Quantos acessos de internet fixa existem no ES? Quem domina o mercado? A fibra já é maioria? Quais municípios têm mais acesso por habitante? **Onde um provedor deveria expandir?** O projeto responde a essas perguntas com dados oficiais, de forma reproduzível: qualquer pessoa roda o pipeline e chega ao mesmo modelo.

## Principais achados

Calculados por `app/calculos.py` (função `achados`) sobre os dados da Anatel (painel de acessos de banda larga fixa, arquivo de 02/12/2026) e a população estimada do IBGE (2026), no **último mês completo: setembro/2026**. Na aba [Principais achados](https://fibrabi.streamlit.app/?aba=achados) do painel os mesmos números são recalculados em tempo real, e mudam sozinhos a cada atualização mensal.

| Achado | Número | O que fazer com isso |
|---|---|---|
| **A fibra já é o padrão do mercado** | **82,4%** dos acessos do ES são fibra (+3,8 p.p. em 12 meses), acima do Brasil (81,2%) | Fibra deixou de ser diferencial: competir exige preço, atendimento e velocidade. A migração restante está em poucos lugares: só 12 municípios têm menos de 70% de fibra. |
| **Provedores pequenos crescem mais que as grandes** | **+1,9 p.p.** de participação dos provedores de pequeno porte em 12 meses (54,0% para 55,9%); base +16,2% contra +7,6% das grandes | O crescimento vem dos regionais: para uma operadora grande, comprar provedores locais tende a render mais que disputar porta a porta. |
| **O estado é competitivo, mas cada município tem dono** | **64 de 78** municípios com concentração alta (HHI acima de 2.500), embora o HHI estadual seja 832; em 44 a líder tem mais da metade dos acessos | Analise a concorrência por município: a média estadual esconde mercados locais dominados por uma empresa. |
| **A internet fixa chega menos ao interior** | **18,3 x 30,9** acessos por 100 habitantes (Noroeste contra Central Espírito-santense) | O Noroeste é o candidato natural para expansão; o [índice de oportunidade](#onde-expandir-índice-de-oportunidade) aponta os municípios. |
| **Os planos ficaram mais rápidos** | **529 Mbps** de velocidade média ponderada, contra 433 Mbps um ano antes (+22,2%) | Oferta abaixo de 500 Mbps tende a competir só por preço; dimensione rede e planos de entrada para esse patamar. |
| **O último mês publicado ainda está incompleto** | **320 x 354** empresas informantes em outubro/2026 contra setembro | A queda de outubro é, em boa parte, falta de envio. Use setembro como referência e trate o último mês como prévia (o painel e o SQL já fazem isso). |

![Painel: principais achados](docs/capturas/streamlit-achados.png)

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

## Onde expandir: índice de oportunidade

Para um provedor de fibra que quer escolher onde investir, o índice (0 a 100) combina quatro critérios por município, todos com dados públicos já carregados pelo ETL:

| Critério | Medida | Peso | Por que conta |
|---|---|---|---|
| Pouca penetração | acessos por 100 habitantes (Anatel / população estimada do IBGE) | 30% | demanda ainda não atendida |
| Pouca fibra | % dos acessos que não são fibra | 25% | base que ainda vai migrar de cabo, rádio ou xDSL |
| Crescimento | variação em 12 meses da mediana dos últimos 3 meses | 25% | demanda aquecida |
| Mercado pouco concentrado | HHI por município (inverso) | 20% | mais fácil de entrar sem enfrentar um dono local |

**Como é calculado** (`indice_oportunidade` em `app/calculos.py`; os pesos ficam só em `PESOS_OPORTUNIDADE`):

1. Cada critério vira uma nota de 0 a 100 pela **posição** do município entre os 78 (o pior vale 0, o melhor 100). Usei posição, e não mínimo-máximo, para que um município atípico (por exemplo +225% de crescimento) não comprima os demais.
2. O índice é a média das notas ponderada pelos pesos.
3. O mês é o último completo (setembro/2026); o crescimento usa a mediana de 3 meses para não confundir mês sem envio com perda de clientes.

**Top 5 (setembro/2026):** Vila Pavão (87), Ecoporanga (84), Governador Lindenberg (82), Rio Bananal (81) e Mantenópolis (77), todos no norte e noroeste do estado, com menos de 16 acessos por 100 habitantes. O top 20 está na aba [Onde expandir](https://fibrabi.streamlit.app/?aba=expandir), com tabela e mapa.

**Limitações** (é um indicador exploratório, **não é recomendação de investimento**):

- Não considera tamanho do mercado: o 1º colocado tem cerca de 600 acessos. Para decisão real, filtre por população ou receita potencial.
- Usa população, não domicílios: a Anatel conta acessos (contratos), que se comparam melhor com domicílios, mas a estimativa municipal de domicílios do IBGE não sai todo ano. Como o número de moradores por domicílio varia entre municípios, o ranking pode mudar com domicílios.
- Não inclui renda, custo de rede, relevo, backhaul nem planos das concorrentes.
- Crescimento alto em município pequeno pode ser uma empresa que passou a informar à Anatel, não clientes novos.
- Os pesos são escolhas minhas e estão num único lugar para quem quiser testar outros cenários.

![Painel: onde expandir](docs/capturas/streamlit-expandir.png)

## Consultas SQL

Em [`sql/`](sql/) estão 8 consultas de negócio sobre o modelo estrela, em DuckDB, cada uma começando com a pergunta que responde: evolução mensal e anual com acumulado do ano, participação de mercado com curva de Pareto, líder por município, concentração (HHI), avanço da fibra, penetração por quartil, empresas que mais ganharam e perderam e o ES comparado com as outras UFs. Usam CTEs e funções de janela (`LAG`, `RANK`, `ROW_NUMBER`, `NTILE`, somas acumuladas, `QUALIFY`). A lista pergunta por arquivo está em [`sql/README.md`](sql/README.md).

```bash
python -m etl.consultas     # roda todas e mostra as primeiras linhas
```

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

### Atualização automática

O workflow [`atualizar-dados.yml`](.github/workflows/atualizar-dados.yml) roda todo dia 8 (e sob demanda, em *Run workflow*): baixa o ZIP mais recente da Anatel e a população do IBGE, refaz a amostra do ES, roda pipeline, consultas SQL e testes e, **só se os dados mudaram**, commita `dados/amostra/` e os gráficos na `main` como `github-actions[bot]`, com a mensagem `dados: atualização mensal Anatel AAAA-MM`. O push faz o Streamlit Community Cloud republicar o painel.

- **O que é versionado:** só o recorte do ES (`dados/amostra/`, menos de 1 MB). Os brutos (cerca de 470 MB) são baixados a cada execução no runner e descartados. Os `.gz` são gravados com data fixa e fim de linha `\n`, para que o mesmo conteúdo gere os mesmos bytes e não haja commit sem dado novo.
- **Janela:** os 3 anos mais recentes do ZIP; quando a Anatel publicar o arquivo de 2027, a janela passa a 2025 a 2027 sozinha.
- **Valores fixos:** os testes marcados `referencia` (e os números deste README) são do arquivo de 02/12/2026. Depois de uma atualização eles são pulados, e o resto dos testes continua valendo. Limitação conhecida: o README não se atualiza sozinho; o painel sim.
- Limitação conhecida: o GitHub desativa agendamentos em repositórios sem atividade por 60 dias; nesse caso, reative em *Actions*.

Depois, monte o painel seguindo [`docs/montagem.md`](docs/montagem.md).

### Painel em Streamlit

Versão publicada: **[fibrabi.streamlit.app](https://fibrabi.streamlit.app)** (atualiza sozinha a cada push na `main`). Para rodar localmente:

```bash
streamlit run app/painel.py     # abre em http://localhost:8501
```

O painel monta o modelo direto da amostra versionada (não precisa rodar o `etl.modelo` antes) e tem as mesmas três páginas do Power BI, mais duas de análise:

- **Visão geral:** indicadores com variação e minigráfico, evolução mensal (total e fibra) e fibra do recorte comparada com a do Brasil.
- **Mercado e empresas:** participação das 10 maiores, porte das prestadoras, concentração do mercado (índice HHI) e evolução das 5 líderes.
- **Municípios e tecnologia:** mapa dos 78 municípios (cor por % de fibra, acessos por 100 habitantes ou velocidade média), meio de acesso, faixas de velocidade e ranking ordenável.
- **Principais achados:** os seis achados acima, com números recalculados em tempo real e uma recomendação cada.
- **Onde expandir:** índice de oportunidade por município, com mapa e top 20.

Filtros de mês, tipo de cliente e municípios (as duas abas de análise usam sempre o ES inteiro no último mês completo). Cada aba abre direto pelo link: `?aba=geral`, `?aba=mercado`, `?aba=mapa`, `?aba=achados` ou `?aba=expandir`. Os cálculos ficam em `app/calculos.py`, separados da interface, e os testes conferem que batem com os indicadores de referência abaixo. O visual segue uma escala fixa de espaçamento e tipografia (fonte Inter) e uma paleta curta: azul-marinho, verde-água para fibra e cinzas azulados.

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

`pytest` (19 testes) roda o ETL sobre a amostra versionada e verifica:

- chaves únicas em todas as dimensões e grão único na fato;
- nenhuma linha da fato sem dimensão correspondente;
- totais por mês do modelo iguais aos da origem;
- total do ES na fato igual ao agregado do Brasil por UF;
- calendário contínuo e limpeza (sem espaços, sem acessos zerados);
- indicadores do painel iguais aos de referência;
- todas as consultas SQL rodam, com as colunas esperadas, e batem com os cálculos em Python (HHI, penetração, totais, acumulado do ano);
- regras do índice de oportunidade com dados sintéticos: município com mais espaço vale 100, o saturado vale 0, pesos somam 1 e mudam o resultado como esperado.

O CI (`.github/workflows/ci.yml`) executa `ruff`, o pipeline, as consultas SQL e o `pytest` a cada push e pull request.

## Estrutura

```
etl/            baixar.py, extrair.py, modelo.py, analise.py, consultas.py (roda o SQL)
sql/            consultas de negócio em DuckDB, uma pergunta por arquivo
dados/amostra/  recorte do ES versionado (< 1 MB), atualizado todo mês pelo GitHub Actions
dados/modelo/   CSV do modelo estrela (gerado, não versionado)
powerbi/        consultas/*.pq (Power Query) e medidas.dax
app/            painel em Streamlit (painel.py) e cálculos testados (calculos.py)
docs/           montagem.md, gráficos e capturas do painel
tests/          testes do modelo, do painel, do SQL e do índice
.github/        CI e atualização mensal dos dados
```

## Capturas do painel

- Streamlit: [visão geral](docs/capturas/streamlit-geral.png), [mercado](docs/capturas/streamlit-mercado.png), [municípios](docs/capturas/streamlit-mapa.png), [principais achados](docs/capturas/streamlit-achados.png) e [onde expandir](docs/capturas/streamlit-expandir.png)
- Power BI: serão adicionadas em `docs/capturas/` quando o `.pbix` for montado.

## Próximos passos

- [x] Escolha da base pública, download e limpeza
- [x] Modelo em estrela (fatos e dimensões) e medidas DAX
- [x] Painel em Streamlit publicado no Streamlit Community Cloud, com mapa e capturas
- [x] Consultas SQL de negócio (DuckDB)
- [x] Principais achados com recomendações
- [x] Índice de oportunidade por município (onde expandir)
- [x] Atualização mensal automática dos dados
- [ ] Montar as 3 páginas do painel e publicar o `.pbix`
- [ ] Índice com domicílios e renda (Censo 2022 do IBGE) no lugar da população estimada

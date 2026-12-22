# Modelo de dados e medidas DAX

Detalhe do modelo estrela e das medidas do Power BI. Visão geral no [README](../README.md).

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


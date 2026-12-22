# Onde expandir: índice de oportunidade

Detalhe do índice mostrado na aba [Onde expandir](https://fibrabi.streamlit.app/?aba=expandir). Visão geral no [README](../README.md).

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

![Painel: onde expandir](capturas/streamlit-expandir.png)

## Gráficos estáticos

Gerados pelo `etl.analise` com os mesmos números do painel (e refeitos pela atualização mensal):

![Evolução dos acessos](grafico_evolucao.png)

| Participação por empresa | Maiores municípios |
|---|---|
| ![Participação](grafico_participacao.png) | ![Municípios](grafico_municipios.png) |

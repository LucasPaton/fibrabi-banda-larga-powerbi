# Montagem do painel no Power BI Desktop

O arquivo `.pbix` só pode ser criado no **Power BI Desktop** (Windows), que é um programa com interface gráfica.
Este guia leva de 1 a 2 horas e usa tudo que já está pronto no repositório: os CSV do modelo, as consultas M e as medidas DAX.

## 0. Preparar os dados

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python -m etl.modelo      # usa a amostra versionada, não precisa baixar nada
python -m etl.analise     # imprime os indicadores para você conferir o painel depois
```

Isso cria os CSV em `dados/modelo/`. (Para atualizar os dados com a Anatel, rode antes `python -m etl.baixar` e `python -m etl.extrair`.)

## 1. Importar as tabelas (Power Query)

1. Abra o Power BI Desktop e escolha **Página Inicial > Transformar dados** (abre o Editor do Power Query).
2. Crie o parâmetro: **Gerenciar Parâmetros > Novo Parâmetro**. Nome `PastaModelo`, tipo `Texto`, valor com o caminho completo da pasta `dados\modelo\`, **terminando com `\`**. Exemplo: `C:\Users\voce\PROJETOS\painel-powerbi-dados-publicos\dados\modelo\`.
3. Para cada arquivo de `powerbi/consultas/*.pq` (menos `parametros.pq`): **Nova Fonte > Consulta em Branco > Editor Avançado**, apague o conteúdo, cole o texto do arquivo e clique em **Concluído**. Renomeie a consulta com o nome do arquivo (por exemplo `fato_acessos`).
4. Confira se todas as 8 consultas carregam sem erro e clique em **Fechar e Aplicar**.

Tabelas esperadas: `fato_acessos`, `fato_brasil_uf`, `dim_calendario`, `dim_municipio`, `dim_empresa`, `dim_tecnologia`, `dim_faixa_velocidade`, `dim_perfil`.

## 2. Modelo e relacionamentos

Abra a **Exibição de Modelo** e crie os relacionamentos (arraste a coluna da fato sobre a coluna da dimensão). Todos são **muitos para um**, filtro em **uma direção** (da dimensão para a fato).

```mermaid
erDiagram
    dim_calendario ||--o{ fato_acessos : "data = data_mes"
    dim_calendario ||--o{ fato_brasil_uf : "data = data_mes"
    dim_municipio ||--o{ fato_acessos : "codigo_ibge"
    dim_empresa ||--o{ fato_acessos : "cnpj"
    dim_tecnologia ||--o{ fato_acessos : "id_tecnologia"
    dim_faixa_velocidade ||--o{ fato_acessos : "id_faixa"
    dim_perfil ||--o{ fato_acessos : "id_perfil"
    fato_acessos {
        date data_mes
        text codigo_ibge
        text cnpj
        int id_tecnologia
        int id_faixa
        int id_perfil
        int acessos
        number acessos_x_mbps
    }
    fato_brasil_uf {
        date data_mes
        text uf
        int acessos
        int acessos_fibra
    }
```

| Da (muitos) | Para (um) |
|---|---|
| `fato_acessos[data_mes]` | `dim_calendario[data]` |
| `fato_brasil_uf[data_mes]` | `dim_calendario[data]` |
| `fato_acessos[codigo_ibge]` | `dim_municipio[codigo_ibge]` |
| `fato_acessos[cnpj]` | `dim_empresa[cnpj]` |
| `fato_acessos[id_tecnologia]` | `dim_tecnologia[id_tecnologia]` |
| `fato_acessos[id_faixa]` | `dim_faixa_velocidade[id_faixa]` |
| `fato_acessos[id_perfil]` | `dim_perfil[id_perfil]` |

Ajustes finais no modelo:

- Em `dim_calendario`: **Ferramentas de tabela > Marcar como tabela de datas**, coluna `data`.
- **Classificar por coluna** (Ferramentas de coluna): `mes_nome` por `mes_num`; `mes_abrev` por `mes_num`; `ano_mes` por `ano_mes_ordem`; `faixa_velocidade` por `ordem`.
- Oculte as colunas de chave (`id_*`, `cnpj`, `codigo_ibge` na fato) e `acessos`/`acessos_x_mbps` da fato, para que só as medidas apareçam nos visuais.
- Resumo `Não resumir` nos campos numéricos das dimensões (`populacao`, `ano`, `mes_num` etc.), para o Power BI não tentar somá-los.

> Por que `fato_brasil_uf` só liga ao calendário: ela guarda o total de cada UF no mês e serve para comparar o ES com o Brasil. Por isso as medidas da seção 6 do DAX ignoram os filtros de empresa, município e tecnologia.

## 3. Criar as medidas DAX

1. Crie uma tabela vazia para guardar as medidas: **Inserir dados**, nome `_Medidas`, confirme.
2. Em `powerbi/medidas.dax`, cada bloco (do nome até a próxima linha em branco) é uma medida. Selecione `_Medidas`, clique em **Nova medida**, cole o bloco e confirme. Repita para todas.
3. Formatos (aba **Ferramentas de medida**): contagens com separador de milhar e 0 casa; as medidas terminadas em `%` como porcentagem com 1 casa; `Velocidade Média Ponderada (Mbps)` e `Acessos por 100 Habitantes` com 1 casa.
4. **Importante:** `[Acessos]` é um estoque e sempre mostra o último mês do filtro (veja o comentário no topo do arquivo). Não use a soma direta de `fato_acessos[acessos]` nos visuais.

## 4. Páginas do painel

**Paleta:** azul escuro `#1F4E79` (destaque e título), verde `#2A9D8F` (fibra e valores positivos), cinza azulado `#8D99AE` (demais categorias), vermelho `#C8553D` (valores negativos), fundo `#F5F7FA` com cartões brancos. Fonte Segoe UI. Tema: **Exibir > Temas > Personalizar tema atual**.

Em todas as páginas: um segmentador de **Ano** e outro de **Mês** (`dim_calendario[ano]`, `[mes_nome]`) no topo, e o cartão `Alerta Mês Incompleto` em letras pequenas vermelhas. Sem filtro de mês, os cartões mostram o último mês disponível.

### Página 1: Visão geral

| Visual | Campos | Observação |
|---|---|---|
| Cartão | `Acessos` | com legenda `Mês de Referência` |
| Cartão | `Variação Mês a Mês %` | formatação condicional: verde positivo, vermelho negativo |
| Cartão | `Variação Ano a Ano %` | idem |
| Cartão | `Fibra %` | |
| Cartão | `Velocidade Média Ponderada (Mbps)` | |
| Cartão | `Acessos por 100 Habitantes` | |
| Gráfico de linhas | Eixo `dim_calendario[ano_mes]`; valores `Acessos` e `Acessos Fibra` | série da fibra em verde |
| Colunas | Eixo `ano_mes`; valores `Adições Líquidas Mês` | mostra o crescimento mensal |
| Cartão | `Participação do ES no Brasil %` | |

Layout: faixa de 6 cartões no topo, o gráfico de linhas ocupando a largura inteira no meio e as colunas de adições líquidas abaixo.

### Página 2: Mercado e empresas

| Visual | Campos | Observação |
|---|---|---|
| Barras horizontais | Eixo `dim_empresa[empresa]`; valores `Acessos` | filtro de visual **Top 10** por `Acessos` |
| Rosca ou barras 100% | `dim_empresa[empresa]` (top 7) e `Participação de Mercado %` | agrupe o resto em "Demais" pelo filtro Top N |
| Matriz | Linhas `empresa`; colunas `dim_calendario[ano]`; valores `Acessos`, `Variação Ano a Ano %`, `Ranking Empresas` | |
| Linhas | Eixo `ano_mes`; legenda `empresa` (Top 5); valores `Participação de Mercado %` | evolução da disputa |
| Cartões | `Empresa Líder`, `Participação da Empresa Líder %`, `Empresas Informantes` | |
| Segmentadores | `dim_empresa[porte]`, `dim_perfil[tipo_pessoa]`, `dim_perfil[tipo_produto]` | marque `INTERNET` para ver só o acesso à internet |

> Quase metade das empresas do ES é de pequeno porte. Mostre o filtro de `porte` com destaque: é uma das conclusões do painel.

### Página 3: Municípios e tecnologia

| Visual | Campos | Observação |
|---|---|---|
| Mapa de árvore ou barras | `dim_municipio[municipio]`; valores `Acessos` | Top 15 |
| Tabela | `municipio`, `populacao`, `Acessos`, `Acessos por 100 Habitantes`, `Fibra %`, `Ranking Municípios` | barras de dados em `Acessos por 100 Habitantes` |
| Rosca | `dim_tecnologia[meio_acesso]`; valores `Acessos` | Fibra, Rádio, Cabo coaxial etc. |
| Colunas empilhadas 100% | Eixo `ano_mes`; legenda `dim_faixa_velocidade[faixa_velocidade]`; valores `Acessos` | mostra a migração para faixas altas |
| Barras | Eixo `dim_tecnologia[tecnologia]`; valores `Acessos` | FTTH, Ethernet, HFC... |
| Segmentadores | `dim_municipio[microrregiao]`, `dim_municipio[mesorregiao]` | |

Dica: ative **Detalhamento (drill through)** de município para a página de empresas, para ver quem atende cada cidade.

## 5. Conferir com o script de análise

Selecione o último mês (ou deixe sem filtro) e compare com `python -m etl.analise`: total de acessos, variação mês a mês e ano a ano, `Fibra %`, velocidade média e acessos por 100 habitantes devem bater. As medidas DAX e o script usam o mesmo recorte (ES, todos os perfis).

Os números atuais de referência estão no README. Se alguma medida divergir, confira primeiro os relacionamentos e se `dim_calendario[data]` está marcada como tabela de datas.

## 6. Salvar e documentar

1. Salve como `powerbi/painel-banda-larga-es.pbix` (o arquivo fica em poucos MB e pode ser versionado).
2. Capturas de tela: em cada página, **Arquivo > Exportar > PDF** ou a ferramenta de recorte, salvando em `docs/capturas/` com os nomes `pagina-1-visao-geral.png`, `pagina-2-mercado.png` e `pagina-3-municipios.png`.
3. No README, troque a seção "Capturas do painel" pelas imagens e marque o item no roteiro.

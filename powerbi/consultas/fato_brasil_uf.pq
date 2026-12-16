// fato_brasil_uf
// Contexto nacional: acessos por UF e mês (para a participação do ES no Brasil).
// Depende do parâmetro PastaModelo (veja parametros.pq).
let
    Origem = Csv.Document(
        File.Contents(PastaModelo & "fato_brasil_uf.csv"),
        [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]
    ),
    Cabecalho = Table.PromoteHeaders(Origem, [PromoteAllScalars = true]),
    // A cultura "en-US" garante que o ponto seja lido como decimal e a data como AAAA-MM-DD.
    Tipos = Table.TransformColumnTypes(
        Cabecalho,
        {{"data_mes", type date}, {"uf", type text}, {"acessos", Int64.Type}, {"acessos_fibra", Int64.Type}},
        "en-US"
    )
in
    Tipos

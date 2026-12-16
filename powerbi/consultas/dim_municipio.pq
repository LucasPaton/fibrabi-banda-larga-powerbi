// dim_municipio
// Municípios do ES (IBGE) com a população estimada.
// Depende do parâmetro PastaModelo (veja parametros.pq).
let
    Origem = Csv.Document(
        File.Contents(PastaModelo & "dim_municipio.csv"),
        [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]
    ),
    Cabecalho = Table.PromoteHeaders(Origem, [PromoteAllScalars = true]),
    // A cultura "en-US" garante que o ponto seja lido como decimal e a data como AAAA-MM-DD.
    Tipos = Table.TransformColumnTypes(
        Cabecalho,
        {{"codigo_ibge", type text}, {"municipio", type text}, {"microrregiao", type text}, {"mesorregiao", type text}, {"populacao", Int64.Type}, {"ano_populacao", Int64.Type}},
        "en-US"
    )
in
    Tipos

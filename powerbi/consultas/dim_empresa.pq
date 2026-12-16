// dim_empresa
// Prestadoras (uma linha por CNPJ). O nome e o grupo são os do mês mais recente.
// Depende do parâmetro PastaModelo (veja parametros.pq).
let
    Origem = Csv.Document(
        File.Contents(PastaModelo & "dim_empresa.csv"),
        [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]
    ),
    Cabecalho = Table.PromoteHeaders(Origem, [PromoteAllScalars = true]),
    // A cultura "en-US" garante que o ponto seja lido como decimal e a data como AAAA-MM-DD.
    Tipos = Table.TransformColumnTypes(
        Cabecalho,
        {{"cnpj", type text}, {"empresa", type text}, {"grupo_economico", type text}, {"porte", type text}},
        "en-US"
    )
in
    Tipos

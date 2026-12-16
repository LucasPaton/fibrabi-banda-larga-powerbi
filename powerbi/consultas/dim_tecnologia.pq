// dim_tecnologia
// Tecnologia + meio de acesso. eh_fibra = 1 quando o meio de acesso é fibra.
// Depende do parâmetro PastaModelo (veja parametros.pq).
let
    Origem = Csv.Document(
        File.Contents(PastaModelo & "dim_tecnologia.csv"),
        [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]
    ),
    Cabecalho = Table.PromoteHeaders(Origem, [PromoteAllScalars = true]),
    // A cultura "en-US" garante que o ponto seja lido como decimal e a data como AAAA-MM-DD.
    Tipos = Table.TransformColumnTypes(
        Cabecalho,
        {{"id_tecnologia", Int64.Type}, {"tecnologia", type text}, {"meio_acesso", type text}, {"eh_fibra", Int64.Type}},
        "en-US"
    )
in
    Tipos

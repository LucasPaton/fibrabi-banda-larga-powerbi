// dim_perfil
// Perfil do acesso: pessoa física/jurídica e tipo de produto (INTERNET, LINHA_DEDICADA...).
// Depende do parâmetro PastaModelo (veja parametros.pq).
let
    Origem = Csv.Document(
        File.Contents(PastaModelo & "dim_perfil.csv"),
        [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]
    ),
    Cabecalho = Table.PromoteHeaders(Origem, [PromoteAllScalars = true]),
    // A cultura "en-US" garante que o ponto seja lido como decimal e a data como AAAA-MM-DD.
    Tipos = Table.TransformColumnTypes(
        Cabecalho,
        {{"id_perfil", Int64.Type}, {"tipo_pessoa", type text}, {"tipo_produto", type text}},
        "en-US"
    )
in
    Tipos

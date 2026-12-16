// dim_faixa_velocidade
// Faixas de velocidade da Anatel. Use [ordem] para ordenar a coluna faixa_velocidade.
// Depende do parâmetro PastaModelo (veja parametros.pq).
let
    Origem = Csv.Document(
        File.Contents(PastaModelo & "dim_faixa_velocidade.csv"),
        [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]
    ),
    Cabecalho = Table.PromoteHeaders(Origem, [PromoteAllScalars = true]),
    // A cultura "en-US" garante que o ponto seja lido como decimal e a data como AAAA-MM-DD.
    Tipos = Table.TransformColumnTypes(
        Cabecalho,
        {{"id_faixa", Int64.Type}, {"faixa_velocidade", type text}, {"ordem", Int64.Type}},
        "en-US"
    )
in
    Tipos

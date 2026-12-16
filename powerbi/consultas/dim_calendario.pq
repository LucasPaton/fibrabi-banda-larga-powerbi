// dim_calendario
// Calendário diário gerado pelo ETL (tabela de datas). Marque a coluna [data] como tabela de datas.
// Depende do parâmetro PastaModelo (veja parametros.pq).
let
    Origem = Csv.Document(
        File.Contents(PastaModelo & "dim_calendario.csv"),
        [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]
    ),
    Cabecalho = Table.PromoteHeaders(Origem, [PromoteAllScalars = true]),
    // A cultura "en-US" garante que o ponto seja lido como decimal e a data como AAAA-MM-DD.
    Tipos = Table.TransformColumnTypes(
        Cabecalho,
        {{"data", type date}, {"data_mes", type date}, {"ano", Int64.Type}, {"trimestre", Int64.Type}, {"mes_num", Int64.Type}, {"mes_nome", type text}, {"mes_abrev", type text}, {"ano_mes", type text}, {"ano_mes_ordem", Int64.Type}},
        "en-US"
    )
in
    Tipos

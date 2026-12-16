// fato_acessos
// Fato principal: acessos de banda larga fixa no ES por mês, município, empresa, tecnologia, faixa e perfil.
// acessos_x_mbps = acessos multiplicados pela velocidade (Mbps); serve para a média ponderada.
// Depende do parâmetro PastaModelo (veja parametros.pq).
let
    Origem = Csv.Document(
        File.Contents(PastaModelo & "fato_acessos.csv"),
        [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]
    ),
    Cabecalho = Table.PromoteHeaders(Origem, [PromoteAllScalars = true]),
    // A cultura "en-US" garante que o ponto seja lido como decimal e a data como AAAA-MM-DD.
    Tipos = Table.TransformColumnTypes(
        Cabecalho,
        {{"data_mes", type date}, {"codigo_ibge", type text}, {"cnpj", type text}, {"id_tecnologia", Int64.Type}, {"id_faixa", Int64.Type}, {"id_perfil", Int64.Type}, {"acessos", Int64.Type}, {"acessos_x_mbps", type number}},
        "en-US"
    )
in
    Tipos

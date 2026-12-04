## MODIFIED Requirements

### Requirement: Critérios declarados com destino
Cada linha de `[[criterios]]` SHALL ter:
- `ids`, uma lista de `CEn`;
- `rotulo`;
- `destino`, que é `consulta`, `ancora`, `interface`, `local`, `variante`, `aproximado`,
  `dispensado` ou `nao`;
- `como`.

O destino `consulta` e o destino `variante` SHALL ter `clausula`, que é a sintaxe literal do
filtro, sem conector na borda: o `AND` que a liga ao bloco é posto pela composição. A
`clausula` de destino `consulta` é a única fonte dos filtros dos blocos de expressão.

O destino `local` SHALL valer só para critério da dimensão do recorte temporal do protocolo
(`[conferencia] dimensao_recorte`): o recorte se aplica pelo ano do registro exportado, e o
procedimento gerado o apresenta como aplicado localmente.

#### Scenario: Filtro sem cláusula
- **WHEN** o critério CE1 da WoS tem `destino = "consulta"` sem `clausula`
- **THEN** a leitura da WoS reprova, nomeando CE1 e `clausula`

#### Scenario: Cláusula com conector na borda
- **WHEN** a `clausula` de um critério começa ou termina com `AND`, `OR` ou `NOT`
- **THEN** a leitura da base reprova, nomeando o critério e `clausula`

#### Scenario: Recorte local declarado
- **WHEN** a fonte da ERIC declara CE1 e CE2 com `destino = "local"`
- **THEN** a leitura aceita, e a §2 do procedimento gerado diz que o critério se aplica
  localmente, pelo ano do registro exportado

#### Scenario: Recorte local fora do intervalo temporal
- **WHEN** a fonte de uma base declara o critério de idioma com `destino = "local"`
- **THEN** a leitura da base reprova, nomeando o critério e dizendo que `local` vale só para
  o critério de intervalo temporal

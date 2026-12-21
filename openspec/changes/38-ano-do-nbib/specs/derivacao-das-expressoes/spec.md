## MODIFIED Requirements

### Requirement: Leitura MEDLINE da exportação do ERIC
O arquivo de exportação com extensão `.nbib` SHALL ser lido no formato MEDLINE: cada linha
traz uma tag de duas a quatro letras, um hífen e o valor; a linha indentada continua o valor
da tag anterior, unida com espaço; o registro começa em `OWN` ou depois de linha em branco, e
o arquivo com quebra CRLF se lê como o com LF. O registro sem título MUST NOT ser contado.
Cada tag SHALL alimentar o campo que os demais leitores alimentam:

| Tag | Campo |
| --- | --- |
| `TI` | título |
| `AB` | resumo |
| `OT` | palavras-chave, um valor por tag |
| `AU` | autores |
| `DP` | ano: o último número de quatro dígitos entre 1900 e 2099 do valor; sem ele, vazio |
| `JT` | veículo |
| `AID` | DOI, sem prefixo de URL; o valor que não é DOI não conta |
| `OID` | identificador da base |
| `LA` | idioma |
| `PT` | tipo documental, na forma canônica |

O tipo documental SHALL ser `JOUR` quando algum `PT` do registro é `Journal Articles`; senão,
o do primeiro `PT` reconhecido: `Speeches/Meeting Papers` e `Collected Works - Proceedings`
como `CPAPER`, `Books` como `BOOK`, `Dissertations/Theses` (com ou sem complemento) como
`THES` e `Reports` (com ou sem complemento) como `RPRT`. Sem `PT` reconhecido, o tipo fica
vazio. `buscas importar` SHALL conferir o retorno declarado contra os registros lidos do
`.nbib` como contra qualquer outra exportação.

#### Scenario: Registro do ERIC
- **WHEN** um `.nbib` com quebra CRLF traz um registro com `TI`, dez `OT`, `DP  - 2023`,
  `AID  - http://dx.doi.org/10.1080/10494820.2022.2039947`, `OID  - EJ1406645`, `PT  - Journal Articles`
  e `PT  - Reports - Research`
- **THEN** o registro sai com o título, dez palavras-chave separadas, ano `2023`, DOI
  `10.1080/10494820.2022.2039947`, identificador `EJ1406645` e tipo `JOUR`

#### Scenario: Relatório sem artigo
- **WHEN** um registro traz só `PT  - Reports - Descriptive`
- **THEN** o tipo é `RPRT`

#### Scenario: Valor continuado
- **WHEN** o `AB` de um registro continua em linha indentada
- **THEN** o resumo é a união das duas linhas, com espaço

#### Scenario: Importação conferida
- **WHEN** `buscas importar --base eric --expressao EB4 --arquivo eric_4b.nbib --retorno 62`
  é executado sobre um `.nbib` com 62 registros
- **THEN** a conferência do retorno aprova, como com a mesma exportação em RIS

#### Scenario: Ano depois do número do artigo
- **WHEN** o `DP` de um registro é `e12809 2024`, e o de outro é `Article 1263006 2017`
- **THEN** os anos são `2024` e `2017`

#### Scenario: Data sem ano
- **WHEN** o `DP` de um registro é `0`
- **THEN** o ano fica vazio

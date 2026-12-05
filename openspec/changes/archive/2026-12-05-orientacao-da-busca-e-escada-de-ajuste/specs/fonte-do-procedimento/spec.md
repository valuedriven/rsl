## MODIFIED Requirements

### Requirement: Fragmentos de prosa com nome fixo
A tabela `[prosa]` da fonte SHALL admitir só os campos de texto que a gramática declara,
cada um em markdown, em texto de várias linhas:
- `notas_sintaxe`;
- `estrategia_de_proximidade`;
- `como_executar`, obrigatório;
- `notas_execucao`;
- `notas_sementes`.

Campo de nome desconhecido em `[prosa]`, ou a falta de `como_executar`, MUST reprovar a base
com PROTOCOLO_ILEGIVEL, nomeando o campo e os nomes admitidos. O campo `variantes` SHALL
reprovar como retirado, dizendo que as variantes se declaram em `[[variantes]]`.

#### Scenario: Fragmento com nome errado
- **WHEN** a fonte da BRAPCI traz `[prosa] variante`
- **THEN** a leitura da BRAPCI reprova, nomeando o campo e os nomes admitidos

#### Scenario: Variantes em prosa
- **WHEN** a fonte da WoS ainda traz `[prosa] variantes`
- **THEN** a leitura da WoS reprova, dizendo que o campo foi retirado e que as variantes vão
  a `[[variantes]]`

### Requirement: Fragmento não quebra o esqueleto
Os casos abaixo MUST reprovar a base com PROTOCOLO_ILEGIVEL, nomeando o campo de `[prosa]` ou
a variante, e a linha dentro dele:
- título de qualquer nível em qualquer campo de `[prosa]` ou na `forma` de uma variante;
- a linha `- Execução:` em qualquer campo de `[prosa]` ou na `forma` de uma variante.

#### Scenario: Título que quebraria o esqueleto
- **WHEN** `[prosa] como_executar` da Scopus traz `## Passos`
- **THEN** a leitura da Scopus reprova, nomeando o campo e a linha

#### Scenario: Título na forma da variante
- **WHEN** a `forma` de uma variante da ERIC traz `#### Camada 3`
- **THEN** a leitura da ERIC reprova, nomeando a variante e a linha, porque o título da
  variante é gerado

## ADDED Requirements

### Requirement: Variantes estruturadas
O `estrategia.toml` SHALL poder declarar `[[variantes]]`, cada uma com `titulo` único na base,
`classe` (`contingencia`, `revocacao`, `precisao` ou `medicao`), `degrau` (exigido em
`revocacao` e `precisao`, proibido nas demais), `disparo`, `nota_disparo` opcional e `forma`
em markdown, que pode trazer bloco de código com a consulta literal. Violação MUST reprovar a
base com PROTOCOLO_ILEGIVEL, nomeando a variante e o campo.

#### Scenario: Contingência sem degrau
- **WHEN** a WoS declara a variante "Fracionamento do intervalo temporal" com `classe =
  "contingencia"` e `disparo = "teto_retorno"`, sem `degrau`
- **THEN** a leitura aceita

### Requirement: Degrau e disparo coerentes com a escada
O `degrau` SHALL ser da escada do protocolo e da classe da variante; mais de uma variante no
mesmo degrau é admitida, e o `NOT` é admitido como qualquer degrau. O `disparo` SHALL ser da
classe: `recusa_interface` ou `teto_retorno` em `contingencia`; `recuperacao_sementes` ou
`anatomia_da_perda` em `revocacao`; `volume` em `precisao`; `medicao` em `medicao`. Violação
MUST reprovar com PROTOCOLO_ILEGIVEL, nomeando a variante e os valores admitidos.

#### Scenario: Degrau inexistente
- **WHEN** uma variante da Scopus declara `classe = "precisao"` e `degrau = "P9"`, e a escada
  vai até `P4`
- **THEN** a leitura da Scopus reprova, nomeando a variante, o degrau e os degraus admitidos

#### Scenario: Disparo incoerente com a classe
- **WHEN** uma variante declara `classe = "precisao"` e `disparo = "recuperacao_sementes"`
- **THEN** a leitura reprova, nomeando a variante e os disparos admitidos para a classe

#### Scenario: Duas variantes no mesmo degrau
- **WHEN** a ERIC declara duas variantes de classe `revocacao` no degrau `R3`, com títulos
  distintos
- **THEN** a leitura aceita

### Requirement: Degrau sustentado pela sintaxe da base
O degrau cuja categoria de sintaxe não tem, na base, elemento com situação diferente de
`inexistente` MUST reprovar a base com PROTOCOLO_ILEGIVEL, nomeando o degrau e a categoria.

#### Scenario: Degrau sem sintaxe na base
- **WHEN** a BRAPCI declara uma variante no degrau de restrição por categoria, e o seu
  `adaptador.toml` não tem elemento dessa categoria com situação diferente de `inexistente`
- **THEN** a leitura da BRAPCI reprova, nomeando o degrau e a categoria

## ADDED Requirements

### Requirement: Classe obrigatória das expressões
Cada expressão de `[protocolo] expressoes` SHALL trazer `classe`, com o valor `geral` ou
`complementar`. Expressão sem `classe`, ou com valor fora desse domínio, MUST reprovar a leitura
com PROTOCOLO_ILEGIVEL, nomeando a expressão e o domínio. `projeto mostrar --gramatica` SHALL
exibir o campo e o seu domínio no grupo de `[protocolo] expressoes`.

#### Scenario: Expressão sem classe
- **WHEN** uma expressão de `[protocolo] expressoes` não traz `classe`
- **THEN** a leitura reprova, nomeando a expressão e os valores `geral` e `complementar`

#### Scenario: Classe fora do domínio
- **WHEN** uma expressão traz `classe = "controle"`
- **THEN** a leitura reprova, nomeando a expressão, o valor e o domínio

## MODIFIED Requirements

### Requirement: Prosa do protocolo é texto humano
Os campos de texto declarados como prosa na gramática (explicação da estrutura da questão,
notas operacionais das expressões, ordem e via das bases, acervos, regras do conjunto-semente,
ordem e regra de decisão da escada, orientação de extração) SHALL ser lidos como texto. O
leitor MUST NOT extrair deles parâmetro, salvo a conferência de que os trechos que aplicam os
parâmetros de qualidade citam o parâmetro pelo nome, sem repetir o valor. Campo de prosa
opcional ausente MUST NOT reprovar.

#### Scenario: Notas operacionais com percentual
- **WHEN** a nota operacional da expressão geral traz "15%"
- **THEN** nenhum parâmetro é lido da nota, e a conferência dos trechos que remetem aos
  parâmetros reprova, como hoje

#### Scenario: Sem notas operacionais
- **WHEN** `[protocolo] expressoes` não traz notas operacionais
- **THEN** a leitura aprova

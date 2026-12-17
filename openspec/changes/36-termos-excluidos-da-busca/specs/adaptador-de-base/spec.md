## ADDED Requirements

### Requirement: Negação é capacidade declarada
A negação SHALL ser capacidade do adaptador, como as demais (requisito "Adaptador aplica
capacidades declaradas"). A estratégia da base SHALL declarar a sua forma em
`[composicao] negacao`: o operador (`AND NOT`, `NOT` ou o prefixo `-`), o campo e a forma do
campo, com os valores admitidos para as facetas. A situação SHALL vir do `[[sintaxe]]` de
categoria `negacao` do adaptador: oficial, medida por sondagem ou não verificada. A tabela de
capacidades do procedimento SHALL trazer a linha `negacao`, com estado, elemento e sondagem.
Operador fora do domínio reprova a leitura com PROTOCOLO_ILEGIVEL, nomeando a base e o valor.

#### Scenario: Negação oficial da Scopus
- **WHEN** a Scopus declara `[[sintaxe]]` de categoria `negacao` com `situacao = "oficial"` e
  `[composicao] negacao` com operador `AND NOT` e campo `TITLE-ABS-KEY`
- **THEN** a capacidade `negacao` fica documentada, com o elemento declarado

#### Scenario: Negação sem verificação
- **WHEN** o ERIC declara a negação com prefixo `-` e o `[[sintaxe]]` dela não tem fonte
  oficial nem sondagem
- **THEN** a capacidade `negacao` do ERIC fica não verificada

#### Scenario: Operador fora do domínio
- **WHEN** a estratégia declara `negacao` com operador `EXCEPT`
- **THEN** a leitura reprova com PROTOCOLO_ILEGIVEL, nomeando a base e `EXCEPT`

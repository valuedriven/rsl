# Spec Delta

## MODIFIED Requirements

### Requirement: Nenhum artefato fica invisível
A lista de artefatos SHALL ser derivada das chaves de `[documentos]`, `[dados]`, `[analise]` e
`[saidas]`, com os templates expandidos. Chave nova MUST aparecer no panorama ou ser
declarada como não exibida, com a razão. O autoteste MUST acrescentar uma chave e exigir que o
panorama a relacione ou reprove.

#### Scenario: Chave nova
- **WHEN** uma chave nova entra em `[documentos]` e o panorama não a exibe
- **THEN** o autoteste reprova, e o pesquisador a inclui ou declara a razão de não exibir

#### Scenario: Template expandido
- **WHEN** a configuração declara `buscas = "buscas/{sigla}"`
- **THEN** o panorama lista, por base da tabela do protocolo, os quatro arquivos da pasta
  da base

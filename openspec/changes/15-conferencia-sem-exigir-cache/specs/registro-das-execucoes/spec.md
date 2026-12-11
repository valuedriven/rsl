# Spec Delta

## Purpose

Manter a conferência do registro presa ao que o registro declara, e deixar a presença da cópia
no cache para a leitura, que a recupera do Zotero quando falta.

## ADDED Requirements

### Requirement: A conferência não exige o cache da exportação
`buscas validar` SHALL NOT reprovar uma execução não vazia só porque a exportação não está no
cache: o `identificador` e a `colecao_zotero` registrados são a via de recuperação da leitura.
A execução com registros e `colecao_zotero` vazio, ou sem `identificador`, MUST reprovar. A
leitura sem cache SHALL baixar a cópia do Zotero e calcular; sem acesso ao Zotero, SHALL sair
com DADOS, nomeando a execução e a obtenção, sem calcular.

#### Scenario: Cache ausente não reprova a conferência
- **WHEN** uma execução não vazia tem `identificador` e `colecao_zotero`, e nenhuma cópia dela
  está no cache
- **THEN** `buscas validar` não a reprova por isso

#### Scenario: Leitura sem cache e sem Zotero
- **WHEN** uma análise precisa de uma execução cujo cache não existe e o Zotero não responde
- **THEN** a análise sai com DADOS, nomeia a execução e a obtenção, e nenhum cálculo é feito

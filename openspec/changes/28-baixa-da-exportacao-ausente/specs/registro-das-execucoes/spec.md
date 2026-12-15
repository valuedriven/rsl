## MODIFIED Requirements

### Requirement: A conferência não exige o cache da exportação
`buscas validar` SHALL NOT reprovar uma execução não vazia só porque a exportação não está no
cache: o `identificador` e a `colecao_zotero` registrados são a via de recuperação da leitura.
A execução com registros e `colecao_zotero` vazio, ou sem `identificador`, MUST reprovar. A
leitura sem cache, nos comandos que conferem as cópias de execução, SHALL baixar a cópia do
Zotero e calcular; sem resposta do Zotero, SHALL prosseguir com o que houver e registrar a
exportação como defasagem, nomeando a execução e a obtenção, pela exigência "Exportação
ausente é defasagem, nunca DADOS" de `vigencia-das-execucoes`.

#### Scenario: Cache ausente não reprova a conferência
- **WHEN** uma execução não vazia tem `identificador` e `colecao_zotero`, e nenhuma cópia dela
  está no cache
- **THEN** `buscas validar` não a reprova por isso

#### Scenario: Leitura sem cache e sem Zotero
- **WHEN** uma análise precisa de uma execução cujo cache não existe e o Zotero não responde
- **THEN** a análise prossegue sem os registros dessa execução, registra a defasagem nomeando
  a execução e a obtenção, e não sai com DADOS por isso

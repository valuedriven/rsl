## MODIFIED Requirements

### Requirement: Cópia das sementes renovada pelas análises
O subcomando que lê exportações de execução e usa sementes SHALL conferir a cópia em
`[temporarios] zotero` com a coleção de sementes, pelo marcador de atualização, e baixá-la de novo
quando estiver desatualizada ou com `--force`. A cópia é a mesma que a etapa de cópia de
`sementes sincronizar --gravar` produz. Os demais subcomandos que usam sementes SHALL ler os
dados do Zotero da cópia; ausente a cópia, SHALL obtê-la do Zotero pela via de `[zotero] acesso`
e gravá-la com o marcador. Falhando o acesso com a cópia ausente, o subcomando MUST sair com
FONTE_EXTERNA, nomeando a via e a coleção. Todos SHALL imprimir a data e hora da cópia lida.

#### Scenario: Sem rede
- **WHEN** se executa `documentos validar` sem acesso à rede e com a cópia presente
- **THEN** o comando termina normalmente e informa a data da cópia usada

#### Scenario: Cópia ausente
- **WHEN** o arquivo de `[temporarios] zotero` não existe e se executa um subcomando que não lê
  exportações de execução, com o Zotero disponível
- **THEN** a cópia é obtida pela via configurada, gravada com o marcador, e o subcomando segue
  e informa a data da cópia

#### Scenario: Cópia ausente e Zotero indisponível
- **WHEN** o arquivo de `[temporarios] zotero` não existe, o Zotero não responde e se executa
  um subcomando que não lê exportações de execução
- **THEN** o subcomando sai com FONTE_EXTERNA, nomeando a via e a coleção, nada é calculado, e
  nenhuma cópia parcial é gravada

#### Scenario: Recuperação com cópia renovada
- **WHEN** o título de uma semente mudou no Zotero depois da última cópia e se executa
  `recuperacao medir`
- **THEN** a cópia é baixada de novo antes da medição, que usa o título atual

## MODIFIED Requirements

### Requirement: Contrato do guia de procedimentos na gramática
`gramatica mostrar` SHALL exibir, num grupo próprio, o contrato de forma do guia de
procedimentos que o catálogo lê: título de módulo, de etapa e de passo, os rótulos dos
subitens, o item aninhado sob rótulo, a marca de adaptação e os marcadores do bloco gerado.
O guia MUST NOT repetir esse contrato em prosa: remete ao subcomando.

#### Scenario: Grupo do guia
- **WHEN** se executa `rsl gramatica mostrar`
- **THEN** a saída traz o grupo do guia, com `## M<n> — `, `### E<n> — `, os rótulos
  `Fonte`, `Fontes`, `Script`, `Scripts`, `Skill`, `Skills`, `Apoio` e `Ordem`, o item
  aninhado `    - <item>` e os dois marcadores do bloco gerado

#### Scenario: Rótulo novo no leitor
- **WHEN** uma change acrescenta um rótulo de subitem ao leitor do guia
- **THEN** `rsl gramatica mostrar` passa a exibi-lo, sem edição do guia

## ADDED Requirements

### Requirement: Subitem de script em uma linha
No guia, o subitem `Script:` ou `Script principal:` de um passo SHALL ocupar uma só linha,
sem linha de continuação. A conferência do catálogo MUST reprovar com REPROVADO o subitem
de script com linha de continuação, nomeando o passo e o comando citado, sem interromper as
demais conferências. Os subitens `Fonte`, `Ordem`, `Skill`, `Skill principal` e `Apoio` continuam
admitindo linha de continuação. `documentos gramatica` SHALL declarar a restrição na
descrição dos dois rótulos de script.

#### Scenario: Script em uma linha
- **WHEN** um passo traz `  - Script principal: \`python3 -m rsl busca importar\` — registra a execução`
- **THEN** a conferência aceita o subitem

#### Scenario: Script com continuação
- **WHEN** a linha seguinte a um subitem `Script:` é uma continuação indentada que não
  começa por `-`
- **THEN** `catalogo gerar` termina com REPROVADO, nomeando o passo e o comando do subitem

#### Scenario: Ordem com continuação
- **WHEN** um subitem `Ordem:` continua na linha seguinte
- **THEN** a conferência não reprova por isso

#### Scenario: Gramática exibida
- **WHEN** se executa `python3 -m rsl documentos gramatica`
- **THEN** a descrição de `Script principal` e de `Script` diz que o subitem tem uma linha

#### Scenario: Autoteste da linha única
- **WHEN** o autoteste injeta um subitem `Script:` com linha de continuação
- **THEN** o caso reprova com REPROVADO; com a conferência desligada, o caso falha

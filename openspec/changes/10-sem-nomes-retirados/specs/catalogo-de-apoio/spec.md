## ADDED Requirements

### Requirement: Itens aninhados sob rótulo da gramática
Os subitens de um passo SHALL usar um dos rótulos `Documento`, `Documentos`, `Script`,
`Scripts`, `Skill`, `Skills`, `Apoio` e `Ordem`, com o mesmo significado no singular e no
plural. Cada linha aninhada sob o rótulo que começa por `- ` SHALL ser um item dele, assim
como o valor na linha do rótulo. Item aninhado sem rótulo acima e indentação fora dos níveis
do subitem e do item MUST terminar com DADOS, nomeando a linha.

#### Scenario: Skills aninhadas
- **WHEN** um passo traz `  - Skills:` seguido de `    - \`validar-protocolo\`` e
  `    - \`registrar-decisao\``
- **THEN** o catálogo mostra as duas skills citadas nesse passo

#### Scenario: Fonte com texto livre aninhado
- **WHEN** um passo traz `  - Documentos:` com um item aninhado sem crase
- **THEN** a leitura aceita o item, e ele entra nos documentos do passo

#### Scenario: Singular com itens aninhados
- **WHEN** um passo traz `  - Documento:` vazio, seguido de dois itens aninhados
- **THEN** a leitura aceita os dois itens como documentos do passo

#### Scenario: Indentação fora do nível
- **WHEN** um passo traz `   - Scripts:`, com três espaços
- **THEN** `projeto gerar --catalogo` termina com DADOS, nomeando a linha

#### Scenario: Rótulo fora da gramática do passo
- **WHEN** um passo traz item aninhado com rótulo que a gramática não declara, como
  `  - Rótulo desconhecido: \`avaliar-busca\``
- **THEN** `projeto gerar --catalogo` termina com DADOS, nomeando o passo e o rótulo fora da gramática

#### Scenario: Rótulo de referência fora da gramática do passo
- **WHEN** um passo traz item aninhado com rótulo que a gramática não declara e valor em forma
  de referência, como `  - Origem: \`[gestao.plano] introducao\` §1.1`
- **THEN** `projeto gerar --catalogo` termina com DADOS, nomeando o passo e o rótulo fora da gramática

## REMOVED Requirements

### Requirement: Itens aninhados sob rótulo
**Reason**: o requisito tem cenário de título com item retirado; vale o estado atual, e o histórico fica no git.
**Migration**: o requisito volta como «Itens aninhados sob rótulo da gramática», com o texto vigente e as recusas como casos da recusa genérica.

### Requirement: Catálogo sem correspondência de nomes
**Reason**: vale o estado atual; o histórico do item retirado fica no git.
**Migration**: nenhuma; sem lista de nomes retirados em lugar nenhum, o catálogo não tem o que corresponder.

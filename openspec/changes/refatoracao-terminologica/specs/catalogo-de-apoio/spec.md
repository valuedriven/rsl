## MODIFIED Requirements

### Requirement: Itens aninhados sob rótulo
Os subitens de um passo SHALL usar um dos rótulos `Documento`, `Documentos`, `Script`,
`Scripts`, `Skill`, `Skills`, `Apoio` e `Ordem`, com o mesmo significado no singular e no
plural. Cada linha aninhada sob o rótulo que começa por `- ` SHALL ser um item dele, assim
como o valor na linha do rótulo. Item aninhado sem rótulo acima e indentação fora dos níveis
do subitem e do item MUST terminar com DADOS, nomeando a linha. Os rótulos `Fonte` e
`Fontes` estão fora da gramática.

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
- **THEN** `catalogo gerar` termina com DADOS, nomeando a linha

#### Scenario: Rótulo retirado
- **WHEN** um passo traz `  - Skill principal: \`avaliar-busca\``
- **THEN** `catalogo gerar` termina com DADOS, nomeando o passo e o rótulo fora da gramática

#### Scenario: Rótulo Fonte retirado
- **WHEN** um passo traz `  - Fonte: \`docs/plano.md\` §1.1`
- **THEN** `catalogo gerar` termina com DADOS, nomeando o passo e o rótulo fora da gramática

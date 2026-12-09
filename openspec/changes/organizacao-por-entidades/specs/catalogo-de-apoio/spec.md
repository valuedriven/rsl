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
- **WHEN** um passo traz `  - Fonte: \`[gestao.plano] introducao\` §1.1`
- **THEN** `catalogo gerar` termina com DADOS, nomeando o passo e o rótulo fora da gramática

### Requirement: Catálogo derivado do guia
O sistema SHALL ler o guia de procedimentos, localizado por `[protocolo] guia`, e produzir
um catálogo com módulo, etapa, passo, origem, fonte, skills e scripts. O catálogo SHALL ter
visão por passo, por skill e por script, sem exigir um segundo arquivo de mapeamento. Guia
ausente ou ilegível MUST terminar com o código DADOS. A leitura dos passos MUST ignorar o
bloco gerado do guia.

#### Scenario: Passo com skill e script
- **WHEN** um passo cita `redigir-questoes-de-revisao` e `execucoes importar`
- **THEN** o catálogo mostra o passo nas visões por passo, por skill e por script

#### Scenario: Passo sem apoio
- **WHEN** um passo não cita skill nem script
- **THEN** o catálogo o lista na visão de cobertura, sem omiti-lo

#### Scenario: Guia ausente
- **WHEN** o arquivo de `[protocolo] guia` não existe
- **THEN** o comando termina com DADOS, nomeando o arquivo

#### Scenario: Citação no bloco gerado não conta
- **WHEN** o bloco gerado cita `execucoes importar` no índice por comando
- **THEN** a leitura dos passos não conta essa citação, e a citação do comando vem só dos
  passos e da tabela de conferências transversais

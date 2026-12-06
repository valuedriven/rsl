## ADDED Requirements

### Requirement: Itens aninhados sob rótulo
Os subitens de um passo SHALL usar um dos rótulos `Fonte`, `Fontes`, `Script`, `Scripts`,
`Skill`, `Skills`, `Apoio` e `Ordem`, com o mesmo significado no singular e no plural. Cada
linha aninhada sob o rótulo que começa por `- ` SHALL ser um item dele, assim como o valor na
linha do rótulo. Item aninhado sem rótulo acima e indentação fora dos níveis do subitem e do
item MUST terminar com DADOS, nomeando a linha.

#### Scenario: Skills aninhadas
- **WHEN** um passo traz `  - Skills:` seguido de `    - \`validar-protocolo\`` e
  `    - \`registrar-decisao\``
- **THEN** o catálogo mostra as duas skills citadas nesse passo

#### Scenario: Fonte com texto livre aninhado
- **WHEN** um passo traz `  - Fontes:` com um item aninhado sem crase
- **THEN** a leitura aceita o item, e ele entra na fonte do passo

#### Scenario: Singular com itens aninhados
- **WHEN** um passo traz `  - Fonte:` vazio, seguido de dois itens aninhados
- **THEN** a leitura aceita os dois itens como fonte do passo

#### Scenario: Indentação fora do nível
- **WHEN** um passo traz `   - Scripts:`, com três espaços
- **THEN** `catalogo gerar` termina com DADOS, nomeando a linha

#### Scenario: Rótulo retirado
- **WHEN** um passo traz `  - Skill principal: \`avaliar-busca\``
- **THEN** `catalogo gerar` termina com DADOS, nomeando o passo e o rótulo fora da gramática

### Requirement: Subpasso sem rótulo
Linha no nível do subitem que não começa por rótulo SHALL ser um subpasso do passo. Começa por
rótulo a linha cujo texto antes do primeiro `:` tem no máximo duas palavras e nenhuma crase;
esse rótulo MUST estar na lista de rótulos. O subpasso SHALL aparecer sob o passo na visão por
passo e no `--json`; MUST NOT contar na contagem de passos. O subpasso SHALL valer como
cobertura do passo, como skill, script ou `Apoio:`.

#### Scenario: Subpasso aceito
- **WHEN** um passo traz `  - Realizado previamente com dry run das sementes localmente.`
- **THEN** a leitura aceita a linha como subpasso, e a visão por passo a mostra sob o passo

#### Scenario: Subpasso não é passo
- **WHEN** um passo tem dois subpassos
- **THEN** a contagem de passos do guia não muda

#### Scenario: Subpasso cobre o passo
- **WHEN** um passo tem só subpassos, sem skill, script nem `Apoio:`
- **THEN** a conferência não reprova o passo por cobertura

#### Scenario: Rótulo de duas palavras fora da lista
- **WHEN** um passo traz `  - Script auxiliar: \`termos validar\``
- **THEN** `catalogo gerar` termina com DADOS, nomeando o passo e o rótulo fora da gramática

## MODIFIED Requirements

### Requirement: Catálogo derivado do guia
O sistema SHALL ler o guia de procedimentos, localizado por `[documentos] guia`, e produzir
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
- **WHEN** o arquivo de `[documentos] guia` não existe
- **THEN** o comando termina com DADOS, nomeando o arquivo

#### Scenario: Citação no bloco gerado não conta
- **WHEN** o bloco gerado cita `execucoes importar` no índice por comando
- **THEN** a leitura dos passos não conta essa citação, e a citação do comando vem só dos
  passos e da tabela de conferências transversais

### Requirement: Skills citadas e órfãs
Toda skill citada em um passo SHALL existir em `.agents/skills/`; o `name` do frontmatter
MUST ser igual ao nome da pasta. Toda skill existente MUST ser citada em ao menos um passo,
e MAY ser citada em vários. Skill citada inexistente ou skill existente não citada MUST
reprovar.

#### Scenario: Skill citada inexistente
- **WHEN** um passo cita `skill-que-nao-existe`
- **THEN** a conferência reprova, nomeando a skill e o passo

#### Scenario: Skill órfã
- **WHEN** existe `.agents/skills/skill-nova/` e nenhum passo a cita
- **THEN** a conferência reprova, nomeando a skill não integrada

#### Scenario: Skill transversal declarada
- **WHEN** `registrar-decisao` é citada em mais de um passo
- **THEN** a conferência não a trata como órfã, e o catálogo lista todos os passos que a citam

### Requirement: Subitem de script em uma linha
No guia, cada item de script de um passo — o valor de `Script:` ou `Scripts:` na linha do
rótulo, ou cada item aninhado sob ele — SHALL ocupar uma só linha, sem linha de continuação:
a citação do comando e uma frase sobre o seu papel no passo. A conferência do catálogo MUST
reprovar com REPROVADO o item com continuação, nomeando o passo e o comando, sem interromper
as demais conferências. Os demais rótulos continuam admitindo continuação.

#### Scenario: Script em uma linha
- **WHEN** um passo traz `  - Scripts:` seguido de `    - \`sondagem executar --folha\` — grava a folha de sessão`
- **THEN** a conferência aceita o item

#### Scenario: Script com continuação
- **WHEN** a linha seguinte a um item de script é uma continuação indentada que não começa
  por `-`
- **THEN** `catalogo gerar` termina com REPROVADO, nomeando o passo e o comando do item

#### Scenario: Ordem com continuação
- **WHEN** um subitem `Ordem:` continua na linha seguinte
- **THEN** a conferência não reprova por isso

### Requirement: Citação de comando sem sinopse
Em cada item de script, o primeiro trecho em crase SHALL ser a citação do comando, com ou sem o
prefixo `python3 -m rsl`; os demais trechos em crase do item são texto e MUST NOT ser lidos
como citação. Item de script sem trecho em crase é texto livre. A citação SHALL conter só o
caminho do comando e as opções `--longas` que distinguem o uso no passo. Placeholder,
posicional, valor de opção, colchete ou reticência na citação MUST reprovar com REPROVADO,
nomeando o passo, o comando e o token, sem interromper as demais conferências. `gramatica
mostrar` SHALL declarar esta regra e a da linha única na descrição dos rótulos de script.

#### Scenario: Citação com placeholder
- **WHEN** um item de `Scripts:` cita `sondagem executar BASE SDn`
- **THEN** `catalogo gerar` termina com REPROVADO, nomeando o passo, o comando e `BASE`

#### Scenario: Citação com valor de opção
- **WHEN** um item de `Script:` cita `python3 -m rsl execucoes importar --retorno RETORNO`
- **THEN** `catalogo gerar` termina com REPROVADO, nomeando o passo, o comando e `RETORNO`

#### Scenario: Gramática exibida
- **WHEN** se executa `python3 -m rsl gramatica mostrar`
- **THEN** a descrição de `Script` e de `Scripts` diz que cada item tem uma linha, que o
  primeiro trecho em crase é o comando e que a citação traz só o caminho e as opções que
  distinguem o uso

#### Scenario: Autoteste da linha única e da citação
- **WHEN** o autoteste injeta um item de script com linha de continuação e outro com
  placeholder na citação
- **THEN** cada caso reprova com REPROVADO; com a conferência correspondente desligada, o
  caso falha

### Requirement: Cobertura declarada
Todo passo SHALL ter ao menos uma skill, um script, um subpasso, `Apoio: manual — razão` ou
`Apoio: lacuna — razão`. A razão MUST ser não vazia. Passo sem qualquer um deles ou com
razão vazia MUST reprovar. `Apoio: lacuna` MUST ser relatado sem, por si só, reprovar.

#### Scenario: Passo com skill
- **WHEN** um passo cita uma skill existente
- **THEN** não é exigido marcador de apoio manual

#### Scenario: Passo sem apoio e sem marcador
- **WHEN** um passo não cita skill, não cita script, não tem subpasso e não tem marcador
- **THEN** a conferência reprova, nomeando o passo

#### Scenario: Razão vazia
- **WHEN** um passo tem `Apoio: manual —` sem razão
- **THEN** a conferência reprova, nomeando o passo

#### Scenario: Lacuna declarada
- **WHEN** um passo tem `Apoio: lacuna — skill a decidir`
- **THEN** a conferência relata a lacuna e não reprova por ela

### Requirement: Comandos e opções citados
Todo caminho de comando citado em item de script SHALL existir no parser; toda opção longa
MUST existir para aquele caminho. Todo comando do parser MUST ser citado em ao menos um passo
ou declarado na tabela de conferências transversais; MAY ser citado em vários passos e
também estar na tabela. Placeholder, posicional ou valor de opção na citação MUST NOT ser
tratado como comando nem como opção, e MUST reprovar pelo requisito "Citação de comando sem
sinopse". Caminho ou opção inexistente MUST reprovar.

#### Scenario: Comando inexistente
- **WHEN** um passo cita `busca inexistente`
- **THEN** a conferência reprova, nomeando o caminho e o passo

#### Scenario: Opção inexistente
- **WHEN** um passo cita `termos validar --opcao-que-nao-existe`
- **THEN** a conferência reprova, nomeando a opção

#### Scenario: Placeholder não é comando
- **WHEN** a citação é `busca gerar --gravar BASE`
- **THEN** `BASE` não é tratado como comando nem como opção, e a conferência reprova
  nomeando `BASE` como token fora da citação

#### Scenario: Comando não citado
- **WHEN** `pendencias mostrar` existe no parser e não é citado nem declarado transversal
- **THEN** a conferência reprova, nomeando o comando não integrado

#### Scenario: Transversal citado em passo
- **WHEN** `autoteste executar` está na tabela de conferências transversais e é citado num
  item de script de um passo
- **THEN** a conferência aceita

## REMOVED Requirements

### Requirement: Papel de cada skill
**Reason**: decisão do pesquisador: o guia deixa de declarar papel de skill.
**Migration**: a seção "Papel das skills" e a tabela de subordinadas saem do guia; a
integração de cada skill é conferida pela citação em ao menos um passo.

### Requirement: Marca de principal no passo
**Reason**: decisão do pesquisador: o passo não distingue citação principal de apoio.
**Migration**: `Skill principal:` vira `Skill:` e `Script principal:` vira `Script:` no guia.

### Requirement: Skill principal ancorada em um passo
**Reason**: sem papéis nem marca de principal, não há âncora de skill.
**Migration**: a skill órfã continua reprovando por "Skills citadas e órfãs".

### Requirement: Skill subordinada ligada à sua principal
**Reason**: sem papéis, não há subordinada.
**Migration**: nenhuma; a citação da skill no passo continua no catálogo.

### Requirement: Comando ancorado em um passo
**Reason**: sem marca de principal, não há âncora de comando.
**Migration**: o comando sem citação nem tabela de transversais continua reprovando por
"Comandos e opções citados".

### Requirement: Autoteste das âncoras
**Reason**: as regras de papel e de âncora saem.
**Migration**: os casos de papel e de âncora saem do autoteste do catálogo.

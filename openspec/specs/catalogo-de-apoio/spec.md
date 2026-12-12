# catalogo-de-apoio Specification

## Purpose

Deriva do guia de procedimentos um catálogo de skills e scripts por passo, verifica a
integridade das citações e declara a cobertura de apoio de cada passo.

## Requirements

### Requirement: Subpasso sem rótulo
Linha no nível do subitem que não começa por rótulo SHALL ser um subpasso do passo. Começa por
rótulo a linha cujo texto antes do primeiro `:` tem no máximo duas palavras e nenhuma crase;
esse rótulo MUST estar na lista de rótulos. O subpasso SHALL aparecer sob o passo na visão por
passo e no `--json`; MUST NOT contar na contagem de passos.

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
- **THEN** `projeto gerar --catalogo` termina com DADOS, nomeando o passo e o rótulo fora da gramática

### Requirement: Catálogo derivado do guia
O sistema SHALL ler o guia de procedimentos, localizado pelas chaves de `[guia]` — os passos
em `[guia] fluxo`; as citações em todos os arquivos autorais da seção (`fluxo`,
`conferencias`, `indices` e `apoio`) —, e produzir
um catálogo com módulo, etapa, passo, origem, fonte, skills e scripts. O catálogo SHALL ter
visão por passo, por skill e por script, sem exigir um segundo arquivo de mapeamento. Guia
ausente ou ilegível MUST terminar com o código DADOS. A leitura MUST ignorar o arquivo gerado
`[guia] catalogo`.

#### Scenario: Passo com skill e script
- **WHEN** um passo cita `redigir-questoes-de-revisao` e `buscas importar`
- **THEN** o catálogo mostra o passo nas visões por passo, por skill e por script

#### Scenario: Passo sem apoio
- **WHEN** um passo não cita skill nem script
- **THEN** o catálogo o lista na visão de cobertura, sem omiti-lo

#### Scenario: Guia ausente
- **WHEN** o arquivo de `[guia] fluxo` não existe
- **THEN** o comando termina com DADOS, nomeando o arquivo

#### Scenario: Citação no bloco gerado não conta
- **WHEN** o arquivo gerado `[guia] catalogo` cita `buscas importar` no índice por comando
- **THEN** a leitura dos passos não conta essa citação, e a citação do comando vem só dos
  passos e da tabela de conferências transversais

### Requirement: Contagem de passos calculada
O catálogo SHALL registrar a origem de cada passo como `modelo` ou `adaptação`. A conferência
SHALL exigir `modelo = 63`, calculado dos passos lidos, e contar os passos marcados como
adaptação; a contagem total SHALL ser calculada da estrutura do guia, sem exigir nem validar
declaração de contagem no topo. Passo extra sem a marca MUST reprovar.

#### Scenario: Conta 63 + 1
- **WHEN** o guia tem 63 passos do modelo e um passo marcado como adaptação
- **THEN** a conferência aceita 64 passos e registra a origem de cada um

#### Scenario: Passo extra sem marca
- **WHEN** o guia tem 64 passos e nenhum está marcado como adaptação
- **THEN** a conferência reprova, nomeando o passo sem origem

#### Scenario: Guia sem declaração de contagem
- **WHEN** o guia tem 63 passos do modelo e não declara `totalizando ...`
- **THEN** a conferência aprova, e a contagem é calculada dos passos lidos

### Requirement: Skills citadas e órfãs
As skills do catálogo SHALL ser as pastas de `.agents/skills/` sem entrada em
`skills-lock.json`, na raiz do projeto; a pasta com entrada nele é skill de terceiros e fica
fora do catálogo. Sem `skills-lock.json`, todas as pastas de `.agents/skills/` SHALL ser do
catálogo.

Toda skill citada em um passo SHALL ser skill do catálogo; o `name` do frontmatter MUST ser
igual ao nome da pasta. Toda skill do catálogo MUST ser citada em ao menos um passo, e MAY
ser citada em vários. Skill citada inexistente, skill de terceiros citada ou skill do catálogo
não citada MUST reprovar. Skill de terceiros MUST NOT ser tratada como órfã e MUST NOT
aparecer no índice por skill, na saída impressa nem no `--json`.

#### Scenario: Skill citada inexistente
- **WHEN** um passo cita `skill-que-nao-existe`
- **THEN** a conferência reprova, nomeando a skill e o passo

#### Scenario: Skill órfã
- **WHEN** existe `.agents/skills/skill-nova/`, sem entrada em `skills-lock.json`, e nenhum
  passo a cita
- **THEN** a conferência reprova, nomeando a skill não integrada

#### Scenario: Skill transversal declarada
- **WHEN** `registrar-decisao` é citada em mais de um passo
- **THEN** a conferência não a trata como órfã, e o catálogo lista todos os passos que a citam

#### Scenario: Skill de terceiros não citada
- **WHEN** existe `.agents/skills/ferramenta/`, com entrada em `skills-lock.json`, e nenhum
  passo a cita
- **THEN** a conferência aprova, e a skill não aparece no índice por skill nem no `--json`

#### Scenario: Skill de terceiros citada
- **WHEN** um passo cita uma skill com entrada em `skills-lock.json`
- **THEN** a conferência reprova, nomeando a skill como de terceiros e o passo

#### Scenario: Sem skills-lock.json
- **WHEN** o projeto não tem `skills-lock.json` e existe `.agents/skills/skill-nova/` não
  citada
- **THEN** a conferência reprova, nomeando a skill não integrada

### Requirement: Subitem de script em uma linha
No guia, cada item de script de um passo — o valor de `Script:` ou `Scripts:` na linha do
rótulo, ou cada item aninhado sob ele — SHALL ocupar uma só linha, sem linha de continuação:
a citação do comando e uma frase sobre o seu papel no passo. A conferência do catálogo MUST
reprovar com REPROVADO o item com continuação, nomeando o passo e o comando, sem interromper
as demais conferências. Os demais rótulos continuam admitindo continuação.

#### Scenario: Script em uma linha
- **WHEN** um passo traz `  - Scripts:` seguido de `    - \`buscas sondar --base wos --folha\` — grava a folha de sessão`
- **THEN** a conferência aceita o item

#### Scenario: Script com continuação
- **WHEN** a linha seguinte a um item de script é uma continuação indentada que não começa
  por `-`
- **THEN** `projeto gerar --catalogo` termina com REPROVADO, nomeando o passo e o comando do item

#### Scenario: Ordem com continuação
- **WHEN** um subitem `Ordem:` continua na linha seguinte
- **THEN** a conferência não reprova por isso

### Requirement: Citação de comando sem sinopse
Em cada item de script, o primeiro trecho em crase SHALL ser a citação do comando, com ou sem o
prefixo `python3 -m rsl`; os demais trechos em crase do item são texto e MUST NOT ser lidos
como citação. Item de script sem trecho em crase é texto livre. A citação SHALL conter só o
caminho do comando e as opções `--longas` que distinguem o uso no passo. Placeholder,
posicional, valor de opção, colchete ou reticência na citação MUST reprovar com REPROVADO,
nomeando o passo, o comando e o token, sem interromper as demais conferências. `projeto
mostrar --gramatica` SHALL declarar esta regra e a da linha única na descrição dos rótulos de
script.

#### Scenario: Citação com placeholder
- **WHEN** um item de `Scripts:` cita `buscas sondar --base BASE --sondagem SDn`
- **THEN** `projeto gerar --catalogo` termina com REPROVADO, nomeando o passo, o comando e `BASE`

#### Scenario: Citação com valor de opção
- **WHEN** um item de `Script:` cita `python3 -m rsl buscas importar --retorno RETORNO`
- **THEN** `projeto gerar --catalogo` termina com REPROVADO, nomeando o passo, o comando e `RETORNO`

#### Scenario: Gramática exibida
- **WHEN** se executa `python3 -m rsl projeto mostrar --gramatica`
- **THEN** a descrição de `Script` e de `Scripts` diz que cada item tem uma linha, que o
  primeiro trecho em crase é o comando e que a citação traz só o caminho e as opções que
  distinguem o uso

#### Scenario: Autoteste da linha única e da citação
- **WHEN** o autoteste injeta um item de script com linha de continuação e outro com
  placeholder na citação
- **THEN** cada caso reprova com REPROVADO; com a conferência correspondente desligada, o
  caso falha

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
- **WHEN** a citação é `buscas gerar --gravar --base BASE`
- **THEN** `BASE` não é tratado como comando nem como opção, e a conferência reprova
  nomeando `BASE` como token fora da citação

#### Scenario: Comando não citado
- **WHEN** `projeto mostrar --pendencias` existe no parser e não é citado nem declarado transversal
- **THEN** a conferência reprova, nomeando o comando não integrado

#### Scenario: Transversal citado em passo
- **WHEN** `projeto validar --autoteste` está na tabela de conferências transversais e é citado num
  item de script de um passo
- **THEN** a conferência aceita

### Requirement: Apoio declarado
Skill, script, subpasso e `Apoio:` SHALL ser opcionais: um passo pode ter só a fonte. Quando
declarado, `Apoio:` MUST ter tipo `manual` ou `lacuna` e razão não vazia; `Apoio:` em passo
que já tem skill ou script MUST reprovar. `Apoio: lacuna` MUST ser relatado sem, por si só,
reprovar.

#### Scenario: Passo sem apoio
- **WHEN** um passo não cita skill, não cita script, não tem subpasso e não tem marcador
- **THEN** a conferência não reprova o passo por cobertura

#### Scenario: Razão vazia
- **WHEN** um passo tem `Apoio: manual —` sem razão
- **THEN** a conferência reprova, nomeando o passo

#### Scenario: Lacuna declarada
- **WHEN** um passo tem `Apoio: lacuna — skill a decidir`
- **THEN** a conferência relata a lacuna e não reprova por ela

#### Scenario: Apoio em passo com skill ou script
- **WHEN** um passo cita skill ou script e também traz `Apoio: manual — razão`
- **THEN** a conferência reprova, nomeando o passo

### Requirement: Autoteste do catálogo
Cada conferência do catálogo SHALL ter um caso de autoteste que injeta o defeito
correspondente. O caso MUST falhar quando a conferência é desligada e MUST reprovar com o
código esperado quando ela está ligada.

#### Scenario: Skill inexistente no autoteste
- **WHEN** o autoteste injeta uma skill citada inexistente
- **THEN** o caso reprova com REPROVADO; com a conferência desligada, o caso falha

#### Scenario: Contagem no autoteste
- **WHEN** o autoteste injeta um passo extra sem marca de adaptação
- **THEN** o caso reprova com REPROVADO; com a conferência desligada, o caso falha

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

### Requirement: Catálogo em arquivo gerado
A contagem de passos e os índices por skill e por comando SHALL ficar no arquivo
`[guia] catalogo`, inteiro saída de geração, cuja primeira linha diz que ele é gerado por
`projeto gerar --catalogo --gravar` e não se edita. Os arquivos autorais do guia MUST NOT
conter o catálogo gerado. A visão por passo, a cobertura por etapa e os passos sem skill nem
comando SHALL sair só na saída impressa e no `--json`.

#### Scenario: Visão por passo só na saída
- **WHEN** se executa `python3 -m rsl projeto gerar --catalogo --gravar`
- **THEN** `[guia] catalogo` não traz a visão por passo nem a cobertura por etapa, e ambas estão
  na saída impressa

#### Scenario: Arquivo do catálogo editado à mão
- **WHEN** uma linha do índice por skill de `[guia] catalogo` é alterada à mão
- **THEN** `projeto gerar --catalogo` sem `--gravar` reprova, nomeando o arquivo defasado

### Requirement: Gravação do arquivo do catálogo
`projeto gerar --catalogo --gravar` SHALL gravar `[guia] catalogo` de forma atômica, e os
arquivos autorais do guia MUST ficar idênticos byte a byte. Sem `--gravar`, o comando SHALL
imprimir o catálogo e terminar com REPROVADO se alguma conferência falhar ou se o arquivo
gravado diferir do gerado, inclusive quando ele falta. `--json` SHALL emitir o catálogo
legível por máquina.

#### Scenario: Gravação do catálogo
- **WHEN** se executa `python3 -m rsl projeto gerar --catalogo --gravar`
- **THEN** `[guia] catalogo` é gravado, os arquivos autorais não mudam e a conferência seguinte
  sai OK

#### Scenario: Fluxo alterado sem regravar
- **WHEN** um passo de `[guia] fluxo` muda e `[guia] catalogo` não é regravado
- **THEN** `projeto gerar --catalogo` sem `--gravar` reprova, nomeando `[guia] catalogo`

#### Scenario: Ajuda de comando alterada sem regravar
- **WHEN** a descrição de um comando muda na tabela de comandos e `[guia] catalogo` não é
  regravado
- **THEN** `projeto gerar --catalogo` sem `--gravar` reprova, nomeando `[guia] catalogo`

#### Scenario: Falha sem gravação
- **WHEN** uma conferência reprova durante `--gravar`
- **THEN** `[guia] catalogo` anterior permanece intacto

#### Scenario: Catálogo em JSON
- **WHEN** se executa `python3 -m rsl projeto gerar --catalogo --json`
- **THEN** a saída contém os passos, as skills e os comandos em estrutura legível por máquina

### Requirement: Catálogo defasado no estado do projeto
O catálogo defasado SHALL aparecer como conferência reprovada em `projeto mostrar --falhas` e
em `projeto avaliar`, e `projeto atualizar` SHALL listá-lo como saída regenerável defasada, com
o comando `projeto gerar --catalogo --gravar`; com `--gravar`, `projeto atualizar` SHALL
regenerá-lo e conferi-lo de novo. O autoteste SHALL provar os três relatos com o catálogo
defasado injetado, e cada caso MUST falhar com a conferência desligada.

#### Scenario: Panorama com catálogo defasado
- **WHEN** `[guia] catalogo` difere do gerado e se executa `projeto mostrar --falhas`
- **THEN** o catálogo aparece entre as conferências reprovadas, com o comando que o regenera

#### Scenario: Atualização do catálogo
- **WHEN** `[guia] catalogo` difere do gerado e se executa `projeto atualizar --gravar`
- **THEN** o catálogo é regravado e conferido de novo, e a conferência seguinte sai OK

#### Scenario: Relato desligado
- **WHEN** a conferência do catálogo é desligada no panorama, no autoteste
- **THEN** o caso do panorama com catálogo defasado falha

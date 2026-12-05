# catalogo-de-apoio Specification

## Purpose

Deriva do guia de procedimentos um catálogo de skills e scripts por passo, verifica a
integridade das citações e declara a cobertura de apoio de cada passo.

## Requirements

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
- **THEN** a leitura dos passos não conta essa citação, e a âncora do comando vem só dos
  passos e da tabela de conferências transversais

### Requirement: Passo de adaptação
O catálogo SHALL registrar a origem de cada passo como `modelo` ou `adaptação`. A
conferência SHALL exigir `modelo = 63`, contar os passos marcados como adaptação e exigir
`total = modelo + adaptação`. Passo extra sem a marca ou contagem divergente MUST reprovar.

#### Scenario: Conta 63 + 1
- **WHEN** o guia tem 63 passos do modelo e um passo marcado como adaptação
- **THEN** a conferência aceita 64 passos e registra a origem de cada um

#### Scenario: Passo extra sem marca
- **WHEN** o guia tem 64 passos e nenhum está marcado como adaptação
- **THEN** a conferência reprova, nomeando o passo sem origem

#### Scenario: Contagem declarada errada
- **WHEN** o guia declara 63 passos e lista 64, sem explicar a diferença
- **THEN** a conferência reprova com a contagem encontrada e a declarada

### Requirement: Skills citadas e órfãs
Toda skill citada em um passo SHALL existir em `.agents/skills/`; o `name` do frontmatter
MUST ser igual ao nome da pasta. Toda skill existente MUST ser citada ao menos uma vez ou
declarada transversal no guia. Skill citada inexistente ou skill existente não citada MUST
reprovar.

#### Scenario: Skill citada inexistente
- **WHEN** um passo cita `skill-que-nao-existe`
- **THEN** a conferência reprova, nomeando a skill e o passo

#### Scenario: Skill órfã
- **WHEN** existe `.agents/skills/skill-nova/` e nenhum passo a cita
- **THEN** a conferência reprova, nomeando a skill não integrada

#### Scenario: Skill transversal declarada
- **WHEN** `registrar-decisao` é declarada transversal e citada como apoio em mais de um passo
- **THEN** a conferência não a trata como órfã e registra o papel transversal

### Requirement: Subitem de script em uma linha
No guia, o subitem `Script:` ou `Script principal:` de um passo SHALL ocupar uma só linha,
sem linha de continuação: a citação do comando e uma frase sobre o seu papel no passo. A
conferência do catálogo MUST reprovar com REPROVADO o subitem com continuação, nomeando o
passo e o comando, sem interromper as demais conferências. Os demais rótulos continuam
admitindo continuação.

#### Scenario: Script em uma linha
- **WHEN** um passo traz `  - Script principal: \`python3 -m rsl sondagem executar --folha\` — grava a folha de sessão`
- **THEN** a conferência aceita o subitem

#### Scenario: Script com continuação
- **WHEN** a linha seguinte a um subitem `Script:` é uma continuação indentada que não
  começa por `-`
- **THEN** `catalogo gerar` termina com REPROVADO, nomeando o passo e o comando do subitem

#### Scenario: Ordem com continuação
- **WHEN** um subitem `Ordem:` continua na linha seguinte
- **THEN** a conferência não reprova por isso

### Requirement: Citação de comando sem sinopse
A citação num subitem de script SHALL conter só `python3 -m rsl`, o caminho do comando e as
opções `--longas` que distinguem o uso no passo. Placeholder, posicional, valor de opção,
colchete ou reticência na citação MUST reprovar com REPROVADO, nomeando o passo, o comando
e o token, sem interromper as demais conferências. `gramatica mostrar` SHALL declarar
esta regra e a da linha única na descrição dos dois rótulos de script.

#### Scenario: Citação com placeholder
- **WHEN** um subitem `Script principal:` cita `python3 -m rsl sondagem executar BASE SDn`
- **THEN** `catalogo gerar` termina com REPROVADO, nomeando o passo, o comando e `BASE`

#### Scenario: Citação com valor de opção
- **WHEN** um subitem `Script:` cita `python3 -m rsl execucoes importar --retorno RETORNO`
- **THEN** `catalogo gerar` termina com REPROVADO, nomeando o passo, o comando e `RETORNO`

#### Scenario: Gramática exibida
- **WHEN** se executa `python3 -m rsl gramatica mostrar`
- **THEN** a descrição de `Script principal` e de `Script` diz que o subitem tem uma linha
  e que a citação traz só o caminho e as opções que distinguem o uso

#### Scenario: Autoteste da linha única e da citação
- **WHEN** o autoteste injeta um subitem `Script:` com linha de continuação e outro com
  placeholder na citação
- **THEN** cada caso reprova com REPROVADO; com a conferência correspondente desligada, o
  caso falha

### Requirement: Comandos e opções citados
Todo caminho de comando em uma linha `Script:` SHALL existir no parser; toda opção longa
MUST existir para aquele caminho. Todo comando do parser MUST ser citado ou declarado
transversal. Placeholder, posicional ou valor de opção na citação MUST NOT ser tratado como
comando nem como opção, e MUST reprovar pelo requisito "Citação de comando sem sinopse".
Caminho ou opção inexistente MUST reprovar.

#### Scenario: Comando inexistente
- **WHEN** um passo cita `python3 -m rsl busca inexistente`
- **THEN** a conferência reprova, nomeando o caminho e o passo

#### Scenario: Opção inexistente
- **WHEN** um passo cita `python3 -m rsl termos validar --opcao-que-nao-existe`
- **THEN** a conferência reprova, nomeando a opção

#### Scenario: Placeholder não é comando
- **WHEN** a citação é `python3 -m rsl busca gerar --gravar BASE`
- **THEN** `BASE` não é tratado como comando nem como opção, e a conferência reprova
  nomeando `BASE` como token fora da citação

#### Scenario: Comando não citado
- **WHEN** `pendencias mostrar` existe no parser e não é citado nem declarado transversal
- **THEN** a conferência reprova, nomeando o comando não integrado

### Requirement: Cobertura declarada
Todo passo SHALL ter ao menos uma skill, um script, `Apoio: manual — razão` ou
`Apoio: lacuna — razão`. A razão MUST ser não vazia. Passo sem qualquer um deles ou com
razão vazia MUST reprovar. `Apoio: lacuna` MUST ser relatado sem, por si só, reprovar.

#### Scenario: Passo com skill
- **WHEN** um passo cita uma skill existente
- **THEN** não é exigido marcador de apoio manual

#### Scenario: Passo sem apoio e sem marcador
- **WHEN** um passo não cita skill, não cita script e não tem marcador
- **THEN** a conferência reprova, nomeando o passo

#### Scenario: Razão vazia
- **WHEN** um passo tem `Apoio: manual —` sem razão
- **THEN** a conferência reprova, nomeando o passo

#### Scenario: Lacuna declarada
- **WHEN** um passo tem `Apoio: lacuna — skill a decidir`
- **THEN** a conferência relata a lacuna e não reprova por ela

### Requirement: Catálogo gravado e atualizado
`catalogo gerar --gravar` SHALL gravar, de forma atômica, o bloco gerado do guia, delimitado
pelos dois marcadores, com a contagem de passos e os índices por skill e por comando. O texto
do guia fora do bloco MUST ficar idêntico byte a byte. A visão por passo, a cobertura por
etapa e os passos sem skill nem comando SHALL sair só na saída impressa e no `--json`. Sem
`--gravar`, o comando SHALL imprimir o catálogo e terminar com REPROVADO se alguma
conferência falhar ou se o bloco gravado estiver defasado. `--json` SHALL emitir o catálogo
legível por máquina.

#### Scenario: Gravação
- **WHEN** se executa `python3 -m rsl catalogo gerar --gravar`
- **THEN** o bloco é gravado, o texto autoral do guia não muda e a conferência seguinte sai
  OK

#### Scenario: Catálogo defasado
- **WHEN** o guia muda num passo e o bloco não é regravado
- **THEN** `catalogo gerar` sem `--gravar` reprova, nomeando o guia e o bloco defasado

#### Scenario: Bloco editado à mão
- **WHEN** uma linha do índice por skill é alterada à mão
- **THEN** `catalogo gerar` sem `--gravar` reprova, nomeando o bloco defasado

#### Scenario: Falha sem gravação parcial
- **WHEN** uma conferência reprova durante `--gravar`
- **THEN** o guia anterior permanece intacto

#### Scenario: Visão por passo fora do arquivo
- **WHEN** se executa `python3 -m rsl catalogo gerar --gravar`
- **THEN** o guia não traz a visão por passo nem a cobertura por etapa, e ambas estão na
  saída impressa

#### Scenario: Saída JSON
- **WHEN** se executa `python3 -m rsl catalogo gerar --json`
- **THEN** a saída contém os passos, as skills e os comandos em estrutura legível por máquina

### Requirement: Bloco gerado delimitado no guia
O bloco gerado SHALL ficar no fim do guia, entre um marcador de início e um de fim, e o
marcador de início SHALL dizer que o bloco é gerado por `catalogo gerar --gravar` e não se
edita. Marcador ausente, repetido ou fora de ordem MUST terminar com DADOS, nomeando o
marcador, sem gravar. O autoteste SHALL provar a recusa, e o caso MUST falhar com a
conferência desligada.

#### Scenario: Marcador de fim ausente
- **WHEN** o guia tem o marcador de início e não tem o de fim
- **THEN** `catalogo gerar --gravar` termina com DADOS, nomeando o marcador de fim, e o guia
  não muda

#### Scenario: Primeira gravação
- **WHEN** o guia não tem nenhum dos dois marcadores e se executa `catalogo gerar --gravar`
- **THEN** o bloco é acrescentado no fim do guia, com os dois marcadores

#### Scenario: Recusa desligada
- **WHEN** a recusa de marcador ausente é desligada no autoteste
- **THEN** o caso do marcador de fim ausente falha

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

### Requirement: Catálogo sem correspondência de nomes
O catálogo MUST NOT trazer tabela de correspondência entre nomes antigos e canônicos, nem no
bloco gravado nem na saída `--json`. A conferência MUST NOT ter regra de nome antigo:
depois da remoção dos aliases, o catálogo não guarda lista de nomes antigos de comando, de
skill ou de chave de configuração.

#### Scenario: Catálogo gravado
- **WHEN** se executa `python3 -m rsl catalogo gerar --gravar`
- **THEN** o bloco gerado do guia não tem a seção "Correspondência de nomes"

#### Scenario: Saída JSON
- **WHEN** se executa `python3 -m rsl catalogo gerar --json`
- **THEN** a saída não tem o campo `correspondencia`

### Requirement: Papel de cada skill
Toda skill existente SHALL ter exatamente um papel declarado no guia: `principal`, `subordinada` ou
`transversal`. Skill sem papel, com mais de um papel ou com papel fora desses três MUST reprovar.

#### Scenario: Skill sem papel
- **WHEN** existe `.agents/skills/skill-nova/` e o guia não lhe atribui papel
- **THEN** a conferência reprova, nomeando a skill

#### Scenario: Papel antigo
- **WHEN** o guia atribui a uma skill o papel `artefato`
- **THEN** a conferência reprova, nomeando a skill e o papel não reconhecido

### Requirement: Marca de principal no passo
O guia SHALL distinguir, sob cada passo, a citação principal da de apoio pelos rótulos
`Skill principal:` e `Script principal:`; `Skill:` e `Script:` SHALL significar apoio. O catálogo SHALL
mostrar, em cada visão, se a citação é principal ou de apoio. A forma dos rótulos é contrato do leitor.

#### Scenario: Passo com principal e apoio
- **WHEN** um passo tem `Skill principal: \`avaliar-busca\`` e `Skill: \`definir-conjunto-semente\``
- **THEN** o catálogo mostra a primeira como principal e a segunda como apoio desse passo

#### Scenario: Rótulo fora da forma
- **WHEN** um passo tem o subitem `Skill (principal):`
- **THEN** a leitura do guia reprova, nomeando o passo e o rótulo

### Requirement: Skill principal ancorada em um passo
Toda skill de papel `principal` SHALL ser principal em exatamente um passo. Todo passo SHALL ter no
máximo uma skill principal. Skill de papel `subordinada` ou `transversal` MUST NOT ser principal em
passo algum. Cada violação MUST reprovar.

#### Scenario: Principal sem passo
- **WHEN** a skill `redigir-relatorio` tem papel `principal` e não é principal em nenhum passo
- **THEN** a conferência reprova, nomeando a skill

#### Scenario: Principal em dois passos
- **WHEN** a skill `filtrar-estudos` é principal na 1ª e na 2ª filtragem
- **THEN** a conferência reprova, nomeando a skill e os dois passos

#### Scenario: Passo com duas principais
- **WHEN** um passo tem duas linhas `Skill principal:`
- **THEN** a conferência reprova, nomeando o passo

#### Scenario: Transversal como principal
- **WHEN** `registrar-decisao`, de papel `transversal`, aparece como `Skill principal:` em um passo
- **THEN** a conferência reprova, nomeando a skill e o passo

### Requirement: Skill subordinada ligada à sua principal
Toda skill de papel `subordinada` SHALL declarar no guia a skill principal que complementa. A principal
declarada MUST existir e ter papel `principal`, e a subordinada MUST ser citada no passo em que essa
principal é principal. Cada violação MUST reprovar.

#### Scenario: Subordinada sem principal declarada
- **WHEN** `gerar-strings-de-busca` tem papel `subordinada` e não declara principal
- **THEN** a conferência reprova, nomeando a skill

#### Scenario: Subordinada fora do passo da principal
- **WHEN** `gerar-strings-de-busca` complementa `estabelecer-controle-terminologico` e não é citada no passo em que esta é principal
- **THEN** a conferência reprova, nomeando a subordinada e o passo

### Requirement: Comando ancorado em um passo
Todo comando do parser SHALL ser principal em exatamente um passo ou estar declarado na tabela de
conferências transversais, e não ambas as coisas. Um passo MAY ter mais de um comando principal.
Comando sem âncora, principal em mais de um passo, ou transversal e principal ao mesmo tempo MUST
reprovar.

#### Scenario: Vários comandos principais no mesmo passo
- **WHEN** `expressoes derivar`, `fidelidade medir` e `sensibilidade medir` são `Script principal:` do mesmo passo
- **THEN** a conferência aceita, e cada um é principal nesse passo

#### Scenario: Comando só de apoio
- **WHEN** `expressoes derivar` é citado só em linhas `Script:` e não é transversal
- **THEN** a conferência reprova, nomeando o comando sem passo principal

#### Scenario: Comando principal em dois passos
- **WHEN** `expressoes derivar` é `Script principal:` em dois passos
- **THEN** a conferência reprova, nomeando o comando e os dois passos

#### Scenario: Transversal como principal
- **WHEN** `documentos validar` está na tabela de conferências transversais e é `Script principal:` de um passo
- **THEN** a conferência reprova, nomeando o comando e o passo

### Requirement: Autoteste das âncoras
Cada regra de papel e de âncora SHALL ter um caso de autoteste que injeta o defeito correspondente
sobre o guia corrente. O caso MUST falhar quando a regra é desligada e MUST reprovar com REPROVADO
quando ela está ligada.

#### Scenario: Skill principal em dois passos no autoteste
- **WHEN** o autoteste marca a mesma skill como principal em dois passos
- **THEN** o caso reprova com REPROVADO; com a regra desligada, o caso falha

#### Scenario: Comando sem âncora no autoteste
- **WHEN** o autoteste troca o único `Script principal:` de um comando por `Script:`
- **THEN** o caso reprova com REPROVADO; com a regra desligada, o caso falha

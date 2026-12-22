# cascata-dos-artefatos Specification

## Purpose

Tornar explícito o que cada componente do projeto arrasta, com um grafo declarado que alimenta
a análise de impacto prospectiva e o estado retrospectivo das arestas.

## Requirements

### Requirement: Grafo declarado em fonte única
O grafo SHALL ser lido do arquivo de `[gestao] avaliacao`, com componentes e arestas que
declaram `de`, `para`, `tipo` (`construcao`, `conferencia` ou `manual`), a verificação e a
ação. O grafo MUST ser acíclico.

#### Scenario: Grafo válido
- **WHEN** o arquivo declara a faceta das práticas do processo de ensino-aprendizagem para o seu quadro e esse quadro para a STR dessa faceta
- **THEN** `projeto mostrar --dependencias` percorre a cadeia e lista os dependentes

#### Scenario: Ciclo
- **WHEN** o grafo declara `A` para `B` e `B` para `A`
- **THEN** a leitura termina com REPROVADO, nomeando o ciclo

#### Scenario: Tipo inválido
- **WHEN** uma aresta declara `tipo = "depende"`
- **THEN** a leitura termina com PROTOCOLO_ILEGIVEL, nomeando o valor

### Requirement: Componente declarado no vocabulário do projeto
Cada componente SHALL declarar `fonte` (`protocolo`, `codigo` ou `artefato`); o de código
nomeia o módulo, e o de artefato, a chave de caminho do `config.toml` em `chave`, nunca o
caminho. Componente de artefato com `caminho`, ou com `chave` que não é chave de caminho da
configuração, MUST reprovar a leitura com PROTOCOLO_ILEGIVEL, nomeando o componente. Todo
componente citado MUST existir no vocabulário declarado — no protocolo, no código ou nos
artefatos do projeto.

#### Scenario: Componente de código
- **WHEN** o arquivo declara o engine de derivação e o adaptador por base como componentes de código
- **THEN** `projeto mostrar --dependencias --componente ENG` lista os procedimentos que dependem dele, com a ação de cada aresta

#### Scenario: Componente inexistente
- **WHEN** uma aresta cita um id de faceta inexistente, que não existe no protocolo nem no vocabulário declarado
- **THEN** a leitura termina com REPROVADO, nomeando o id e a aresta

#### Scenario: Artefato por caminho
- **WHEN** o componente `EXEC` declara `caminho` em vez de `chave`
- **THEN** a leitura termina com PROTOCOLO_ILEGIVEL, nomeando `EXEC` e dizendo que se declara
  a chave

#### Scenario: Artefato por chave
- **WHEN** o componente `EXEC` declara `chave = "execucao.registro"`
- **THEN** o panorama e o estado das arestas resolvem o caminho pela configuração

### Requirement: Aresta de construção imposta
Aresta `construcao` SHALL nomear a verificação que reprova a saída defasada da fonte. Se a
verificação não existir, ou não reprovar o defeito injetado, o grafo MUST reprovar; a aresta
não pode prometer garantia que o projeto não tem. A aresta que passa pelo engine e pelo
adaptador é provada pelo autoteste do engine/adaptador e por `buscas validar`, que
reprova o procedimento defasado.

#### Scenario: Aresta imposta
- **WHEN** a aresta do quadro da faceta das práticas do processo de ensino-aprendizagem para a sua STR nomeia `protocolo validar --expressoes`
- **THEN** o autoteste confirma que a STR dessa faceta defasada reprova

#### Scenario: Aresta do engine
- **WHEN** a aresta `ENG` para `PROC` nomeia `buscas validar`
- **THEN** o autoteste confirma que o procedimento gerado de uma STR defasada reprova, e
  `projeto validar --autoteste` prova o engine

#### Scenario: Aresta sem verificação
- **WHEN** a aresta de construção nomeia verificação que não reprova o defeito
- **THEN** o grafo termina com REPROVADO, nomeando a aresta

#### Scenario: Aresta de conferência
- **WHEN** a aresta é `conferencia`
- **THEN** ela nomeia a métrica e a origem do limiar

### Requirement: Impacto prospectivo
`projeto mostrar --dependencias --componente COMPONENTE` SHALL imprimir o fecho transitivo dos dependentes, em ordem
topológica, com o tipo de cada aresta e a ação exigida: regenerar, remedir ou revisar.
Componente fora do grafo MUST terminar com USO, listando os componentes conhecidos.

#### Scenario: Impacto de um termo
- **WHEN** se executa `projeto mostrar --dependencias --componente` com o componente do quadro da faceta das práticas do processo de ensino-aprendizagem
- **THEN** a saída lista a STR dessa faceta, as expressões que a usam e os procedimentos, com a ação de
  cada aresta

#### Scenario: Ordem topológica
- **WHEN** um componente tem dois níveis de dependentes
- **THEN** a fonte aparece antes do dependente na saída

#### Scenario: Componente desconhecido
- **WHEN** se executa `projeto mostrar --dependencias --componente` com um componente inexistente no grafo
- **THEN** a saída tem o código USO e lista os componentes conhecidos

### Requirement: Estado retrospectivo
`projeto validar --dependencias` SHALL percorrer as arestas e relatar o estado corrente: `construcao` pelo
resultado da verificação, `conferencia` pela última medição contra o limiar, `manual` como
não detectável automaticamente e componente de código como provado pelo autoteste, não
executado por padrão. Aresta `manual` MUST NOT ser apresentada como verificada. Uma
reprovação da verificação SHALL marcar como defasada só a aresta cujo componente de origem
ou de destino ela nomeia. A aresta cuja verificação reprova só por componente alheio a ela
SHALL sair como `ok na aresta`, com remissão à reprovação, e a reprovação SHALL ser relatada
uma vez, sob o componente que ela nomeia. Reprovação que não nomeia componente do
grafo SHALL sair como `reprovado, não localizado`, uma vez, e MUST NOT marcar aresta alguma
como defasada nem como `ok`. Cada aresta que leva a REPROVADO e cada reprovação não
localizada SHALL ter ação corretiva: na aresta com comando de regeneração declarado, esse
comando com `--gravar`; na de conferência, a ação da métrica.

#### Scenario: Defasagem
- **WHEN** a STR da faceta das práticas do processo de ensino-aprendizagem difere da string gerada do quadro
- **THEN** a aresta correspondente é relatada como defasada

#### Scenario: Reprovação alheia à aresta
- **WHEN** a verificação `documento_coerente` reprova só pela pasta da ERIC
- **THEN** as arestas `FCT → QT` e `FCTn → QTn` saem como `ok na aresta`, com remissão, e a
  reprovação aparece uma vez, sob o componente `ADP`

#### Scenario: Reprovação não localizada
- **WHEN** uma verificação reprova sem nomear componente do grafo
- **THEN** a saída traz `reprovado, não localizado` uma vez, e nenhuma aresta sai como `ok`
  por causa dela

#### Scenario: Métrica sem dado
- **WHEN** a recuperação das sementes não foi medida
- **THEN** a aresta de conferência sai como `sem dado`, e não como `ok`

#### Scenario: Aresta manual
- **WHEN** a aresta da questão para os objetivos é `manual`
- **THEN** ela é listada como `não detectável`, com a skill que a revisa

#### Scenario: Componente de código
- **WHEN** a aresta é de código e o autoteste não foi executado nesta chamada
- **THEN** o estado sai como `prova no autoteste, não executada`, e não como `ok`

#### Scenario: Grafo sem defeito
- **WHEN** todas as arestas de construção estão atualizadas
- **THEN** o comando termina com OK

#### Scenario: Ação da aresta defasada
- **WHEN** a aresta `ADP → PROC` está defasada e declara o comando `buscas gerar`
- **THEN** o bloco `AÇÕES CORRETIVAS` traz `python3 -m rsl buscas gerar --gravar`

### Requirement: Mapa do panorama derivado do grafo
`projeto mostrar --mapa` SHALL derivar o encadeamento do mesmo grafo, com o estado de cada
componente. Sem o arquivo de avaliação, o mapa mínimo MUST listar só os artefatos conhecidos
e MUST NOT inventar arestas.

#### Scenario: Mapa com grafo
- **WHEN** o grafo existe e declara `FCT -> QT -> STR -> ENG -> PROC`
- **THEN** `projeto mostrar --mapa` mostra essa cadeia, com `ok`, `defasado`, `ausente` ou
  `não medido` por componente

#### Scenario: Mapa sem grafo
- **WHEN** o arquivo de `[gestao] avaliacao` não existe
- **THEN** o mapa mínimo mostra os artefatos e diz que o grafo não está configurado, sem
  arestas inventadas

### Requirement: Impacto declarado no registro de decisão
Toda emenda que altere componente do grafo SHALL declarar, na mensagem do commit que a
registra, os dependentes impactados lidos de `dependencias mostrar`, com as ações exigidas. O
registro MUST citar os componentes e as ações, sem transcrever contagem.

#### Scenario: Emenda com impacto
- **WHEN** uma emenda altera o quadro da faceta das práticas do processo de ensino-aprendizagem
- **THEN** a mensagem do commit nomeia a STR dessa faceta e os procedimentos, e as ações de cada aresta

#### Scenario: Emenda de aresta manual
- **WHEN** a aresta impactada é `manual`
- **THEN** a mensagem do commit declara a revisão manual, e não uma verificação automática

### Requirement: Comando de regeneração declarado na aresta
Aresta `construcao` com ação `regenerar` SHALL poder declarar `comando`, o subcomando do `rsl`
que regenera o seu destino a partir da fonte. O comando MUST pertencer ao conjunto fechado
que a gramática do arquivo de avaliação declara, formado só por subcomandos que gravam saída
de geração, com ensaio sem `--gravar`, e que não acessam rede. Comando fora do conjunto, e
`comando` declarado em aresta que não é `construcao` com ação `regenerar`, MUST reprovar o
grafo com PROTOCOLO_ILEGIVEL, nomeando a aresta e o comando. Aresta sem `comando` continua
válida e é regenerada à mão.

#### Scenario: Comando fora do conjunto
- **WHEN** a aresta `ADP → PROC` declara `comando = "buscas importar"`
- **THEN** a leitura do grafo reprova com PROTOCOLO_ILEGIVEL, nomeando a aresta e o comando

#### Scenario: Comando em aresta que não regenera
- **WHEN** a aresta `EXEC → MET`, de ação `remedir`, declara `comando = "buscas gerar"`
- **THEN** a leitura do grafo reprova com PROTOCOLO_ILEGIVEL, nomeando a aresta e o comando

### Requirement: Atualização das saídas defasadas
`projeto atualizar` SHALL listar, em ordem topológica, as arestas `construcao` com ação
`regenerar` relatadas como defasadas por `projeto validar --dependencias`, com o comando declarado de cada
uma ou a marca `regenerar à mão`, e MUST NOT gravar nada. Com `--gravar`, SHALL executar o
comando de cada aresta, na ordem, com `--gravar`, e conferir de novo a verificação da aresta
depois dele. O comando SHALL parar, com o código do comando executado ou com REPROVADO, no
primeiro comando que não termina com OK, na primeira aresta que continua defasada depois da
regeneração ou na primeira aresta sem `comando`, nomeando-a, e MUST NOT executar as
seguintes. Parando em comando que não termina com OK, SHALL conferir de novo a aresta e dizer
se ela continua defasada ou se o código vem de parte do comando alheia a ela. O comando MUST NOT executar ação `remedir` nem `revisar`: ao fim, SHALL listar as
arestas dependentes com essas ações, como pendentes de quem as executa.

#### Scenario: Ensaio
- **WHEN** a STR da faceta do domínio educacional está defasada e se executa `projeto atualizar`
- **THEN** a saída lista as arestas defasadas a partir da aresta do quadro da faceta do domínio educacional para a sua STR, com o comando de cada
  uma, e nenhum arquivo muda

#### Scenario: Regeneração em cadeia
- **WHEN** a STR da faceta do domínio educacional está defasada e se executa `projeto atualizar --gravar`
- **THEN** os comandos das arestas defasadas são executados na ordem do grafo, cada aresta é
  conferida depois do seu comando, a saída lista `EXEC → MET` como `remedir`, pendente, e o
  comando termina com OK

#### Scenario: Parada na fonte reprovada
- **WHEN** a pasta da ERIC está ilegível e se executa `projeto atualizar --gravar`
- **THEN** o comando para na primeira aresta cujo comando não termina com OK, nomeia a aresta e
  a reprovação, e não executa as arestas seguintes

#### Scenario: Comando que regrava parte e falha em outra
- **WHEN** o comando de uma aresta regrava o procedimento da WoS e termina com
  PROTOCOLO_ILEGIVEL pela pasta da ERIC
- **THEN** o comando para com PROTOCOLO_ILEGIVEL e, conferida de novo a aresta, diz se ela
  continua defasada ou se o código vem de parte do comando alheia a ela

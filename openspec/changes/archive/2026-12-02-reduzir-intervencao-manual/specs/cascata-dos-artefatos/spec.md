## ADDED Requirements

### Requirement: Comando de regeneração declarado na aresta
Aresta `construcao` com ação `regenerar` SHALL poder declarar `comando`, o subcomando do `rsl`
que regenera o seu destino a partir da fonte. O comando MUST pertencer ao conjunto fechado
que a gramática do arquivo de avaliação declara, formado só por subcomandos que gravam saída
de geração, com ensaio sem `--gravar`, e que não acessam rede. Comando fora do conjunto, e
`comando` declarado em aresta que não é `construcao` com ação `regenerar`, MUST reprovar o
grafo com PROTOCOLO_ILEGIVEL, nomeando a aresta e o comando. Aresta sem `comando` continua
válida e é regenerada à mão.

#### Scenario: Comando fora do conjunto
- **WHEN** a aresta `ADP → PROC` declara `comando = "busca importar"`
- **THEN** a leitura do grafo reprova com PROTOCOLO_ILEGIVEL, nomeando a aresta e o comando

#### Scenario: Comando em aresta que não regenera
- **WHEN** a aresta `EXEC → MET`, de ação `remedir`, declara `comando = "busca gerar"`
- **THEN** a leitura do grafo reprova com PROTOCOLO_ILEGIVEL, nomeando a aresta e o comando

### Requirement: Atualização das saídas defasadas
`projeto atualizar` SHALL listar, em ordem topológica, as arestas `construcao` com ação
`regenerar` relatadas como defasadas por `projeto cascata`, com o comando declarado de cada
uma ou a marca `regenerar à mão`, e MUST NOT gravar nada. Com `--gravar`, SHALL executar o
comando de cada aresta, na ordem, com `--gravar`, e conferir de novo a verificação da aresta
depois dele. O comando SHALL parar, com o código do comando executado ou com REPROVADO, no
primeiro comando que não termina com OK, na primeira aresta que continua defasada depois da
regeneração ou na primeira aresta sem `comando`, nomeando-a, e MUST NOT executar as
seguintes. Parando em comando que não termina com OK, SHALL conferir de novo a aresta e dizer
se ela continua defasada ou se o código vem de parte do comando alheia a ela. O comando MUST NOT executar ação `remedir` nem `revisar`: ao fim, SHALL listar as
arestas dependentes com essas ações, como pendentes de quem as executa.

#### Scenario: Ensaio
- **WHEN** a `STR2` está defasada e se executa `projeto atualizar`
- **THEN** a saída lista as arestas defasadas a partir de `CT2 → STR2`, com o comando de cada
  uma, e nenhum arquivo muda

#### Scenario: Regeneração em cadeia
- **WHEN** a `STR2` está defasada e se executa `projeto atualizar --gravar`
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

## MODIFIED Requirements

### Requirement: Estado retrospectivo
`projeto cascata` SHALL percorrer as arestas e relatar o estado corrente: `construcao` pelo
resultado da verificação, `conferencia` pela última medição contra o limiar, `manual` como
não detectável automaticamente e componente de código como provado pelo autoteste, não
executado por padrão. Aresta `manual` MUST NOT ser apresentada como verificada. Uma
reprovação da verificação SHALL marcar como defasada só a aresta cujo componente de origem
ou de destino ela nomeia. A aresta cuja verificação reprova só por componente alheio a ela
SHALL sair como `ok na aresta`, com remissão à reprovação, e a reprovação SHALL ser relatada
uma vez, sob o componente que ela nomeia. Reprovação que não nomeia componente do
grafo SHALL sair como `reprovado, não localizado`, uma vez, e MUST NOT marcar aresta alguma
como defasada nem como `ok`.

#### Scenario: Defasagem
- **WHEN** a `STR3` difere da string gerada do quadro
- **THEN** a aresta correspondente é relatada como defasada

#### Scenario: Reprovação alheia à aresta
- **WHEN** a verificação `documento_coerente` reprova só pela pasta da ERIC
- **THEN** as arestas `FCT → CT` e `FCTn → CTn` saem como `ok na aresta`, com remissão, e a
  reprovação aparece uma vez, sob o componente `ADP`

#### Scenario: Reprovação não localizada
- **WHEN** uma verificação reprova sem nomear componente do grafo
- **THEN** a saída traz `reprovado, não localizado` uma vez, e nenhuma aresta sai como `ok`
  por causa dela

#### Scenario: Métrica sem dado
- **WHEN** a aderência não foi medida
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

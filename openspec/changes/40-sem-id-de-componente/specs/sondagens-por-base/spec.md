## MODIFIED Requirements

### Requirement: Consultas da sondagem
Cada sondagem SHALL ter ao menos uma consulta em `[[sondagens.consultas]]`, com `papel`
(`teste` ou `controle`), `onde` (o lugar de submissão) e, de modo exclusivo, `texto` literal,
`expressao`, a referência de "Consulta por referência a uma expressão", ou só
`sementes = true`, o controle de "Consulta restrita às sementes esperadas na base". Sondagem
sem consulta, ou com papel fora do domínio, MUST reprovar a base com PROTOCOLO_ILEGIVEL. Ciclo
em `depende_de` também MUST reprovar.

#### Scenario: Ciclo de dependência
- **WHEN** uma sondagem depende de outra, e a outra depende da primeira
- **THEN** a leitura reprova, nomeando as duas sondagens

### Requirement: Consulta por referência a uma expressão
Uma consulta de sondagem SHALL poder declarar `expressao`, com o identificador de uma expressão do protocolo, no lugar de `texto`. O
texto da consulta é então o da expressão na composição corrente da base, o mesmo da seção 4.
Quando a expressão tem mais de uma consulta, `consulta` SHALL dizer qual: o identificador
dela ou `mais_longa`. Com uma só, `consulta` é dispensável.

#### Scenario: Expressão de consulta única
- **WHEN** uma sondagem da WoS declara `expressao` com a geral, e a geral tem uma só consulta
- **THEN** o roteiro traz, no bloco da consulta, o mesmo texto do bloco da geral da seção 4

#### Scenario: Expressão particionada
- **WHEN** uma sondagem da ERIC declara `expressao` com a geral e `consulta = "mais_longa"`, e a geral tem
  várias consultas
- **THEN** o roteiro traz o texto da consulta da geral com mais caracteres e o identificador
  dela

### Requirement: Transformações declaradas da referência
Uma consulta por referência SHALL poder declarar uma transformação de conjunto fechado,
aplicada na composição da expressão, e não no texto final:
- `sem_proximidade = true` une as âncoras por `AND` no lugar do operador de proximidade;
- `distancia = N`, com N inteiro positivo, mantém o operador de proximidade da base com a
  distância N no lugar da declarada;
- `metade = { faceta = "FCTn", parte = 1 | 2 }` mantém só uma das duas metades contíguas dos
  termos da faceta. A primeira metade fica com o termo excedente;
- `restricao = { termos = [...] }` acrescenta, unido por `AND` e antes das cláusulas de
  filtro, um grupo com os termos em forma literal, no campo das âncoras e com a regra de
  aspas da base.

As transformações se combinam, exceto `sem_proximidade` com `distancia`. No roteiro, a
origem da consulta SHALL nomear cada transformação, e os termos de `restricao` SHALL vir
listados com a marca "fora do protocolo".

#### Scenario: Controle sem proximidade
- **WHEN** uma sondagem da Scopus declara, no controle, `expressao` com a geral e
  `sem_proximidade = true`
- **THEN** o controle é o texto da geral com `AND` entre os grupos das âncoras, e o teste
  com `expressao` com a geral é o texto dela com `W/5`; os dois diferem só nesse operador

#### Scenario: Metades de uma faceta
- **WHEN** uma sondagem da BRAPCI declara dois controles com `expressao` com a geral e `metade` da
  faceta 🟦, partes 1 e 2
- **THEN** cada controle traz a geral com metade dos termos da faceta 🟦, e a união dos termos
  das duas metades, na ordem, é a string inteira da faceta

#### Scenario: Outra distância de proximidade
- **WHEN** uma consulta da WoS declara `expressao` com a geral e `distancia = 15`, e a base
  declara `NEAR` com distância 5
- **THEN** o texto é o da geral com `NEAR/15` entre os grupos das âncoras, e difere do texto
  da geral só nesse operador

#### Scenario: Grupo de restrição
- **WHEN** uma consulta da WoS declara `expressao` com a geral, `sem_proximidade = true` e
  `restricao = { termos = ["machine learning", "deep learning"] }`
- **THEN** o texto é o da geral com `AND` entre as âncoras e com
  `AND TS=("machine learning" OR "deep learning")` antes das cláusulas de filtro, e o roteiro
  lista os dois termos como fora do protocolo

#### Scenario: Strings alteradas depois da declaração
- **WHEN** o quadro terminológico da faceta do domínio educacional muda, e o procedimento da WoS é regenerado
- **THEN** as consultas com `distancia` e com `restricao` trazem a string nova da faceta, sem edição da
  fonte

### Requirement: Referência inválida reprova
A leitura da fonte ou a composição da base MUST reprovar a base com PROTOCOLO_ILEGIVEL,
nomeando a sondagem e a consulta, quando a consulta:
- tem `texto` e `expressao` juntos, ou nenhum dos dois sem `sementes = true`;
- aponta expressão sem bloco na base, ou consulta, faceta ou parte inexistente;
- omite `consulta` numa expressão de várias consultas;
- declara `sem_proximidade` ou `distancia` numa base sem proximidade, ou as duas juntas;
- declara `distancia` igual à da base, ou que não é inteiro positivo;
- declara `restricao` com lista vazia.

#### Scenario: Expressão inexistente
- **WHEN** uma sondagem da WoS declara `expressao` com um identificador que o protocolo não declara
- **THEN** a leitura da WoS reprova, nomeando a sondagem, a consulta 1 e o identificador

#### Scenario: Sem proximidade na base que não a usa
- **WHEN** uma consulta da BRAPCI declara `sem_proximidade = true`, e a BRAPCI não declara
  proximidade
- **THEN** a leitura da BRAPCI reprova, nomeando a sondagem e a transformação

#### Scenario: Distância que não muda a consulta
- **WHEN** uma consulta da WoS declara `distancia = 5`, e a base declara `NEAR/5`
- **THEN** a leitura da WoS reprova, nomeando a sondagem, a consulta e a transformação, porque
  o controle seria cópia do teste

#### Scenario: Proximidade e distância juntas
- **WHEN** uma consulta declara `sem_proximidade = true` e `distancia = 15`
- **THEN** a leitura reprova, nomeando a sondagem, a consulta e as duas transformações

#### Scenario: Restrição vazia
- **WHEN** uma consulta da Scopus declara `restricao = { termos = [] }`
- **THEN** a leitura da Scopus reprova, nomeando a sondagem, a consulta e `restricao`

### Requirement: Consulta literal sem marca de referência
O `texto` de uma consulta de sondagem MUST NOT conter marca de referência a outro trecho do
procedimento: identificador de expressão, de string ou de faceta (`STRn`, `FCTn`), a cor de
uma faceta ou "procedimento gerado". Isso reprova a base com PROTOCOLO_ILEGIVEL, nomeando a
sondagem, a consulta e a marca, e indicando o uso de `expressao`.

#### Scenario: Consulta em prosa
- **WHEN** uma sondagem da Scopus declara em `texto` o identificador da geral seguido de "no procedimento gerado"
- **THEN** a leitura da Scopus reprova, nomeando a sondagem, a consulta 1 e a marca (o identificador), e
  indica `expressao`

#### Scenario: Consulta literal comum
- **WHEN** uma sondagem da WoS declara `texto = "TS=(ontology AND education)"`
- **THEN** essa consulta não reprova

### Requirement: Leituras da sondagem
Cada sondagem SHALL ter ao menos duas leituras em `[[sondagens.leituras]]`, cada uma com
`resultado`, `conclusao` e `estado`, sendo uma delas a do resultado inconclusivo. `estado`
fora do domínio de `situacao`, ou a falta da leitura inconclusiva, MUST reprovar a base com
PROTOCOLO_ILEGIVEL.

#### Scenario: Sondagem sem leitura inconclusiva
- **WHEN** uma sondagem da ERIC tem só as leituras "retorno > 0" e "retorno = 0"
- **THEN** a leitura da ERIC reprova, nomeando a sondagem e a leitura inconclusiva ausente

### Requirement: Roteiro escrito no procedimento
O procedimento gerado SHALL trazer, na tabela de sintaxe da §1, a coluna "Sondagem", com o
`SNDn` ou o motivo de `sem_sondagem`. Quando houver sondagem sem resultado registrado que não
bloqueie a base, a §7 SHALL trazer a subseção `### Sondagens a executar`, só com essas
sondagens, aberta pela linha fixa de segurança: uma consulta por vez, sem nova tentativa
automática, parada diante de captcha, aviso de atividade atípica ou bloqueio. As sondagens
SHALL vir na ordem de `depende_de` e, dentro dela, na ordem do `id`. Dependência de sondagem
registrada SHALL aparecer como "SNDn (registrada)". A sondagem que sustenta capacidade usada
sem lastro não integra procedimento gerado — a base reprova na geração — e o roteiro dela
sai por `buscas sondar --base <base> --sondagem SNDn`, ou pela folha de sessão (`--folha`).

#### Scenario: Ordem por dependência
- **WHEN** uma sondagem depende de outra
- **THEN** a sondagem da qual ela depende aparece antes no roteiro

#### Scenario: Sondagem pendente que não bloqueia
- **WHEN** uma base tem sondagens registradas e uma sem resultado que não sustenta
  capacidade usada pela estratégia
- **THEN** `### Sondagens a executar`, na §7, traz só essa sondagem

#### Scenario: Sondagem que bloqueia a base
- **WHEN** a sondagem da ERIC que sustenta `numero` não tem resultado
- **THEN** `buscas gerar --base eric` reprova, e `buscas sondar --base eric --sondagem SNDn` imprime o roteiro completo,
  sem gerar procedimento

### Requirement: Forma de cada sondagem no roteiro
Cada sondagem SHALL vir em `#### SNDn — <objetivo>`, nesta ordem:
1. os elementos verificados, com a situação atual;
2. os pré-requisitos;
3. cada consulta em bloco cercado que contém só a consulta, pronta para colar, precedida do
   papel e do lugar de submissão; na consulta por referência, também da origem (expressão,
   consulta e transformação) e do número de caracteres;
4. os passos numerados;
5. o que observar;
6. a tabela de leitura, com resultado, conclusão e estado;
7. o resultado registrado vigente, com a citação `(BDn/<id>)`, a data e a leitura, só no
   roteiro impresso de uma sondagem registrada.

O roteiro MUST NOT pedir evidência a guardar em arquivo: o que se registra é o resultado, por
`buscas sondar`.

#### Scenario: Sondagem de proximidade
- **WHEN** a fonte da WoS declara uma sondagem com o teste `TS=(ontology NEAR/5 education)`, o
  controle `TS=(ontology AND education)` e três leituras
- **THEN** o procedimento da WoS traz `#### SNDn — …` com os dois blocos rotulados "teste"
  e "controle", a tabela com as três leituras e a linha "NEAR/x entre grupos" com essa
  sondagem na coluna "Sondagem"

#### Scenario: Consulta por referência no roteiro
- **WHEN** uma sondagem da WoS declara `expressao` com a geral
- **THEN** a linha que precede o bloco diz que a consulta é a geral e o seu número de
  caracteres, e o bloco contém só o texto da geral

#### Scenario: Strings alteradas
- **WHEN** o quadro terminológico muda, as strings e o procedimento da WoS são regenerados
- **THEN** o bloco da sondagem que referencia a geral acompanha o novo texto da geral sem edição da fonte, e o
  procedimento não gerado de novo reprova em `buscas validar`

#### Scenario: Resultado registrado no roteiro
- **WHEN** uma sondagem da Scopus tem resultado registrado e outra da mesma base continua sem resultado
- **THEN** o procedimento gravado traz a sondagem com resultado na tabela das sondagens registradas, com
  a citação calculada do resultado, e a outra no roteiro, sem resultado

#### Scenario: Sem evidência a registrar
- **WHEN** o procedimento de qualquer base é gerado
- **THEN** nenhuma sondagem traz o bloco "Evidência a registrar"

### Requirement: Registro do resultado por comando
`python3 -m rsl buscas sondar --base <base> --sondagem <SNDn>`, com `--retorno`, SHALL gravar, de forma atômica, o
resultado de uma sondagem no bloco de resultados do `sondagens.toml` da base, criando o bloco
quando não existe. O registro da mesma sondagem SHALL substituir o resultado anterior.
Recebe `--retorno CONSULTA RETORNO` uma vez por consulta declarada, em qualquer ordem, `--leitura` (número da leitura
observada, dispensado quando a leitura é calculada, conforme “Leitura calculada no
registro”), `--data-hora` ISO 8601 obrigatório e, opcionais, `--conferido`, `--submetido <k>
<texto>`, `--mensagem <k> <texto>` (mensagem exibida pela interface na consulta k),
`--exportacao <arquivo>` e `--observacao`. O resultado registrado é a evidência da sondagem:
nenhum arquivo de transcrição o acompanha.

#### Scenario: Registro criado pelo comando
- **WHEN** o `sondagens.toml` da ERIC não tem bloco de resultados e se registra uma sondagem
- **THEN** o arquivo ganha o bloco com o resultado, e `buscas validar` não o reprova

#### Scenario: Ajuda do registro
- **WHEN** se executa `buscas sondar -h`
- **THEN** a ajuda mostra os argumentos e diz que `--data-hora` é obrigatório porque o
  registro costuma ser posterior à sondagem, e que `--leitura` é dispensado quando a leitura é
  calculada

#### Scenario: Sondagem refeita substitui a anterior
- **WHEN** a Scopus já tem resultado registrado de uma sondagem e se registra a mesma sondagem de novo em outra data
- **THEN** o bloco da Scopus passa a ter um único resultado dessa sondagem, com o id da data nova, e o anterior não é conservado

#### Scenario: Refeita no mesmo dia
- **WHEN** se registra de novo a mesma sondagem na mesma data do resultado vigente
- **THEN** o resultado é substituído e mantém o id do vigente, no formato de id de resultado da sondagem, ou o id com
  sufixo, quando é esse o vigente, porque a prosa da fonte pode citá-lo

#### Scenario: Registro sem arquivo de evidência
- **WHEN** se executa `buscas sondar --base eric --sondagem SNDn --retorno 1 0 --retorno 2 214 --leitura 2 --data-hora 2026-11-12T15:40`
- **THEN** o resultado é gravado no `sondagens.toml` da ERIC, e nenhum outro arquivo do
  projeto é criado ou alterado

#### Scenario: Mensagem da interface
- **WHEN** se registra uma sondagem da ERIC com `--mensagem 2 "No results matched your query."`
- **THEN** a segunda consulta do resultado traz essa mensagem, ao lado do texto e do retorno

### Requirement: Forma do resultado registrado
O resultado gravado SHALL ter `id` (`snd<n>-<data>`), `sondagem`, `data_hora`, `consultas`
(texto submetido, retorno e, quando houver, mensagem da interface de cada uma), `leitura` (o
número da leitura observada), `leitura_origem` (`calculada` ou `declarada`), `observacao` e
`selo`, e, quando houver exportação,
`exportacao`. `leitura_origem` é opcional no resultado gravado; o registro novo MUST gravá-lo. O resultado e o estado da leitura SHALL ser lidos do roteiro no momento do
cálculo, e não copiados para o resultado. O texto submetido de uma consulta por referência
SHALL ser o literal resolvido no momento do registro, salvo `--submetido`. Ao terminar, o
comando SHALL exibir a citação `BDn/<id>` e, por elemento da sondagem e por capacidade que
ele sustenta, a situação e o estado calculados. O comando MUST NOT alterar o roteiro, o
`adaptador.toml` nem o `estrategia.toml`.

#### Scenario: Sondagem já feita registrada depois
- **WHEN** se executa `buscas sondar --base eric --sondagem SNDn --retorno 1 0 --retorno 2 214 --leitura 2 --data-hora 2026-11-12T15:40`
- **THEN** o bloco da ERIC ganha o resultado da sondagem, com as duas consultas, os
  retornos, a leitura `2` e o selo. A saída mostra a citação calculada do resultado e os elementos dessa sondagem
  com a situação da leitura 2

#### Scenario: Registro de consulta por referência
- **WHEN** se registra da WoS uma sondagem cuja consulta declara `expressao` com a geral
- **THEN** o texto gravado da consulta é o literal da geral naquele momento, não a referência

#### Scenario: Leitura lida da fonte
- **WHEN** um resultado da ERIC aponta uma leitura e essa leitura do roteiro passa a ter outro `estado`
- **THEN** a situação calculada dos elementos acompanha o `estado` novo, sem alteração do
  resultado nem do selo

### Requirement: Conferência das sondagens isolada do registro das execuções
A conferência dos resultados de sondagem, das citações de sondagem e da exportação das
sondagens SHALL ler só o `sondagens.toml` e o `adaptador.toml` da base e a exportação em
`[temporarios] pasta`. O resultado dela MUST NOT mudar com a presença, a ausência ou a
validade do registro das execuções (`execucoes.toml` da pasta da base), e o problema desse
registro MUST NOT ser atribuído às sondagens. O `id` de cada resultado SHALL ter a forma de
resultado de sondagem que a gramática declara; fora dela, reprova só aquela base.

#### Scenario: Registro das execuções ausente
- **WHEN** nenhuma base tem `execucoes.toml` e os resultados de sondagem estão em forma
- **THEN** `buscas validar` não relata problema de sondagem, e a ausência do registro das
  execuções não reprova

#### Scenario: Id fora da forma
- **WHEN** um resultado da WoS tem `id` fora da forma de id de resultado de sondagem
- **THEN** `buscas validar` reprova a WoS, nomeando o resultado e a forma exigida

### Requirement: Exportação de sondagem identificada por hash
A exportação usada numa sondagem SHALL ficar em `[temporarios] pasta`, fora do controle de
versão. O resultado registrado SHALL guardar, em `exportacao`, o nome do arquivo, o SHA-256 e
as contagens calculadas pelo comando: registros, com título, com resumo, com palavras-chave e
com DOI. `buscas validar` MUST reprovar a base quando o arquivo existe e o SHA-256 difere; a
ausência do arquivo não reprova.

#### Scenario: Exportação registrada
- **WHEN** se registra uma sondagem da WoS com `--exportacao` para um arquivo em `[temporarios] pasta`
- **THEN** o resultado traz o nome do arquivo, o SHA-256 e as contagens calculadas dele, e o
  arquivo não entra no controle de versão

#### Scenario: Arquivo ausente num clone
- **WHEN** o resultado de uma sondagem traz `exportacao` e o arquivo não existe em `[temporarios] pasta`
- **THEN** `buscas validar` não reprova por isso

#### Scenario: Arquivo alterado
- **WHEN** o arquivo nomeado em `exportacao` existe e o SHA-256 dele difere do registrado
- **THEN** `buscas validar` reprova a WoS, nomeando o resultado e o arquivo

### Requirement: Sondagens registradas em tabela
A §7 do procedimento gerado SHALL trazer a subseção `### Sondagens registradas`, quando
houver sondagem com resultado registrado, com uma linha por sondagem: sondagem, objetivo,
leitura, conclusão e estado da leitura e a citação `(BDn/<id>)`. A subseção SHALL remeter a
`buscas sondar --base <base> --sondagem SNDn` para o roteiro completo.

#### Scenario: Linha da sondagem registrada
- **WHEN** uma sondagem da ERIC tem resultado registrado com a leitura 1
- **THEN** a tabela da §7 traz a sondagem, o objetivo, a leitura 1, a conclusão e o estado dessa
  leitura e a citação calculada do resultado

#### Scenario: Nenhuma registrada
- **WHEN** nenhuma sondagem da base tem resultado registrado
- **THEN** o procedimento não tem a subseção `### Sondagens registradas`

### Requirement: Roteiro de sondagem registrada sob pedido
`buscas sondar --base <base> --sondagem SNDn`, sem `--retorno`, SHALL imprimir o roteiro completo da sondagem,
na forma de cada sondagem no roteiro, com o resultado vigente, e MUST NOT gravar. Sondagem
inexistente na fonte da base MUST sair com USO, nomeando a sondagem e a base.

#### Scenario: Refazer uma sondagem
- **WHEN** se executa `buscas sondar --base eric --sondagem SNDn`
- **THEN** a saída traz o roteiro completo dessa sondagem com o resultado vigente, e nenhum arquivo
  muda

#### Scenario: Sondagem inexistente
- **WHEN** se executa `buscas sondar --base eric --sondagem SNDn` e a sondagem não existe na base
- **THEN** o comando sai com USO, nomeando a sondagem e a ERIC

### Requirement: Bloco de resultados delimitado no arquivo de sondagens
Os resultados registrados SHALL ficar, no `sondagens.toml` da base, num único bloco no fim
do arquivo, entre o marcador de início e o de fim que a gramática declara, como tabelas
`[[resultados]]`. Só `buscas sondar` grava o bloco; o restante do arquivo é o roteiro,
que o comando MUST preservar byte a byte. Marcador ausente com resultado presente, marcador
repetido ou fora de ordem, ou `[[resultados]]` fora do bloco, MUST reprovar a base com DADOS.

#### Scenario: Roteiro preservado
- **WHEN** se registra uma sondagem da WoS e o roteiro do `sondagens.toml` tem comentários e
  alinhamento próprios
- **THEN** o arquivo muda só dentro do bloco de resultados

#### Scenario: Resultado fora do bloco
- **WHEN** o `sondagens.toml` da Scopus traz `[[resultados]]` antes do marcador de início
- **THEN** `buscas validar` reprova a Scopus com DADOS, nomeando a linha

#### Scenario: Base sem resultado
- **WHEN** o `sondagens.toml` da BRAPCI não tem bloco de resultados
- **THEN** nenhuma sondagem da BRAPCI tem resultado, e a leitura não reprova por isso

### Requirement: Resultado selado pelo comando
Cada resultado SHALL trazer `selo`, o SHA-256 da forma canônica dos seus demais campos,
calculado por `buscas sondar`. `buscas validar` MUST reprovar a base cujo resultado
tem selo ausente ou divergente, nomeando o resultado e dizendo que o resultado se refaz por
`buscas sondar`, e não à mão.

#### Scenario: Retorno editado à mão
- **WHEN** o retorno da consulta 2 de um resultado da WoS é alterado à mão
- **THEN** `buscas validar` reprova a WoS, nomeando esse resultado

#### Scenario: Selo desligado
- **WHEN** a reprovação do selo divergente é desligada no autoteste
- **THEN** o caso do retorno editado à mão falha

### Requirement: Roteiro e registro no mesmo comando
`buscas sondar --base <base> --sondagem <SNDn>` SHALL imprimir o roteiro quando chamado sem `--retorno` e
registrar o resultado quando chamado com `--retorno`. Sem `--retorno`, as opções próprias do
registro (`--leitura`, `--data-hora`, `--conferido`, `--mensagem`, `--submetido`,
`--exportacao`, `--observacao`) MUST sair com USO, sem gravar, nomeando a opção. Sem `SNDn`,
o comando SHALL exigir `--folha` ou `--lote`, com USO.

#### Scenario: Roteiro antes da sondagem
- **WHEN** se executa `buscas sondar --base wos --sondagem SNDn`
- **THEN** a saída traz o roteiro dessa sondagem sem resultado, e nenhum arquivo muda

#### Scenario: Opção de registro sem retorno
- **WHEN** se executa `buscas sondar --base wos --sondagem SNDn --leitura 1 --data-hora 2026-12-02T10:00`
- **THEN** a saída tem o código USO, nomeando `--leitura` e `--data-hora`, e nada é gravado

#### Scenario: Sigla sem sondagem nem lote
- **WHEN** se executa `buscas sondar --base wos`
- **THEN** a saída tem o código USO e nomeia `SNDn`, `--folha` e `--lote`

### Requirement: Leitura declarada como relação entre retornos
Uma leitura de `[[sondagens.leituras]]` SHALL poder declarar `relacao`, uma conjunção de
comparações (`<`, `<=`, `=`, `!=`, `>=`, `>`) entre os retornos das consultas da sondagem,
citados por `RET<k>` na ordem das consultas, e inteiros não negativos, e, opcional, `conferir`,
o texto da verificação qualitativa que o retorno não decide. A leitura inconclusiva MUST NOT
declarar `relacao`. `relacao` que cite consulta inexistente, use operador fora do conjunto ou
não se deixe ler, e `conferir` em leitura sem `relacao`, MUST reprovar a base com
PROTOCOLO_ILEGIVEL, nomeando a sondagem e a leitura. Leitura sem `relacao` continua válida e
é decidida pelo pesquisador.

#### Scenario: Relação válida
- **WHEN** uma leitura de uma sondagem da BRAPCI declara `relacao` com comparações encadeadas entre os retornos de quatro consultas existentes e inteiros não negativos e `conferir = "os registros abertos trazem as duas palavras"`
- **THEN** a leitura da BRAPCI não reprova

#### Scenario: Consulta inexistente na relação
- **WHEN** uma sondagem da BRAPCI tem quatro consultas e uma leitura declara `relacao` que cita o retorno de uma consulta inexistente
- **THEN** a leitura da BRAPCI reprova com PROTOCOLO_ILEGIVEL, nomeando a sondagem, a leitura e o retorno citado

#### Scenario: Relação na leitura inconclusiva
- **WHEN** a leitura inconclusiva de uma sondagem da ERIC declara `relacao`
- **THEN** a leitura da ERIC reprova com PROTOCOLO_ILEGIVEL, nomeando a sondagem e a leitura

### Requirement: Leitura calculada no registro
Quando toda leitura não inconclusiva da sondagem declara `relacao`, `buscas sondar` SHALL
calcular a leitura pelos retornos informados: a única leitura cuja relação se verifica ou,
nenhuma se verificando, a inconclusiva. Retorno com `--mensagem` na mesma consulta SHALL
levar à leitura inconclusiva. O comando MUST recusar a gravação, sem gravar:
- quando mais de uma relação se verifica, com REPROVADO, nomeando as leituras, porque o
  roteiro é ambíguo;
- quando a leitura calculada declara `conferir` e falta `--conferido`, com USO, exibindo o
  texto a conferir;
- quando `--leitura` difere da calculada, com REPROVADO, salvo se `--leitura` aponta a
  inconclusiva e há `--observacao`, que registra a conferência qualitativa que falhou.
Sondagem com alguma leitura não inconclusiva sem `relacao` SHALL continuar exigindo
`--leitura`. O resultado SHALL registrar em `leitura_origem` se a leitura foi `calculada` ou
`declarada`.

#### Scenario: Leitura calculada sem conferência
- **WHEN** uma sondagem da ERIC tem relações nas leituras e se executa `buscas sondar --base eric --sondagem SNDn --retorno 1 0 --retorno 2 214 --data-hora 2026-11-12T15:40`
- **THEN** o resultado é gravado com a leitura cuja relação se verifica e
  `leitura_origem = "calculada"`

#### Scenario: Conferência qualitativa exigida
- **WHEN** a leitura calculada de uma sondagem da BRAPCI declara `conferir` e falta `--conferido`
- **THEN** nada é gravado, e a saída tem o código USO e mostra o texto a conferir

#### Scenario: Conferência qualitativa que falhou
- **WHEN** os retornos verificam a leitura 1 de uma sondagem da BRAPCI, mas os registros abertos não
  trazem as duas palavras, e se passa `--leitura 2 --observacao "registros sem a segunda
  palavra"`, sendo a 2 a inconclusiva
- **THEN** o resultado é gravado com a leitura 2 e `leitura_origem = "declarada"`

#### Scenario: Leitura declarada contra o cálculo
- **WHEN** a relação da leitura 1 se verifica e se passa `--leitura 3`, que não é a
  inconclusiva
- **THEN** nada é gravado, e a saída tem o código REPROVADO, nomeando a leitura calculada e a
  declarada

#### Scenario: Roteiro ambíguo
- **WHEN** as relações das leituras 1 e 2 se verificam com os mesmos retornos
- **THEN** nada é gravado, e a saída tem o código REPROVADO, nomeando as duas leituras

### Requirement: Folha de sessão das sondagens
`buscas sondar --base <base> --folha [<SNDn> ...]` SHALL gravar, no arquivo de
`[saidas] folha_sondagens` da pasta de `[saidas]`, a folha de sessão da base: para cada
sondagem pedida ou, sem `SNDn`, para cada sondagem sem resultado registrado, na ordem das
dependências (`depende_de` e, dentro dela, o `id`), o texto de cada consulta e os campos a preencher
(`retorno`, `mensagem`, `submetido`, `data_hora`, `leitura`, `conferido`, `exportacao`,
`observacao`), com o texto de `conferir` de cada leitura. O comando MUST NOT alterar a pasta
da base. Folha existente MUST NOT ser sobrescrita sem `--substituir`, com USO. A chave
`[saidas] folha_sondagens` ausente MUST terminar com CONFIGURACAO, nomeando-a.

#### Scenario: Folha das pendentes
- **WHEN** a BRAPCI não tem resultado registrado e se executa `buscas sondar --base brapci --folha`
- **THEN** a folha traz todas as sondagens da BRAPCI na ordem das dependências, e o
  `sondagens.toml` não muda

#### Scenario: Folha preenchida protegida
- **WHEN** a folha da BRAPCI existe e se executa `buscas sondar --base brapci --folha`
- **THEN** nada é gravado, e a saída tem o código USO e nomeia `--substituir`

### Requirement: Registro em lote
`buscas sondar --base <base> --lote <arquivo>` SHALL registrar cada sondagem preenchida da folha
pelas mesmas regras do registro individual, inclusive a leitura calculada. Sondagem sem
nenhum `retorno` preenchido SHALL ser ignorada e listada. Se alguma sondagem preenchida for
recusada, o comando MUST NOT gravar nenhuma, MUST listar todas as recusas e MUST terminar
com o código mais grave entre elas. Sem recusa, SHALL gravar todas numa só escrita atômica do
bloco de resultados e exibir, por sondagem, a citação e a situação calculada. `--lote` com
`SNDn` ou com opção de registro individual MUST sair com USO.

#### Scenario: Lote aceito
- **WHEN** a folha da BRAPCI traz quatro sondagens preenchidas e as demais em branco
- **THEN** o bloco ganha os quatro resultados numa só gravação, e a saída lista as demais como
  ignoradas

#### Scenario: Lote com uma recusa
- **WHEN** uma sondagem preenchida da folha tem menos retornos que consultas
- **THEN** nenhum resultado é gravado, e a saída lista a recusa dessa sondagem e termina com USO

### Requirement: Expressão restrita às sementes
Com `expressao`, o grupo das sementes SHALL entrar unido por `AND` ao texto da consulta,
depois das demais transformações e antes das cláusulas de filtro, e SHALL combinar-se com
`sem_proximidade`, `distancia`, `metade` e `restricao`.

#### Scenario: Expressão com distância e sementes
- **WHEN** uma consulta da Scopus declara `expressao` com a geral, `distancia = 3` e
  `sementes = true`, a fonte declara `doi = "DOI({doi})"`, e o arquivo de sementes espera na
  Scopus duas sementes, ambas com DOI
- **THEN** o texto é o da geral com `W/3` entre as âncoras e com
  `AND (DOI(<doi de uma>) OR DOI(<doi de outra>))` das duas sementes, antes das cláusulas de filtro

### Requirement: Sementes nomeadas no roteiro
No roteiro, a origem da consulta com `sementes = true` SHALL nomear a restrição às sementes e
listar os identificadores das sementes do grupo; as esperadas na base sem DOI SHALL vir
listadas como fora do grupo.

#### Scenario: Origem com as sementes
- **WHEN** a consulta da geral com `distancia = 3` e `sementes = true` da Scopus inclui duas sementes
  com DOI, e a Scopus espera também uma semente sem DOI
- **THEN** a origem nomeia a distância, a restrição às sementes e os identificadores das duas
  sementes do grupo, e lista a semente sem DOI como fora do grupo

### Requirement: Sondagem declarada em roteiro executável
Cada `[[sondagens]]` da fonte da base SHALL ter os campos que a gramática declara: `id`
(`SNDn`, em sequência por base), `elementos` (elementos de `[[sintaxe]]` ou regras de
`[[regras_de_montagem]]` da mesma fonte), `objetivo`, `pre_requisitos`, `consultas`,
`passos`, `observar` e `leituras`; `depende_de` e `apura` são opcionais. O campo ausente, o
campo desconhecido ou o elemento que não existe, MUST reprovar a base com
PROTOCOLO_ILEGIVEL, nomeando a sondagem e o campo.

#### Scenario: Elemento inexistente
- **WHEN** uma sondagem da WoS aponta o elemento "Proximidade entre frases", que não está em
  `[[sintaxe]]`
- **THEN** a leitura da WoS reprova, nomeando a sondagem e o elemento

#### Scenario: Campo fora do conjunto no roteiro
- **WHEN** uma sondagem da WoS declara campo fora do conjunto
- **THEN** a leitura da WoS reprova com PROTOCOLO_ILEGIVEL, nomeando a sondagem e o campo
  desconhecido

### Requirement: Registro de sondagem recusado sem lastro
`buscas sondar` MUST recusar a gravação, sem gravar, quando:
- a sigla não é base do protocolo, com o código USO;
- o roteiro não declara a sondagem, com PROTOCOLO_ILEGIVEL;
- falta, repete ou nomeia consulta inexistente em `--retorno CONSULTA RETORNO`, com USO;
- a leitura não existe, com USO;
- falta `--data-hora`, com USO;
- `--mensagem` ou `--submetido` nomeia consulta que não existe, com USO;
- o arquivo de `--exportacao` não existe, com DADOS;
- o arquivo de `--exportacao` fica fora de `[temporarios] pasta`, com USO;
- se passa opção desconhecida, com USO;
- o bloco de resultados está fora da forma, ou algum resultado tem selo divergente, com
  DADOS.

#### Scenario: Retorno faltando na sondagem
- **WHEN** se executa `buscas sondar --base eric --sondagem SNDn --retorno 1 0
  --leitura 2 --data-hora 2026-11-12T15:40`
- **THEN** nada é gravado, e a saída tem o código USO, nomeando as consultas sem retorno

#### Scenario: Opção desconhecida no registro
- **WHEN** se executa `buscas sondar --base eric --sondagem SNDn --retorno 1 0 --retorno 2 214 --leitura 2 --data-hora 2026-11-12T15:40 --inexistente x`
- **THEN** nada é gravado, e a saída tem o código USO e nomeia a opção como desconhecida

#### Scenario: Exportação em data/
- **WHEN** se executa `buscas sondar --base wos --sondagem SNDn ... --exportacao data/SNDn.ris`
- **THEN** nada é gravado, e a saída tem o código USO e diz que a exportação fica em
  `[temporarios] pasta`

#### Scenario: Mensagem de consulta inexistente
- **WHEN** uma sondagem da ERIC declara duas consultas e se passa `--mensagem 3 "..."`
- **THEN** nada é gravado, e a saída tem o código USO, nomeando a consulta 3

#### Scenario: Bloco adulterado
- **WHEN** um resultado da WoS foi editado à mão e se registra uma sondagem da WoS
- **THEN** nada é gravado, e a saída tem o código DADOS, nomeando o resultado de selo
  divergente

### Requirement: Resultado de sondagem registrado e conferido
`buscas validar` MUST reprovar só aquela base quando um resultado do bloco de resultados:
- não tem um campo obrigatório;
- traz campo desconhecido;
- repete o `id` na base;
- repete a `sondagem` na base;
- tem `sondagem` que não existe no roteiro da base;
- tem `leitura` que não é inteiro, ou fora das leituras declaradas;
- tem selo ausente ou divergente.

#### Scenario: Resultado de sondagem inexistente
- **WHEN** o bloco da ERIC tem um resultado que aponta uma sondagem que o roteiro da ERIC não tem
- **THEN** `buscas validar` reprova a ERIC, nomeando o resultado e a sondagem

#### Scenario: Campo fora do conjunto no resultado
- **WHEN** um resultado da WoS traz campo fora do conjunto
- **THEN** `buscas validar` reprova a WoS, nomeando o resultado e o campo desconhecido

#### Scenario: Resultado ainda não levado à fonte
- **WHEN** um resultado registrado de uma sondagem da ERIC tem a leitura de estado `medicao` e o `adaptador.toml` da
  ERIC não foi editado
- **THEN** os elementos dessa sondagem já têm a situação `medicao` calculada, e `buscas validar` não
  reprova por isso: não há mudança a levar à fonte

#### Scenario: Citação de outro resultado
- **WHEN** a prosa da WoS cita uma citação de sondagem que não resolve no bloco de resultados, e há resultado vigente dessa sondagem
- **THEN** `buscas validar` reprova a WoS, nomeando a citação que não resolve no bloco de
  resultados e o resultado vigente

#### Scenario: Resultado admitido
- **WHEN** o resultado tem todos os campos, leitura declarada e selo que confere
- **THEN** essa dimensão não reprova

### Requirement: Resultado de sondagem em arquivo da base
O resultado registrado de sondagem SHALL ficar só no bloco de resultados do `sondagens.toml`
da base, com no máximo um resultado por sondagem. Nenhum outro arquivo do projeto SHALL
guardar resultado de sondagem.

#### Scenario: Arquivo de sondagens ausente
- **WHEN** nenhum `sondagens.toml` tem bloco de resultados e se executa `buscas validar` ou
  `buscas gerar`
- **THEN** nenhuma base reprova por isso, e o roteiro sai sem resultado registrado

#### Scenario: Resultado repetido da mesma sondagem
- **WHEN** o bloco da Scopus tem dois resultados da mesma sondagem
- **THEN** `buscas validar` reprova a Scopus, nomeando a sondagem repetida

#### Scenario: Resultado de sondagem fora da pasta da base
- **WHEN** existe arquivo de resultado de sondagem em `[execucao] pasta`, fora da pasta de uma base
- **THEN** `projeto validar --configuracao` reprova, nomeando o arquivo, porque o resultado de sondagem fica
  no `sondagens.toml` da pasta da base (`[execucao] buscas`)

### Requirement: O que a sondagem apura
O campo `apura` da sondagem SHALL aceitar `"sintaxe"` ou `"retorno"`; ausente, vale
`"sintaxe"`. Outro valor MUST reprovar a base com PROTOCOLO_ILEGIVEL, nomeando a sondagem e o
domínio. A sondagem com `apura = "retorno"` mede volume e MUST ter `elementos` vazio; com
elemento, MUST reprovar a base com PROTOCOLO_ILEGIVEL, nomeando a sondagem. `buscas validar`
SHALL relatar como sem elemento só a sondagem de sintaxe com `elementos` vazio.

#### Scenario: Sondagem de retorno sem elemento
- **WHEN** uma sondagem da WoS declara `apura = "retorno"` e `elementos = []`
- **THEN** `buscas validar` não relata essa sondagem

#### Scenario: Sondagem de sintaxe sem elemento
- **WHEN** uma sondagem da WoS não declara `apura` e tem `elementos = []`
- **THEN** `buscas validar` relata essa sondagem como sondagem sem elemento, e o código não muda por
  esse relato

#### Scenario: Sondagem de retorno com elemento
- **WHEN** uma sondagem da WoS declara `apura = "retorno"` e lista um elemento
- **THEN** a leitura da WoS reprova com PROTOCOLO_ILEGIVEL, nomeando a sondagem

#### Scenario: Valor fora do domínio
- **WHEN** uma sondagem da WoS declara `apura = "volume"`
- **THEN** a leitura da WoS reprova com PROTOCOLO_ILEGIVEL, nomeando a sondagem e o domínio de `apura`

### Requirement: Sondagem sem resultado relatada
`buscas validar` SHALL relatar cada sondagem da base sem resultado vigente no bloco de
resultados, de sintaxe ou de retorno, nomeando-a, na ordem das sondagens da §7. A sondagem com
resultado vigente MUST NOT ser relatada. O relato MUST NOT alterar o código de saída, respeita
`--base` e sai também em `--json`.

#### Scenario: Sondagem de retorno pendente
- **WHEN** uma sondagem da WoS declara `apura = "retorno"` e não tem resultado no bloco de resultados
- **THEN** `buscas validar` relata essa sondagem da WoS como sondagem sem resultado registrado, e o
  código de saída é o mesmo sem esse relato

#### Scenario: Sondagem de sintaxe pendente
- **WHEN** uma sondagem de sintaxe da ERIC, com elemento, não tem resultado no bloco de
  resultados
- **THEN** `buscas validar` relata essa sondagem como sem resultado registrado

#### Scenario: Sondagem registrada
- **WHEN** uma sondagem da WoS tem resultado vigente no bloco de resultados
- **THEN** `buscas validar` não relata essa sondagem como sem resultado registrado

#### Scenario: Restrição à base
- **WHEN** a WoS e a Scopus têm sondagem sem resultado e se executa
  `buscas validar --base scopus`
- **THEN** só a sondagem da Scopus é relatada

### Requirement: Orientação da sondagem sem resultado
Quando o bloco RELATOS de `buscas validar` trouxer sondagem sem resultado registrado, SHALL
terminar com uma só orientação para o tipo, que nomeia `buscas sondar --base <sigla>
--sondagem <SNDn>` para o roteiro e o registro por `--retorno` ou pela folha (`--folha`,
`--lote`). A orientação MUST NOT alterar o código de saída.

#### Scenario: Orientação da sondagem pendente
- **WHEN** o bloco RELATOS traz duas sondagens sem resultado registrado
- **THEN** o bloco termina com uma só orientação para elas, que nomeia `buscas sondar`,
  `--retorno` e a folha

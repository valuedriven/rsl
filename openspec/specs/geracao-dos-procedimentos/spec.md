# geracao-dos-procedimentos Specification

## Purpose

Compor o procedimento de busca de cada base, inteiro, a partir do protocolo, do arquivo de
sementes, da fonte da base e da flexão dos termos, de modo que o arquivo seja reprodutível,
tenha a mesma forma em todas as bases e não possa divergir das suas fontes sem reprovar.

## Requirements

### Requirement: Procedimento inteiro é saída de geração
O procedimento de busca de cada base, no arquivo `procedimento.md` da pasta da base
(`pasta-de-busca-por-base`), SHALL ser inteiramente produzido por `buscas gerar`.
Nenhuma parte dele é autoral, e toda correção se faz na fonte, no protocolo ou no arquivo de
sementes.

#### Scenario: Prosa vem da fonte
- **WHEN** o pesquisador reescreve `[prosa] como_executar` do `estrategia.toml` da pasta `wos` de `[execucao] buscas` e
  executa `buscas gerar --base wos --gravar`
- **THEN** a subseção "Como executar" do `procedimento.md` da pasta `wos` de `[execucao] buscas` passa a ser o campo
  reescrito, e nada mais muda

### Requirement: Origem de cada parte do procedimento
O conteúdo de cada parte do procedimento gerado SHALL vir só da origem que a gramática
declara para ela: o protocolo, o arquivo de sementes filtrado pela base, os arquivos da
fonte da base, o arquivo de exceções, os resultados registrados das sondagens ou o texto
fixo. Os cenários dão a correspondência.

#### Scenario: Correspondência das partes
- **WHEN** se gera o procedimento de qualquer base
- **THEN** cada parte vem desta origem:

  | Parte | Origem |
  | --- | --- |
  | título | nome da base na tabela de bases do protocolo |
  | §1 tabela de sintaxe, notas | `[[sintaxe]]` e `[prosa] notas_sintaxe` do `adaptador.toml`, com a situação e a citação calculadas |
  | §1 capacidades | `[adaptador]` do `adaptador.toml`, com o estado calculado |
  | §2 | `[[criterios]]` do `estrategia.toml`, com os IDs conferidos contra o protocolo |
  | §3 mapa, declaração, redução | facetas do protocolo, `[cobertura]`, `reducao` da tabela do termo em `[protocolo] termos` |
  | §3 blocos de string | STR do protocolo, `[cobertura]`, `[composicao]`, `[[subconjuntos]]`, `subconjuntos` da tabela do termo, `[[radical]]` e flexão |
  | §4 composição e tabela de execução | composição e papéis do protocolo; `[execucao]` |
  | §4 montagem, curadas, proximidade | `[[regras_de_montagem]]` do `adaptador.toml`, `[[curadas]]`, `[prosa] estrategia_de_proximidade` |
  | §4 expressões e blocos | composição do protocolo, blocos de string, `[composicao]`, cláusulas de `[[criterios]]`, partição |
  | §5 | sementes cuja lista `bases` contém a sigla, observação de `[[sementes]]` do `estrategia.toml`, texto fixo, `[prosa] notas_sementes` |
  | §6 linhas fixas | texto fixo da gramática, condicionado ao estatuto das expressões; `[prosa] notas_execucao` |
  | §6 como executar, ressalvas | `[prosa] como_executar`, `ressalvas` |
  | §6 variantes previstas | orientação geral e escada do protocolo, `[[variantes]]` do `estrategia.toml`, texto fixo da regra de cada classe |
  | §7 roteiro | `[[sondagens]]` do `sondagens.toml`, sem resultado registrado |
  | §7 sondagens registradas | bloco de resultados do `sondagens.toml`, com a leitura e a conclusão lidas do roteiro |

#### Scenario: Semente com DOI no arquivo de sementes
- **WHEN** uma semente tem `doi` no arquivo de sementes e `bases = ["brapci"]`
- **THEN** a linha dessa semente no procedimento da BRAPCI traz o DOI

#### Scenario: Resultado registrado sem o registro das execuções
- **WHEN** uma sondagem da Scopus tem resultado no `sondagens.toml` da Scopus e
  nenhuma base tem `execucoes.toml`
- **THEN** a tabela das sondagens registradas da Scopus traz a citação e a data do
  resultado: o gerador não lê o registro das execuções

### Requirement: Esqueleto único
Todo procedimento gerado SHALL ter o mesmo esqueleto, declarado na gramática:
- os títulos e a sua ordem;
- o separador entre seções;
- as colunas das tabelas;
- o formato do título de cada expressão, `### EBn (<função>)`;
- a linha `- Execução: <forma>`.

A subseção opcional SHALL aparecer só quando há dado ou campo de `[prosa]` que a alimente. Número
calculado (de consultas, de termos, de partes) MUST NOT aparecer em prosa. O rótulo "parte k
de n" das partições é a única exceção.

#### Scenario: Subseção sem fonte
- **WHEN** a fonte da Scopus não tem `[prosa] estrategia_de_proximidade`
- **THEN** o procedimento da Scopus não tem a subseção "Estratégia de proximidade"

#### Scenario: Linha condicionada ao estatuto
- **WHEN** uma fonte declara as complementares como derivadas que não se executam
- **THEN** o procedimento não traz a linha de fidelidade, que só existe quando alguma
  expressão do estatuto de fidelidade se executa

### Requirement: Composição dos blocos de expressão
O bloco de cada expressão que se executa SHALL ser a composição do protocolo, com:
- o grupo de cada faceta entre parênteses;
- a proximidade de `[composicao]` entre as âncoras;
- as cláusulas de `[[criterios]]` com `destino = "consulta"`.

Expressão derivada que não se executa MUST NOT ter bloco.

#### Scenario: Filtros da seção 2
- **WHEN** a fonte da WoS declara um critério com `destino = "consulta"` e `clausula =
  "PY=(2017-2026)"`, e um critério com `destino = "variante"`
- **THEN** os blocos das expressões que se executam trazem `AND PY=(2017-2026)`, com o `AND` posto pela
  composição, e a cláusula da variante não entra em bloco nenhum

#### Scenario: Derivada sem bloco
- **WHEN** uma complementar é derivada localmente
- **THEN** a subseção dela não tem bloco cercado

### Requirement: Consultas de campo e subconjuntos
Com `[[consultas_de_campo]]`, cada expressão executada SHALL ser escrita como uma consulta
por entrada, rotulada `<n><letra>`, com a faceta indicada na string e no campo declarados.
As demais facetas ficam iguais em todas as consultas. O subconjunto SHALL trazer só os
termos que declara. Termo de subconjunto ou de forma radical que não está na STR da faceta,
nem é subsumido por termo dela, MUST reprovar a base.

#### Scenario: Duas consultas de campo
- **WHEN** a fonte da ERIC declara `a` = a STR da faceta dos artefatos de representação e
  organização do conhecimento em `title` e `b` = o subconjunto `b` dessa STR em `abstract`,
  com `disjuncao = "em_linha"`
- **THEN** a geral é escrita nas consultas `<n>a…` e `<n>b…`, com a faceta do domínio
  educacional idêntica em todas

#### Scenario: Disjunção em consultas separadas
- **WHEN** a fonte da ERIC declara as consultas de campo `a` e `b` e `[composicao] disjuncao
  = "consultas_separadas"`, e a expressão é `STRn AND STRn AND (STRn OR STRn)`
- **THEN** a expressão é escrita nas consultas `<n>a`, `<n>b`, `<n>c` e `<n>d`, uma por par de consulta de
  campo e alternativa da disjunção, rotuladas "<rótulo da consulta de campo> × <rótulo da
  faceta>"; a disjunção não aparece dentro de nenhuma consulta

### Requirement: Partição pelo teto de caracteres
Com teto numérico, a geração SHALL partir o grupo OR de maior comprimento entre as facetas
que não são âncora, em partes contíguas, até cada consulta caber no teto. A partição MUST
NOT retirar termo nem partir o grupo de uma âncora. A união dos termos das partes SHALL ser
conferida contra o grupo original.

Os casos abaixo MUST reprovar, nomeando a base, a expressão e o comprimento:
- as âncoras sozinhas não cabem no teto;
- `[execucao] forma = "unica"` exige partição.

#### Scenario: Expressão acima do teto
- **WHEN** a fonte da ERIC declara teto 1400 e a consulta 4a composta passa disso
- **THEN** o gerador produz as consultas `4a1`, `4a2`…, todas dentro de 1.400 caracteres,
  com as âncoras íntegras, e a união dos termos é a do grupo original

#### Scenario: Âncoras acima do teto
- **WHEN** o teto é menor que o comprimento das duas âncoras juntas
- **THEN** `buscas gerar` reprova, nomeando a base, a expressão e o comprimento, e
  não grava

### Requirement: Ensaio antes de gravar
`buscas gerar [--base <base>]` SHALL exibir a diferença entre o procedimento gravado e o
gerado, por base e por seção. A diferença inclui os termos a acrescentar e a retirar em cada
bloco e as formas da flexão com a sua origem. O ensaio MUST sair com REPROVADO quando há
diferença, e não grava. Sem sigla, o comando age sobre todas as bases da tabela do
protocolo.

#### Scenario: Ensaio com diferença
- **WHEN** a fonte da WoS acabou de ganhar uma variante em `variantes.md`
- **THEN** `buscas gerar --base wos` mostra a subseção acrescentada, não grava e sai com
  REPROVADO

### Requirement: Gravação atômica do procedimento
Com `--gravar`, `buscas gerar` SHALL substituir o arquivo inteiro, de forma atômica,
depois de reler as fontes, e SHALL criar o procedimento ainda inexistente. A gravação MUST
ser recusada quando:
- uma fonte mudou durante a execução;
- a leitura reprova;
- uma flexão é indecidível.

#### Scenario: Gravação interrompida
- **WHEN** a gravação falha antes de terminar
- **THEN** o procedimento anterior permanece intacto

#### Scenario: Flexão indecidível
- **WHEN** uma STR tem `classificação facetada`, sem exceção, e a base declara plural
  explícito em pt
- **THEN** `buscas gerar --gravar` reprova, nomeando o termo, e não grava

### Requirement: Procedimento editado à mão reprova
`buscas validar` SHALL gerar em memória o procedimento de cada base e reprovar a base
cujo arquivo gravado difere. A reprovação nomeia a base, a primeira linha divergente e
`buscas gerar --base <base> --gravar` como correção. As demais bases não são afetadas.

#### Scenario: Termo acrescentado à mão
- **WHEN** alguém acrescenta à mão um termo ao bloco da geral do procedimento da Scopus
- **THEN** `buscas validar` reprova a Scopus, nomeando a linha e `buscas gerar --base scopus --gravar`; as demais bases passam

#### Scenario: Prosa editada no procedimento
- **WHEN** alguém corrige uma ressalva diretamente no procedimento da WoS
- **THEN** `buscas validar` reprova a WoS; a correção tem de ir a `ressalvas` na fonte

### Requirement: Autoteste prova a geração
O autoteste SHALL provar, numa cópia, cada caso abaixo:
- o procedimento editado à mão reprova só a sua base;
- a gravação produz um arquivo igual ao gerado em memória;
- a gravação interrompida deixa o arquivo intacto;
- a partição respeita o teto e conserva os termos;
- âncoras acima do teto impedem a gravação;
- a expressão derivada não ganha bloco;
- a subseção sem fonte não aparece.

Cada caso MUST falhar com a conferência ou a recusa correspondente desligada.

#### Scenario: Conferência de igualdade desligada
- **WHEN** a comparação entre o arquivo e a geração é desligada
- **THEN** o caso do procedimento editado à mão falha

### Requirement: Ensaio mostra variante do engine e forma do adaptador
O ensaio de `buscas gerar` SHALL listar, por base, faceta e idioma, cada variante de
padrão ou singularização acrescentada pelo engine e cada forma de número ou truncamento
acrescentada pelo adaptador, com a origem. Variante não listada MUST NOT entrar no
procedimento.

#### Scenario: Variante listada
- **WHEN** o engine gera `prática de ensino` para `prática educacional`
- **THEN** o ensaio lista a variante e a origem `padrão N+PREP+N`

#### Scenario: Forma de número listada
- **WHEN** o adaptador acrescenta `práticas educacionais` por plural explícito
- **THEN** o ensaio lista a forma e a origem `regra` ou `exceção`

#### Scenario: Sem diferença
- **WHEN** o procedimento gravado é igual ao gerado
- **THEN** o ensaio diz que não há diferença, e nada é gravado

### Requirement: Sete seções do procedimento
O esqueleto do procedimento SHALL ter, nesta ordem, as seções: 1. estado de verificação da
sintaxe e capacidades; 2. critérios de elegibilidade e sua implementação; 3. strings por
faceta e declaração de cobertura; 4. expressões e consultas operacionais; 5. conjunto-semente
e procedimento de recuperação das sementes; 6. instruções de execução, exportação, registro, variantes e
ressalvas; 7. sondagens pendentes e registradas.

#### Scenario: Títulos e ordem
- **WHEN** se gera o procedimento de qualquer base
- **THEN** os títulos de nível 2 são os sete acima, nessa ordem, cada um com o seu número

#### Scenario: Como executar na §6
- **WHEN** se gera o procedimento da WoS
- **THEN** "Como executar" e "Variantes previstas" vêm na §6, antes das ressalvas, e a §4
  traz só a composição, a tabela de execução e os blocos das expressões

#### Scenario: Sondagens na §7
- **WHEN** a WoS tem uma sondagem sem resultado, sem sustentar capacidade usada pela
  estratégia, e oito sondagens registradas
- **THEN** a §7 traz `### Sondagens a executar` com essa sondagem e
  `### Sondagens registradas` com as oito, e a §1 traz só a tabela de sintaxe e a de
  capacidades

### Requirement: Variantes ordenadas pela escada
A subseção "Variantes previstas" da §6 SHALL abrir com a orientação geral do protocolo e
agrupar as variantes por classe, na ordem contingência, revocação, precisão, medição. Em
`revocacao` e `precisao`, a ordem SHALL ser a dos degraus na escada e, no mesmo degrau, a da
declaração; o título SHALL trazer o degrau e o ajuste. A ordem de declaração MUST NOT alterar
a ordem gerada. Base sem variantes não traz a subseção.

#### Scenario: Ordem pela escada
- **WHEN** a WoS declara, nesta ordem, variantes nos degraus de precisão e de revocação
- **THEN** a §6 traz o degrau de revocação na revocação e, na precisão, o degrau de precisão
  de menor ordem antes do de maior

#### Scenario: Base sem variantes
- **WHEN** a fonte de uma base não declara `[[variantes]]`
- **THEN** a §6 não traz a subseção "Variantes previstas"

### Requirement: Disparo e regra de cada variante
Cada variante SHALL trazer o disparo, com o parâmetro citado pelo nome e pelo comando que
exibe o valor, sem transcrever o valor, e o texto fixo da classe: contingência, registro como
adaptação e união por deduplicação; revocação e precisão, medição contra o conjunto-semente,
reprovação abaixo do limiar e adoção por emenda; medição, execução fora do corpus. O degrau do
operador `NOT` SHALL exigir, além disso, listar e inspecionar os registros que a negação
retira, antes da adoção.

#### Scenario: Disparo por volume
- **WHEN** a Scopus declara uma variante de precisão com `disparo = "volume"`
- **THEN** o texto do disparo cita `capacidade_filtragem` e `python3 -m rsl projeto mostrar
  --configuracao`, e não traz o número

#### Scenario: Negação
- **WHEN** a ERIC declara uma variante no degrau da escada cujo ajuste é o operador `NOT`
- **THEN** a variante gerada traz a exigência de listar e inspecionar os registros retirados

### Requirement: Composição dos blocos de string por faceta
O bloco de string de cada faceta SHALL conter os termos da string genérica produzida pelo
engine a partir da STR visual, nos idiomas que `[cobertura]` declara, menos a redução, depois
da seleção das classes de derivação do adaptador, sem filtro por linha do controle
terminológico. Somam-se a eles as formas de número da flexão (`flexao-dos-termos`), na ordem
da string genérica, cada uma logo depois do seu termo. Termo repetido entra uma vez. O campo,
a forma do campo e as aspas SHALL ser os de `[composicao]`.

#### Scenario: Termo novo na STR
- **WHEN** a string genérica da faceta do domínio educacional ganha `plataforma educacional`,
  sem exceção, e a fonte da Scopus declara essa faceta em pt com plural explícito
- **THEN** o ensaio de `buscas gerar --base scopus` lista, na STR dessa faceta e em cada
  expressão com ela, `"plataforma educacional"` e `"plataformas educacionais"` a acrescentar

#### Scenario: Variante de padrão
- **WHEN** a string genérica da faceta das práticas do processo de ensino-aprendizagem traz
  `prática educacional` e a base declara a classe `padrao`
- **THEN** o bloco de STR dessa faceta traz também `prática de ensino`, no mesmo idioma do
  termo, com a origem da variante

#### Scenario: Classe não declarada
- **WHEN** a base não declara a classe `padrao`
- **THEN** o bloco de STR dessa faceta não traz as variantes de padrão

#### Scenario: Termo reduzido
- **WHEN** a tabela de `massive open online course` (faceta do domínio educacional) em
  `[protocolo] termos` traz
  `reducao = { eric = "…" }`
- **THEN** nenhum bloco da ERIC o contém

#### Scenario: Prefixo por termo e aspas só na locução
- **WHEN** a fonte da ERIC declara a faceta das práticas do processo de ensino-aprendizagem
  com campo `abstract`, `forma = "prefixa"` e `aspas = "locucao"`
- **THEN** o bloco de STR dessa faceta traz `abstract:pedagogy` e `abstract:"teaching strategy"`

### Requirement: Selo do quadro no procedimento
O procedimento gerado de cada base SHALL registrar, no aviso de geração, o selo do quadro
terminológico de que foi gerado. O selo SHALL ser calculado dos dados lidos: os termos de cada
faceta, linha e idioma do quadro e as contagens de flexão do arquivo de termos. Mudança só de
comentário, espaço ou ordem das tabelas MUST NOT mudar o selo. `buscas validar` MUST reprovar
o procedimento sem selo ou com selo diferente do atual, nomeando a base e mandando gerar com
`buscas gerar --base <base> --gravar`.

#### Scenario: Procedimento recém-gerado
- **WHEN** se executa `buscas gerar --base eric --gravar`
- **THEN** o aviso do procedimento traz o selo do quadro atual, e `buscas validar --base eric`
  não acusa o selo

#### Scenario: Comentário no quadro
- **WHEN** o pesquisador acrescenta só um comentário ao arquivo do quadro
- **THEN** o selo não muda, e nenhuma validação acusa o quadro alterado

#### Scenario: Procedimento sem selo
- **WHEN** o procedimento gravado de uma base não traz selo
- **THEN** `buscas validar` reprova, nomeando a base e mandando gerar o procedimento

### Requirement: Quadro alterado desde a geração reprova o protocolo
`protocolo validar`, sem atributo ou com `--termos`, MUST reprovar quando o selo atual do
quadro difere do selo registrado no procedimento de alguma base da tabela de bases. A mensagem
SHALL nomear cada base defasada e mandar executar `buscas gerar --gravar` e, em seguida,
`buscas validar`. A conferência SHALL ler só o selo registrado, sem gerar o procedimento.
`protocolo validar` com outro atributo MUST NOT fazer essa conferência. Base sem procedimento
gravado SHALL ser nomeada como defasada.

#### Scenario: Termo retirado do quadro
- **WHEN** o pesquisador retira `learning` do quadro da faceta do domínio educacional em en e não regenera as bases
- **THEN** `protocolo validar` termina com REPROVADO, nomeando as bases cujo procedimento foi
  gerado do quadro anterior, e manda executar `buscas gerar --gravar` e `buscas validar`

#### Scenario: Bases regeneradas
- **WHEN** depois da edição se executa `buscas gerar --gravar`
- **THEN** `protocolo validar` não acusa o quadro alterado

#### Scenario: Contagem alterada
- **WHEN** o pesquisador muda a contagem de `educacional` de `nao_contavel` para `irregular`
- **THEN** `protocolo validar --termos` reprova, nomeando as bases defasadas

#### Scenario: Outro componente
- **WHEN** o quadro foi alterado e se executa `protocolo validar --criterios`
- **THEN** a saída não acusa o quadro alterado

#### Scenario: Conferência desligada no autoteste
- **WHEN** o autoteste desliga a comparação do selo e altera o quadro sem regenerar
- **THEN** o caso do quadro alterado falha, e o autoteste prova que, com a comparação,
  `protocolo validar` reprova

### Requirement: Exclusão na consulta da base
Com a STR de exclusão presente, o bloco de toda expressão que se executa e toda consulta de
partição SHALL terminar com a negação da base aplicada ao grupo de exclusão: `AND NOT (…)` ou
`NOT (…)`, com o grupo entre parênteses, ou, com o prefixo `-`, o prefixo em cada termo. O
grupo de exclusão SHALL ser composto como o de uma faceta (requisito "Composição dos blocos de
string por faceta"), com o campo, a forma e as aspas declarados para a negação, e sem
variante de padrão. Na partição pelo teto de caracteres, a exclusão SHALL entrar inteira em
cada consulta, e MUST NOT ser partida. O procedimento SHALL ter um bloco de string para a STRX.

#### Scenario: Scopus com exclusão
- **WHEN** a STRX traz `"child rearing"` e a Scopus declara negação `AND NOT` em
  `TITLE-ABS-KEY`
- **THEN** o bloco da geral termina com `AND NOT TITLE-ABS-KEY("child rearing" OR "child
  rearings")`, antes das cláusulas de critério, e o de cada complementar que se executa também

#### Scenario: Partição com exclusão
- **WHEN** a geral de uma base é partida em duas consultas pelo teto de caracteres
- **THEN** as duas consultas trazem o grupo de exclusão inteiro, e o teto conta os caracteres
  dele

#### Scenario: Sem termo excluído
- **WHEN** não há STRX
- **THEN** os blocos não trazem negação, e o procedimento é o mesmo gerado antes desta
  capacidade

### Requirement: Exclusão sem negação verificada reprova
Com a STR de exclusão presente, `buscas gerar` MUST reprovar a base cuja capacidade `negacao`
não esteja documentada nem medida, ou que não declare `[composicao] negacao`, sem gravar o
procedimento. A ação corretiva SHALL nomear a base e dizer que a negação deve ser declarada e
verificada na fonte oficial ou por sondagem. Sem STR de exclusão, a capacidade `negacao` MUST
NOT ser exigida.

#### Scenario: Brapci sem negação
- **WHEN** a STRX existe e a Brapci não declara negação
- **THEN** `buscas gerar --base brapci` sai com REPROVADO, sem gravar, nomeando a Brapci e a
  negação a declarar e verificar

#### Scenario: ERIC com negação não medida
- **WHEN** a STRX existe e a negação do ERIC está não verificada
- **THEN** `buscas gerar --base eric` sai com REPROVADO, indicando a sondagem da negação

#### Scenario: Base sem negação e sem exclusão
- **WHEN** não há STRX e a WoS não declara negação
- **THEN** `buscas gerar --base wos` não reprova por isso

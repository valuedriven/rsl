# gramatica-do-protocolo Specification

## Purpose

Tornar explícito, numa fonte única, o contrato de forma que o leitor exige do protocolo e
dos procedimentos de busca, para que quem edita esses documentos saiba o que pode mudar sem
quebrar a leitura e o que não pode.

## Requirements

### Requirement: Fonte única da gramática
Todo literal de forma que o leitor exige SHALL ser declarado num único lugar do código:

- o esquema de cada arquivo do protocolo: tabelas, campos, tipo, exigência, domínio
  e os campos de prosa;
- o nome de exibição de cada tabela (por exemplo, "Expressões de busca"), usado nas mensagens
  e no protocolo legível;
- forma de identificador (`QERn`, `FCTn`, `STRn`, `EBn`, `CEn`, `BDn`, `SEn`, `PRDn`, `In`,
  `FERn`, `FORn`, `QTn`, `SNDn`, os degraus `Pn` e `Rn`), a forma do identificador de execução
  (`EXn`) e a do retorno de consulta citado numa relação de sondagem (`RETn`), sem prefixo
  repetido entre famílias;
- os nomes dos parâmetros de qualidade que a prosa cita;
- o domínio da classe das expressões (`geral` e `complementar`), o nome de cada classe por
  extenso e o nome da perda da restrição;
- os títulos e o marcador de cada seção do protocolo legível; a ordem das seções é a do
  modelo de `[gestao] modelo_protocolo`.

Os leitores, o gerador do protocolo legível e as saídas MUST usar essas declarações e MUST NOT
repetir o literal. Id que o código compõe, como o da próxima execução registrada, MUST sair do
prefixo declarado.

#### Scenario: Título repetido no leitor
- **WHEN** se procura, nos módulos de leitura e no gerador, o nome "Strings de busca por
  faceta" como literal
- **THEN** ele aparece só na declaração da gramática

#### Scenario: Título do controle terminológico no contrato
- **WHEN** se executa `rsl projeto mostrar --gramatica`
- **THEN** a saída traz o grupo de `[protocolo] controle_terminologico`, com `[[quadros]]`,
  `faceta`, as três linhas (`livre`, `descritores`, `relacionados`) como listas por idioma e a
  tabela dos instrumentos; e não traz a forma `### QTn (FCTn)` nem campo de decisão sobre termo

#### Scenario: Coluna do modo de execução no contrato
- **WHEN** se executa `rsl projeto mostrar --gramatica`
- **THEN** o grupo de `[protocolo] expressoes` traz as expressões com `id`, `composicao`,
  `classe`, `finalidade`, `modo_execucao` e `uso_resultados`, as notas operacionais como prosa opcional e
  os parâmetros de qualidade

#### Scenario: Ferramenta na forma antiga
- **WHEN** um procedimento de `[protocolo] procedimentos` cita a ferramenta `F1`
- **THEN** a leitura reprova, nomeando o procedimento e a forma `FERn`

#### Scenario: Procedimento na forma antiga
- **WHEN** um procedimento de `[protocolo] procedimentos` tem `id` com o prefixo antigo, sem a
  forma `PRDn`
- **THEN** a leitura reprova, nomeando o procedimento e a forma `PRDn`

#### Scenario: Sondagem e retorno na forma antiga
- **WHEN** uma sondagem tem `id` com o prefixo antigo, sem a forma `SNDn`, ou a sua relação cita
  um retorno sem a forma `RETn`
- **THEN** a leitura reprova, nomeando a base, a sondagem e a forma esperada

#### Scenario: Prefixo único por família
- **WHEN** se listam as formas de identificador que `rsl projeto mostrar --gramatica` exibe
- **THEN** nenhum prefixo serve a duas famílias

#### Scenario: Id de execução pela forma declarada
- **WHEN** a forma do identificador de execução declarada na gramática muda de prefixo
- **THEN** a próxima execução registrada recebe o id com o prefixo novo, sem outra alteração
  no código

### Requirement: Contrato exibido a partir do leitor
`python3 -m rsl projeto mostrar --gramatica` SHALL exibir o contrato completo a partir dessas
declarações. O contrato vem agrupado por documento:
- um grupo por arquivo do protocolo, nomeado pela chave de `[protocolo]`, inclusive
  `geral` e `analise`;
- pasta da base, com um grupo por arquivo editável — `adaptador.toml`, `sondagens.toml`
  (roteiro e bloco de resultados) e `estrategia.toml` — e o `execucoes.toml`, escrito só
  pelo fluxo de execução;
- arquivo de sementes;
- arquivo de termos (`[[termos]]`, com os campos da consulta e os do pesquisador, e
  `[[palavras]]`);
- arquivo de mapeamento das etapas do Zotero;
- instantâneo das chaves por etapa.

Para cada elemento, o contrato mostra o que é exigido, o que é opcional e o que reprova. O
grupo de cada arquivo SHALL trazer as suas tabelas e campos, com tipo, exigência e domínio, os
campos de prosa, marcados como tais, e os campos calculados, marcados como tais. O
procedimento gerado e o protocolo legível MUST NOT ter grupo próprio, porque são saída.

O contrato MUST NOT ser mantido à mão num segundo arquivo: documentação que o cite remete
ao subcomando.

#### Scenario: Elemento novo na gramática
- **WHEN** uma change acrescenta à gramática a exigência de um campo
- **THEN** `rsl projeto mostrar --gramatica` passa a exibi-lo, sem edição de outro arquivo

#### Scenario: Conteúdo do contrato
- **WHEN** se executa `rsl projeto mostrar --gramatica`
- **THEN** a saída traz um grupo para cada uma das dez chaves do protocolo, com a
  tabela de bases e os seus campos exigidos e as formas de identificador, cada um com o seu
  nível de exigência

#### Scenario: Arquivo de sementes no contrato
- **WHEN** se executa `rsl projeto mostrar --gramatica`
- **THEN** a saída traz o grupo do arquivo de sementes, com a tabela `[[sementes]]` e os
  campos `id` e `bases`, cada um com tipo e exigência

#### Scenario: Fonte do procedimento no contrato
- **WHEN** se executa `rsl projeto mostrar --gramatica`
- **THEN** a saída traz o grupo do `adaptador.toml`, com `[[sintaxe]]`, `situacao` e os seus
  valores declaráveis, `sondagem` e a situação e a citação calculadas, `[adaptador]` com o
  estado calculado; o grupo do `sondagens.toml`, com `[[sondagens]]`,
  as leituras e a exigência da leitura inconclusiva; e o grupo do `estrategia.toml`, com os
  campos admitidos de `[prosa]`

#### Scenario: Arquivo de termos no contrato
- **WHEN** se executa `rsl projeto mostrar --gramatica`
- **THEN** a saída traz o grupo do arquivo de termos, com `[[termos]]` e `[[palavras]]`, os
  campos `reducao` e `subconjuntos`, o domínio de `contagem`, a exigência de `origem` e os campos da consulta, e não traz grupo de
  registro de consultas; e não traz grupo do arquivo de exceções de flexão

#### Scenario: Procedimento gerado fora do contrato
- **WHEN** se executa `rsl projeto mostrar --gramatica`
- **THEN** não há grupo de forma do markdown do procedimento de busca nem do protocolo legível,
  e a saída diz que são gerados por `buscas gerar` e `protocolo gerar`

#### Scenario: Resultado de sondagem no contrato
- **WHEN** se executa `rsl projeto mostrar --gramatica`
- **THEN** o grupo do `sondagens.toml` traz os marcadores do bloco de resultados e
  `[[resultados]]`, com `leitura` do tipo inteiro, a forma do `id` (`sd<n>-<data>`) e
  `selo`, e não traz os campos `resultado` e `estado`, que vêm do roteiro

#### Scenario: Informações gerais e análise no contrato
- **WHEN** se executa `rsl projeto mostrar --gramatica`
- **THEN** a saída traz os grupos de `[protocolo] geral` e `[protocolo] analise`, com as
  tabelas, os campos de prosa marcados como tais e a forma dos níveis de formalização

### Requirement: Contrato do guia de procedimentos na gramática
`projeto mostrar --gramatica` SHALL exibir, num grupo próprio, o contrato de forma do guia de
procedimentos que o catálogo lê: título de módulo, de etapa e de passo, os rótulos dos
subitens, o item aninhado sob rótulo, a marca de adaptação e os marcadores do bloco gerado.
O guia MUST NOT repetir esse contrato em prosa: remete ao subcomando.

#### Scenario: Grupo do guia
- **WHEN** se executa `rsl projeto mostrar --gramatica`
- **THEN** a saída traz o grupo do guia, com `## M<n> — `, `### E<n> — `, os rótulos
  `Documento`, `Documentos`, `Script`, `Scripts`, `Skill`, `Skills`, `Apoio` e `Ordem`, o
  item aninhado `    - <item>` e os dois marcadores do bloco gerado, e não traz os rótulos
  `Fonte` e `Fontes`

#### Scenario: Rótulo novo no leitor
- **WHEN** uma change acrescenta um rótulo de subitem ao leitor do guia
- **THEN** `rsl projeto mostrar --gramatica` passa a exibi-lo, sem edição do guia

### Requirement: Gramática descreve a forma, não o conteúdo
A gramática SHALL declarar só a forma: nomes de seção, colunas, rótulos, marcadores e
formas de identificador. Valores do projeto MUST NOT fazer parte dela; eles vêm do
protocolo ou do `config.toml`. São exemplos de valor: siglas de base, facetas existentes,
limiares, idiomas e composição.

#### Scenario: Sigla de base
- **WHEN** se procura `wos`, ou o id concreto de uma faceta do protocolo, nas declarações da
  gramática
- **THEN** não há ocorrência

### Requirement: Violação da gramática nomeia o elemento
A leitura que encontra o documento fora da gramática SHALL reprovar com o código
PROTOCOLO_ILEGIVEL. A mensagem MUST nomear o documento, a seção e o elemento do contrato
que faltou ou veio fora da forma, com o mesmo nome que `rsl projeto mostrar --gramatica` exibe.

#### Scenario: Coluna ausente
- **WHEN** a tabela de bases não tem a coluna `Sigla`
- **THEN** a leitura reprova com PROTOCOLO_ILEGIVEL, nomeando a tabela e a coluna como
  `rsl projeto mostrar --gramatica` as exibe

### Requirement: Autoteste cobre a gramática
O autoteste SHALL, para cada elemento exigido da gramática, retirar ou deformar esse
elemento numa cópia do documento e exigir a reprovação com PROTOCOLO_ILEGIVEL. Elemento
exigido sem caso de autoteste MUST fazer o autoteste falhar.

#### Scenario: Elemento sem caso
- **WHEN** a gramática ganha um elemento exigido e o autoteste não tem caso para ele
- **THEN** o autoteste falha, nomeando o elemento

### Requirement: Esquema do arquivo de sementes na gramática
A gramática SHALL declarar o esquema do arquivo de sementes: o nome da tabela e, para cada
campo, o nome, o tipo e a exigência. O leitor MUST usar essa declaração para aceitar ou
reprovar o arquivo, e o autoteste MUST gerar a partir dela os casos de campo ausente e de
campo desconhecido. Os campos declarados SHALL ser os do esquema estruturado: `id`,
`autores`, `ano`, `titulo`, `veiculo`, `volume`, `numero`, `paginas`, `doi`, `bases`,
`facetas`, `verificacao`, `nota` e `veiculo_conferido`.

#### Scenario: Campo novo no esquema
- **WHEN** uma change acrescenta um campo obrigatório ao esquema
- **THEN** `rsl projeto mostrar --gramatica` o exibe, e o autoteste passa a gerar o caso de campo ausente

#### Scenario: Caminho fora da gramática
- **WHEN** se procura nas declarações da gramática o caminho configurado em `[protocolo] sementes`
- **THEN** não há ocorrência, porque o caminho vem do `config.toml`

#### Scenario: Esquema estruturado exibido
- **WHEN** se executa `rsl projeto mostrar --gramatica`
- **THEN** o grupo do arquivo de sementes traz os 14 campos do esquema estruturado, cada
  um com tipo e exigência, o `id` com a exigência de sequência a partir da primeira semente, e não
  traz `semente`

### Requirement: Esquema da fonte do procedimento na gramática
A gramática SHALL declarar a forma da fonte do procedimento (esquema do arquivo da fonte,
campos admitidos de `[prosa]` e categorias mínimas), o esqueleto e o texto fixo do procedimento
gerado, o esquema do arquivo de termos e o do resultado de
sondagem no arquivo de sondagens. O leitor e o gerador MUST usar essas declarações, sem
repetir o literal. O autoteste MUST gerar delas os casos de campo ausente, campo desconhecido
e valor fora do domínio.

#### Scenario: Campo novo na fonte
- **WHEN** uma change acrescenta um campo obrigatório a `[[sondagens]]`
- **THEN** `rsl projeto mostrar --gramatica` o exibe, e o autoteste passa a gerar o caso de campo
  ausente

#### Scenario: Campo novo no resultado de sondagem
- **WHEN** uma change acrescenta um campo obrigatório ao resultado de sondagem
- **THEN** `rsl projeto mostrar --gramatica` o exibe no grupo do arquivo de sondagens, e o
  autoteste passa a gerar o caso de campo ausente desse arquivo

#### Scenario: Campo novo no arquivo de termos
- **WHEN** uma change acrescenta um campo a `[[termos]]`
- **THEN** `rsl projeto mostrar --gramatica` o exibe, e o autoteste passa a gerar o caso de valor fora
  do domínio

### Requirement: Esquema do arquivo de avaliação na gramática
A gramática SHALL declarar, num grupo próprio de `projeto mostrar --gramatica`, o esquema do arquivo
de avaliação: `versao`, `[faixas]`, `[[componentes]]`, `[[arestas]]`, `[[secoes]]` e
`[[secoes.criterios]]`, com campo, tipo e exigência. O leitor MUST usar essa declaração, e o
autoteste MUST gerar os casos de campo ausente e desconhecido.

#### Scenario: Grupo no contrato
- **WHEN** se executa `rsl projeto mostrar --gramatica`
- **THEN** a saída traz o grupo do arquivo de avaliação, com as tabelas `[[componentes]]`,
  `[[arestas]]`, `[[secoes]]` e `[[secoes.criterios]]`, cada campo com tipo e exigência,
  inclusive `fonte` do componente

#### Scenario: Campo ausente
- **WHEN** `versao` não consta do arquivo
- **THEN** a leitura termina com PROTOCOLO_ILEGIVEL, nomeando o campo

#### Scenario: Campo desconhecido
- **WHEN** uma tabela do arquivo traz o campo `foo`
- **THEN** a leitura termina com PROTOCOLO_ILEGIVEL, nomeando o campo

#### Scenario: Autoteste do esquema
- **WHEN** o esquema ganha um campo obrigatório
- **THEN** o autoteste passa a gerar o caso de campo ausente para ele

### Requirement: Campos do componente e da aresta
O componente MUST declarar `fonte` (`protocolo`, `codigo` ou `artefato`) e MAY declarar
`estado` (`presenca`, `procedimento`, `execucao` ou `metricas`), que diz como o mapa apura o
estado do componente; sem ele, a apuração é a presença do artefato. A aresta MUST declarar
`de`, `para`, `tipo`, `verificacao` e `acao`.

#### Scenario: Componente de código
- **WHEN** o arquivo declara um componente com `fonte = "codigo"`
- **THEN** a gramática aceita o campo e o leitor exige o caminho do módulo

#### Scenario: Apuração do estado declarada
- **WHEN** o arquivo declara `estado = "metricas"` num componente de artefato
- **THEN** a gramática aceita o campo e o mapa apura o estado pelas métricas, não pelo id do
  componente

#### Scenario: Aresta completa
- **WHEN** uma aresta não declara `acao`
- **THEN** a leitura termina com PROTOCOLO_ILEGIVEL, nomeando o campo

### Requirement: Trechos que remetem à tabela no contrato
A gramática SHALL declarar os trechos do protocolo que remetem à tabela "Parâmetros de
qualidade da busca" sem percentual: a regra de ajuste do conjunto-semente, a coluna "Uso dos
resultados" da expressão geral e a nota operacional da expressão geral, localizadas pela classe
declarada, e não pelo identificador.

#### Scenario: Trechos no contrato
- **WHEN** se executa `rsl projeto mostrar --gramatica`
- **THEN** o grupo do protocolo lista os três trechos e diz que neles percentual reprova

#### Scenario: Trecho da geral pela classe
- **WHEN** uma cópia do protocolo declara geral outra expressão, com a sua nota operacional
- **THEN** a conferência dos trechos lê o uso dos resultados e a nota dessa expressão

### Requirement: Subseção da orientação da busca no contrato
A gramática SHALL declarar, como opcional, a subseção de nível 4 "Objetivos da pesquisa e
nível de revocação", filha de "Fontes de informação" e anterior a "Bases de dados", com a
tabela das dimensões (`Dimensão`, `Situação do projeto`, `Orientação`, `Onde se materializa`;
dimensões `A` a `E`; `Orientação` em `Revocação`, `Precisão` ou `Equilíbrio`) e a frase
"Orientação geral: <texto>.". `projeto mostrar --gramatica` SHALL exibi-las com os domínios.

#### Scenario: Subseção no contrato
- **WHEN** se executa `rsl projeto mostrar --gramatica`
- **THEN** o grupo do protocolo traz a subseção, com o caminho "Fontes de informação ›
  Objetivos da pesquisa e nível de revocação", as duas tabelas com os seus domínios e a
  frase da orientação geral

#### Scenario: Subseção fora do lugar
- **WHEN** a subseção vem depois de "Bases de dados" ou em nível 3
- **THEN** a leitura reprova com PROTOCOLO_ILEGIVEL, nomeando a subseção e a posição exigida

### Requirement: Escada de ajuste no contrato
A gramática SHALL declarar, dentro da subseção, a tabela "Escada de ajuste" (`Degrau`,
`Classe`, `Ajuste`, `Categoria de sintaxe`, `Efeito esperado`), com `Degrau` na forma `Rn`
(`revocação`) ou `Pn` (`precisão`), em ordem crescente do custo esperado, e `Categoria de
sintaxe` no domínio de `[[sintaxe]]`; e a regra de decisão, que cita os parâmetros pelo nome
sem repetir o valor. `projeto mostrar --gramatica` SHALL exibi-las.

#### Scenario: Escada no contrato
- **WHEN** se executa `rsl projeto mostrar --gramatica`
- **THEN** o grupo do protocolo traz a tabela "Escada de ajuste", os domínios de `Classe` e de
  `Categoria de sintaxe` e o trecho da regra de decisão

### Requirement: Tabela de parâmetros de qualidade no contrato da gramática
A gramática SHALL declarar a tabela "Parâmetros de qualidade da busca": o título, as colunas
`Parâmetro`, `Valor` e `Uso`, as chaves admitidas (`limiar_recuperacao_sementes`, `sensibilidade`,
`divergencia_fidelidade`, `fracao_cega`, `capacidade_filtragem`) e a forma do valor de cada uma
(percentual; para a faixa, dois percentuais; para `capacidade_filtragem`, inteiro positivo de
registros). `projeto mostrar --gramatica` SHALL exibi-la no grupo do protocolo, como opcional.

#### Scenario: Tabela no contrato
- **WHEN** se executa `rsl projeto mostrar --gramatica`
- **THEN** o grupo do protocolo traz a tabela, as cinco chaves e a forma do valor de cada
  uma, marcada como opcional

#### Scenario: Parâmetro desconhecido na tabela do protocolo
- **WHEN** a tabela do protocolo traz a linha `parametro_inexistente`
- **THEN** a leitura reprova com PROTOCOLO_ILEGIVEL como parâmetro desconhecido, e a lista
  dos admitidos nomeia `limiar_recuperacao_sementes`

### Requirement: Marcadores do modelo do protocolo no contrato
`projeto mostrar --gramatica` SHALL trazer o grupo do modelo de `[gestao] modelo_protocolo`,
com cada marcador admitido, o arquivo de `[protocolo]` de onde a seção vem e se ela é
opcional, a partir das mesmas declarações que o gerador usa.

#### Scenario: Grupo do modelo
- **WHEN** se executa `rsl projeto mostrar --gramatica`
- **THEN** a saída traz o grupo do modelo do protocolo, com um marcador por seção declarada,
  inclusive as de `[protocolo] geral` e `[protocolo] analise`

#### Scenario: Seção nova declarada
- **WHEN** uma change declara uma seção nova do protocolo legível
- **THEN** o marcador dela aparece no grupo do modelo, sem edição de outro arquivo

### Requirement: Marcadores do modelo do plano no contrato
`projeto mostrar --gramatica` SHALL trazer o grupo do modelo de `[gestao] modelo_plano`, com
um marcador por chave de `[gestao.plano]`, derivado do esquema da configuração.

#### Scenario: Grupo do modelo do plano
- **WHEN** se executa `rsl projeto mostrar --gramatica`
- **THEN** a saída traz o grupo do modelo do plano, com os marcadores `introducao`, `escopo`,
  `cronograma`, `recursos`, `custos`, `qualidade`, `riscos` e `uso_ia`

### Requirement: Nenhum id concreto em componente
Código, autoteste, skills, specs, deltas das changes ativas e comentários do `config.toml` MUST
NOT citar id concreto de componente, isto é, prefixo de uma forma de identificador da gramática
seguido de dígito. Exemplos e cenários SHALL descrever o componente pelo papel; ajudas e
mensagens que precisam mostrar a forma SHALL usar a forma da família (`FCTn`), composta do
prefixo declarado. Ficam fora os dados do protocolo e da execução, o histórico arquivado e o
requisito de spec principal que um delta da change ativa remove ou modifica. A conferência
SHALL fazer parte do autoteste, reprovando com o arquivo, a linha e a família do id.

#### Scenario: Id concreto plantado em cada alvo
- **WHEN** o autoteste planta, numa cópia, um id concreto de qualquer família no código, numa
  fixture do autoteste, numa skill, numa spec principal, num delta ou num comentário do
  `config.toml`
- **THEN** a conferência reprova, nomeando o arquivo, a linha e a família

#### Scenario: Forma da família não é id concreto
- **WHEN** uma ajuda mostra `FCTn` ou um texto cita o id fixo de exclusão das strings
- **THEN** a conferência aprova

#### Scenario: Dado do protocolo fora da conferência
- **WHEN** um arquivo do protocolo ou o registro das execuções traz ids concretos
- **THEN** a conferência não o examina

#### Scenario: Requisito substituído por delta
- **WHEN** a spec principal cita id concreto num requisito que o delta da change ativa remove
  ou modifica
- **THEN** a conferência não reprova esse requisito; o mesmo id fora dele reprova

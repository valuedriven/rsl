## MODIFIED Requirements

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

### Requirement: Gramática descreve a forma, não o conteúdo
A gramática SHALL declarar só a forma: nomes de seção, colunas, rótulos, marcadores e
formas de identificador. Valores do projeto MUST NOT fazer parte dela; eles vêm do
protocolo ou do `config.toml`. São exemplos de valor: siglas de base, facetas existentes,
limiares, idiomas e composição.

#### Scenario: Sigla de base
- **WHEN** se procura `wos`, ou o id concreto de uma faceta do protocolo, nas declarações da
  gramática
- **THEN** não há ocorrência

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

## ADDED Requirements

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

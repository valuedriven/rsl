## MODIFIED Requirements

### Requirement: Fonte única da gramática
Todo literal de forma que o leitor exige SHALL ser declarado num único lugar do código:

- o esquema de cada arquivo do protocolo: tabelas, campos, tipo, exigência, domínio
  e os campos de prosa;
- o nome de exibição de cada tabela (por exemplo, "Expressões de busca"), usado nas mensagens
  e no protocolo legível;
- forma de identificador (`QERn`, `FCTn`, `STRn`, `EBn`, `CEn`, `BDn`, `SEn`, `Pn`, `In`, `FERn`, `FORn`);
- os nomes dos parâmetros de qualidade que a prosa cita;
- o domínio da classe das expressões (`geral` e `complementar`), o nome de cada classe por
  extenso e o nome da perda da restrição;
- os títulos e o marcador de cada seção do protocolo legível; a ordem das seções é a do
  modelo de `[gestao] modelo_protocolo`.

Os leitores, o gerador do protocolo legível e as saídas MUST usar essas declarações e MUST NOT
repetir o literal.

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

## MODIFIED Requirements

### Requirement: Fonte única da gramática
Todo literal de forma que o leitor exige SHALL ser declarado num único lugar do código:

- o esquema de cada arquivo do protocolo: tabelas, campos, tipo, exigência, domínio
  e os campos de prosa;
- o nome de exibição de cada tabela (por exemplo, "Expressões de busca"), usado nas mensagens
  e no protocolo legível;
- forma de identificador (`QERn`, `FCTn`, `STRn`, `EBn`, `CEn`, `BDn`, `SEn`, `Pn`, `In`, `FERn`, `FORn`);
- os nomes dos parâmetros de qualidade que a prosa cita;
- nome dos papéis das expressões (`executada` e `controle`) e a sua forma por extenso;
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
  `finalidade`, `modo_execucao` e `uso_resultados`, as notas operacionais como prosa opcional e
  os parâmetros de qualidade

#### Scenario: Ferramenta na forma antiga
- **WHEN** um procedimento de `[protocolo] procedimentos` cita a ferramenta `F1`
- **THEN** a leitura reprova, nomeando o procedimento e a forma `FERn`

## ADDED Requirements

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

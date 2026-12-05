## MODIFIED Requirements

### Requirement: Tabela de parâmetros de qualidade no contrato
A gramática SHALL declarar a tabela "Parâmetros de qualidade da busca": o título, as colunas
`Parâmetro`, `Valor` e `Uso`, as chaves admitidas (`limiar_recuperacao_sementes`, `sensibilidade`,
`divergencia_fidelidade`, `fracao_cega`, `capacidade_triagem`) e a forma do valor de cada uma
(percentual; para a faixa, dois percentuais; para `capacidade_triagem`, inteiro positivo de
registros). `documentos gramatica` SHALL exibi-la no grupo do protocolo, como opcional.

#### Scenario: Tabela no contrato
- **WHEN** se executa `rsl documentos gramatica`
- **THEN** o grupo do protocolo traz a tabela, as cinco chaves e a forma do valor de cada
  uma, marcada como opcional

#### Scenario: Chave antiga do limiar
- **WHEN** a tabela do protocolo traz a linha `limiar_aderencia`
- **THEN** a leitura reprova com PROTOCOLO_ILEGIVEL como parâmetro desconhecido, e a lista
  dos admitidos nomeia `limiar_recuperacao_sementes`

## ADDED Requirements

### Requirement: Subseção da orientação da busca no contrato
A gramática SHALL declarar, como opcional, a subseção de nível 4 "Objetivos da pesquisa e
nível de revocação", filha de "Fontes de informação" e anterior a "Bases de dados", com a
tabela das dimensões (`Dimensão`, `Situação do projeto`, `Orientação`, `Onde se materializa`;
dimensões `A` a `E`; `Orientação` em `Revocação`, `Precisão` ou `Equilíbrio`) e a frase
"Orientação geral: <texto>.". `documentos gramatica` SHALL exibi-las com os domínios.

#### Scenario: Subseção no contrato
- **WHEN** se executa `rsl documentos gramatica`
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
sem repetir o valor. `documentos gramatica` SHALL exibi-las.

#### Scenario: Escada no contrato
- **WHEN** se executa `rsl documentos gramatica`
- **THEN** o grupo do protocolo traz a tabela "Escada de ajuste", os domínios de `Classe` e de
  `Categoria de sintaxe` e o trecho da regra de decisão

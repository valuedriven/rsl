# Spec Delta

## Purpose

Reunir num relatório regenerável os indicadores de qualidade da busca — aderência,
calibração, sensibilidade, fração elegível da diferença, fidelidade e integridade —, por base
e na união, cada um com o conjunto medido, o numerador, o denominador, o limiar e a sua
origem, sem decidir no lugar do pesquisador.

## ADDED Requirements

### Requirement: Comando do relatório
`python3 -m rsl busca indicadores [<sigla>]` SHALL calcular os indicadores, imprimi-los e
gravar o relatório em `[saidas] indicadores`, de forma atômica. Sem sigla, cobre todas as
bases da tabela do protocolo e a união; com sigla, só a base. O comando MUST NOT acessar rede
nem o Zotero: lê o cache das exportações, o registro das execuções, o arquivo de sementes e
a amostra classificada.

#### Scenario: Relatório de todas as bases
- **WHEN** se executa `busca indicadores`
- **THEN** a saída e `tmp/indicadores_busca.md` trazem uma seção por base e a seção da união

#### Scenario: Cache ausente
- **WHEN** a exportação de uma execução registrada não está em `[dados] execucoes`
- **THEN** o comando sai com DADOS, nomeando a execução e indicando `busca obter`

### Requirement: Forma de cada indicador
Cada indicador SHALL trazer a base ou a união, o conjunto medido, as execuções lidas com a
data, o numerador, o denominador, o valor, o intervalo quando houver, o limiar com a origem
(`protocolo` ou `padrão (config.toml)`) e a leitura da regra. Indicador sem dado SHALL sair
como `não medido`, com o motivo, e MUST NOT sair como zero nem como aprovado.

#### Scenario: Linha completa
- **WHEN** a aderência da WoS foi medida
- **THEN** a linha traz o conjunto (sementes indexadas na WoS), a execução lida e a data, o
  numerador, o denominador, a proporção, o intervalo de Wilson a 95% e o limiar com a origem

#### Scenario: Fidelidade sem piloto
- **WHEN** a ERIC não tem execução direta de EB2 nem de EB3
- **THEN** a fidelidade da ERIC sai `não medido`, com o motivo "sem piloto de fidelidade"

### Requirement: Execução defasada sinalizada
Indicador calculado sobre execução cujo texto registrado difere do texto vigente da expressão
na base SHALL sair marcado `defasado`, nomeando a execução, e MUST NOT ser comparado ao
limiar.

#### Scenario: Strings mudaram depois da execução
- **WHEN** o quadro terminológico mudou depois da execução da EB4 na Scopus
- **THEN** a aderência e a sensibilidade da Scopus saem `defasado`, sem leitura da regra

### Requirement: Aderência ao conjunto-semente
A aderência SHALL ser, por base, as sementes recuperadas pela executada sobre as sementes com
a base em `bases`, e, na união, as sementes recuperadas em ao menos uma base sobre as
sementes com ao menos uma base, pela regra de recuperação de `derivacao-das-expressoes`, com
o intervalo de Wilson a 95% e o limiar de aderência. Semente fora de toda base MUST NOT
entrar em denominador.

#### Scenario: União abaixo do limiar
- **WHEN** a aderência da união é 0,74 e o limiar é 0,80
- **THEN** a leitura da regra diz que a regra de ajuste do protocolo pede revisão da
  estratégia antes da busca definitiva

### Requirement: Calibração
A calibração SHALL ser, por base, os registros da executada que o casamento local reconhece
na EB1 sobre os registros da executada, com a contagem da derivação. É descritiva: MUST NOT
ter limiar nem leitura de regra, e o relatório SHALL declarar que a EB1 é caracterização da
interseção, nunca exclusão, e que o casamento local só aproxima a base.

#### Scenario: Calibração da WoS
- **WHEN** a executada de uma base tem 200 registros únicos e 60 casam as quatro facetas
- **THEN** a calibração da base é 60/200, sem limiar, com a declaração do casamento local

### Requirement: Sensibilidade e fração elegível da diferença
A sensibilidade SHALL ser, por base, os registros da sonda que a executada não traz sobre os
registros da sonda, sem limiar. A fração elegível da diferença SHALL ser os elegíveis sobre os
registros classificados da amostra da diferença, com o método de amostragem, a fração
classificada e a faixa de sensibilidade. O relatório MUST NOT chamá-la de recall.

#### Scenario: Amostra parcial
- **WHEN** metade da amostra da Scopus está classificada
- **THEN** a fração elegível sai `parcial`, com a fração classificada, sem leitura da regra

#### Scenario: Leitura da faixa
- **WHEN** a amostra da WoS está classificada e a fração elegível é 0,10, com a faixa
  [0,05; 0,15]
- **THEN** a leitura da regra diz "inconclusivo", com a remissão à análise qualitativa que o
  protocolo prevê

### Requirement: Fidelidade da derivação
A fidelidade SHALL ser, por base e por expressão de fidelidade com execução direta
registrada, a divergência simétrica entre o conjunto derivado e o executado, com o limiar de
divergência, pela regra de `derivacao-das-expressoes`.

#### Scenario: Divergência acima do limiar
- **WHEN** a divergência de EB2 na WoS é 0,14 e o limiar é 0,10
- **THEN** a leitura da regra diz que a derivação local de EB2 é reprovada nessa base

### Requirement: Indicadores de integridade
O relatório SHALL trazer, por base, o retorno exibido contra os registros lidos de cada
execução, as relações de continência entre as expressões verificáveis nos dados e a
cobertura de campo (registros sem resumo e sem palavras-chave sobre os registros da
exportação).

#### Scenario: Retorno divergente justificado
- **WHEN** uma execução registrada tem retorno diferente dos registros lidos, com
  justificativa
- **THEN** a linha mostra os dois números e a justificativa registrada

### Requirement: Relatório não decide
A leitura da regra SHALL repetir o que a regra do protocolo indica para o valor medido e MUST
NOT registrar decisão, emendar o protocolo nem alterar pendência. O relatório SHALL terminar
com a lista do que não foi medido.

#### Scenario: Regra indica reconsiderar
- **WHEN** a fração elegível da diferença fica acima do limite superior da faixa
- **THEN** o relatório diz que a regra indica reconsiderar a EB4, e nenhum arquivo além do
  relatório é gravado

### Requirement: Autoteste do relatório
O autoteste SHALL provar, com exportações sintéticas, um arquivo de sementes e uma amostra
classificada, cada indicador, a união, `não medido`, `parcial`, `defasado`, a origem do
limiar e a ausência de rede; cada caso MUST falhar com o cálculo ou a marca correspondente
desligada.

#### Scenario: Defasagem desligada
- **WHEN** a marca `defasado` é desligada
- **THEN** o caso das strings que mudaram depois da execução falha

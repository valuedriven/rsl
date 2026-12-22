## ADDED Requirements

### Requirement: Perda da restrição e fração elegível
A sensibilidade SHALL ser, por base, os registros da perda da restrição sobre os registros
únicos da geral, sem limiar. A fração elegível da perda SHALL ser os elegíveis sobre os
registros classificados da amostra da perda, com o método de amostragem, a fração classificada
e a faixa de sensibilidade.

#### Scenario: Amostra parcial
- **WHEN** metade da amostra da Scopus está classificada
- **THEN** a fração elegível sai `parcial`, com a fração classificada, sem leitura da regra

#### Scenario: Sensibilidade pela geral
- **WHEN** a geral da WoS tem 1.000 registros únicos e a perda da restrição tem 600
- **THEN** a sensibilidade da WoS é 600/1.000, sem leitura de regra

### Requirement: Integridade das execuções na base
O relatório SHALL trazer, por base, o retorno exibido contra os registros lidos de cada
execução e, onde houver piloto de fidelidade, a continência de cada expressão de conferência
geral na base dentro da geral. Relação entre expressão derivada localmente e a
geral é verdadeira por construção e MUST NOT ser exibida como verificada; relação sem as
duas execuções SHALL sair `não medido`.

#### Scenario: Retorno divergente justificado
- **WHEN** uma execução registrada tem retorno diferente dos registros lidos, com
  justificativa
- **THEN** a linha mostra os dois números e a justificativa registrada

#### Scenario: Continência sem piloto
- **WHEN** a ERIC tem só a geral, sem piloto de fidelidade
- **THEN** as relações das complementares com a geral saem `não medido`, com o motivo "derivada
  localmente"

#### Scenario: Conferência fora da geral
- **WHEN** um registro da execução direta de uma complementar na WoS não está na exportação da geral
- **THEN** a relação dessa complementar com a geral sai violada, nomeando o registro

### Requirement: Relatório só repete a regra
A leitura da regra SHALL repetir o que a regra do protocolo indica para o valor medido e MUST
NOT registrar decisão, emendar o protocolo nem alterar pendência. O relatório SHALL terminar
com a lista do que não foi medido.

#### Scenario: Regra indica manter a geral
- **WHEN** a fração elegível da perda da restrição fica acima do limite superior da faixa
- **THEN** o relatório diz que a regra indica manter a geral, e nenhum arquivo além do
  relatório é gravado

## MODIFIED Requirements

### Requirement: Alcance da fração elegível declarado
O relatório SHALL declarar que a fração elegível estima a fração elegível da perda da
restrição **dentro da geral**, isto é, o custo em elegíveis de restringir a geral à
união das complementares, e não mede elegíveis fora da geral. MUST NOT chamá-la de recall
nem de limite superior da perda.

#### Scenario: Declaração do alcance
- **WHEN** a fração elegível da WoS é exibida
- **THEN** a linha diz que a medida vale dentro da geral, que estima o custo da restrição às complementares e que elegíveis fora da geral não são medidos

### Requirement: Alcance e estado do indicador da lacuna
A linha do indicador SHALL declarar que a medida vale dentro da perda da restrição e da
literatura alcançada e não mede registros fora da geral. Amostra ausente sai `não medido`;
execução da geral defasada sai `defasado`, com a mesma marca dos demais indicadores.

#### Scenario: Declaração do alcance
- **WHEN** o indicador da lacuna da WoS é exibido
- **THEN** a linha diz que a medida vale dentro da perda da restrição e da literatura alcançada

#### Scenario: Amostra ausente
- **WHEN** a ERIC não tem arquivo de sensibilidade
- **THEN** o indicador da ERIC sai `não medido`, nomeando o arquivo

### Requirement: Leitura da faixa pela estimativa
A leitura da regra da faixa de sensibilidade SHALL usar a estimativa, sem intervalo de
Wilson: `restrição admissível` quando a estimativa fica abaixo do limite inferior; `manter a
geral` quando fica acima do limite superior; `inconclusivo` quando fica dentro da faixa.
A linha SHALL mostrar a estimativa e a faixa de decisão.

#### Scenario: Estimativa dentro da faixa
- **WHEN** a amostra da WoS está classificada, a fração elegível é 0,10 e a faixa é
  [0,05; 0,15]
- **THEN** a leitura da regra diz "inconclusivo", com a remissão à análise qualitativa que o
  protocolo prevê

#### Scenario: Estimativa abaixo do limite inferior
- **WHEN** a fração elegível é 0,03 e a faixa é [0,05; 0,15]
- **THEN** a leitura diz que a regra admite restringir a geral às complementares como degrau de precisão

#### Scenario: Estimativa acima do limite superior
- **WHEN** a fração elegível é 0,21 e a faixa é [0,05; 0,15]
- **THEN** a leitura diz que a regra indica manter a geral

#### Scenario: Leitura pela estimativa desligada
- **WHEN** o autoteste desliga a comparação da estimativa com a faixa
- **THEN** o caso "Estimativa abaixo do limite inferior" falha

### Requirement: Execução defasada sinalizada
Indicador calculado sobre execução cujo texto registrado difere do texto vigente da expressão
na base SHALL sair marcado `defasado`, nomeando a execução, e MUST NOT ser comparado ao
limiar. Em expressão particionada, o texto vigente é o de qualquer uma das suas consultas na
fonte da base; execução sem texto registrado também é defasada.
Havendo indicador marcado `defasado`, `indicadores gerar` SHALL gravar o relatório com as
marcas e sair com OK: a defasagem não interrompe o processamento (decisão de 2026-12-12).

#### Scenario: Strings mudaram depois da execução
- **WHEN** o quadro terminológico mudou depois da execução da geral na Scopus
- **THEN** todo indicador da Scopus que lê essa execução — recuperação das sementes, calibração,
  sensibilidade, fração elegível da perda e fidelidade — sai `defasado`, sem leitura da
  regra

#### Scenario: Expressão particionada
- **WHEN** a geral da ERIC é geral em quatro consultas e uma das execuções registradas tem
  texto que não é o de nenhuma consulta vigente da geral
- **THEN** os indicadores da ERIC que leem essa execução saem `defasado`, nomeando-a

#### Scenario: Partição vigente
- **WHEN** cada execução registrada da geral da ERIC tem o texto de uma das consultas vigentes
- **THEN** nenhuma é marcada `defasado`

#### Scenario: Relatório com indicador defasado
- **WHEN** algum indicador do relatório sai `defasado`
- **THEN** `indicadores gerar` grava o relatório com a marca e o código é OK

### Requirement: Forma de cada indicador
Cada indicador SHALL trazer a base ou a união, o conjunto medido, as execuções lidas com a
data, o numerador, o denominador, o valor, o limiar com a origem (`protocolo` ou `padrão
(config.toml)`) e a leitura da regra. Indicador sem dado SHALL sair como `não medido`, com o
motivo, e MUST NOT sair como zero nem como aprovado.

#### Scenario: Linha completa
- **WHEN** a recuperação das sementes da WoS foi medida
- **THEN** a linha traz o conjunto (sementes indexadas na WoS), a execução lida e a data, o
  numerador, o denominador, a proporção e o limiar com a origem

#### Scenario: Fidelidade sem piloto
- **WHEN** a ERIC não tem execução direta de nenhuma complementar
- **THEN** a fidelidade da ERIC sai `não medido`, com o motivo "sem piloto de fidelidade"

### Requirement: Indicador sem exportação no cache
Indicador que lê os registros de uma execução cuja exportação a leitura não obteve — ausente
no cache e não baixada, porque o Zotero não respondeu ou o comando roda com `--copia` — MUST
NOT trazer valor, numerador nem leitura da regra, e SHALL nomear as execuções sem exportação e
o comando que a reobtém, com a base, a expressão e a execução. A marca `defasado`, quando
também couber, SHALL ser mantida. A ausência da exportação MUST NOT ser lida como zero
registro.

#### Scenario: Cache ausente
- **WHEN** a recuperação das sementes da WoS lê execuções vigentes cujas exportações não
  estão no cache e o Zotero não responde
- **THEN** o indicador sai não medido, sem valor, e nomeia as execuções sem exportação e o
  comando de reobtenção

#### Scenario: Cache ausente e texto defasado
- **WHEN** a execução da geral da Scopus tem texto diferente do vigente, a exportação não está
  no cache e o Zotero não responde
- **THEN** o indicador sai `defasado`, sem valor, nomeando a execução defasada e a exportação
  ausente

#### Scenario: Autoteste da exportação ausente
- **WHEN** o autoteste remove do cache a exportação de uma execução vigente, sem Zotero que
  responda
- **THEN** a recuperação das sementes sai sem valor; com a regra desligada, sai com valor zero
  e o caso falha

### Requirement: Calibração
A calibração SHALL ser, por base, os registros da geral que o casamento local reconhece
na complementar que exige todas as facetas, sobre os registros da geral, com a contagem da derivação. É descritiva: MUST NOT
ter limiar nem leitura de regra, e o relatório SHALL declarar que essa complementar é caracterização da
interseção, nunca exclusão, e que o casamento local só aproxima a base.

#### Scenario: Calibração da WoS
- **WHEN** a geral da WoS tem 200 registros únicos e 60 casam as quatro facetas
- **THEN** a calibração da WoS é 60/200, sem limiar, com a declaração do casamento local

### Requirement: Fidelidade da derivação
A fidelidade SHALL ser, por base e por complementar com execução direta
registrada, a divergência simétrica entre o conjunto derivado e o executado, com o limiar de
divergência, pela regra de `derivacao-das-expressoes`.

#### Scenario: Divergência acima do limiar
- **WHEN** a divergência de uma complementar na WoS é 0,14 e o limiar é 0,10
- **THEN** a leitura da regra diz que a derivação local dessa complementar é reprovada nessa base

### Requirement: Recuperação das sementes
A recuperação das sementes SHALL ser, por base, as sementes recuperadas pela geral sobre as sementes com
a base em `bases` (sementes indexadas na base, e não o conjunto inteiro), e, na união, as sementes recuperadas em ao menos uma base sobre as
sementes com ao menos uma base, pela regra de recuperação de `derivacao-das-expressoes`, com
o limiar de recuperação das sementes. Semente fora de toda base MUST NOT entrar em denominador.

#### Scenario: União abaixo do limiar
- **WHEN** a recuperação das sementes da união é 0,74 e o limiar é 0,80
- **THEN** a leitura da regra diz que a regra de ajuste do protocolo pede revisão da
  estratégia antes da busca definitiva

### Requirement: Fração cega das exportações
A fração cega SHALL ser, por base, os registros da exportação da geral sem resumo e sem
palavras-chave sobre os registros da exportação, com as contagens de registros sem resumo e
sem palavras-chave exibidas à parte, e com o limiar `fracao_cega` e a sua origem. O nome MUST
NOT ser "cobertura de campo", que é a verificação da cobertura dos termos nos blocos de cada
base.

#### Scenario: Fração acima do limiar
- **WHEN** a exportação da ERIC tem 300 registros, 45 sem resumo e sem palavras-chave, e o
  limiar é 10%
- **THEN** a linha traz 45/300, as contagens por campo, o limiar com a origem e o uso
  declarado na tabela

### Requirement: Volume da filtragem do protocolo
O relatório SHALL trazer, na seção da união, o indicador `volume_filtragem`: os registros
únicos da geral na união, após a primeira passagem de deduplicação, contra a capacidade
de filtragem (`capacidade_filtragem`), na forma dos demais indicadores. A capacidade SHALL
sair com a origem, `protocolo` ou `padrão (config.toml)`. Execução defasada SHALL marcar o
indicador `defasado`.

#### Scenario: Capacidade pelo padrão
- **WHEN** o protocolo não traz `capacidade_filtragem` e o `config.toml` traz 2000
- **THEN** o indicador compara com 2000, com a origem `padrão (config.toml)`

#### Scenario: Parâmetro desconhecido na tabela de qualidade
- **WHEN** a tabela "Parâmetros de qualidade da busca" traz `parametro_inexistente`
- **THEN** a leitura reprova com PROTOCOLO_ILEGIVEL como parâmetro desconhecido, e a lista
  dos admitidos nomeia `capacidade_filtragem`

## REMOVED Requirements

### Requirement: Sensibilidade e fração elegível da diferença
**Reason**: Não há diferença com expressão de controle.
**Migration**: "Perda da restrição e fração elegível".

### Requirement: Indicadores de integridade
**Reason**: Sai a continência da executada na expressão de controle.
**Migration**: "Integridade das execuções na base".

### Requirement: Relatório não decide
**Reason**: O cenário nomeava a decisão da expressão retirada.
**Migration**: "Relatório só repete a regra".

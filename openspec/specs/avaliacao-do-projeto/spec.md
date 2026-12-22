# avaliacao-do-projeto Specification

## Purpose

Produzir um dossiê de avaliação do projeto, com índice de consistência verificável por seção,
a partir de uma rubrica declarada e das verificações que o projeto já executa.

## Requirements

### Requirement: Rubrica declarada em fonte única
A rubrica SHALL ser lida do arquivo de `[gestao] avaliacao`, fonte editada pelo pesquisador, com
versão, faixas, seções, critérios, tipo de verificação e pesos. Nenhum subcomando SHALL
gravar esse arquivo. Ausente, a avaliação termina com DADOS; fora da gramática, com
PROTOCOLO_ILEGIVEL.

#### Scenario: Rubrica lida
- **WHEN** o arquivo existe com seções e critérios
- **THEN** o dossiê lista cada seção declarada, na ordem da rubrica

#### Scenario: Arquivo ausente
- **WHEN** o arquivo de `[gestao] avaliacao` não existe
- **THEN** a avaliação termina com DADOS, nomeando o arquivo

#### Scenario: Fora da gramática
- **WHEN** uma seção não declara `peso`
- **THEN** a leitura termina com PROTOCOLO_ILEGIVEL, nomeando a seção e o campo

### Requirement: Rubrica validada contra o projeto
A avaliação SHALL reprovar, com REPROVADO, critério que cite componente inexistente no
protocolo, verificação inexistente no registro de verificações, peso negativo, seção sem
critério ou faixa fora de ordem. A mensagem MUST nomear o critério e o elemento inválido.

#### Scenario: Componente inexistente
- **WHEN** uma seção cita uma faceta fora da tabela de facetas do protocolo
- **THEN** a avaliação termina com REPROVADO, nomeando a faceta e a seção

#### Scenario: Verificação inexistente
- **WHEN** um critério cita uma verificação que o código não implementa
- **THEN** a avaliação termina com REPROVADO, nomeando o critério e a verificação

#### Scenario: Peso inválido
- **WHEN** uma seção tem peso zero ou negativo
- **THEN** a avaliação termina com REPROVADO, nomeando a seção

#### Scenario: Rubrica válida
- **WHEN** todos os componentes e verificações existem e os pesos são válidos
- **THEN** a avaliação prossegue e produz o índice

### Requirement: Índice de consistência por seção
O índice de uma seção SHALL ser a razão entre o peso dos critérios atendidos e o peso dos
critérios com estado determinado, considerando só verificação automática e medida com dado.
Seção sem critério determinado SHALL ser `não avaliada` e não entra no índice global.

#### Scenario: Seção com critérios determinados
- **WHEN** três quintos do peso da seção foram atendidos
- **THEN** o índice da seção é 0,6 e o diagnóstico vem da faixa declarada

#### Scenario: Seção sem dado
- **WHEN** todos os critérios da seção estão `sem dado`
- **THEN** a seção sai como `não avaliada` e não entra no índice global

#### Scenario: Critério manual
- **WHEN** um critério tem verificação manual
- **THEN** ele é listado como pergunta ao revisor e não entra no índice

### Requirement: Índice global e cobertura
O índice global SHALL ser a média dos índices das seções avaliadas, ponderada pelo peso da
seção. A cobertura SHALL ser a fração do peso total representada pelos critérios com estado
determinado, e MUST acompanhar todo índice exibido.

#### Scenario: Índice global
- **WHEN** duas seções são avaliadas
- **THEN** o índice global é a média ponderada e a cobertura aparece ao lado do número

#### Scenario: Cobertura parcial
- **WHEN** metade dos critérios está sem dado
- **THEN** o índice é exibido com a cobertura de 50%, e não como se fosse completo

#### Scenario: Nenhuma seção avaliada
- **WHEN** nenhum critério tem estado determinado
- **THEN** o índice global sai como `não avaliado` e o relatório lista o que falta

### Requirement: Estados sem dado e não aplicável
Critério cuja entrada não existe SHALL ser `sem dado`; critério de etapa ainda não alcançada
SHALL ser `não aplicável`. Nenhum dos dois conta como atendido nem entra no índice, e ambos
MUST ser listados no relatório.

#### Scenario: Aderência sem execução
- **WHEN** não há execução registrada
- **THEN** o critério de recuperação das sementes é `sem dado`, e o relatório diz que não foi medido

#### Scenario: Extração antes da seleção
- **WHEN** o projeto ainda não alcançou a extração
- **THEN** os critérios de extração são `não aplicável`, e não reprovados

#### Scenario: Sem dado não é aprovação
- **WHEN** uma métrica não tem valor
- **THEN** o índice da seção não sobe por causa da ausência

### Requirement: Motivo do sem dado
Critério `sem dado` SHALL trazer o motivo do indicador que o alimenta. Havendo execução direta
de complementar registrada e a medição não sendo possível, o motivo SHALL ser o
dessa impossibilidade, e MUST NOT ser que nenhuma execução direta foi registrada.

#### Scenario: Fidelidade sem exportação
- **WHEN** a WoS tem execuções diretas ativas de duas complementares e as exportações não estão no
  cache
- **THEN** o critério de fidelidade sai `sem dado` e o motivo nomeia as exportações ausentes

#### Scenario: Fidelidade sem execução direta
- **WHEN** nenhuma base tem execução direta de complementar
- **THEN** o critério de fidelidade sai `sem dado` e o motivo diz que não há execução direta
  registrada

### Requirement: Dossiê simples, detalhado e JSON
`projeto avaliar` SHALL imprimir o dossiê e, sem `--gravar`, MUST NOT gravar arquivo. Sem opção, a saída é
simples: índice global, tabela por seção, achados prioritários e o que não foi medido. Com
`--detalhado`, acrescenta critério, evidência, métricas e impacto. Com `--json`, emite a
mesma informação legível por máquina. `--secao` restringe a uma seção.

#### Scenario: Saída simples
- **WHEN** se executa `projeto avaliar` sem opção
- **THEN** imprime índice global, tabela por seção, achados prioritários e a lista do que não
  foi medido, e não grava arquivo

#### Scenario: Saída detalhada
- **WHEN** se executa `projeto avaliar --detalhado`
- **THEN** cada seção mostra os critérios com estado e evidência

#### Scenario: Saída JSON
- **WHEN** se executa `projeto avaliar --json`
- **THEN** a saída traz seções, critérios, métricas e achados em estrutura legível por máquina

#### Scenario: Filtro por seção
- **WHEN** se executa `projeto avaliar --secao controle-terminologico`
- **THEN** só essa seção aparece, com o seu índice e a sua cobertura

### Requirement: Dossiê distinto da visão geral
O dossiê SHALL medir a consistência pela rubrica; a visão geral do estado SHALL ser de
`projeto mostrar`. O dossiê MUST NOT ser apresentado como o andamento da revisão, e o
panorama MUST NOT ser apresentado como avaliação de consistência.

#### Scenario: Papéis distintos
- **WHEN** o pesquisador quer saber o índice de consistência
- **THEN** usa `projeto avaliar`; o panorama remete a ele e não calcula nota

#### Scenario: Estado sem rubrica
- **WHEN** a rubrica não existe
- **THEN** o panorama ainda mostra o estado; o dossiê termina com DADOS

### Requirement: Achados e backlog propostos
Cada problema relatado pelas verificações automáticas SHALL virar achado com identificador
local `A01`, componente, evidência, classe de conserto e dependentes impactados. As perguntas
de critério manual SHALL ser listadas numa lista própria, com `status: manual`, e não recebem
`A01` enquanto o revisor não as responder. O relatório MUST declarar que a prioridade é
proposta e que tratar o achado é decisão do pesquisador; nenhum subcomando SHALL gravar
arquivo a partir do backlog.

#### Scenario: Achado com evidência
- **WHEN** uma conferência reprova
- **THEN** o achado nomeia o comando e o componente que ele atinge

#### Scenario: Backlog não registrado
- **WHEN** o relatório lista `A01`
- **THEN** nenhum arquivo versionado é criado ou alterado

#### Scenario: Status epistêmico
- **WHEN** o relatório lista uma pergunta de critério manual
- **THEN** ela sai na lista de achados manuais, marcada como `manual`, e não como medida

### Requirement: Métricas de qualidade com limiar e origem
O relatório SHALL exibir recuperação das sementes, calibração, fidelidade, sensibilidade (fração elegível da
diferença) e as demais métricas da tabela de índices com valor, limiar, origem e data; as
métricas dos indicadores de busca SHALL vir do mesmo cálculo de `indicadores gerar`
(`relatorio-de-indicadores`), e nenhuma delas SHALL ser calculada em dois lugares. A cobertura de campo (critério B04) mantém
o cálculo próprio da verificação `cobertura_campo`, porque mede a cobertura dos termos nos
blocos de cada base, não um indicador do relatório. A verificação `calibracao` SHALL existir
no registro de verificações, como medida sem limiar, para que a rubrica possa citá-la.
Métrica sem medição SHALL sair como `não medido`, e nenhuma nota SHALL ser calculada de
métrica sem limiar.

#### Scenario: Aderência medida
- **WHEN** a recuperação das sementes foi medida
- **THEN** o relatório mostra a taxa observada e a data da execução

#### Scenario: Sensibilidade parcial
- **WHEN** a amostra da sensibilidade está parcialmente classificada
- **THEN** o relatório diz `parcial` e informa a fração classificada

#### Scenario: Métrica sem limiar
- **WHEN** uma métrica não tem limiar declarado
- **THEN** ela é exibida como valor, sem contribuir para o índice

#### Scenario: Coerência entre expressões
- **WHEN** a coerência entre expressões não foi medida
- **THEN** ela sai como `não medido`, e não como aprovada

#### Scenario: Calibração no dossiê
- **WHEN** a rubrica tem um critério com a verificação `calibracao`
- **THEN** o dossiê exibe a calibração de cada base como valor, sem limiar, e o índice da
  seção não muda por causa dela

#### Scenario: Mesmo valor nos dois relatórios
- **WHEN** se executam `indicadores gerar` e `projeto avaliar` sobre os mesmos dados
- **THEN** a recuperação das sementes, a calibração, a fração elegível (verificação `sensibilidade`) e a
  fidelidade de cada base têm o mesmo valor nas duas saídas

### Requirement: Métrica de execução defasada
Métrica que lê execução registrada SHALL conferir o texto submetido com o texto vigente da
expressão na fonte da base. Texto diferente, ou texto ausente, SHALL fazer a métrica sair com
estado `defasado`; o critério que a usa SHALL reprovar com essa evidência, e o próximo passo
SHALL ser reexecutar a busca, nunca remedir sobre a execução antiga.

#### Scenario: Texto diferente do vigente
- **WHEN** a execução registrada traz texto diferente do procedimento vigente
- **THEN** a recuperação das sementes e a fidelidade saem como `defasado`, e o critério que as usa reprova
  com a execução nomeada

#### Scenario: Texto ausente
- **WHEN** a execução registrada não traz o texto submetido
- **THEN** a métrica sai como `defasado`, e não como medida

#### Scenario: Execução vigente
- **WHEN** o texto registrado é o vigente da expressão
- **THEN** a métrica não é marcada como defasada

### Requirement: Autoteste da avaliação
Toda verificação nova da avaliação SHALL ter caso de autoteste que injeta o defeito e exige a
reprovação com o código esperado; com a verificação desligada, o caso MUST falhar.

#### Scenario: Verificação inexistente no autoteste
- **WHEN** o autoteste injeta um critério com verificação desconhecida
- **THEN** o caso reprova com REPROVADO; com a verificação desligada, o caso falha

#### Scenario: Seção sem peso no autoteste
- **WHEN** o autoteste injeta uma seção de peso zero
- **THEN** o caso reprova com REPROVADO; com a verificação desligada, o caso falha

#### Scenario: Sem dado não conta no autoteste
- **WHEN** o autoteste remove a execução e mantém o critério de recuperação das sementes
- **THEN** o índice não sobe, e o caso passa só quando a regra está ligada

### Requirement: Retrato datado do dossiê
`projeto avaliar --gravar` SHALL gravar em `[relato] avaliacao`, de forma atômica, o retrato do
dossiê em Markdown, com o mesmo conteúdo de `--detalhado` (índice global, cobertura, tabela
por seção, critérios com estado e evidência, métricas, achados propostos e o que não foi
medido) e a data e a hora da avaliação. O código de saída SHALL ser o do dossiê.

#### Scenario: Gravação do retrato
- **WHEN** se executa `projeto avaliar --gravar` com a rubrica aprovada
- **THEN** o arquivo de `[relato] avaliacao` traz o dossiê detalhado e a data e a hora da
  avaliação, e o subcomando sai com o código do dossiê

#### Scenario: Retrato e terminal concordam
- **WHEN** se executa `projeto avaliar --detalhado` e `projeto avaliar --gravar` sobre o mesmo
  estado
- **THEN** o retrato traz os mesmos índices, estados e achados que o terminal

#### Scenario: Rubrica reprovada
- **WHEN** a rubrica reprova e se executa `projeto avaliar --gravar`
- **THEN** o subcomando sai com REPROVADO, relata os problemas e nada é gravado

#### Scenario: Combinação recusada
- **WHEN** se executa `projeto avaliar --gravar --json` ou `projeto avaliar --gravar --secao X`
- **THEN** o subcomando sai com USO e nada é gravado

### Requirement: Retrato não é fonte nem saída reproduzível
Nenhum subcomando SHALL ler valor do arquivo de `[relato] avaliacao`, e nenhuma conferência
MUST reprovar o retrato por diferir do estado corrente: ele descreve o projeto na data que
declara.

#### Scenario: Estado mudou depois do retrato
- **WHEN** uma execução é importada depois de `projeto avaliar --gravar` e se executa
  `projeto validar --tudo --sem-autoteste`
- **THEN** nenhuma conferência reprova por causa de `[relato] avaliacao`

### Requirement: Ação corretiva por achado
Cada achado de `projeto avaliar` SHALL trazer, ao lado da classe de conserto, a ação corretiva,
sem corte de texto, na forma textual, no JSON e no retrato. A do achado de verificação
automática SHALL ser a dos problemas que ela relatou. A rubrica reprovada SHALL trazer ação que
nomeie o arquivo da avaliação.

#### Scenario: Filtro por seção
- **WHEN** `projeto avaliar --secao busca` reprova
- **THEN** o bloco `AÇÕES CORRETIVAS` traz só as ações dos achados dessa seção

### Requirement: Ação corretiva da métrica
A ação da métrica defasada SHALL nomear as execuções defasadas e mandar reexecutá-las,
importá-las e remedir. A da métrica vigente fora do limiar SHALL mandar diagnosticar a causa,
com o comando ou a skill.

#### Scenario: Recuperação defasada
- **WHEN** a recuperação das sementes reprova porque a geral da WoS e da Scopus tem texto
  diferente do vigente
- **THEN** a ação nomeia a geral da WoS e a da Scopus, cada uma com a base e o id da expressão, `buscas importar` e `indicadores medir`, e
  diz que a execução nas bases é do pesquisador

#### Scenario: Recuperação vigente abaixo do limiar
- **WHEN** a recuperação, medida sobre execuções vigentes, fica abaixo do limiar
- **THEN** a ação manda diagnosticar a perda com `indicadores diagnosticar`, e não reexecutar a
  busca

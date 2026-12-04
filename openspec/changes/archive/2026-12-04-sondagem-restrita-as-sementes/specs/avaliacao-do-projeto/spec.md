## MODIFIED Requirements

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

### Requirement: Métricas de qualidade com limiar e origem
O relatório SHALL exibir recuperação das sementes, calibração, fidelidade, sensibilidade (fração elegível da
diferença) e as demais métricas da tabela de índices com valor, limiar, origem e data; as
métricas dos indicadores de busca SHALL vir do mesmo cálculo de `busca indicadores`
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
- **WHEN** se executam `busca indicadores` e `projeto avaliar` sobre os mesmos dados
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

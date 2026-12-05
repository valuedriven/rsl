# Spec Delta

## MODIFIED Requirements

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

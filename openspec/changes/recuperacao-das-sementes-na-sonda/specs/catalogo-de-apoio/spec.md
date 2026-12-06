## MODIFIED Requirements

### Requirement: Subpasso sem rótulo
Linha no nível do subitem que não começa por rótulo SHALL ser um subpasso do passo. Começa por
rótulo a linha cujo texto antes do primeiro `:` tem no máximo duas palavras e nenhuma crase;
esse rótulo MUST estar na lista de rótulos. O subpasso SHALL aparecer sob o passo na visão por
passo e no `--json`; MUST NOT contar na contagem de passos.

#### Scenario: Subpasso aceito
- **WHEN** um passo traz `  - Realizado previamente com dry run das sementes localmente.`
- **THEN** a leitura aceita a linha como subpasso, e a visão por passo a mostra sob o passo

#### Scenario: Subpasso não é passo
- **WHEN** um passo tem dois subpassos
- **THEN** a contagem de passos do guia não muda

#### Scenario: Subpasso cobre o passo
- **WHEN** um passo tem só subpassos, sem skill, script nem `Apoio:`
- **THEN** a conferência não reprova o passo por cobertura

#### Scenario: Rótulo de duas palavras fora da lista
- **WHEN** um passo traz `  - Script auxiliar: \`termos validar\``
- **THEN** `catalogo gerar` termina com DADOS, nomeando o passo e o rótulo fora da gramática

## REMOVED Requirements

### Requirement: Passo de adaptação
**Reason**: a contagem é calculada da estrutura lida, sem exigir nem validar a declaração
`totalizando ...` no topo do guia.

### Requirement: Cobertura declarada
**Reason**: skill, script, subpasso e `Apoio:` são opcionais; a cobertura deixou de ser
exigida. `Apoio:` continua conferido quando declarado, no requisito novo "Apoio declarado".

## ADDED Requirements

### Requirement: Contagem de passos calculada
O catálogo SHALL registrar a origem de cada passo como `modelo` ou `adaptação`. A conferência
SHALL exigir `modelo = 63`, calculado dos passos lidos, e contar os passos marcados como
adaptação; a contagem total SHALL ser calculada da estrutura do guia, sem exigir nem validar
declaração de contagem no topo. Passo extra sem a marca MUST reprovar.

#### Scenario: Conta 63 + 1
- **WHEN** o guia tem 63 passos do modelo e um passo marcado como adaptação
- **THEN** a conferência aceita 64 passos e registra a origem de cada um

#### Scenario: Passo extra sem marca
- **WHEN** o guia tem 64 passos e nenhum está marcado como adaptação
- **THEN** a conferência reprova, nomeando o passo sem origem

#### Scenario: Guia sem declaração de contagem
- **WHEN** o guia tem 63 passos do modelo e não declara `totalizando ...`
- **THEN** a conferência aprova, e a contagem é calculada dos passos lidos

### Requirement: Apoio declarado
Skill, script, subpasso e `Apoio:` SHALL ser opcionais: um passo pode ter só a fonte. Quando
declarado, `Apoio:` MUST ter tipo `manual` ou `lacuna` e razão não vazia; `Apoio:` em passo
que já tem skill ou script MUST reprovar. `Apoio: lacuna` MUST ser relatado sem, por si só,
reprovar.

#### Scenario: Passo sem apoio
- **WHEN** um passo não cita skill, não cita script, não tem subpasso e não tem marcador
- **THEN** a conferência não reprova o passo por cobertura

#### Scenario: Razão vazia
- **WHEN** um passo tem `Apoio: manual —` sem razão
- **THEN** a conferência reprova, nomeando o passo

#### Scenario: Lacuna declarada
- **WHEN** um passo tem `Apoio: lacuna — skill a decidir`
- **THEN** a conferência relata a lacuna e não reprova por ela

#### Scenario: Apoio em passo com skill ou script
- **WHEN** um passo cita skill ou script e também traz `Apoio: manual — razão`
- **THEN** a conferência reprova, nomeando o passo

## MODIFIED Requirements

### Requirement: Skills citadas e órfãs
As skills do catálogo SHALL ser as pastas de `.agents/skills/` sem entrada em
`skills-lock.json`, na raiz do projeto; a pasta com entrada nele é skill de terceiros e fica
fora do catálogo. Sem `skills-lock.json`, todas as pastas de `.agents/skills/` SHALL ser do
catálogo.

Toda skill citada em um passo SHALL ser skill do catálogo; o `name` do frontmatter MUST ser
igual ao nome da pasta. Toda skill do catálogo MUST ser citada em ao menos um passo, e MAY
ser citada em vários. Skill citada inexistente, skill de terceiros citada ou skill do catálogo
não citada MUST reprovar. Skill de terceiros MUST NOT ser tratada como órfã e MUST NOT
aparecer no índice por skill, na saída impressa nem no `--json`.

#### Scenario: Skill citada inexistente
- **WHEN** um passo cita `skill-que-nao-existe`
- **THEN** a conferência reprova, nomeando a skill e o passo

#### Scenario: Skill órfã
- **WHEN** existe `.agents/skills/skill-nova/`, sem entrada em `skills-lock.json`, e nenhum
  passo a cita
- **THEN** a conferência reprova, nomeando a skill não integrada

#### Scenario: Skill transversal declarada
- **WHEN** `registrar-decisao` é citada em mais de um passo
- **THEN** a conferência não a trata como órfã, e o catálogo lista todos os passos que a citam

#### Scenario: Skill de terceiros não citada
- **WHEN** existe `.agents/skills/ferramenta/`, com entrada em `skills-lock.json`, e nenhum
  passo a cita
- **THEN** a conferência aprova, e a skill não aparece no índice por skill nem no `--json`

#### Scenario: Skill de terceiros citada
- **WHEN** um passo cita uma skill com entrada em `skills-lock.json`
- **THEN** a conferência reprova, nomeando a skill como de terceiros e o passo

#### Scenario: Sem skills-lock.json
- **WHEN** o projeto não tem `skills-lock.json` e existe `.agents/skills/skill-nova/` não
  citada
- **THEN** a conferência reprova, nomeando a skill não integrada

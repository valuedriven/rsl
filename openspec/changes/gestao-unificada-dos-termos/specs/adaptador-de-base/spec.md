## MODIFIED Requirements

### Requirement: Adaptador não inventa termo
Todo termo da string por base SHALL derivar da string genérica, de `[[reducao]]`,
`[[subconjuntos]]`, `[[radical]]` ou `[[curadas]]` declarados, cujos termos são termos do
quadro, ou de `[[formas_da_base]]` do `adaptador.toml` (`gestao-dos-termos`). Termo sem origem
MUST reprovar a base, nomeando o termo e as duas saídas: incluir o termo no quadro ou
declará-lo como forma da base.

#### Scenario: Termo estranho
- **WHEN** um bloco da base traz `termo que não existe no protocolo`
- **THEN** a conferência da base reprova, nomeando o termo

#### Scenario: Termo reduzido
- **WHEN** a fonte declara `massive open online course` em `[[reducao]]`
- **THEN** o adaptador não o inclui na string da base

#### Scenario: Forma da base
- **WHEN** a forma radical da ERIC traz `learners`, declarada em `[[formas_da_base]]` do
  `adaptador.toml` da ERIC
- **THEN** a conferência não reprova por ela

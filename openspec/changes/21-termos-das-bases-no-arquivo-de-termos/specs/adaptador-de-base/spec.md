## ADDED Requirements

### Requirement: Termo da base tem origem no quadro
Todo termo da string por base SHALL derivar da string genérica, de `[[subconjuntos]]`,
`[[radical]]` ou `[[curadas]]` declarados, e do arquivo de termos (`reducao` e `subconjuntos`
da tabela do termo em `[protocolo] termos`), cujos termos são termos do quadro
(`gestao-dos-termos`). Termo sem origem MUST reprovar a base, nomeando o termo e a saída:
incluir o termo no quadro.

#### Scenario: Termo sem origem no quadro
- **WHEN** um bloco da base traz `termo que não existe no protocolo`
- **THEN** a conferência da base reprova, nomeando o termo

#### Scenario: Termo reduzido na base
- **WHEN** a tabela de `massive open online course` em `[protocolo] termos` traz
  `reducao = { eric = "…" }`
- **THEN** o adaptador não o inclui na string da base

## REMOVED Requirements

### Requirement: Adaptador não inventa termo
**Reason**: a origem do termo da base passa a ser o quadro e o arquivo de termos; a forma da
base fora do quadro (`[[formas_da_base]]`) deixa de existir e `[[reducao]]` sai do
`estrategia.toml`.
**Migration**: substituído por "Termo da base tem origem no quadro"; a forma que a base
precisa entra no quadro da faceta, e a redução se declara em `reducao` da tabela do termo.

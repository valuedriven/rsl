## MODIFIED Requirements

### Requirement: Cópia das sementes renovada pelas análises
Todo subcomando que usa as sementes SHALL, por padrão, ler a coleção de sementes viva do
Zotero, pela via de `[zotero] acesso`; com `--copia`, SHALL ler o instantâneo de
`[temporarios] zotero`, sem acesso à rede. O instantâneo SHALL ser produzido só pela etapa de
cópia de `sementes sincronizar --gravar`, e as análises MUST NOT criá-lo, baixá-lo ou
regravá-lo. Ausente ou ilegível o instantâneo no modo `--copia`, o subcomando MUST sair com
DADOS, nomeando `sementes sincronizar --gravar`; instantâneo de outra biblioteca ou coleção
MUST sair com DADOS, nomeando as duas. Falhando o acesso no padrão, o subcomando MUST sair com
FONTE_EXTERNA, nomeando a via e a coleção, sem nova tentativa e sem cair no instantâneo. Todos
SHALL imprimir a origem e a data e hora da leitura: a coleção viva, com via, coleção e versão,
ou o instantâneo, com via e data e hora da cópia.

#### Scenario: Sem rede
- **WHEN** se executa `documentos validar --copia` sem acesso à rede e com o instantâneo
  presente
- **THEN** o comando termina normalmente e informa a via e a data e hora da cópia usada

#### Scenario: Cópia ausente
- **WHEN** o arquivo de `[temporarios] zotero` não existe e se executa um subcomando com
  `--copia`
- **THEN** o subcomando sai com o código DADOS e a mensagem indica `sementes sincronizar
  --gravar`

#### Scenario: Recuperação com cópia renovada
- **WHEN** o título de uma semente mudou no Zotero e o instantâneo é regravado por `sementes
  sincronizar --gravar` antes de `recuperacao medir --copia`
- **THEN** a medição usa o título atual do instantâneo

#### Scenario: Leitura viva padrão
- **WHEN** o Zotero responde e se executa `documentos validar` sem `--copia`
- **THEN** as sementes são lidas da coleção viva, e nenhum arquivo de `[temporarios] zotero` é
  criado ou alterado

#### Scenario: Leitura viva com Zotero indisponível
- **WHEN** o Zotero não responde e se executa um subcomando sem `--copia`
- **THEN** o subcomando sai com FONTE_EXTERNA, nomeando a via e a coleção, nada é calculado, e
  o instantâneo existente não é usado

#### Scenario: Análise não regrava o instantâneo
- **WHEN** se executa uma análise com o instantâneo presente, no padrão ou com `--copia`
- **THEN** o arquivo de `[temporarios] zotero` e o marcador permanecem como estavam

### Requirement: Campos extraídos do item do Zotero
A leitura SHALL extrair de cada item lido das sementes, vivo ou do instantâneo, sem
transcrição: autores (criadores do tipo autor, na ordem do item), ano (da data interpretada
pelo Zotero), título, veículo (título da publicação, dos anais ou do livro, conforme o tipo do
item), volume, número, páginas, DOI (do campo DOI ou, na falta, da linha `DOI:` do campo
extra), resumo e palavras-chave (as etiquetas do item).

#### Scenario: Trabalho em anais
- **WHEN** o item é do tipo trabalho em anais
- **THEN** o veículo da semente é o título dos anais do item

#### Scenario: DOI no campo extra
- **WHEN** o item não tem o campo DOI preenchido e o campo extra traz `DOI: 10.5771/9783956507762-484`
- **THEN** o DOI do item é `10.5771/9783956507762-484`

#### Scenario: Item sem título
- **WHEN** o item casado com uma semente tem título vazio, nenhum autor ou nenhum ano
- **THEN** a leitura reprova, citando o `id` da semente, o DOI e a chave do item

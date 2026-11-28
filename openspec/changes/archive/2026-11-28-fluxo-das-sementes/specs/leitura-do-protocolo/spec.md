## MODIFIED Requirements

### Requirement: Pendência de semente relatada, sem reprovar
`projeto pendencias` SHALL relatar, nomeando a semente, sem reprovar a leitura:

- `alinhamento_facetas` vazio ou ausente;
- alinhamento sem nenhuma faceta marcada `Sim` em "Âncora obrigatória", enquanto o
  pesquisador não decide a regra; com o alinhamento vazio, só "alinhamento a informar";
- item do Zotero sem resumo ou sem palavras-chave na cópia da coleção;
- semente sem registro na OpenAlex, quando o cache das respostas tem resultado da OpenAlex.

#### Scenario: Alinhamento a informar
- **WHEN** a semente SE3 não traz `alinhamento_facetas`
- **THEN** a leitura aprova, e `projeto pendencias` relata SE3 com alinhamento a informar

#### Scenario: Validação sem âncora
- **WHEN** a semente SE5 traz `alinhamento_facetas = { FCT3 = "metodologia da problematização" }`,
  e FCT1 e FCT2 são as âncoras
- **THEN** a leitura aprova, e `projeto pendencias` relata SE5 sem faceta âncora

#### Scenario: Validação sem alinhamento
- **WHEN** a semente SE3 não traz `alinhamento_facetas`
- **THEN** `projeto pendencias` relata SE3 com alinhamento a informar, e não relata SE3 sem
  faceta âncora

#### Scenario: Resumo ausente
- **WHEN** o item do Zotero da semente SE5 não tem resumo na cópia da coleção
- **THEN** a leitura aprova, e `projeto pendencias` relata SE5 com resumo ausente

#### Scenario: Sem cache das respostas
- **WHEN** o cache das respostas da OpenAlex não existe
- **THEN** a leitura aprova, e `projeto pendencias` não relata semente sem registro na OpenAlex

### Requirement: Autoteste prova a reprovação da junção com o Zotero
O autoteste SHALL injetar numa cópia da coleção o item de uma semente sem título, e retirar
dela o item de outra semente, e exigir a reprovação em cada caso.

#### Scenario: Item sem título
- **WHEN** o autoteste esvazia o título do item de uma semente numa cópia da coleção
- **THEN** a leitura reprova; se for aprovada, o autoteste falha

#### Scenario: Item retirado da cópia
- **WHEN** o autoteste retira da cópia da coleção o item de uma semente
- **THEN** a leitura reprova com DADOS; se for aprovada, o autoteste falha

## REMOVED Requirements

### Requirement: Semente retirada não deixa resto na evidência
**Reason**: as sementes deixam de ter evidência versionada. As respostas da OpenAlex e do
Crossref passam a ser cache em `[dados] metadados`, dentro da pasta de temporários, lidas só
para os DOIs do arquivo de sementes, de modo que a resposta de semente retirada não entra em
cálculo nenhum; a prova da conferência de referências (`referencias/`) é expurgada, porque a
verificação é a declaração booleana do pesquisador, sem registro de onde e como se conferiu.
Não resta arquivo de semente em `[dados] evidencia` para conferir.
**Migration**: retirar a semente do arquivo de sementes e, se for o caso, o item da coleção
com `sementes completar --retirar`; nenhum arquivo de evidência a remover ou renomear. O
cache da semente retirada pode ficar ou ser apagado com a pasta de temporários.

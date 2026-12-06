# Design

## Context

A semente tem `doi` obrigatório e único no arquivo de sementes; o `id` é posicional desde que
a skill `definir-conjunto-semente` manda renumerar na retirada. A fonte de cada base é autoral
(não se regenera) e cita sementes em dois lugares: a tabela `[[sementes]]` e o texto livre de
`[prosa] notas_sementes`. Hoje só ERIC, BRAPCI e WoS citam; nenhum outro artefato versionado
cita `id` de semente, salvo o histórico.

## Goals / Non-Goals

**Goals:** a fonte não muda quando o `id` muda; semente retirada e ainda citada reprova com
o DOI; um só comando, o que já existe, deixa as buscas em dia.

**Non-Goals:** propagar `id` ao histórico; detectar a mudança de sementes sem rodar a geração
(a defasagem do procedimento já reprova em `documentos validar`).

## Decisions

- **Chave pelo DOI, e não comando que reescreve `id`.** Um comando de renumeração precisaria
  da correspondência antiga→nova, que só existe comparando com versão anterior do arquivo
  (git ou cópia guardada): depende de o pesquisador rodá-lo antes do commit e de nenhuma
  edição intermediária. O DOI já é a chave da semente no Zotero e é obrigatório e único: com
  ele, a renumeração não toca a fonte. Garantia por construção, não por conferência.
- **Marcador `{semente:DOI}` na prosa, e proibição de `SEn` literal.** Sem a proibição, a
  prosa continuaria a apontar para o estudo errado em silêncio, como no caso da WoS. O
  marcador fica ilegível ao leitor da fonte, mas o leitor do procedimento gerado vê o `id`.
- **Ordem de resolução:** a validação da fonte resolve os DOIs contra o arquivo de sementes
  antes da geração; a geração só substitui.

## Risks / Trade-offs

- Fonte com DOI longo é menos legível → a tabela da fonte pode trazer comentário TOML com a
  referência curta; o código não o lê.
- `SE` seguido de número com outro sentido na prosa reprovaria → não há uso assim hoje;
  revisar se surgir.

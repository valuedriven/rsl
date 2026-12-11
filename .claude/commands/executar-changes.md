---
description: Executa changes do OpenSpec em sequência, bloco a bloco, até o arquivamento
argument-hint: "[nomes das changes; vazio = pastas numeradas em ordem]"
---

Execute as changes `$ARGUMENTS` conforme a seção "Execução autônoma das changes" do
`OPENCODE.md`, com as regras de "Git das changes". Leia essas duas seções antes de começar.
Você é o orquestrador: delegue cada bloco ao subagente `executor-de-bloco` e a verificação ao
`verificador-de-change`, e não leia código.

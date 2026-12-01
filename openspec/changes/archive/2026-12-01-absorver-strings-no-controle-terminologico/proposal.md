# Proposal

## Why

O passo “Gerar as strings de busca por faceta a partir do quadro terminológico” existe separado do
controle terminológico, mas a STR é a leitura visual do próprio quadro, e o passo anterior já
edita o quadro e regenera as STRs. Hoje a separação esconde a divergência: `termos validar` não
relata a STR diferente da gerada, e `termos validar --gravar` só regenera quando aplica ação ao
quadro; `strings gerar` acaba sendo o único acionador visível. A absorção elimina o passo
duplicado e deixa `termos validar --gravar` como o acionador normal, sem tirar de `strings gerar`
o papel de diagnóstico detalhado.

## What Changes

- **Passo absorvido.** O passo “Gerar as strings de busca por faceta a partir do quadro
  terminológico (adaptação do projeto)” deixa de existir no guia; a fonte, os comandos e a skill
  passam para “Estabelecer o controle terminológico”. O guia passa a ter três passos de
  adaptação, e a contagem declarada é a do bloco gerado.
- **Seção das STRs em `termos validar`.** A listagem ganha uma seção própria, por faceta, com a
  diferença entre a STR do protocolo e a gerada do quadro. A seção é **só relato**: não altera o
  código de saída e recomenda `strings gerar` para o detalhe.
- **Regeneração no `--gravar`.** `termos validar --gravar` regenera as STRs divergentes mesmo
  quando não há ação sobre o quadro, de forma atômica, e relata quantas regravou. É o caminho
  normal.
- **`strings gerar` fora do passo.** O comando continua com `--gravar`, mas sai do fluxo do
  passo e entra na tabela de conferências transversais como diagnóstico detalhado e reparo
  manual. O guia não o cita no procedimento.
- **Skill subordinada.** `gerar-strings-de-busca` deixa de ser principal em passo próprio e passa
  a subordinada de `estabelecer-controle-terminologico`, citada como `Skill:` no passo
  absorvente. Os onze critérios e o julgamento da STR continuam nela.
- **Correção de `documentos conferir`.** A mensagem de STR divergente passa a apontar
  `termos validar --gravar` como correção normal, com `strings gerar` como detalhe.
- **Documentação e conferências.** Atualizar guia, skills, `README.md`, `data/historico.md` e o
  bloco gerado do catálogo; acrescentar o autoteste da STR divergente sem ação no quadro.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `validacao-terminologica`: a listagem ganha a seção das STRs, só relato, e o `--gravar` passa a
  regenerar STR divergente mesmo sem ação sobre o quadro, com o respectivo autoteste.
- `leitura-do-protocolo`: o cenário de STR divergente da gerada passa a indicar
  `termos validar --gravar` como correção normal, com `strings gerar` como detalhe.

## Impact

- `src/rsl/termos/validacao.py`: seção das STRs na listagem e regeneração no `--gravar`.
- `src/rsl/geracao.py`: mensagem de correção da STR divergente.
- `src/rsl/autoteste/validacao.py`: casos da seção e da regeneração sem ação no quadro.
- `docs/procedimentos.md`: passo absorvido, abertura, tabela de conferências transversais,
  papel das skills e ordem do passo dos procedimentos.
- `.agents/skills/estabelecer-controle-terminologico/SKILL.md`,
  `.agents/skills/gerar-strings-de-busca/SKILL.md`,
  `.agents/skills/destacar-termos-da-questao/SKILL.md`,
  `.agents/skills/gerar-procedimento-de-busca/SKILL.md`,
  `.agents/skills/revisar-projeto/SKILL.md`.
- `README.md` e `data/historico.md`.
- Sem efeito em `config.toml`, no protocolo, nos procedimentos gerados, nos dados ou no Zotero.

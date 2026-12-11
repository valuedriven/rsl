# Tasks

Pré-condição: a 06 arquivada no `main`. Ordem recomendada: depois de 07 e 08, antes da 10;
não é pré-condição.

## 1. Preparação

- [x] 1.1 Branch `09-historico-e-pendencias-no-git` e worktree `../rsl-historico`, a partir do
      `main` (`OPENCODE.md`, "Git das changes"). Aprovar o `projeto validar --autoteste` como linha de
      base e refazer, com `grep`, o inventário do Contexto do design no código que a 06
      deixou.

## 2. Configuração e panorama

- [x] 2.1 Tirar `[gestao] decisoes` e `[gestao] pendencias` do esquema da configuração, sem
      entrada na tabela de chaves retiradas e sem mexer na mensagem de `[dados] reservados`
      (decisão 1). Acrescentar ao autoteste da configuração os casos das duas chaves
      e demonstrar que reprovam como chave desconhecida em `[gestao]`.
- [x] 2.2 Tirar do panorama a leitura e a exibição das pendências registradas, no texto e no
      `--json`, e passar o próximo passo às pendências dos artefatos (decisão 2). Ajustar o
      autoteste do panorama e da atualização; demonstrar que o caso novo reprova se a seção
      de registradas voltar.
- [x] 2.3 Rodar o autoteste e commitar o bloco.

## 3. Arquivos, skills e documentos

- [x] 3.1 Remover as chaves do `config.toml` e os dois arquivos da pasta da gestão, com as
      pendências abertas, sem migrá-las (decisão 4).
- [x] 3.2 Reescrever `registrar-decisao` para o registro na mensagem do commit (decisão 3) e
      retirar das demais skills, do README, do `OPENCODE.md` (handoff), dos documentos da
      gestão e do protocolo e da rubrica (decisão 5) as menções ao histórico, ao arquivo de
      pendências e aos `PDnn`. Conferir com `grep` e com `documentos validar`.
- [x] 3.3 Rodar o autoteste, `documentos validar` e `dados validar`, e commitar o bloco.

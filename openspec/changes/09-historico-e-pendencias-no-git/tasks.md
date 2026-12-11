# Tasks

Pré-condição: a 06 arquivada no `main`. Não se toca `openspec/changes/archive/`.

## 1. Preparação

- [ ] 1.1 Branch `09-historico-e-pendencias-no-git` e worktree `../rsl-historico`, a partir do
      `main` (`OPENCODE.md`, "Git das changes"). Aprovar o `autoteste executar` como linha de
      base e refazer, com `grep`, o inventário do Contexto do design no código que a 06
      deixou.

## 2. Configuração e panorama

- [ ] 2.1 Retirar `[gestao] decisoes` e `[gestao] pendencias` da configuração, com mensagem
      de retirada (decisão 1), e ajustar a de `[dados] reservados`. Acrescentar ao autoteste
      da configuração os casos das duas chaves e demonstrar que reprovam.
- [ ] 2.2 Tirar do panorama a leitura e a exibição das pendências registradas, no texto e no
      `--json`, e passar o próximo passo às pendências dos artefatos (decisão 2). Ajustar o
      autoteste do panorama e da atualização; demonstrar que o caso novo reprova se a seção
      de registradas voltar.
- [ ] 2.3 Rodar o autoteste e commitar o bloco.

## 3. Arquivos, skills e documentos

- [ ] 3.1 Remover as chaves do `config.toml` e os dois arquivos da pasta da gestão, com as
      pendências abertas, sem migrá-las (decisão 4).
- [ ] 3.2 Reescrever `registrar-decisao` para o registro na mensagem do commit (decisão 3) e
      retirar das demais skills, do README, do `OPENCODE.md` (handoff), dos documentos da
      gestão e do protocolo e da rubrica (decisão 5) as menções ao histórico, ao arquivo de
      pendências e aos `PDnn`. Conferir com `grep` e com `documentos validar`.
- [ ] 3.3 Rodar o autoteste, `documentos validar` e `dados validar`, e commitar o bloco.

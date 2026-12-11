# Tasks

Pré-condição: a 06 arquivada no `main`. Ordem recomendada: depois de 07, 08 e 09; não é
pré-condição.

## 1. Preparação e deltas

- [x] 1.1 Branch `10-sem-nomes-retirados` e worktree `../rsl-retirados`, a partir do `main`
      (`OPENCODE.md`, "Git das changes"). Aprovar o `projeto validar --autoteste` e o
      `corpus validar` como linha de base, guardando as saídas em `tmp/`.
- [x] 1.2 Refazer, com `grep` em `openspec/specs/`, `src/` e no autoteste, o inventário da
      decisão 4 e do Contexto do design: requisito, cenário e código de item retirado, inclusive
      os que changes arquivadas depois da 06 criaram. Conferir que as deltas REMOVED nomeiam requisitos que
      existem no `main`.
- [x] 1.3 Gerar as deltas MODIFIED (decisão 4): requisito inteiro, do texto do `main`, sem a
      frase e o cenário do item retirado e sem citação de change passada. Verificar com
      `openspec validate 10-sem-nomes-retirados --strict` e com `grep` dos itens retirados nas
      deltas: nenhum pode aparecer.

## 2. Configuração e coerência

- [x] 2.1 Tirar de `config.py` a tabela de chaves retiradas, o mapa das seções que mudaram e
      o caso da chave `protocolo` em texto; tirar da conferência de caminho literal os padrões
      de seção retirada (decisão 1). Demonstrar no autoteste que uma chave antiga de cada
      nível (raiz, seção, chave) reprova com CONFIGURACAO como desconhecida.
- [x] 2.2 Tirar o autoteste dos nomes antigos de comando e os casos de recusa desligada de
      configuração. Rodar o autoteste e commitar o bloco.

## 3. Esquemas e registros

- [ ] 3.1 Onde o `execucoes.toml` é conferido, fechar o esquema de cada execução e tirar a
      lista de campos retirados (decisão 2). Demonstrar que campo fora do conjunto reprova com DADOS e
      que o caso falha com o fechamento desligado. Rodar `corpus validar` no projeto e relatar
      cada reprovação nova, sem editar dado.
- [ ] 3.2 Tirar os `retirados` dos esquemas, salvo as regras de lugar vigente (decisão 3),
      e renomear o mecanismo; tirar `--evidencia`, o parâmetro renomeado do protocolo, os
      nomes antigos e renomeados onde o registro de consultas dos termos é lido, a recusa do CSV antigo
      de sensibilidade e a nota do leitor retirado em `gramatica mostrar`. Antes de cada
      retirada, conferir que a recusa genérica cobre o item; onde não cobrir, fechar o esquema
      primeiro (decisão 1).
- [ ] 3.3 Ajustar o autoteste (decisão 5), rodar o autoteste, `corpus validar` e
      `protocolo validar`, e commitar o bloco.

## 4. Migração e formato anterior

- [ ] 4.1 Conferir nos dados do projeto, sem gravar (`termos validar`, `corpus validar` e leitura
      dos arquivos de `[execucao] consultas`, `[execucao] sensibilidade` e dos
      `execucoes.toml`), que nenhuma tabela, entrada ou execução cai numa tolerância da
      decisão 7. Se cair, parar e relatar.
- [ ] 4.2 Tirar `termos migrar`, o código e o autoteste da migração (decisão 6) e as
      leituras de formato anterior (decisão 7). Demonstrar no autoteste que o formato antigo
      reprova pela regra vigente de cada arquivo. Rodar o autoteste, `corpus validar` e
      `protocolo validar`, e commitar o bloco.

## 5. Documentos

- [ ] 5.1 Conferir com `grep` skills, guia de execução, README, `OPENCODE.md` e comentários do
      `config.toml` que citem recusa de item retirado, nome antigo, `termos migrar` ou leitura
      de formato anterior, e ajustá-los. Rodar
      `protocolo validar` e commitar o bloco.

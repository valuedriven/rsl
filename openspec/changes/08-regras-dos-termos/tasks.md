# Tasks

Pré-condição: a 06 arquivada no `main`. Ordem recomendada: 07 e 08 (em paralelo), depois 09,
depois 10. Não se toca `gestao/decisoes_metodologicas.md`.

## 1. Preparação

- [ ] 1.1 Branch `08-regras-dos-termos` e worktree `../rsl-termos`, criados a partir do
      `main` (`OPENCODE.md`, "Git das changes").
      - Refazer o inventário do Contexto do design no código que a 06 deixou, com `grep` dos
        imports entre `coerencia` e `termos` e das trocas do autoteste.
      - Aprovar o `autoteste executar` como linha de base.
      - Guardar em `tmp/` as saídas de referência, sem `--gravar` e com os nomes vigentes
        depois da 06, da conferência do protocolo, da conferência dos termos, da validação
        dos termos e da padronização dos termos.
      - Depois de cada `git merge main` na branch, tirar de novo as saídas de referência no
        `main` (mesmos comandos, mesma cópia) antes de qualquer comparação: mudança de
        comportamento que entrou no `main` não é da 08 e não se compara com a referência
        antiga. Nunca afrouxar a comparação.

## 2. Regras do QT no pacote `termos`

- [ ] 2.1 Criar o módulo de consistência do QT com as regras do inventário (decisão 1) e
      passar `Resultado` para `achados` (decisão 2). Fazer `coerencia`, `dados`,
      `avaliacao/registro` e `termos/*` importarem dos donos, sem reexportação e sem import
      tardio entre `coerencia` e `termos` (decisão 3). Verificar com `grep` que nenhum dos
      dois importa o outro e que as saídas de referência da 1.1 não mudaram (`diff`).
- [ ] 2.2 Reapontar ao novo dono as trocas do autoteste. Para cada uma, confirmar que o caso
      reprova com a regra trocada. Verificar com o autoteste aprovado e com o mesmo número de
      casos que na 1.1, ou mais.

## 3. Conferência por construção

- [ ] 3.1 Implementar a conferência da decisão 4 no autoteste. Demonstrar que ela reprova com
      um módulo sintético para cada direção do ciclo. Verificar com o autoteste aprovado e
      com as saídas de referência da 1.1 idênticas.

## Workflow follow-up

- Arquivar conforme o `OPENCODE.md`, "Git das changes".

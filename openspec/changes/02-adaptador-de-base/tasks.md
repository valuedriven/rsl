## 1. Preparação

- [ ] 1.1 Branch `02-adaptador-de-base` e worktree `../rsl-adaptador`, a partir do `main`
      (`OPENCODE.md`, "Git das changes"); `autoteste executar` aprovado como linha de base e
      saídas de referência de `documentos validar`, `dados validar`, `base gerar --copia` (sem
      `--gravar`, todas as bases) e `projeto mostrar --copia` guardadas em `tmp/`

## 2. Pacote de adaptadores

- [ ] 2.1 `src/rsl/adaptadores/` com `pasta`, `capacidades`, `composicao`, `derivado`,
      `procedimento`, `inicio` e `leitores` (decisão 1); `fonte.py`, `procedimentos.py`,
      `derivado.py` e `busca/leitores.py` retirados sem reexportação; `valida_esquema` em
      `gramatica.py` e `idiomas_do_termo` importado de `geracao.py` (decisão 5); imports
      tardios por ciclo `derivado` ↔ `procedimentos` desfeitos; `__main__` apontando os
      `cmd_*` para o pacote
- [ ] 2.2 Alvos das demonstrações `_desligada` (procedimentos, lote, busca) apontando para os
      módulos novos; autoteste aprovado sem afrouxar nenhuma demonstração

## 3. Interface por sigla

- [ ] 3.1 `adaptadores.da_base` e as operações de pacote (decisão 2); `composicao_da_base` e
      `base_derivada` absorvidos; `coerencia`, `dados`, `relatorio`, `cobertura`,
      `sondagens`, `busca/*` e `avaliacao/registro` usando só `rsl.adaptadores`
- [ ] 3.2 Compositor no `Contexto` com `com_composicao` (decisão 3); `sondagens.py` sem
      `Composicao` direta; parâmetro `composicao=` retirado
- [ ] 3.3 Autoteste aprovado, com o reuso do memo do derivado ainda conferido em
      `autoteste/derivado`

## 4. Autoteste pela interface

- [ ] 4.1 Retirados os monkeypatches do tipo 1: `SO.Composicao` e o compositor de
      `autoteste/derivado` via `ctx.com_composicao`; `PR.cria_pasta_atomica` substituído por
      pasta temporária na configuração (decisão 4); casos do autoteste de procedimentos
      chamando a interface por sigla
- [ ] 4.2 Conferência de import (decisão 6), demonstrada reprovando com módulo sintético que
      importa `rsl.adaptadores.<submódulo>` de fora do pacote
- [ ] 4.3 Autoteste aprovado

## 5. Encerramento

- [ ] 5.1 Saídas de referência da 1.1 idênticas; `documentos validar` e `dados validar`
      aprovados; `base gerar --copia --gravar` no worktree sem diferença em `execucao/buscas/`
      (`git diff` vazio)

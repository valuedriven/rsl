# Tasks

Sem pré-condição sobre as changes 07 a 10. Linha de base medida em 2026-12-11 com
`projeto validar --autoteste --tempo`: 44 s decorridos; `gramatica` 32,6 s.

## 1. Preparação

- [x] 1.1 Branch `11-autoteste-enxuto` e worktree `../rsl-autoteste`, a partir do `main`
      (`OPENCODE.md`, "Git das changes"). Rodar `projeto validar --autoteste --tempo` e
      guardar o decorrido e o tempo de `gramatica` como linha de base.

## 2. Saída padrão enxuta e `--verbose`

- [x] 2.1 `src/rsl/tabela_de_comandos.py`: opção `verbose`, restrita a `autoteste` como
      `detalhado`, com ajuda. `src/rsl/autoteste/__init__.py`: `relatorio` com o modo
      padrão (uma linha por grupo, nome e resultado, falhas sob o grupo) e o modo
      `--verbose` (o relatório de hoje); `_executa` e `_registra` só repassam a saída de
      cada grupo (cabeçalho `==`, mensagens de contexto) com `--verbose`; `--detalhado`
      liga `--verbose`. A conclusão, a mensagem do escopo reduzido e o código de saída não
      mudam. Pronto: os cenários do delta valem; `--grupo interface` aprovado.
- [x] 2.2 `src/rsl/autoteste/interface.py`, casos do relatório (perto da linha 219):
      acrescentar casos para o modo padrão (sem contagem, sem aprovado, com a falha sob o
      grupo), para `--verbose` e para `--detalhado` implicar `--verbose`. Demonstrar que cada
      caso novo reprova quando o modo padrão volta a imprimir a contagem. `--grupo
      interface` aprovado.
- [x] 2.3 Trocar `--detalhado` por `--verbose` onde a documentação manda ler as falhas
      (`README.md`, seção do autoteste; `OPENCODE.md`; `.claude/agents/`). Grep
      `autoteste` em `README.md`, `OPENCODE.md`, `.agents/skills/` e `.claude/agents/`.
- [x] 2.4 Rodar o autoteste e commitar o bloco.

## 3. Grupo `gramatica` repartido

- [x] 3.1 `src/rsl/autoteste/gramatica.py`, `casos`: separar o laço dos elementos exigidos
      em funções por documento (as ramificações já existentes: consultas, TOML, avaliação,
      corpus, genérico) e o bloco final do contrato de `gramatica mostrar`. Em
      `src/rsl/autoteste/__init__.py`, `grupos`: um grupo por função, todos com a chave
      `gramatica`; atualizar `CAROS`. A soma dos casos dos novos grupos é igual aos 150 de
      hoje. Pronto: `--grupo gramatica` aprovado com a mesma contagem total.
- [x] 3.2 Medir com `--tempo`: decorrido abaixo da linha de base, e nenhum grupo de
      `gramatica` acima de 15 s. Se algum passar, dividir de novo antes de seguir.
- [x] 3.3 Rodar o autoteste e commitar o bloco.

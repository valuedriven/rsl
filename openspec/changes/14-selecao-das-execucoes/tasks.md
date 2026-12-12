# Tasks

Pré-condição: a change 13 (`13-registro-como-modulo`) arquivada no `main`, com `b.registro`
disponível. Esta change aplica a regra única de vigência que o pesquisador decidiu em
2026-12-11: todo comando que consome execuções reprova quando a cadeia está defasada.

## 1. Preparação e medida do impacto

- [ ] 1.1 Criar a branch `14-selecao-das-execucoes` e o worktree `../rsl-selecao` a partir do
      `main`. Rodar o autoteste completo com `--tempo` e guardar o tempo como linha de base.
- [ ] 1.2 No projeto real, rodar `projeto mostrar`, que só lê. Registrar no relatório do bloco
      quais elos da cadeia (STR, procedimento, execução) estão defasados hoje. Se houver algum,
      **parar e relatar ao pesquisador** antes do bloco 2: os comandos da lista vão reprovar no
      projeto real até que ele reexecute as buscas (`OPENCODE.md`, "Parar e relatar").

## 2. A `Leitura` com a conferência da cadeia

- [ ] 2.1 `src/rsl/busca/registro.py`:
      - `CadeiaDefasada(Reprovado)` em `src/rsl/erros.py`;
      - `Registro.leitura(sigla, expressao, modo="reprova")` e `Registro.corpus(modo=...)`,
        conforme o design (D2 e D4);
      - mover para cá `problemas_defasagem` (de `execucao.py` ~449; a importação passa a
        importá-la daqui), `defasagens` e `_textos_vigentes` (de `indicadores.py` ~68–113),
        `registros_da_expressao` (de `sensibilidade.py` ~543), e `execucoes_da_expressao` e
        `motivo_sem_leitura` (de `anatomia.py` ~116–140);
      - a recusa nomeia cada elo e o comando que o corrige (spec "Elos da cadeia");
      - o relato do corpus (o texto de `consultas_do_corpus` ~408) vira uma função que recebe a
        `Leitura` e a `saida`.

      Pronto quando `--grupo busca` aprova.
- [ ] 2.2 Casos novos em `src/rsl/autoteste/busca.py`, sobre registro e protocolo em memória.
      Um caso por elo:
      - STR fora do quadro;
      - procedimento fora da geração;
      - texto diferente do vigente;
      - sem texto.

      Mais estes casos:
      - mudança do quadro que não altera a STR não reprova;
      - `modo="marca"` devolve as defasagens sem levantar.

      Demonstrar que os casos de recusa falham quando a conferência é retirada da `Leitura`.
      Pronto quando `--grupo busca` aprova.
- [ ] 2.3 Rodar o autoteste completo e commitar o bloco.

## 3. Indicadores pela `Leitura`

- [ ] 3.1 `sensibilidade.py` (~567–590) e `simulacao.py` (~68, ~367): usar `leitura`, sem
      `exige_vigentes` e sem carga dupla, capturando `CadeiaDefasada` por base (D4).
      `fidelidade.py` (~42–117): usar `leitura` e `corpus`. Pronto quando `--grupo busca` e
      `--grupo indicadores` aprovam.
- [ ] 3.2 `anatomia.py` (~55, ~410): usar `leitura`. O nível defasado deixa de ser pulado, e a
      base é recusada (cenário "Execução defasada na anatomia"). `recuperacao.py` (~57): usar
      `leitura` e reprovar a união. Pronto quando `--grupo busca` aprova.
- [ ] 3.3 `indicadores.py`:
      - `calcula` usa `modo="marca"`;
      - `cmd_indicadores` (~808) sai com REPROVADO quando há marca `defasado` (delta de
        `relatorio-de-indicadores`) e recusa sem gravar diante de STR ou procedimento defasado.

      `avaliacao/registro.py` (~157–241, ~334) usa `modo="marca"`. Pronto quando
      `--grupo indicadores` e `--grupo avaliacao` aprovam.
- [ ] 3.4 Rodar o autoteste completo e commitar o bloco.

## 4. Comandos do corpus pela `Leitura`

- [ ] 4.1 `derivacao.py` (~197, `corpus derivar` e `corpus filtrar`): usar `corpus()`.
      `deduplicacao.py` e `complemento.py`: em `cmd_deduplicar` e `cmd_complementar`, construir
      a `Leitura` antes de qualquer acesso ao Zotero, também sem `--gravar` (D5).
      `auditoria_corpus/contagem.py` (~190, `corpus contar`): o mesmo, antes de ler o Zotero e
      antes de gravar. Pronto quando `--grupo busca` e `--grupo corpus` aprovam.
- [ ] 4.2 Casos de autoteste dos cenários "Corpus sobre executada defasada" e "Deduplicação não
      toca o Zotero". O segundo usa o adapter em memória do Zotero e exige zero chamadas.
      Demonstrar que cada caso falha sem a conferência. Pronto quando `--grupo corpus` e
      `--grupo busca` aprovam.
- [ ] 4.3 Rodar o autoteste completo e commitar o bloco.

## 5. Autoteste, garantia por construção e limpeza

- [ ] 5.1 Corrigir os fixtures do autoteste que registram execuções com texto não vigente para
      registrar o texto da composição (`autoteste/busca.py`, `indicadores.py`, `corpus.py`,
      `dados.py`). Retirar as neutralizações de `exige_vigentes` (`F.` ~555, `S.` ~1421 e
      ~1449, `SIM.` ~1513). Nenhum caso pode passar por afrouxamento da regra. Pronto quando os
      grupos aprovam. Com a change 16 arquivada, os casos que usam o cenário sintético já
      registram o texto vigente; resta corrigir os fixtures montados à mão.
- [ ] 5.2 Caso de autoteste da garantia D3. Ele varre `src/rsl` e exige:
      - `modo="marca"` só em `busca/indicadores.py` e em `avaliacao/`;
      - nenhum import de `coleta`, `identifica`, `registros_da_expressao` ou
        `carrega_consultas` fora de `busca/registro.py`.

      Demonstrar que o caso reprova quando um módulo de `busca/` importa `coleta`. Pronto
      quando `--grupo busca` aprova.
- [ ] 5.3 `src/rsl/busca/registro.py`: remover `carrega_consultas`, `exige_vigentes`,
      `consultas_do_corpus` e `selecao_do_corpus` como interface, depois de `grep -rn` sem uso.
      Medir com `--tempo` contra a linha de base: se algum grupo ficar mais de 20% mais lento,
      relatar no commit. Pronto quando o autoteste completo aprova.
- [ ] 5.4 `.agents/skills/avaliar-busca/SKILL.md` (~237): atualizar o trecho da recusa para a
      regra única e os três elos. `openspec/specs/INDEX.md`: acrescentar a linha de
      `vigencia-das-execucoes` e atualizar as contagens de `relatorio-de-indicadores`, medidas
      nos arquivos depois da sincronização. Pronto quando
      `openspec validate 14-selecao-das-execucoes --strict` aprova.
- [ ] 5.5 Rodar o autoteste completo e commitar o bloco.

## Workflow follow-up

- Verificar com o `verificador-de-change` e depois arquivar conforme o `OPENCODE.md`, "Git das
  changes".

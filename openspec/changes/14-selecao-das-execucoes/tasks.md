# Tasks

Pré-condição: a change 13 (`13-registro-como-modulo`) arquivada no `main`, com `b.registro`
disponível. Esta change aplica a regra decidida em 2026-12-12: nenhum comando interrompe por
defasagem — prossegue com as últimas informações disponíveis e registra cada elo defasado
(STR, procedimento, execução) no relato, saindo com OK.

## 1. Preparação e medida do impacto

- [x] 1.1 Criar a branch `14-selecao-das-execucoes` e o worktree `../rsl-selecao` a partir do
      `main`. Rodar o autoteste completo com `--tempo`. Como hoje as leituras sem exportação no
      cache local saem DADOS, o autoteste corrente termina reprovado (4 falhas e 24 casos não
      executados, todos por exportação ausente); registrar esse estado como marca da linha de
      base — a comparação de `--tempo` vale entre os blocos e o 5.3, sobre base reprovando.
- [x] 1.2 No projeto real, rodar `projeto mostrar`, que só lê, e registrar no relatório do bloco
      quais elos da cadeia (STR, procedimento, execução) estão defasados hoje — estado, não
      bloqueio.

## 2. A `Leitura` com o relato da defasagem

- [x] 2.1 `src/rsl/busca/registro.py`:
      - `Registro.leitura(sigla, expressao)` e `Registro.corpus()`, conforme o design (D2 e
        D4): selecionam as últimas informações disponíveis, conferem os três elos e preenchem
        `Leitura.defasagens`, sem levantar nada;
      - mover para cá `problemas_defasagem` (de `execucao.py` ~449; a importação passa a
        importá-la daqui), `defasagens` e `_textos_vigentes` (de `indicadores.py` ~68–113),
        `registros_da_expressao` (de `sensibilidade.py` ~543), e `execucoes_da_expressao` e
        `motivo_sem_leitura` (de `anatomia.py` ~116–140);
      - o relato das defasagens nomeia cada elo e o comando que o corrige (spec "Elos da
        cadeia") e é impresso por onde a saída vai;
      - a ausência de exportação no cache local registra a defasagem (a baixa é passo explícito
        do pesquisador), sem sair DADOS;
      - o relato do corpus (o texto de `consultas_do_corpus` ~408) vira uma função que recebe a
        `Leitura` e a `saida`.

      Pronto quando `--grupo busca` aprova.
- [x] 2.2 Casos novos em `src/rsl/autoteste/busca.py`, sobre registro e protocolo em memória.
      Um caso por elo, exigindo que o comando prossiga, registre o elo no relato e saia com OK:
      - STR fora do quadro;
      - procedimento fora da geração;
      - texto diferente do vigente;
      - sem texto.

      Mais estes casos:
      - mudança do quadro que não altera a STR não registra defasagem;
      - ausência de exportação no cache local registra a defasagem e prossegue com as últimas
        informações, sem DADOS.

      Demonstrar que os casos de relato falham quando o relato da defasagem é retirado da
      `Leitura`. Pronto quando `--grupo busca` aprova.
- [x] 2.3 Rodar o autoteste completo e commitar o bloco.

## 3. Indicadores pela `Leitura`

- [x] 3.1 `sensibilidade.py` (~567–590) e `simulacao.py` (~68, ~367): usar `leitura`, sem
      `exige_vigentes` e sem carga dupla (D4). `fidelidade.py` (~42–117): usar `leitura` e
      `corpus`. Pronto quando `--grupo busca` e `--grupo indicadores` aprovam.
- [x] 3.2 `anatomia.py` (~55, ~410): usar `leitura`. O nível defasado deixa de ser pulado e é
      processado com o que há, registrando a defasagem (cenário "Execução defasada na
      anatomia"). `recuperacao.py` (~57): usar `leitura` e registrar a defasagem da união.
      Pronto quando `--grupo busca` aprova.
- [x] 3.3 `indicadores.py`: a conferência da defasagem entra na `Leitura`, sem modo de
      reprovação; `cmd_indicadores` (~808) registra as marcas `defasado` no relatório e sai com
      OK (delta de `relatorio-de-indicadores`).

      `avaliacao/registro.py` (~157–241, ~334) usa `leitura`/`corpus`. Pronto quando
      `--grupo indicadores` e `--grupo avaliacao` aprovam.
- [x] 3.4 Rodar o autoteste completo e commitar o bloco.

## 4. Comandos do corpus pela `Leitura`

- [x] 4.1 `derivacao.py` (~197, `corpus derivar` e `corpus filtrar`): usar `corpus()`.
      `deduplicacao.py` e `complemento.py`: em `cmd_deduplicar` e `cmd_complementar`, construir
      a `Leitura` antes de qualquer acesso ao Zotero, também sem `--gravar` (D5).
      `auditoria_corpus/contagem.py` (~190, `corpus contar`): o mesmo, antes de ler o Zotero e
      antes de gravar. Pronto quando `--grupo busca` e `--grupo corpus` aprovam.
- [x] 4.2 Casos de autoteste dos cenários "Corpus sobre executada defasada" e "Deduplicação não
      toca o Zotero": o comando prossegue, registra a defasagem e sai OK; o segundo usa o
      adapter em memória do Zotero e exige zero chamadas. Demonstrar que cada caso falha sem o
      relato. Pronto quando `--grupo corpus` e `--grupo busca` aprovam.
- [x] 4.3 Rodar o autoteste completo e commitar o bloco.

## 5. Autoteste, garantia por construção e limpeza

- [ ] 5.1 Corrigir os fixtures do autoteste que registram execuções com texto não vigente para
      registrar o texto da composição (`autoteste/busca.py`, `indicadores.py`, `corpus.py`,
      `dados.py`). Retirar as neutralizações de `exige_vigentes` (`F.` ~555, `S.` ~1421 e
      ~1449, `SIM.` ~1513). Nenhum caso pode passar por afrouxamento do relato. Pronto quando
      os grupos aprovam.
- [ ] 5.2 Caso de autoteste da garantia D3. Ele varre `src/rsl` e exige:
      - nenhum import de `coleta`, `identifica`, `registros_da_expressao` ou
        `carrega_consultas` fora de `busca/registro.py`;
      - todo consumo de execuções passa pela `Leitura` e relata as suas `defasagens`.

      Demonstrar que o caso reprova quando um módulo de `busca/` importa `coleta`. Pronto
      quando `--grupo bUsca` aprova.
- [ ] 5.3 `src/rsl/busca/registro.py`: remover `carrega_consultas`, `exige_vigentes`,
      `consultas_do_corpus` e `selecao_do_corpus` como interface, depois de `grep -rn` sem uso.
      Medir com `--tempo` contra a linha de base: se algum grupo ficar mais de 20% mais lento,
      relatar no commit. Pronto quando o autoteste completo aprova.
- [ ] 5.4 `.agents/skills/avaliar-busca/SKILL.md` (~237): atualizar o trecho da recusa para a
      regra da defasagem registrada e os três elos. `openspec/specs/INDEX.md`: acrescentar a
      linha de `vigencia-das-execucoes` e atualizar as contagens de `relatorio-de-indicadores`,
      medidas nos arquivos depois da sincronização. Pronto quando
      `openspec validate 14-selecao-das-execucoes --strict` aprova.
- [ ] 5.5 Rodar o autoteste completo e commitar o bloco.

## Workflow follow-up

- Verificar com o `verificador-de-change` e depois arquivar conforme o `OPENCODE.md`, "Git das
  changes".

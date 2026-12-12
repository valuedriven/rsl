# Tasks

Executada depois da change 15 (`15-conferencia-sem-exigir-cache`), já arquivada no `main` desta
linha; vem antes das changes 13 e 14, que partem do `main` com esta já arquivada (sequência por
nomes: 15 → 12 → 13 → 14).

## 1. Preparação

- [x] 1.1 Branch e worktree existentes desta linha; `git merge main` aplicado (a 15
      incorporada) e autoteste completo como linha de base: 2666 casos OK, exit 0.

## 2. Escrita no `Contexto`, com dois adapters

- [x] 2.1 `src/rsl/erros.py`: acrescentar `FonteMudou(Reprovado)`, com o caminho relativo do
      arquivo na mensagem. Pronto quando `python3 -c "from rsl.erros import FonteMudou"` roda.
- [x] 2.2 `src/rsl/contexto.py`:
      - guardar o texto de cada alvo na primeira leitura, inclusive em `fonte_bruta`, por
        sigla e papel (design D2);
      - acrescentar `grava(alvo, texto)` e `grava_varios({alvo: texto})` com os alvos de D1;
      - acrescentar o adapter de disco de D4, com `arquivos.grava` e `arquivos.grava_varios`;
      - acrescentar `com_destino_em_memoria()`, que expõe o dict do destino;
      - fazer `_copia` levar o destino e o cache;
      - gravar alvo não lido levanta `RuntimeError`.

      Pronto quando `--grupo configuracao` e `--grupo dados` aprovam.
- [x] 2.3 Novo caso de autoteste em `src/rsl/autoteste/configuracao.py`, registrado em
      `autoteste/__init__.py` com a chave `configuracao`. Os casos, sobre
      `com_destino_em_memoria`:
      - gravação simples;
      - recusa com edição simulada;
      - CRLF preservado;
      - tudo ou nada com dois alvos;
      - segunda gravação do mesmo alvo aceita;
      - alvo não lido recusado.

      Demonstrar que o caso da recusa reprova quando a comparação em `Contexto.grava` é
      trocada por `False`, e desfazer a troca. Pronto quando `--grupo configuracao` aprova.
- [x] 2.4 Rodar o autoteste completo e commitar o bloco.

## 3. Gravadores do protocolo pelo `Contexto`

- [x] 3.1 `src/rsl/geracao.py`, `gera`:
      - trocar a releitura, `mudou_desde_a_leitura` e `A.grava` por
        `ctx.grava(("protocolo", "expressoes"), novo)`;
      - capturar `FonteMudou` com a mensagem atual;
      - retirar `mudou_desde_a_leitura` e o parâmetro `caminho`.

      Ajustar `autoteste/geracao.py` (~40, ~295) para usar `com_destino_em_memoria` em vez de
      `caminho=`. Pronto quando `--grupo geracao` aprova.
- [x] 3.2 `src/rsl/termos/validacao.py`, `_grava_arquivos` (~721): trocar por
      `ctx.grava_varios`, mantendo a mensagem de recusa e sem importar `geracao`. Pronto
      quando `--grupo validacao` aprova.
- [x] 3.3 `src/rsl/autoteste/gravadores_protocolo.py` (~150–162): o caso "arquivo alterado
      depois da leitura" passa a usar a edição simulada no destino em memória, sem substituir
      `GE.mudou_desde_a_leitura`. Demonstrar que ele reprova sem a conferência. Pronto quando
      `--grupo arquivos-do-protocolo` aprova.
- [x] 3.4 Rodar o autoteste completo e commitar o bloco.

## 4. Termos, sondagens e registro das execuções pelo `Contexto`

- [x] 4.1 `src/rsl/termos/registro.py`, `grava` (~395):
      - receber o `ctx`;
      - partir de `ctx.texto_validacao`, e não do disco;
      - gravar por `ctx.grava_varios({"consultas": …, "termos": …})`, só os textos que
        mudaram.

      Ajustar os quatro chamadores em `termos/validacao.py` (~815, ~983, ~998, ~1189).
      `FonteMudou` vira a recusa do cenário "Arquivo de termos editado durante `termos validar
      --gravar`". Pronto quando `--grupo validacao` aprova.
- [x] 4.2 `src/rsl/sondagens.py`, `grava` (~389):
      - receber o `ctx`;
      - ler o texto atual por `ctx.fonte_bruta(sigla, …)["arquivos"]["sondagens"]`;
      - gravar por `ctx.grava(("fonte", sigla, "sondagens"), novo)`.

      Ajustar os chamadores (~473, ~669). Pronto quando `--grupo procedimentos` aprova.
- [x] 4.3 `src/rsl/busca/registro.py`, `grava_toml` e `grava_registro` (~328, ~705):
      - partir do texto lido pelo `ctx` (o de `fonte_bruta`), e não do disco;
      - gravar por `b.ctx.grava(("fonte", sigla, "execucoes"), texto)`;
      - remover `escreve_toml`, se continuar sem chamador fora do autoteste, e ajustar o
        autoteste.

      Pronto quando `--grupo busca` aprova.
- [x] 4.4 Casos novos de autoteste, um por cenário da spec: termos em `validacao`, sondagens em
      `procedimentos`, importação e deduplicação em `busca`. Todos usam o destino em memória e
      a edição simulada. Demonstrar que cada um reprova sem a conferência. Pronto quando os três
      grupos aprovam.

      Correção pós-verificação: os casos de sondagens (`sondagens` em `procedimentos.py`) e do
      registro das execuções (`registro_em_toml` em `busca.py`) passaram a provar a recusa
      `FonteMudou` por construção: o arquivo lido é alterado no destino em memória antes da
      gravação, o comando sai REPROVADO nomeando `sondagens.toml`/`execucoes.toml` com "nada foi
      gravado" e o destino fica com a edição; cada caso demonstra que, com a conferência
      desligada (`Contexto._mesmo_texto` sempre-True, restaurado em seguida), a gravação
      passaria sobre a edição — logo, o caso reprova sem a conferência.
- [x] 4.5 Varrer `src/rsl` com `grep -rn "read_text\|open(" --include=*.py src/rsl | grep -v
      autoteste/`. Nenhum gravador de arquivo-fonte pode reler o disco fora do `Contexto`.
      Listar no commit as leituras de disco que restam e o motivo de cada uma (saída,
      manifesto, exportação).
- [x] 4.6 Rodar o autoteste completo e commitar o bloco.

## 5. Índice das specs

- [x] 5.1 `openspec/specs/INDEX.md`: acrescentar a linha de `gravacao-das-fontes`, com as
      contagens medidas no arquivo da spec depois da sincronização. Pronto quando
      `openspec validate 12-escrita-no-contexto --strict` aprova.
- [x] 5.2 Commitar o bloco.

## Workflow follow-up

- Verificar com o `verificador-de-change` e depois arquivar conforme o `OPENCODE.md`, "Git das
  changes": merge no `main`, exclusão do worktree e da branch.

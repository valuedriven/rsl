# Tasks

## 1. Leitura viva das sementes por padrão

- [x] 1.1 Em `Contexto`, acrescentar a opção `copia` e fazê-la acompanhar as cópias do
  contexto (`com_config`, `com_texto`, `com_zotero`, `com_sementes`). Verificação: um contexto
  criado com `copia=True` a propaga a todas as cópias, e o padrão é `copia=False`.
- [x] 1.2 Em `Contexto.zotero`, trocar a leitura da cópia pela leitura viva da coleção:
  documento em memória devolve como está; `copia=True` lê `[temporarios] zotero` com
  `zotero.le_copia`, sem rede; o padrão confere o par biblioteca/coleção com
  `zotero.confere_colecao` e lê a coleção com `zotero.le_colecao`, memorizando em `_zotero`,
  sem gravar arquivo. Verificação: com o Zotero simulado e sem `[temporarios] zotero` no
  disco, `projeto mostrar` termina em OK e o arquivo não é criado.
- [x] 1.3 Na leitura com `copia=True`, sair com DADOS quando o instantâneo não existir, for
  ilegível ou for de outra biblioteca ou coleção, nomeando as duas e `sementes sincronizar
  --gravar`; na leitura viva, sair com FONTE_EXTERNA quando o acesso falhar, nomeando via e
  coleção, sem cair no instantâneo. Verificação: `documentos validar --copia` sem o arquivo
  dá DADOS; `documentos validar` com o Zotero desligado dá FONTE_EXTERNA.

## 2. `--copia` na interface e nos consumidores

- [x] 2.1 Registrar `--copia` em todo subcomando criado com contexto, exceto `sementes
  sincronizar` e `autoteste executar`, e passá-lo ao `Contexto`. Verificação: `--help` de
  `documentos validar`, `configuracao mostrar`, `projeto mostrar`, `indicadores gerar` e
  `sensibilidade medir` mostra a opção; `sementes sincronizar --copia` reprova como opção
  desconhecida.
- [x] 2.2 Fazer `metadados.resumos_do_zotero`, `sensibilidade.sementes_de_texto`,
  `sensibilidade.ordem_de_leitura` e os demais leitores receberem o documento de
  `ctx.zotero` em vez do caminho do arquivo; `zotero.completa` continua lendo a cópia que a
  etapa anterior de `sementes sincronizar --gravar` acabou de gravar. Verificação: os
  chamadores não abrem `[temporarios] zotero` por caminho, e o autoteste passa com a leitura
  viva injetada.
- [x] 2.3 Restringir `--force` às cópias de execução: `confere_sementes` deixa de existir ou
  perde os chamadores das análises, e `--force` não baixa nem regrava o instantâneo das
  sementes. Verificação: `indicadores gerar --force` rebaixa as cópias de execução e deixa
  `[temporarios] zotero` intacto.
- [x] 2.4 Emitir, uma vez por contexto, a origem das sementes: na leitura viva, via, coleção,
  versão e data e hora; com `--copia`, via e data e hora. Com `--json`, o relato vai para o
  stderr. Verificação: a saída normal e a JSON trazem a origem, e a JSON não é corrompida.

## 3. Sincronização do instantâneo

- [x] 3.1 Manter `sementes sincronizar --gravar` como único produtor do instantâneo, com a
  etapa de cópia lendo a coleção viva e gravando o arquivo e o marcador, e as etapas
  seguintes lendo a cópia recém-gravada. Verificação: `sementes sincronizar --gravar` regrava
  `[temporarios] zotero`; nenhum outro subcomando o cria ou altera.
- [x] 3.2 Atualizar a ajuda dos subcomandos e da opção `--copia` para dizer que o padrão lê o
  Zotero vivo e que o instantâneo é lido só com `--copia` e gravado só por `sementes
  sincronizar --gravar`. Verificação: `documentos validar` em OK e nenhuma ajuda promete
  leitura da cópia por padrão.

## 4. Autoteste e documentação

- [x] 4.1 Acrescentar ao autoteste os casos: leitura viva padrão, sem criar arquivo; leitura
  viva com Zotero desligado dá FONTE_EXTERNA; `--copia` com o Zotero desligado lê o
  instantâneo; `--copia` sem instantâneo dá DADOS; `--copia` com instantâneo de outra coleção
  dá DADOS; `--force` não toca o instantâneo. Verificação: `autoteste executar` passa com os
  casos novos.
- [x] 4.2 Desligar cada regra numa cópia do projeto e confirmar que os casos de 4.1
  reprovam. Verificação: a execução falha nos casos esperados; religar e voltar a passar.
- [x] 4.3 Atualizar o `README.md` nas seções "Cópia conferida, `--force` e complemento",
  "Temporários" e nos trechos que dizem que os demais comandos leem a cópia sem rede: o
  padrão passa a exigir o Zotero, `--copia` mantém o trabalho offline e
  `sementes sincronizar --gravar` produz o instantâneo. Verificação: nenhum trecho promete
  cópia lida por padrão ou leitura sem rede sem `--copia`.

## 5. Verificação de integração

- [x] 5.1 Com o Zotero local aberto, rodar `configuracao mostrar`, `documentos validar`,
  `dados validar` e `projeto mostrar` sem `--copia`; remover `[temporarios] zotero` e repetir,
  conferindo que nada é gravado. Verificação: todos em OK, e o arquivo não reaparece.
- [x] 5.2 Com o Zotero fechado, rodar `documentos validar` (FONTE_EXTERNA) e `documentos
  validar --copia` (OK, se o instantâneo existir); regenerar o instantâneo com `sementes
  sincronizar --gravar` e repetir. Verificação: os códigos de saída e a origem relatada
  conferem com as specs.
- [x] 5.3 Rodar `autoteste executar`, `documentos validar` e `dados validar`. Verificação:
  todos em OK, e o autoteste cobre os cenários de leitura viva e de `--copia`.

## 6. Correções da verificação

- [x] 6.1 Incluir `panorama-do-projeto` e `interface-de-comando` no delta: o panorama lê as
  sementes pela regra de acesso e não confere cópias de execução; as ajudas do panorama e do
  ensaio seco declaram a leitura viva e o `--copia`. Verificação: `openspec validate
  copia-das-sementes-opcional --strict` e as specs principais ficam coerentes com o
  comportamento.
- [x] 6.2 Corrigir as ajudas de `--force` para dizer que baixam só as cópias de execução,
  remover o `--force` sem efeito de `cobertura ensaiar` e ajustar `indicadores gerar`.
  Verificação: nenhuma ajuda promete baixar ou regravar o instantâneo das sementes.
- [x] 6.3 Preservar `--copia` e o destino do relato na recarga de contexto de
  `dependencias atualizar --gravar`. Verificação: o contexto recarregado mantém a opção e a
  saída do contexto original.
- [x] 6.4 Atualizar textos internos, skills e o histórico de decisões; regenerar o catálogo.
  Verificação: `catalogo gerar --gravar` e `documentos validar` em OK.
- [x] 6.5 Acrescentar casos de autoteste: panorama sem `--copia` lê a coleção viva; origem
  relatada uma vez por contexto; `indicadores gerar --copia` sem Zotero e sem `--copia` dá
  FONTE_EXTERNA. Verificação: `autoteste executar` passa com os casos novos.

## Workflow follow-up

- Arquivar a change depois da revisão e do autoteste aprovado, com a sincronização das specs
  e o merge no `main`, conforme `OPENCODE.md`.
- Remover a branch e o worktree da change no mesmo passo do arquivamento.

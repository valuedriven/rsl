# Tasks

A troca é atômica (D8): os blocos 1 e 2 entram no mesmo conjunto de commits, e nenhum fica
pela metade entre sessões. Ficam como estão: `data/historico.md`, `openspec/changes/archive/`,
o relato `medicao.md` de `medir-uso-depois-do-ajuste` e a lista de nomes antigos do autoteste,
que é dado de teste. "busca complementar" em prosa (`docs/plano.md`, protocolo) é o termo
metodológico da busca complementar, não o comando: só se troca citação de comando em crase ou
precedida de `python3 -m rsl`.

## 1. Parser, ajuda e autoteste

- [x] 1.1 Renomear no parser os comandos da tabela D4: `gramatica`, `pendencias`,
  `dependencias`, `autoteste`, `execucoes`, `registros` (com `deduplicar` e `complementar` ao
  lado de `derivar`), `expressoes`, `indicadores`, `fidelidade` e `sensibilidade`, e
  `documentos validar`, `dados validar` e `projeto mostrar`. Tirar `--sugerir` e `--versao` de
  `termos buscar` e criar `termos sugerir` e `versoes validar FACETA IDIOMA TERMO...`,
  sem `--gravar` nem `--listar`. Reescrever a ajuda dos grupos. Verificar que
  `python3 -m rsl -h` lista só os subcomandos de "Ponto de entrada único" e que cada
  `-h` citado nos cenários da delta de `interface-de-comando` mostra o que o cenário exige.
- [x] 1.2 Dividir `conferencia simular` (D4b): `sensibilidade diagnosticar BASE` faz a análise
  e grava `candidatos_<base>.csv`; `sensibilidade simular BASE` exige `--termo`, relata só a
  simulação e não grava. Sem `--termo`, sai com USO e remete a `diagnosticar`. A recusa da
  execução defasada vale para os dois. Atualizar o autoteste da análise e o da defasagem,
  com a contraprova de cada um. Verificar com os cenários da delta de
  `analise-da-sensibilidade` ("Simulação sem termo", "Simulação não grava", "Perda de
  execução antiga").
- [x] 1.3 Aplicar a lista de placeholders (D6): `SIGLA` vira `BASE`, `CAMINHO` vira
  `ARQUIVO`, `N K` vira `NIVEL RETORNO`, `K TEXTO` vira `CONSULTA TEXTO` e `CHAVE=VALOR`
  vira `CAMPO=VALOR`; `--execucao ID` também em `execucoes obter`, e placeholder declarado em
  toda opção que recebe valor. O nome da opção e o valor aceito não mudam. Verificar pelo
  levantamento dos placeholders do parser que o conjunto exibido é igual à lista de D6.
- [x] 1.4 Implementar a conferência de construção (D7): percorre o parser e reprova
  componente sem ação, ação fora de D3, placeholder fora de D6 e opção com valor sem
  placeholder, ignorando opção oculta. Incluí-la em `autoteste executar` com casos que
  injetam um verbo, um placeholder e uma opção sem placeholder fora das regras. Verificar que
  cada caso falha com a conferência desligada.
- [x] 1.5 Acrescentar à lista de nomes antigos do autoteste os nomes de D4, inclusive
  `termos buscar --sugerir`, `termos buscar --versao` e `conferencia simular`, com a
  contraprova do canônico e a recusa desligada para os pares `grupo ação`. Verificar que
  `python3 -m rsl documentos conferir`, `conferencia fidelidade` e `termos buscar --sugerir`
  saem com USO sem ler nem gravar.
- [x] 1.6 Trocar o nome antigo nas mensagens, ajudas, docstrings e remissões de `src/rsl/`
  (inclusive a ação sugerida nos relatos e o exemplo de placeholder em `catalogo.py`).
  Verificar por busca de resíduo em `src/` que só a lista de nomes antigos do autoteste e os
  defeitos injetados na conferência de construção os citam, e que
  `python3 -m rsl autoteste executar` termina sem caso que falhou (OK, ou PARCIAL só por
  casos não executados pelo estado dos dados, que a saída nomeia).

## 2. Documentos, fontes e registros alimentados

- [x] 2.1 Atualizar as citações de comando no guia `docs/procedimentos.md` e regenerar o
  bloco do catálogo com `catalogo gerar --gravar`. Verificar que `catalogo gerar` termina sem
  `comando_existe` nem `comando_orfao`, que os comandos novos (`pendencias mostrar`,
  `versoes validar`, `termos sugerir`, `sensibilidade diagnosticar`) estão citados e que
  ainda há uma linha por script.
- [x] 2.2 Atualizar as citações em `.agents/skills/`, `README.md`, `OPENCODE.md`,
  `docs/glossario.toml` e nos comentários de `config.toml`, inclusive os placeholders de D6
  (`--mensagem CONSULTA TEXTO`, `--filtro CAMPO=VALOR`). Verificar por busca de resíduo, e
  conferir à mão que "busca complementar" em prosa ficou intacta.
- [x] 2.3 Atualizar as fontes das bases (`buscas/<base>/` `estrategia.toml`,
  `adaptador.toml` e cabeçalho de `sondagens.toml`) e regenerar os procedimentos com
  `busca gerar --gravar`. Verificar que `busca gerar` sem `--gravar` não acusa divergência e
  que `documentos validar` termina OK.
- [x] 2.4 Atualizar os comandos declarados no grafo de `docs/avaliacao.toml` e as ações
  sugeridas em `data/pendencias.json`, que precisam ser executáveis. Verificar que
  `dependencias validar` e `dependencias atualizar` listam comandos aceitos pelo parser, que
  `pendencias mostrar` roda e que `dados validar` termina OK.

## 3. Integração

- [x] 3.1 Rodar `autoteste executar`, `documentos validar`, `dados validar`,
  `catalogo gerar`, `busca gerar` e `dependencias validar`, sem `--gravar`, e confirmar que
  nenhum reprova por causa da troca. Fazer a busca de resíduo dos nomes antigos e de `SIGLA`
  no repositório, fora das exclusões do topo, e `openspec validate padronizar-comandos`.

## Workflow follow-up

- Arquivar a change depois da revisão do pesquisador; o arquivamento aplica as 24 deltas.
- Conferir depois do arquivamento que `openspec/specs/` não cita comando recusado.

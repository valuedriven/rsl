# Tasks

## 1. Obtenção da exportação ausente antes da leitura

- [ ] 1.1 `src/rsl/busca/copias.py`: função de obtenção das ausentes (design, decisões 2 e 3). Recebe `b` e as consultas com `exportacao` resolvida; para cada uma não vazia, com `colecao_zotero` e sem arquivo no disco, baixa pela via de `_baixa`/`baixa_execucao` e anota o status como hoje. A primeira `FonteExterna` fica guardada no contexto (atributo ao lado de `_copias_conferidas`, com o motivo) e encerra os pedidos: as restantes não são tentadas. `DadosInvalidos` da baixa continua subindo. Nos dois modos (`usar_cache` verdadeira ou falsa), ausente sem resposta não levanta. Pronto quando, com um Zotero falso que responde, a cópia e o marcador existem depois da chamada, e com um que falha, nenhum segundo pedido é feito.
- [ ] 1.2 `src/rsl/busca/copias.py`, `confere_execucoes` e `_baixa`: com a falta de resposta já guardada no contexto, não fazer pedido — fora do modo cache, `FonteExterna` com o motivo guardado; no modo cache, a presente segue como não verificada (`_usa_nao_verificada`). Tirar de `_baixa` o DADOS da ausente sem resposta no modo cache (passa a ser defasagem, na 1.3). Pronto quando `--grupo busca` passa.
- [ ] 1.3 `src/rsl/busca/registro.py`, `Registro._leitura`: com `b.conferir`, resolver o caminho das consultas selecionadas (`exportacao`) e chamar a obtenção da 1.1 antes de `elos_das_execucoes`. Em `elos_das_execucoes`, a ausente que ficou sem obter por falta de resposta leva no motivo que o Zotero não respondeu. Atualizar as docstrings de `_leitura`, `Leitura`, `Leitura.registros` e `confere_execucoes` (a baixa não é mais só passo explícito). Pronto quando `--grupo busca` e `--grupo indicadores` passam.
- [ ] 1.4 `src/rsl/autoteste/busca.py` (`--grupo busca`, registrar em `src/rsl/autoteste/__init__.py` se o caso for novo): os cenários de "Exportação ausente é defasagem, nunca DADOS" — ausente obtida antes do relato (o relato não a nomeia e o cálculo a lê), ausente sem resposta (defasagem, sem DADOS nem FONTE_EXTERNA, nenhum segundo pedido, contado no Zotero falso), e comando sem conferência (`corpus contar`) que não acessa o Zotero. Provar que, sem a chamada da 1.3, o caso da ausente obtida falha, e que, sem a guarda da 1.1, o de nenhum segundo pedido falha.
- [ ] 1.5 `src/rsl/autoteste/busca.py` ou `src/rsl/autoteste/indicadores.py`: cenário "Zotero indisponível sem cópia de execução" de `cache-local` (modo cache, ausente, sem resposta → defasagem, sem DADOS) e "Leitura sem cache e sem Zotero" de `registro-das-execucoes`. Conferir que os casos existentes de "ausente no cache" com `Busca` sem conferência continuam como estão.
- [ ] 1.6 Rodar `python3 -m rsl projeto validar --autoteste` e commitar o bloco.

## 2. Comando corretor concreto e documentação

- [ ] 2.1 `src/rsl/busca/registro.py`: trocar a constante `OBTER_DO_ZOTERO` por função da consulta que monta `buscas obter --base <sigla> --expressao <EB> --execucao <id>` (design, decisão 4); usar em `falta_exportacao` e em `elos_das_execucoes`. Pronto quando a mensagem de exportação ausente traz os três valores da execução.
- [ ] 2.2 `src/rsl/autoteste/busca.py` e `src/rsl/autoteste/indicadores.py`: os usos de `OBTER_DO_ZOTERO` passam a conferir o comando montado com os valores da execução do caso. Pronto quando `--grupo busca` e `--grupo indicadores` passam, e um comando com `<base>` literal na mensagem faria o caso falhar.
- [ ] 2.3 `README.md` (linhas da exportação ausente e de `[temporarios] execucoes`) e `.agents/skills/avaliar-busca/SKILL.md` (trecho "com a exportação ausente no cache … A leitura é do cache local e vem antes de gravar"): a ausente é baixada nos comandos que conferem; só a não obtida é defasagem.
- [ ] 2.4 Rodar `python3 -m rsl projeto validar --autoteste` e commitar o bloco.

## 3. Conferência no projeto real (passo do pesquisador)

- [ ] 3.1 O pesquisador roda `python3 -m rsl indicadores medir --recuperacao` com `tmp/execucoes/` ausente: as exportações são baixadas do Zotero, o relato não nomeia exportação ausente e a recuperação é medida. Acessa o Zotero; o agente não executa.

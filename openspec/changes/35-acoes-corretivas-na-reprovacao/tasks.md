# Tasks

## 1. Coletor, bloco e exceção

- [x] 1.1 `src/rsl/saida.py`: coletor empilhável, `reprova(*acoes)`, formatação e leitura do bloco `AÇÕES CORRETIVAS` (sem repetição, quebra em 100 colunas) e `acoes` em `imprime_json` (design, decisões 1, 4 e 5). Pronto quando formatar e ler devolve as mesmas ações, inclusive as longas.
- [x] 1.2 `src/rsl/__main__.py`, `main` e `_fecha`: imprimir o bloco antes da linha do código quando REPROVADO; `acoes` no JSON de erro; aviso quando não há ação (decisão 3).
- [x] 1.3 `src/rsl/erros.py`: `Reprovado` aceita `acao` e a registra no coletor ao ser relatada; `FonteMudou` traz a sua (conferir a edição e repetir o comando). A obrigatoriedade só entra na 5.1.
- [x] 1.4 `src/rsl/autoteste/interface.py` (`--grupo interface`): cenários de "Ação corretiva em toda reprovação" e de "Ações corretivas em JSON", com comandos fictícios.
- [x] 1.5 Rodar `python3 -m rsl projeto validar --autoteste` e commitar o bloco.

## 2. Problemas de coerência, dos dados e dos termos

- [ ] 2.1 `src/rsl/achados.py`: `Problema` aceita `acao`; função que reúne as ações de uma lista de achados (por tipo, com as siglas agrupadas, e por `acao`); `formata_bloco` deixa de imprimir a orientação no bloco PROBLEMAS e a mantém no RELATOS.
- [ ] 2.2 `src/rsl/coerencia.py` e `src/rsl/dados.py`: ação em cada `Problema(` (19 e 11 pontos), com tipo novo em `ORIENTACAO` quando a ação se repetir; `cmd_conferir` e os demais comandos que devolvem `Resultado.codigo` registram as ações, na forma textual e na JSON.
- [ ] 2.3 `src/rsl/termos/consistencia.py` e `src/rsl/termos/validacao.py`: ação nos `Problema(` e nos retornos REPROVADO de `termos validar`, `padronizar` e `buscar`, reusando o comando que cada ocorrência já indica.
- [ ] 2.4 `src/rsl/autoteste/validacao.py`, `orientacao` e `forma_dos_blocos` (`--grupo validacao`), e os casos de `protocolo` e `dados` que conferem a saída: cenários do delta `leitura-do-protocolo`.
- [ ] 2.5 Rodar `python3 -m rsl projeto validar --autoteste` e commitar o bloco.

## 3. Geração, busca, sondagens e corpus

- [ ] 3.1 `src/rsl/saida_gerada.py`, `src/rsl/geracao.py`, `src/rsl/catalogo.py` e `src/rsl/adaptadores/procedimento.py`: ensaio com diferença indica o comando com `--gravar`; gravação recusada, a causa a corrigir e a repetição.
- [ ] 3.2 `src/rsl/adaptadores/composicao.py`, `src/rsl/adaptadores/__init__.py`, `src/rsl/sondagens.py` e `src/rsl/busca/derivacao.py`: `acao` em cada `Reprovado(`; a flexão indecidível tem uma ação só, comum aos quatro módulos.
- [ ] 3.3 `src/rsl/busca/` (`__init__.py`, `anatomia.py`, `execucao.py`, `deduplicacao.py`, `fidelidade.py`) e `src/rsl/auditoria_corpus/contagem.py`: ação em cada reprovação, respeitando "Limites da ação corretiva".
- [ ] 3.4 Casos nos grupos `geracao`, `procedimentos`, `busca` e `corpus` que já provocam essas reprovações: conferir a ação, com o cenário da fidelidade entre eles.
- [ ] 3.5 Rodar `python3 -m rsl projeto validar --autoteste` e commitar o bloco.

## 4. Avaliação, cascata e validação agregada

- [ ] 4.1 `src/rsl/avaliacao/registro.py`: tabela de ações por métrica e situação (decisão 6). `src/rsl/avaliacao/estado.py`, `_checagens`: guardar as ações dos problemas junto deles, hoje reduzidos a texto.
- [ ] 4.2 `src/rsl/avaliacao/comandos.py`, `_achados`, `_infraestrutura`, `_imprime_dossie`, `_retrato`, `_renderiza_avaliacao` e `_imprime_falhas`: ação por achado, sem corte, recortada por `--secao`; ação única para a rubrica reprovada nos quatro pontos que a relatam.
- [ ] 4.3 `src/rsl/avaliacao/comandos.py`, `cascata`, `cmd_cascata` e `atualiza`; `src/rsl/avaliacao/rubrica.py` (ciclo no grafo): ação por aresta e por parada.
- [ ] 4.4 `src/rsl/avaliacao/agregada.py`, `relato` e `documento`: ações logo abaixo do código, bloco final reunido com as citações, `acoes` no JSON, e a linha "Conserto pelo guia" só quando houver linha do guia. `src/rsl/autoteste/__init__.py`: autoteste reprovado indica o grupo a repetir com `--grupo CHAVE --detalhado`.
- [ ] 4.5 `src/rsl/autoteste/avaliacao.py` (`--grupo avaliacao`): cenários dos deltas `avaliacao-do-projeto`, `cascata-dos-artefatos` e `validacao-agregada`.
- [ ] 4.6 Rodar `python3 -m rsl projeto validar --autoteste` e commitar o bloco.

## 5. Garantia por construção e documentação

- [ ] 5.1 `src/rsl/erros.py` e `src/rsl/achados.py`: tornar a ação obrigatória em `Reprovado` e em `Problema` REPROVADO (decisão 2), corrigindo o que a obrigatoriedade acusar.
- [ ] 5.2 `src/rsl/autoteste/interface.py` (`--grupo interface`): conferência estática da decisão 3 e conferência de que todo comando citado em ação existe na tabela de comandos com as opções citadas; cada uma com o defeito injetado e a prova de que, desligada, o caso falha.
- [ ] 5.3 `README.md` (códigos de saída) e `.agents/skills/revisar-projeto/SKILL.md`: citar o bloco `AÇÕES CORRETIVAS`.
- [ ] 5.4 Rodar `python3 -m rsl projeto validar --tudo` no worktree, sem `--gravar`: cada citação REPROVADO traz as suas ações abaixo do código. Rodar `python3 -m rsl projeto validar --autoteste` e commitar o bloco.

# Tasks

## 1. Identificados da executada, numa só conta

- [ ] 1.1 `src/rsl/auditoria_corpus/contagem.py`, `_identificacao(b)`: somar só as execuções ativas cuja `expressao` é `b.executada` (o mesmo corpus de `_selecao_do_corpus` em `src/rsl/busca/registro.py`). Pronto quando `corpus contar` no projeto real dá na WoS a soma dos `registros_lidos` da EB4 ativa (183), sem EB2, EB3 nem EB5.
- [ ] 1.2 `src/rsl/avaliacao/estado.py`, bloco do `por_base` (linhas ~155-160): trocar a soma de `retorno_declarado` pela chamada à função da 1.1 (fonte única), mantendo as chaves `execucoes`, `identificados`, `duplicatas` e `unicos` que o panorama e `_medida_contagens` (`src/rsl/avaliacao/registro.py`) leem. Pronto quando `projeto mostrar --copia` e `corpus contar` dão os mesmos identificados por base.
- [ ] 1.3 `src/rsl/autoteste/corpus.py`, `_identificacao` (`--grupo corpus`): casos "Expressões fora do corpus" e "Lotes de uma consulta" do delta `fluxograma-prisma`, com a prova de que somar todas as ativas faz o caso falhar.
- [ ] 1.4 `src/rsl/autoteste/avaliacao.py` (`--grupo avaliacao`): caso do delta `panorama-do-projeto` "Autoteste da contagem" — lotes com retorno repetido; identificados do panorama iguais aos de `corpus contar`; com a soma do retorno, o caso falha.
- [ ] 1.5 Rodar `python3 -m rsl projeto validar --autoteste` e commitar o bloco.

## 2. Coerência dos lotes de uma consulta

- [ ] 2.1 `src/rsl/busca/registro.py`, `problemas_registro`: agrupar as execuções ativas por (base, expressão, texto da consulta); em grupo com mais de uma, reprovar (problema que vira DADOS) quando o `retorno` difere entre elas ou quando a soma de `registros_lidos` difere do retorno, nomeando o grupo, as execuções, a soma e o retorno. Pronto quando, numa cópia do projeto com a EX17 recolocada, `buscas validar` reprova; no projeto real, não reprova.
- [ ] 2.2 `src/rsl/tabela_de_comandos.py`, ajuda de `buscas validar`: acrescentar "os lotes de uma consulta" entre as conferências do registro.
- [ ] 2.3 `src/rsl/autoteste/busca.py`, junto dos casos de `problemas_registro` (`--grupo busca`): os quatro cenários do delta `registro-das-execucoes`, com a prova de que, desligada a regra, o caso de retorno divergente falha.
- [ ] 2.4 Rodar `python3 -m rsl projeto validar --autoteste` e commitar o bloco.

## 3. Medida sem exportação e relatos do dossiê e do panorama

- [ ] 3.1 `src/rsl/busca/indicadores.py`, `_recuperacao_base`, `_recuperacao_uniao` e `_fidelidade` (e os demais indicadores que chamam `_registros_unicos`): conferir, com `falta_exportacao` de `src/rsl/busca/registro.py`, as execuções lidas; faltando exportação, registro sem `valor`, `numerador` nem leitura da regra, com o motivo nomeando as execuções e o comando de reobtenção (`buscas obter`), e com a marca `defasado` mantida quando couber. Pronto quando `projeto mostrar --copia`, com o cache ausente, não mostra `0/15`.
- [ ] 3.2 `src/rsl/avaliacao/registro.py`, `_medida_recuperacao_sementes` e `_medida_fidelidade`: o `SemDado` leva o motivo do registro não medido; "nenhuma execução direta…" só quando não há execução direta. Pronto quando `projeto avaliar` no projeto real dá à fidelidade o motivo das exportações ausentes.
- [ ] 3.3 `src/rsl/avaliacao/comandos.py`, `_imprime_pendencias_e_passo`: sem itens, imprimir que nenhuma pendência foi encontrada, em vez de `estado`.
- [ ] 3.4 `src/rsl/autoteste/indicadores.py` (`--grupo indicadores`): cenários do delta `relatorio-de-indicadores`, com a prova de que, desligada a regra, sai valor zero e o caso falha.
- [ ] 3.5 `src/rsl/autoteste/avaliacao.py` (`--grupo avaliacao`): cenários do delta `avaliacao-do-projeto` e "Nenhuma pendência" do delta `panorama-do-projeto`.
- [ ] 3.6 Rodar `python3 -m rsl projeto validar --autoteste` e commitar o bloco.

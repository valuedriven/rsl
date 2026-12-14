# Tasks

## 1. Campo `apura` da sondagem

- [x] 1.1 `src/rsl/adaptadores/esquema.py`: declarar `CampoFonte(T_SONDAGENS, "apura", "texto", OPCIONAL, dominio=("sintaxe", "retorno"))`, com a descrição; pronto quando `apura = "volume"` reprova com PROTOCOLO_ILEGIVEL nomeando a sondagem e o domínio (`--grupo procedimentos`).
- [x] 1.2 `src/rsl/adaptadores/pasta.py`, `_elementos_da_sondagem`: com `apura == "retorno"` e `elementos` não vazio, `ProtocoloInvalido(A.T_SONDAGENS, …)` nomeando a sondagem; pronto quando o caso reprova (`--grupo procedimentos`).
- [x] 1.3 `src/rsl/coerencia.py`, `relatos_bases`: relatar sem elemento só a sondagem com `apura` ausente ou `"sintaxe"`; `src/rsl/achados.py`, `ORIENTACAO[SONDAGEM_SEM_ELEMENTO]`: nomear as duas saídas (`elementos` ou `apura = "retorno"`).
- [x] 1.4 `src/rsl/autoteste/procedimentos.py`, junto de `sondagens`: os quatro cenários de "O que a sondagem apura" e a prova de que desligar a reprovação da 1.2 faz o caso falhar; `src/rsl/autoteste/validacao.py`, `orientacao`: incluir `apura = "retorno"` nos trechos esperados de `SONDAGEM_SEM_ELEMENTO`.
- [x] 1.5 `docs/execucao/buscas/wos/sondagens.toml` (SD9, SD10, SD11) e `docs/execucao/buscas/scopus/sondagens.toml` (SD10, SD13, SD14): acrescentar `apura = "retorno"` no roteiro, sem tocar o bloco de resultados; pronto quando `python3 -m rsl buscas validar` não relata nenhuma delas e não reprova por selo.
- [x] 1.6 Rodar `python3 -m rsl projeto validar --autoteste` e commitar o bloco.

## 2. Relatos da cobertura e do teto

- [ ] 2.1 `src/rsl/coerencia.py`, `relatos_bases`: omitir do texto da cobertura as contagens iguais a zero (`por radical`, `declarados`, `descobertos`); levar os números da faceta no relato (atributo de `Relato`, em `achados.py`, que não entra em `str`); pronto quando `buscas validar --json` traz os relatos por faceta sem `0 por radical`.
- [ ] 2.2 `src/rsl/coerencia.py`, relato do teto: omitir o rótulo quando igual ao número da expressão (`EB4` e `'4'`); pronto quando o relato da WoS diz `(EB4)` e o de uma consulta `4a2` mantém o rótulo.
- [ ] 2.3 `src/rsl/autoteste/derivado.py`: casos do cenário "Rótulo igual ao número da expressão" e do relato incompleto sem contagem zerada (`--grupo derivado`).
- [ ] 2.4 Rodar `python3 -m rsl projeto validar --autoteste` e commitar o bloco.

## 3. Forma textual dos blocos

- [ ] 3.1 `src/rsl/achados.py`: `formata_bloco(titulo, achados, cfg)`, que devolve as linhas: achados sem base, depois um grupo por sigla na ordem das bases, a ação antes da medida, o prefixo `"{sigla}: "` retirado, a quebra em 100 colunas com recuo (`textwrap`, sem partir palavra) e a orientação ao fim; a cobertura completa de todas as facetas de uma base vira uma linha que nomeia as facetas e as classes.
- [ ] 3.2 `src/rsl/coerencia.py`: `_imprime_relatos`, `imprime_relatos` e `imprime_problemas` passam a usar `formata_bloco`; `cmd_validar_protocolo` e `cmd_validar_buscas` passam `ctx.config` para que o bloco RELATOS traga orientação; o `--json` (`_json_problemas`) fica como está; pronto quando `python3 -m rsl buscas validar` mostra os cabeçalhos `wos` e `scopus` e `buscas validar --json` é igual ao de antes, exceto pelos relatos da sondagem e pelas contagens zeradas.
- [ ] 3.3 `src/rsl/autoteste/validacao.py` (grupo `validacao`): provar o agrupamento, a ordem ação/medida, a largura ≤ 100, o texto recuperável juntando as linhas, a cobertura completa em uma linha, a orientação no bloco RELATOS de `buscas validar`, a reprovação do achado de base sem o prefixo da sigla e a falha quando a formatação descarta um achado.
- [ ] 3.4 Rodar `python3 -m rsl projeto validar --autoteste` e commitar o bloco.

## Workflow follow-up

- Passo do pesquisador, fora desta change: nova sondagem do comprimento da consulta (SD5 da WoS, SD4 da Scopus) com a EB4 atual, antes da execução.
- Arquivar conforme OPENCODE.md, "Git das changes".

# Tasks

## 1. Seção `[excluidos]`, arquivo de termos e comandos de termos

- [x] 1.1 `src/rsl/dominio/controle_terminologico.py`: tabela `[excluidos]` em `T_CT_RAIZ` (uma lista por idioma do quadro), validada em `quadro` (idioma, forma, repetição, termo também em faceta → PROTOCOLO_ILEGIVEL com seção, idioma e termo) e devolvida em `d["excluidos"]`, fora de `d["tabelas"]` (design, decisão 1). Pronto quando `projeto mostrar --gramatica` exibe a seção.
- [x] 1.2 `src/rsl/dominio/termos.py` e `src/rsl/termos/registro.py` (`termos_do_quadro`, `sincroniza`): tabela `faceta = "excluidos"`, só com `contagem`, `formas`, `origem` e `nota_escopo`; os demais campos reprovam; a sincronização cria e retira essas tabelas sem consulta (decisão 2). `le_excecoes` as lê para a flexão.
- [x] 1.3 `src/rsl/termos/validacao.py` (listagem): seção de excluídos por idioma, sem estado de consulta; conferir que `padronizacao.py`, `idiomas.py`, `consistencia.py` e `quadro.py` não os veem.
- [x] 1.4 Autoteste `--grupo protocolo`, `--grupo gramatica` e `--grupo validacao`: cenários dos deltas `gestao-dos-termos` e `validacao-terminologica`, inclusive a prova de que o termo em faceta e em `[excluidos]` reprova.
- [x] 1.5 Rodar `python3 -m rsl projeto validar --autoteste` e commitar o bloco.

## 2. STRX e exclusão nas expressões

- [x] 2.1 `src/rsl/dominio/expressoes.py`: `F_STRING` admite `STRX`/`excluidos`; `exclusao_de` como ponto único (decisão 4); a composição que cita a STRX reprova, nomeando a expressão; `satisfaz_em` falso com `excluidos` atingido (decisão 5).
- [x] 2.2 `src/rsl/geracao.py` (`esperada_str`, `diferencas`, `problemas_str`, `gera`, `regrava_toml`): STRX esperada a partir de `d["excluidos"]`, com plural e sem subsunção; STRX sobrando sem excluídos reprova com a ação de regravar.
- [x] 2.3 `src/rsl/protocolo_legivel.py` e o relato: `AND NOT (STRX)` junto de cada expressão quando há exclusão.
- [x] 2.4 Autoteste `--grupo geracao` e `--grupo protocolo`: cenários do delta `geracao-das-strings`, incluindo a seção esvaziada e a composição que cita a STRX.
- [x] 2.5 Rodar `python3 -m rsl projeto validar --autoteste` e commitar o bloco.

## 3. Negação no adaptador e no procedimento

- [x] 3.1 `src/rsl/dominio/revocacao.py` (`CATEGORIAS`) e `src/rsl/adaptadores/esquema.py` (`CAPACIDADES`, `USO_DA_CAPACIDADE`, `[composicao] negacao` com operador, campo e forma): domínio do operador, com reprovação nomeando base e valor (decisão 6).
- [x] 3.2 `src/rsl/adaptadores/capacidades.py` e `src/rsl/adaptadores/pasta.py`: estado de `negacao` calculado do `[[sintaxe]]`; `composicao.py`, `_verifica_capacidades`: exigir só com exclusão, com a ação corretiva do delta.
- [x] 3.3 `src/rsl/adaptadores/composicao.py` (`_texto`, `_particiona`, `consultas_executaveis`): grupo de exclusão depois das facetas e antes das cláusulas, inteiro em cada partição e contado no teto; prefixo `-` por termo.
- [x] 3.4 `src/rsl/adaptadores/procedimento.py` (`_capacidades`, §3 strings): linha `negacao` e bloco de string da STRX.
- [x] 3.5 Autoteste `--grupo procedimentos` e `--grupo busca` (`composicao`): cenários dos deltas `adaptador-de-base` e `geracao-dos-procedimentos`, com prova de que a base sem negação reprova só quando há STRX.
- [x] 3.6 Rodar `python3 -m rsl projeto validar --autoteste` e commitar o bloco.

## 4. Avaliação local e anatomia da perda

- [x] 4.1 `src/rsl/busca/derivacao.py` (`vocabulario_da_base`, `carrega_facetas`): grupo `excluidos` no vocabulário; omitir a chave onde se exibem facetas (`busca/simulacao.py`, `sensibilidade.py`, `fidelidade.py`, `indicadores.py`).
- [x] 4.2 `src/rsl/busca/recuperacao.py`: indício de perda pela exclusão para a semente não recuperada que casa a STRX, sem mudar a contagem.
- [x] 4.3 `src/rsl/busca/anatomia.py` (`monta_niveis`, causa): nível `X`, níveis 3 e 4 sem exclusão, `--retorno X N`, causa `exclusão` (decisão 7).
- [x] 4.4 Autoteste `--grupo busca` (`casamento`, `recuperacao`, `anatomia`, `sensibilidade_analise`) e `--grupo indicadores`: cenários dos deltas `derivacao-das-expressoes` e `anatomia-da-perda`, e a prova de que, sem STRX, o resultado é igual ao de antes.
- [x] 4.5 Rodar `python3 -m rsl projeto validar --autoteste` e commitar o bloco.

## 5. Documentação

- [x] 5.1 `guia/fluxo.md`, os comentários de `config.toml`, se houver chave nova, e as skills `estabelecer-controle-terminologico`, `elaborar-expressoes-de-busca` e `adaptar-base`: onde declarar os excluídos, o tratamento que eles recebem e a negação por base.
- [x] 5.2 `docs/execucao/buscas/scopus/`: `[composicao] negacao` na estratégia (`AND NOT`, `TITLE-ABS-KEY`, `envolve`) e `[[sintaxe]]` de categoria `negacao`, oficial, com a fonte já citada no elemento de operadores.
- [x] 5.3 Rodar `python3 -m rsl projeto validar --autoteste` e commitar o bloco.

## 6. Passo do pesquisador

- [ ] 6.1 Regenerar os procedimentos com `python3 -m rsl buscas gerar --base <base> --gravar`, por causa da nova linha `negacao` na tabela de capacidades, e conferir com `projeto validar --tudo`.
- [ ] 6.2 Quando houver termo excluído: preencher `[excluidos]`, rodar `termos validar --gravar` e `expressoes gerar --gravar`, e sondar a negação no ERIC, na WoS e na Brapci antes de gerar o procedimento dessas bases.

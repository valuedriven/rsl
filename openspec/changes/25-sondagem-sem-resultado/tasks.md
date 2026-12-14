# Tasks

## 1. Relato da sondagem sem resultado registrado

- [ ] 1.1 `src/rsl/achados.py`: tipo `SONDAGEM_SEM_RESULTADO` com entrada em `ORIENTACAO` que nomeia `buscas sondar --base <sigla> --sondagem <SDn>` (roteiro), `--retorno` e a folha (`--folha`, `--lote`); não entra em `SEM_ACAO`. Pronto quando `A.orientacao([Relato("x", SONDAGEM_SEM_RESULTADO, "wos")], cfg)` traz os três trechos.
- [ ] 1.2 `src/rsl/coerencia.py`, `relatos_bases`: para cada sondagem da base, na ordem de `ordem_das_sondagens(base["fonte"]["sondagens"])` (`adaptadores/pasta.py`), relatar `"{sigla}: sondagem {sd} sem resultado registrado"` com o tipo da 1.1 quando `(base["fonte"].get("resultados") or {}).get(sd)` é vazio (o mesmo critério de `_resultado` em `adaptadores/procedimento.py`), sem olhar `apura`. Pronto quando `python3 -m rsl buscas validar` relata wos SD11 e scopus SD14, e `--base scopus` só a SD14.
- [ ] 1.3 `src/rsl/tabela_de_comandos.py`, ajuda de `buscas validar`: acrescentar "a sondagem sem resultado registrado" entre os relatos.
- [ ] 1.4 `src/rsl/autoteste/procedimentos.py`, junto do caso de "O que a sondagem apura" em `sondagens` (`--grupo procedimentos`): sobre cópia mutada do `sondagens.toml`, os casos de retorno pendente, sintaxe pendente, sondagem registrada não relatada, restrição por base e código de saída inalterado; e a prova de que restringir o relato à sondagem de sintaxe faz o caso de retorno falhar.
- [ ] 1.5 `src/rsl/autoteste/validacao.py`, `orientacao` (`--grupo validacao`): incluir `SONDAGEM_SEM_RESULTADO` em `esperados` com os trechos `buscas sondar`, `--retorno` e `--folha`; e um caso de duas sondagens sem resultado com uma só orientação.
- [ ] 1.6 Rodar `python3 -m rsl projeto validar --autoteste` e commitar o bloco.

# Tasks

## 1. Retrato do dossiê

- [x] 1.1 `src/rsl/config.py` (`ESQUEMA["relato"]`) e `config.toml`: `[relato] avaliacao = "docs/relato/avaliacao.md"`, com comentário (retrato datado de `projeto avaliar --gravar`; não se edita nem se confere contra o estado).
- [x] 1.2 `src/rsl/avaliacao/comandos.py`: renderização Markdown do dossiê a partir do mesmo `dados` de `_renderiza_avaliacao` (o conteúdo de `_imprime_dossie(..., detalhado=True)`, em títulos e tabelas), com a data e a hora da avaliação; `cmd_avaliar` com `a.gravar` grava por `arquivos.grava` só depois da rubrica aprovada e devolve o código do dossiê. `src/rsl/tabela_de_comandos.py`, `Comando("projeto", "avaliar", …)`: opção `gravar`, `grava=True`, e `--gravar` exclusivo com `--json` e `--secao` (USO). Pronto quando `--grupo avaliacao` passa.
- [x] 1.3 `src/rsl/autoteste/avaliacao.py` (`--grupo avaliacao`): cenários "Gravação do retrato", "Retrato e terminal concordam" (mesmos índices, estados e achados, extraídos dos dois), "Rubrica reprovada" (nada gravado), "Combinação recusada" e "Estado mudou depois do retrato", em pasta de relato temporária, nunca no projeto. "Saída simples" continua provando que, sem `--gravar`, nada é gravado.
- [x] 1.4 `README.md` (seção do Relato, linha 282): `[relato] avaliacao` como retrato datado. `guia/fluxo.md` (M4/E2, registro e validação do conteúdo): citar `projeto avaliar --gravar`; regenerar `guia/catalogo.md` por `python3 -m rsl projeto gerar --catalogo --gravar`. Partir da versão corrente.
- [x] 1.5 Rodar `python3 -m rsl projeto validar --autoteste` e commitar o bloco.

## 2. Retrato no projeto real (passo do pesquisador)

- [ ] 2.1 O pesquisador roda `python3 -m rsl projeto avaliar --gravar`. As métricas leem as cópias de execução pelo ponto único, que pode consultar o Zotero; o agente não executa.

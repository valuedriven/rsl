# Tasks

## 1. Esquema da configuração

- [x] 1.1 Acrescentar `[documentos] plano`, `informacoes_gerais` e `guia` ao esquema de `config.py`, sem padrão, e verificar com `configuracao mostrar` que os três aparecem com a origem
- [x] 1.2 Mover `flexoes` de `[documentos]` para `[dados]` e incluir `[documentos] flexoes` nas chaves retiradas, com a correção na mensagem; verificar com autoteste de configuração que a chave antiga sai com CONFIGURACAO nomeando `[dados] flexoes`
- [x] 1.3 Fazer o leitor do guia em `catalogo.py` localizar o guia por `[documentos] guia`; verificar com autoteste que um guia apontado noutra cópia é o lido
- [x] 1.4 Acrescentar a `documentos conferir` a reprovação de chave de `[documentos]` com arquivo ausente, com caso no autoteste que falha com a conferência desligada (demonstrar a falha)

## 2. Renomeação e movimentação

- [x] 2.1 `git mv` de `docs/01_plano.md`, `docs/02_protocolo_informacoes_gerais.md`, `docs/03_protocolo_estrategia_pesquisa.md`, `data/execucoes.json`, `data/consulta_terminologica.json` e `docs/flexoes.toml` para os novos nomes, com `config.toml` atualizado no mesmo passo; verificar com `dados conferir` e `documentos conferir` sem reprovação nova
- [x] 2.2 Atualizar os comentários do `config.toml` que citam os caminhos e verificar por leitura que cada chave de caminho descreve o arquivo novo

## 3. Referências

- [x] 3.1 Atualizar `README.md` (mapa de caminhos e prosa) e verificar que todo caminho citado no mapa existe
- [x] 3.2 Atualizar as skills em `.agents/skills/` e verificar com `catalogo gerar` sem reprovação
- [x] 3.3 Atualizar `docs/procedimentos.md`, o protocolo e `data/pendencias.json`; regenerar o catálogo (`catalogo gerar --gravar`) e os procedimentos de busca (`procedimentos gerar --gravar`); verificar com `documentos conferir`
- [x] 3.4 Conferir uma vez, por `grep`, a ausência dos nomes antigos e dos prefixos `01_`, `02_`, `03_` fora de `data/historico.md` e `openspec/changes/archive/`; registrar o comando e o resultado neste item
  - Comando (2026-11-29, da raiz): `grep -rnIE '01_plano|02_protocolo_informacoes_gerais|03_protocolo_estrategia_pesquisa|execucoes\.json|consulta_terminologica\.json|docs/flexoes|\[documentos\] flexoes|documentos\.flexoes|(^|[^0-9A-Za-z_.])0[123]_[a-z]' . --exclude-dir=.git --exclude-dir=__pycache__ --exclude-dir=tmp --exclude-dir=archive --exclude=historico.md`
  - Resultado: nenhuma ocorrência em `README.md`, `.agents/skills/`, `docs/`, `data/` (fora do histórico) nem no código, exceto as que nomeiam de propósito a chave retirada `[documentos] flexoes` (`config.toml`, comentário das chaves antigas; `src/rsl/config.py`, tabela das retiradas; `src/rsl/autoteste/configuracao.py`, o caso que a recusa). Restam também os artefatos desta change e as specs principais em `openspec/specs/` (cobertura-por-base, derivacao-das-expressoes, flexao-dos-termos, geracao-dos-procedimentos, interface-de-comando, leitura-do-protocolo, registro-das-execucoes, sondagens-por-base, validacao-terminologica), que esta change altera por delta e que mudam na sincronização.

## 4. Integração

- [x] 4.1 Rodar `projeto autoteste`, `dados conferir`, `documentos conferir` e `catalogo gerar` e registrar os códigos de saída neste item
  - Resultado (2026-11-29, `PYTHONPATH=src`, da raiz): `projeto autoteste` 0 (OK, 947 casos com o resultado esperado, nenhum não executado); `dados conferir` 0; `documentos conferir` 0; `catalogo gerar` 0.
  - Repetido em 2026-11-29, depois da retirada das citações a `docs/parametros_complementares.md` (3.1) e da regeneração do catálogo: os mesmos quatro códigos 0, com os 947 casos no resultado esperado.

## Workflow follow-up

- Sincronizar as specs e arquivar depois da verificação.
- Revalidar as changes ativas (`avaliacao-do-projeto`, `sensibilidade-em-toml-com-proposta`, `guia-unico-de-procedimentos`, `procedimentos-por-base-enxutos`) após arquivar.

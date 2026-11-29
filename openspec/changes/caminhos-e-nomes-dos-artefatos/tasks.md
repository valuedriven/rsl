# Tasks

## 1. Esquema da configuração

- [ ] 1.1 Acrescentar `[documentos] plano`, `informacoes_gerais` e `guia` ao esquema de `config.py`, sem padrão, e verificar com `configuracao mostrar` que os três aparecem com a origem
- [ ] 1.2 Mover `flexoes` de `[documentos]` para `[dados]` e incluir `[documentos] flexoes` nas chaves retiradas, com a correção na mensagem; verificar com autoteste de configuração que a chave antiga sai com CONFIGURACAO nomeando `[dados] flexoes`
- [ ] 1.3 Fazer o leitor do guia em `catalogo.py` localizar o guia por `[documentos] guia`; verificar com autoteste que um guia apontado noutra cópia é o lido
- [ ] 1.4 Acrescentar a `documentos conferir` a reprovação de chave de `[documentos]` com arquivo ausente, com caso no autoteste que falha com a conferência desligada (demonstrar a falha)

## 2. Renomeação e movimentação

- [ ] 2.1 `git mv` de `docs/01_plano.md`, `docs/02_protocolo_informacoes_gerais.md`, `docs/03_protocolo_estrategia_pesquisa.md`, `data/execucoes.json`, `data/consulta_terminologica.json` e `docs/flexoes.toml` para os novos nomes, com `config.toml` atualizado no mesmo passo; verificar com `dados conferir` e `documentos conferir` sem reprovação nova
- [ ] 2.2 Atualizar os comentários do `config.toml` que citam os caminhos e verificar por leitura que cada chave de caminho descreve o arquivo novo

## 3. Referências

- [ ] 3.1 Atualizar `README.md` (mapa de caminhos e prosa) e verificar que todo caminho citado no mapa existe
- [ ] 3.2 Atualizar as skills em `.agents/skills/` e verificar com `catalogo gerar` sem reprovação
- [ ] 3.3 Atualizar `docs/procedimentos.md`, o protocolo e `data/pendencias.json`; regenerar o catálogo (`catalogo gerar --gravar`) e os procedimentos de busca (`procedimentos gerar --gravar`); verificar com `documentos conferir`
- [ ] 3.4 Conferir uma vez, por `grep`, a ausência dos nomes antigos e dos prefixos `01_`, `02_`, `03_` fora de `data/historico.md` e `openspec/changes/archive/`; registrar o comando e o resultado neste item

## 4. Integração

- [ ] 4.1 Rodar `projeto autoteste`, `dados conferir`, `documentos conferir` e `catalogo gerar` e registrar os códigos de saída neste item

## Workflow follow-up

- Sincronizar as specs e arquivar depois da verificação.
- Revalidar as changes ativas (`avaliacao-do-projeto`, `sensibilidade-em-toml-com-proposta`, `guia-unico-de-procedimentos`, `procedimentos-por-base-enxutos`) após arquivar.

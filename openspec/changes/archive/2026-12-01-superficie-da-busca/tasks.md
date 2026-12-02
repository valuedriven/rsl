# Tasks

## 1. Pré-condições

- [x] 1.1 Revalidar a change contra as specs vigentes com
  `openspec validate superficie-da-busca --strict`.

## 2. Comandos

- [x] 2.1 No parser, criar `busca iniciar`, `busca gerar` e `busca importar` com os
  argumentos dos comandos que substituem, e retirar os grupos `procedimentos` e `sondagens` e
  a ação `busca registrar`; verificar com os casos de "Comandos da busca renomeados
  recusados", cada um falhando com a recusa desligada.
- [x] 2.2 Criar `busca sondar <sigla> <SDn>` (D1): roteiro sem `--retorno`, registro com
  `--retorno`, USO para opção de registro sem `--retorno`; verificar com os casos de "Roteiro
  e registro no mesmo comando" e os de registro de `sondagens-por-base`.
- [x] 2.3 Atualizar as mensagens que indicam comando como correção (gerar, iniciar, sondar,
  importar) em `procedimentos.py`, `sondagens.py`, `fonte.py`, `dados.py`, `busca/` e
  `avaliacao/registro.py`, e os modelos e avisos de `gramatica.py`; verificar com o
  autoteste, que confere o texto das mensagens dos casos.
- [x] 2.4 Renomear o marcador de início do bloco de resultados na gramática (D7) e trocar só
  essa linha nos `sondagens.toml` que têm o bloco; verificar com `dados conferir`, que não
  reprova nenhuma base, e com `git diff`, que mostra uma linha alterada por arquivo.

## 3. Skills

- [x] 3.1 Escrever `adaptar-base` a partir de `gerar-procedimento-de-busca` e
  `declarar-flexao-por-base`, listando no relato o destino de cada seção das duas; retirar as
  pastas antigas; verificar que o `name` do frontmatter é igual ao da pasta.
- [x] 3.2 Escrever `sondar-base` a partir de `executar-sondagens-de-sintaxe`, com o mesmo
  relato de destino; retirar a pasta antiga.
- [x] 3.3 Escrever `executar-busca` a partir de `executar-expressoes-de-busca`, mantendo as
  regras de acesso institucional (AGENTS §9) sem afrouxar nenhuma; retirar a pasta antiga.
- [x] 3.4 Escrever `avaliar-busca` a partir de `testar-aderencia-das-expressoes` e
  `avaliar-resultados-da-busca`, com o relato de destino; retirar as pastas antigas.
- [x] 3.5 Atualizar as skills que citam as retiradas ou os comandos antigos
  (`elaborar-expressoes-de-busca`, `definir-conjunto-semente`, `revisar-projeto`,
  `registrar-decisao` e as demais que a varredura apontar); verificar com
  `grep` nas skills sem ocorrência dos nomes antigos.

## 4. Guia, catálogo e documentos

- [x] 4.1 Atualizar M3/E1 e E2 de `docs/procedimentos.md` com os comandos novos e os papéis
  de D3 (tabela de papéis e de subordinadas); regenerar com `catalogo gerar --gravar` e
  verificar que `catalogo gerar` não reprova.
- [x] 4.2 Atualizar o README (comandos citados) e as ações sugeridas de
  `data/pendencias.json`; verificar com `projeto pendencias`.
- [ ] 4.3 Atualizar os cabeçalhos e a prosa dos arquivos editáveis de `buscas/<sigla>/`
  (`adaptador.toml`, `estrategia.toml`, `sondagens.toml`) e os comentários do `config.toml`
  que citam os comandos antigos; regenerar o procedimento de cada base com
  `busca gerar <sigla> --gravar` e verificar com `documentos conferir`.
- [x] 4.4 Propor ao pesquisador a alteração de `docs/avaliacao.toml` onde ele cite comando
  renomeado, aplicando com o aceite; verificar com `projeto avaliar`.

## 5. Integração

- [x] 5.1 Rodar `projeto autoteste`, `documentos conferir` e `dados conferir` e verificar
  que não há falha nova.
- [x] 5.2 Varrer uma vez `src/`, `docs/`, `.agents/`, `buscas/`, `config.toml`, `README.md`,
  `data/pendencias.json` e `openspec/specs/` por `procedimentos gerar`,
  `procedimentos iniciar`, `sondagens registrar`, `busca registrar`, pelos grupos
  `procedimentos` e `sondagens` citados sem ação e pelos seis nomes de skill retirados, fora
  do histórico, do arquivo de changes e do requisito "Nomes antigos recusados", e registrar o
  resultado no relato.

## Workflow follow-up

- Arquivar a change e sincronizar as specs.
- Detalhar e implementar `relatorio-de-indicadores`.

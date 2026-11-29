# Proposal

## Why

Os nomes dos documentos e de dois registros não dizem o que eles são: o prefixo numérico
(`01_`, `02_`, `03_`) não é usado por nenhuma ordem, `execucoes.json` guarda as consultas às
bases e `consulta_terminologica.json` guarda várias consultas. Além disso, só o protocolo é
localizado pelo `config.toml`; o plano, as informações gerais e o guia de procedimentos são
citados por caminho fixo no código, no README e nas skills, e uma renomeação os deixa órfãos
sem que nenhuma conferência veja. O arquivo de exceções de flexão é dado alimentado pelo
pesquisador, com origem por exceção, e está em `docs/`, ao lado dos documentos.

Esta change vem antes das demais refatorações (`sensibilidade-em-toml-com-proposta`,
`guia-unico-de-procedimentos`, `procedimentos-por-base-enxutos`), porque elas citam esses
caminhos.

## What Changes

- **Renomeações em `docs/`**: `01_plano.md` → `plano.md`;
  `02_protocolo_informacoes_gerais.md` → `informacoes_gerais.md`;
  `03_protocolo_estrategia_pesquisa.md` → `protocolo_geral.md`.
- **Renomeações em `data/`**: `execucoes.json` → `consulta_bases.json`;
  `consulta_terminologica.json` → `consultas_terminologicas.json`. As chaves do
  `config.toml` (`[dados] registro`, `[dados] consulta_terminologica`) mantêm o nome; muda o
  valor.
- **Movimentação**: `docs/flexoes.toml` → `data/flexoes.toml`. **BREAKING** na configuração:
  a chave sai de `[documentos] flexoes` e passa a `[dados] flexoes`; a chave antiga reprova
  a configuração, como as demais chaves retiradas. Em `data/`, a pasta fechada passa a
  aceitar o arquivo por ser o de uma chave de `[dados]`.
- **Parametrização**: novas chaves `[documentos] plano`, `[documentos] informacoes_gerais` e
  `[documentos] guia`, ao lado de `protocolo`. `documentos conferir` reprova chave que aponta
  arquivo ausente, nomeando a chave e o caminho; o leitor do guia passa a localizá-lo pela
  chave, e não por caminho fixo.
- **Referências**: README, skills, `config.toml`, specs, `data/pendencias.json`, guia,
  catálogo e o próprio protocolo passam a citar os novos nomes. A ausência de citação
  remanescente se confere uma vez, na implementação, e o resultado vai ao relato das tarefas;
  não se cria varredura permanente de nome antigo (decisão de 2026-11-23, na change
  `remocao-dos-aliases-de-transicao`).

O que a change **não** faz:

- não reescreve `data/historico.md` nem `openspec/changes/archive/`: são registro do que
  valia na data, e o nome antigo continua correto ali;
- não altera `data/validacao_terminologica.toml` (decisão do pesquisador: o arquivo é
  editado à mão e continua em TOML);
- não move `docs/conjunto_semente.toml`, que não foi pedido;
- não altera o conteúdo de nenhum documento além das referências;
- não implementa a change ativa `avaliacao-do-projeto`, cujos artefatos já foram ajustados aos
  caminhos novos e à chave `[documentos] avaliacao`.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `interface-de-comando`: documentos do projeto localizados por chave de `[documentos]`;
  chave de documento com arquivo ausente reprova; exemplos de nome passam aos novos.
- `flexao-dos-termos`: o arquivo de exceções é localizado por `[dados] flexoes`.
- `validacao-terminologica`: o resultado técnico, no projeto, é
  `data/consultas_terminologicas.json`.
- `registro-das-execucoes`, `cobertura-por-base`, `derivacao-das-expressoes`,
  `geracao-dos-procedimentos`, `leitura-do-protocolo`, `sondagens-por-base`: cenários que
  nomeiam `data/execucoes.json` passam a nomear `data/consulta_bases.json`; o comportamento
  não muda.

## Impact

- `config.toml`, `src/rsl/config.py` (esquema e chaves retiradas), `src/rsl/catalogo.py`
  (caminho fixo do guia e do catálogo), `src/rsl/flexao.py`, conferência de documentos,
  autoteste de configuração e de dados.
- `README.md` (mapa de caminhos), skills em `.agents/skills/`, `docs/procedimentos.md`,
  `docs/catalogo_de_apoio.md` (regenerado), `data/pendencias.json`.
- Arquivos movidos com `git mv`, preservando o histórico.

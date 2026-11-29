# Proposal

## Why

Cada base tem hoje uma pasta de fonte com 4 a 6 arquivos (`procedimento.toml` e fragmentos
de prosa de 1 a 49 linhas), e o procedimento gerado é longo demais para ser usado na
execução: das 1.198 linhas do da ERIC, cerca de 900 são o roteiro completo das 21 sondagens,
quase todas já com resultado registrado. Quem abre o procedimento para executar a busca
precisa rolar o roteiro de sondagens concluídas até chegar às expressões. Além disso, ao
menos um fragmento está desatualizado: `docs/procedimentos/eric/como_executar.md` ainda
manda exportar para `data/execucoes/eric/`, fluxo anterior ao do Zotero.

## What Changes

- **BREAKING** Fonte de cada base passa a ser **um arquivo**,
  `docs/procedimentos/<sigla>.toml`: a prosa dos fragmentos entra na tabela `[prosa]`, com
  os mesmos nomes fixos (`como_executar`, obrigatório; `notas_sintaxe`,
  `estrategia_de_proximidade`, `variantes`, `notas_execucao`, `notas_sementes`), como texto de
  várias linhas em markdown. `[documentos] procedimento_fonte` passa a apontar o arquivo.
  As regras dos fragmentos (nome fixo, título proibido, `PENDENTE`) valem para os campos de
  `[prosa]`.
- **Procedimento gerado enxuto**: a sondagem com resultado registrado sai do roteiro e vai a
  uma tabela `### Sondagens registradas` (sondagem, objetivo, leitura, conclusão, estado,
  citação); o roteiro completo fica só para as sondagens sem resultado. O roteiro de uma
  sondagem registrada, para refazê-la, sai por `procedimentos gerar <sigla> --sondagem SDn`,
  impresso e sem gravar.
- **`procedimentos iniciar`** cria o arquivo único, com `[prosa] como_executar = "PENDENTE"`.
- **Revisão do conteúdo migrado**: instrução operacional desatualizada encontrada na migração
  (como o caminho de exportação da ERIC) é corrigida e listada no relato da tarefa; conteúdo
  que dependa de decisão do pesquisador é listado sem correção.

O que a change **não** faz:

- não muda o esqueleto das seções 2 a 6 do procedimento, as expressões, as sondagens
  declaradas nem os resultados registrados;
- não retira nenhuma validação da fonte;
- não move o procedimento gerado de `docs/procedimentos_busca_<sigla>.md`.

Depende de `caminhos-e-nomes-dos-artefatos` (nomes dos registros citados nos cenários).

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `fonte-do-procedimento`: fonte em arquivo único; prosa em `[prosa]`; regras dos fragmentos
  aplicadas aos campos; início cria o arquivo.
- `sondagens-por-base`: roteiro só das sondagens sem resultado; tabela das registradas;
  roteiro de sondagem registrada sob pedido.
- `geracao-dos-procedimentos`: origem das partes cita os campos de `[prosa]`.
- `gramatica-do-protocolo`: o contrato da fonte exibe `[prosa]` no lugar dos fragmentos.
- `cobertura-por-base`: estratégia de proximidade e citações passam a se referir ao campo de
  `[prosa]`.

## Impact

- `src/rsl/fonte.py`, `src/rsl/procedimentos.py`, `src/rsl/gramatica.py`,
  `src/rsl/sondagens.py`, autoteste da fonte e da geração, `config.toml`.
- `docs/procedimentos/<sigla>/` (quatro pastas, 20 arquivos) → quatro arquivos
  `docs/procedimentos/<sigla>.toml`; procedimentos gerados regravados.
- Skills `gerar-procedimento-de-busca`, `executar-sondagens-de-sintaxe`,
  `declarar-flexao-por-base`; README.

# Design

## Context

Hoje o grupo de DOIs só é montado no diagnóstico da perda: `monta_niveis`, em
`src/rsl/busca/anatomia.py`, aplica o modelo `[composicao] doi` a cada semente e une tudo por
`OR`. As transformações de sondagem ficam em `Composicao` (`src/rsl/procedimentos.py`), que já
recebe os dados do projeto, com o arquivo de sementes, e lê `[composicao] doi` pela fonte.
A forma de cada consulta de sondagem é validada em `src/rsl/fonte.py`, que não conhece o
arquivo de sementes.

## Goals / Non-Goals

**Goals:** um único lugar monta o grupo de DOIs, usado pelo diagnóstico e pela sondagem; as
recusas que dependem das sementes ficam na composição, e as de forma, na leitura da fonte.

**Non-Goals:** mudar os níveis, as causas ou a saída do diagnóstico da perda.

## Decisions

- **Montagem do grupo compartilhada.** O grupo sai de uma função do módulo de procedimentos,
  que recebe o modelo e as sementes e devolve o texto, os incluídos e os sem DOI. O
  diagnóstico passa a chamá-la. Alternativa descartada: copiar a montagem para a sondagem,
  porque duas montagens divergiriam na normalização do DOI.
- **Onde cada recusa vive.** As recusas de forma (`sementes` que não é `true`, junto com
  `texto`, transformação sem `expressao`) ficam em `fonte.py`, com as demais validações de
  consulta. As que dependem do conteúdo (base sem modelo, nenhuma semente com DOI) ficam na
  composição, que já reprova com PROTOCOLO_ILEGIVEL a referência inválida.
- **Posição do grupo.** O grupo entra depois de `restricao` e antes das cláusulas de filtro,
  pelo mesmo ponto de `_texto` que já monta a restrição; o controle só com as sementes usa as
  cláusulas da base, como o nível 2 do diagnóstico.
- **Seleção das sementes.** As sementes esperadas na base são as do campo `bases` do arquivo
  de sementes, as mesmas do §5 do procedimento; não se filtra pela recuperação, ao contrário
  do diagnóstico, porque a sondagem mede o que cada forma recupera.

## Risks / Trade-offs

- [O retorno conta registros, não sementes; DOI ausente ou divergente no registro da base
  some do controle] → o controle só com as sementes é o denominador, e a leitura compara cada
  forma com ele, não com o número de sementes do arquivo.
- [O agrupamento de vários DOIs por `OR` não está medido na Scopus nem na WoS (PD40)] → um
  controle abaixo do número de sementes do grupo sinaliza a falha; a sondagem não o resolve.
- [Grupo longo passa do teto na ERIC] → recusa pela conferência de teto já existente.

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

### Cobertura lexical e dry run (escopo acrescentado em 2026-12-04)

- **Dois nomes para duas medidas (decisão do pesquisador, 2026-12-04).** A conta sobre a
  cópia do Zotero é a **cobertura lexical (dry run)**: indício de vocabulário, sem limiar. A
  medida sobre as exportações é a **recuperação das sementes**: o recall, a única comparada
  ao limiar. As duas divergem muito (em 2026-12-04, EB5: 18/19 no dry run e 10/19 nas
  exportações), e um nome só as confundiria. Alternativa descartada: chamar as duas de
  cobertura lexical, distinguidas só pela marca "dry run".
- **Dois grupos.** Segue a convenção `grupo ação`, com o grupo nomeando a medida:
  `cobertura ensaiar` para o dry run; `recuperacao medir` e `recuperacao diagnosticar` (a
  anatomia da perda é diagnóstico da recuperação). O módulo `busca/aderencia.py` passa a
  `busca/recuperacao.py`. O ensaio continua onde está (`sementes.py`). Não há alias, como nas
  renomeações anteriores: o nome antigo sai com USO e entra em `nomes_antigos.py`.
- **Chaves renomeadas.** O indicador `aderencia` passa a `recuperacao_sementes`. O parâmetro
  `limiar_aderencia` passa a `limiar_recuperacao_sementes`, no protocolo, em `config.toml`
  (`padroes`) e na gramática. A chave antiga no protocolo já reprova como parâmetro
  desconhecido, e nenhuma regra nova é necessária.
- **Composição da sonda.** O ensaio lê do protocolo a composição da executada e a da sonda
  (`b.executada`, `b.sonda`) e as aplica com a mesma função. Nenhuma composição se fixa no
  código.
- **O que não se renomeia.** `data/historico.md` e as changes arquivadas guardam o nome da
  época. Os nomes já retirados que aparecem nas recusas (`busca aderencia`,
  `aderencia planilhar`, `[saidas] aderencia`, `--aderencia`) continuam como estão, porque
  são dado da recusa. Os títulos de cenário que citam "Aderência" também ficam: o validador
  do OpenSpec não aceita renomear cenário dentro de MODIFIED, então eles se corrigem numa
  sincronização posterior das specs.
- **Saída gerada.** `buscas/*/procedimento.md` se regenera a partir de `estrategia.toml` e da
  gramática, e não se edita à mão.

### Limpeza da verificação (2026-12-04)

- **Requisito obsoleto removido.** O requisito "Intervalo de confiança da aderência" ficou
  obsoleto com a decisão de 2026-12-02 (`data/historico.md`) e o código já não exibe
  intervalo. A spec delta de `derivacao-das-expressoes` passa a removê-lo (`REMOVED`), em
  vez de só renomeá-lo; os trechos que o citavam foram ajustados.
- **Citação do comando atual.** O requisito "Casamento por prefixo é indício" passa a citar
  `recuperacao medir`, e não a opção recusada `--aderencia`.

## Risks / Trade-offs

- [Leitor acostumado a "aderência" procura o nome antigo] → o nome antigo sai com USO, e a
  skill `avaliar-busca` diz uma vez de onde veio o nome novo.

- [O retorno conta registros, não sementes; DOI ausente ou divergente no registro da base
  some do controle] → o controle só com as sementes é o denominador, e a leitura compara cada
  forma com ele, não com o número de sementes do arquivo.
- [O agrupamento de vários DOIs por `OR` não está medido na Scopus nem na WoS (PD40)] → um
  controle abaixo do número de sementes do grupo sinaliza a falha; a sondagem não o resolve.
- [Grupo longo passa do teto na ERIC] → recusa pela conferência de teto já existente.

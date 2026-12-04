# Design

## Context

Conferido no código em 2026-12-04:

- `metadados.py` consulta a OpenAlex e o Crossref por DOI e guarda as respostas em
  `[dados] metadados`. `zotero.plano`, `aplica` e `completa` gravam o resumo vazio e
  acrescentam palavras-chave como etiquetas mesmo em item que já tem etiquetas. Tudo isso só
  vale para as sementes, dentro de `sementes sincronizar --gravar`. Pela D10 de
  `2026-12-01-sincronizacao-das-sementes-com-o-zotero`, esses passos não voltam a ser
  subcomandos das sementes.
- **De onde os indicadores leem hoje:**

| Indicador | Dados lidos | Natureza |
| --- | --- | --- |
| recuperação das sementes | cópias das execuções em `tmp/execucoes`; sementes juntadas à cópia `tmp/zotero_sementes.json` | temporário |
| calibração, sensibilidade, fração cega, integridade, fidelidade | cópias das execuções em `tmp/execucoes`; registro `data/consulta_bases.json` | temporário e versionado |
| fração elegível, lacuna | `analise/sensibilidade_<base>.toml`, sobre a perda calculada das cópias das execuções | versionado sobre temporário |
| ordem de leitura da amostra | `tmp/zotero_sementes.json` | temporário |

- O conteúdo de `tmp/execucoes` hoje é a exportação original copiada por `busca importar`, ou
  a coleção reobtida por `busca obter`. Nada garante que ele corresponda ao Zotero atual.
- A cópia das sementes é lida por 19 módulos, inclusive por comandos que não são de análise
  (gramática, geração, avaliação).

## Goals / Non-Goals

**Goals:**
- Todo cálculo sobre execuções parte de uma cópia conferida com o Zotero na mesma execução.
- Complemento por execução, coleção ou item, com os campos escolhidos.
- Fonte externa só para campo vazio.

**Non-Goals:**
- Sobrescrever campo.
- Buscar por título item sem DOI.
- Apagar cópias, cache de metadados ou saídas.

## Decisions

**D1. Cópia mantida e conferida, em vez de apagada.** O pedido inicial era obter, calcular
e apagar. Ele foi trocado, a pedido do pesquisador, por baixar só quando a cópia estiver
desatualizada. A garantia continua por construção: toda leitura de execução passa por um
ponto único que confere a cópia antes de entregá-la ao cálculo. Não há leitura sem
conferência, e só `--force` dispensa a conferência, sempre para baixar de novo.

**D2. Marcador e conferência em dois níveis.** Junto a cada cópia (`<identificador>.ris` e a
cópia das sementes) fica um marcador `<identificador>.versao.json`. Ele guarda biblioteca,
coleção, via, versão da biblioteca, `{chave do item: versão}` de todos os itens lidos,
inclusive os movidos pela deduplicação, e a hora da leitura. A conferência faz:

1. **Por biblioteca, um pedido condicional:** `GET <biblioteca>/items?limit=1` com
   `If-Modified-Since-Version: <menor versão marcada>`. A resposta 304 significa que nada
   mudou na biblioteca, e todas as cópias dela se reaproveitam. Uma execução sem mudança
   custa um pedido por biblioteca (dois no projeto).
2. **Se a biblioteca mudou, por coleção:** `GET collections/<chave>/items/top?format=versions`
   devolve `{chave: versão}`. Se esse mapa difere do marcado, entrou, saiu ou mudou item, e a
   cópia se baixa de novo. Os itens movidos pela deduplicação se conferem por
   `items?itemKey=…&format=versions`, até 50 chaves por pedido. Chave ausente significa item
   apagado.
3. **Via, coleção ou biblioteca diferente da marcada,** ou marcador ausente: baixa de novo,
   porque as versões só valem na via que as leu (D2a de `zotero-como-fonte-unica`).

O `304`, o `format=versions` e o `itemKey` estão na documentação da API web v3 do Zotero
(sincronização). **Não está verificado** se a API local do Zotero instalado os aceita. Se uma
via não os aceitar, a conferência trata a cópia como desatualizada e baixa, dizendo o
motivo. Nunca reaproveita sem conferir.

**D3. `--force` e alcance.** `--force` entra em todo subcomando que lê execuções:
`busca indicadores`, `busca derivar`, `recuperacao medir`, `recuperacao diagnosticar`,
`cobertura ensaiar` e `conferencia fidelidade`, `sensibilidade` e `simular`. Ele baixa de
novo todas as cópias que o subcomando usa, inclusive a das sementes. `busca obter` equivale
a `--force` de uma execução. Os subcomandos que só usam a cópia das sementes (`documentos
conferir`, `busca gerar` e os outros) continuam lendo a cópia sem rede. O cache de metadados
e as saídas não mudam.

**D4. Alvo e assinatura.**
`busca complementar (<base> [<expressao>] [--execucao] | --colecao <chave> | --item <chave>)
[--biblioteca] [--campos] [--gravar]`.
- O alvo por base resolve as coleções pelo registro.
- `--colecao` e `--item` usam a chave do Zotero, na biblioteca das buscas ou em
  `--biblioteca`, o que permite alcançar itens da biblioteca das sementes.
- O plano lê o alvo no Zotero, sem escrita. A leitura no Zotero é permitida.

**D5. Campo vazio, fonte externa só para ele.** "Sem palavras-chave" significa item sem
nenhuma etiqueta. O plano é calculado antes de qualquer consulta, e só os DOIs de itens com
algum campo pedido vazio vão à OpenAlex. A mesma regra passa a valer para as sementes. Isso
muda o cenário que antes somava as etiquetas da OpenAlex às existentes.

**D6. Campos e proveniência.** O conjunto fechado é `resumo`, `palavras_chave` e `idioma`. O
padrão de `[metadados] campos` é `["resumo", "palavras_chave"]`. A linha do `Extra` tem a
forma `rsl-complemento: <campo> <fonte> <AAAA-MM-DD>`.

**D7. Versão no relatório.** O relatório nomeia a versão de cada biblioteca lida e a hora da
leitura. Assim, outro leitor sabe sobre que estado do Zotero os números foram calculados.

## Risks / Trade-offs

- **A análise passa a depender do Zotero aberto** (via local) ou da rede (via web). Sem
  acesso, a saída é FONTE_EXTERNA e nada se calcula com cópia não conferida. É a troca
  pedida.
- **Custo.** Sem mudança, um pedido por biblioteca. Com mudança, um pedido por coleção e o
  download só das coleções alteradas. Um complemento gravado muda as versões dos itens, e por
  isso a análise seguinte baixa de novo as coleções complementadas, como deve ser.
- **Item na lixeira.** Não está verificado se um item na lixeira do Zotero continua
  aparecendo na coleção com `format=versions`. A sondagem da tarefa 1.3 confere.
- **Etiqueta de trabalho conta como palavra-chave.** O RIS do Zotero exporta todas as
  etiquetas em `KW`, e uma etiqueta posta pelo pesquisador num item de execução também faz o
  item contar como "com palavras-chave". A orientação é não etiquetar itens de execução.
  Não verificado: se hoje existe alguma etiqueta assim.
- **Fidelidade do RIS reexportado.** Ainda não está verificado se o Zotero preserva `AB`,
  `DO`, `PY`, `LA` e o tipo dos itens importados. Isso se confere na migração, campo a campo.
- **Edição no Zotero muda a contagem.** Apagar ou mesclar um item de execução no Zotero faz a
  conferência de `registros_lidos` reprovar com DADOS. Isso é desejado, porque a alteração
  aparece em vez de passar em silêncio.
- **Mudança no significado da medida.** As palavras-chave da OpenAlex passam a entrar na
  fração cega e no casamento local. Essa é uma decisão do pesquisador e vai ao histórico.

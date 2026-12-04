# Tasks

## 1. Verificações antes do código

- [ ] 1.1 Termos de uso e limites vigentes da OpenAlex, do Crossref e da API web do Zotero,
  com a fonte e a data registradas no `README.md`. Sem esse registro, a consulta continua
  sendo uma por DOI.
- [ ] 1.2 Num item de execução da nova busca na WoS, conferir se o RIS reexportado pelo
  Zotero traz `AB`, `DO`, `PY`, `LA`, `TY` e `KW`, e se uma etiqueta automática nova aparece
  em `KW`. Conferir também se há etiquetas de trabalho em itens das coleções de execução.
- [ ] 1.3 Sondagem nas duas vias, sem escrita: `If-Modified-Since-Version` com resposta 304,
  `format=versions` numa coleção, `itemKey` com `format=versions`, e o comportamento de um
  item na lixeira. Registrar o que a via local aceita. O que ela não aceitar cai no download.

## 2. Cópia conferida e `--force`

- [ ] 2.1 Ponto único de leitura das execuções e da cópia das sementes:
  - conferência pelo marcador em dois níveis (D2);
  - download só do que estiver desatualizado, com marcador gravado depois da cópia;
  - recomposição e conferência de `registros_lidos` como em `busca obter`;
  - relato por cópia ("atualizada" ou "baixada: <motivo>").

  Todos os consumidores atuais de `coleta` e `registros_da_consulta` passam por ele.
  `--force` entra nos subcomandos da D3.
- [ ] 2.2 `busca importar` grava o cache baixado da coleção, com marcador, em vez da
  exportação da base, e confere `registros_lidos`. O relatório de indicadores passa a nomear a versão e a hora de leitura de cada
  biblioteca.

## 3. Complemento

- [ ] 3.1 `[metadados] campos` no `ESQUEMA` e no `config.toml`. Consulta e plano
  parametrizados pela lista de DOIs, pelos itens e pelos campos. Fonte externa só para campo
  vazio. Linha de proveniência no `Extra`. `sementes sincronizar` passa a seguir as mesmas
  regras.
- [ ] 3.2 `busca complementar` com os três alvos, `--biblioteca`, `--campos` e `--gravar`.

## 4. Autoteste

- [ ] 4.1 Casos dos cenários das cinco specs. Cada caso novo tem de falhar com a regra
  desligada:
  - cópia reaproveitada com item alterado, entrado, saído ou apagado;
  - cópia rebaixada por mudança em outra coleção;
  - `--force` sem novo download;
  - marcador gravado depois de download interrompido;
  - palavra-chave da OpenAlex em item com etiqueta;
  - campo não pedido gravado;
  - consulta externa sem `--gravar`.

  Depois, `projeto autoteste` sem falha.

## 5. Migração e documentação

- [ ] 5.1 Guardar o `busca indicadores` atual. As cópias antigas, sem marcador, se baixam
  de novo na primeira execução. Rodar o novo `busca indicadores`, comparar
  indicador a indicador e investigar cada diferença.
- [ ] 5.2 Atualizar:
  - skills `executar-busca` e `avaliar-busca`;
  - `docs/procedimentos.md`;
  - `docs/glossario.toml` (origem dos dados e das palavras-chave);
  - `README.md` (Zotero como fonte única, conferência das cópias e `--force`, `busca complementar`,
    etiquetas de trabalho);
  - comentário de `[dados] execucoes` no `config.toml`.
- [ ] 5.3 `documentos conferir`, `dados conferir`, `catalogo` e `openspec validate` sem
  reprovação nova.

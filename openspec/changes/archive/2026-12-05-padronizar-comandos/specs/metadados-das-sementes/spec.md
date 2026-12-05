# Spec Delta

## MODIFIED Requirements

### Requirement: Cópia das sementes renovada pelas análises
O subcomando que lê exportações de execução e usa sementes SHALL conferir a cópia em
`[dados] zotero` com a coleção de sementes, pelo marcador de atualização, e baixá-la de novo
quando estiver desatualizada ou com `--force`. A cópia é a mesma que a etapa de cópia de
`sementes sincronizar --gravar` produz. Os demais subcomandos que usam sementes SHALL ler os
dados do Zotero só dessa cópia, sem acesso à rede. Todos SHALL imprimir a data e hora da
cópia lida.

#### Scenario: Sem rede
- **WHEN** se executa `documentos validar` sem acesso à rede e com a cópia presente
- **THEN** o comando termina normalmente e informa a data da cópia usada

#### Scenario: Cópia ausente
- **WHEN** o arquivo de `[dados] zotero` não existe e se executa um subcomando que não lê
  exportações de execução
- **THEN** o subcomando sai com o código DADOS e a mensagem indica `sementes sincronizar --gravar`

#### Scenario: Recuperação com cópia renovada
- **WHEN** o título de uma semente mudou no Zotero depois da última cópia e se executa
  `recuperacao medir`
- **THEN** a cópia é baixada de novo antes da medição, que usa o título atual

### Requirement: Pendência de dados das sementes calculada das fontes
`pendencias mostrar` SHALL relatar, por semente e sem reprovar, calculando das respostas
gravadas no cache, dos marcadores de 404 e da cópia: "sem resposta da OpenAlex (não
consultada ou interrompida)", "sem registro na OpenAlex" e "resumo ausente em todas as
fontes", esta com a indicação de que o pesquisador preenche o resumo no Zotero. As pendências
que dependem da OpenAlex SHALL ser relatadas só quando o cache tem resultado da OpenAlex de
alguma semente; sem nenhum, só valem as calculadas da cópia.

#### Scenario: Consulta interrompida
- **WHEN** a consulta à OpenAlex foi interrompida antes do DOI de uma semente
- **THEN** `pendencias mostrar` relata a semente como sem resposta da OpenAlex, e não como sem registro nem como sem resumo

#### Scenario: Último recurso
- **WHEN** nem a OpenAlex, nem o Crossref, nem o item do Zotero trazem resumo para uma semente
- **THEN** `pendencias mostrar` relata "resumo ausente em todas as fontes", indicando o preenchimento no Zotero pelo pesquisador

#### Scenario: Cache das respostas ausente
- **WHEN** o cache de `[dados] metadados` não tem resultado da OpenAlex de semente nenhuma e o
  item do Zotero de uma semente tem resumo
- **THEN** `pendencias mostrar` não relata pendência da OpenAlex para semente nenhuma, nem
  pendência de resumo para essa semente

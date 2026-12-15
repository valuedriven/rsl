## ADDED Requirements

### Requirement: Listagem sem consulta aos instrumentos
`termos validar --sem-consulta` SHALL fazer a listagem de `termos validar` sem nenhuma
requisição a fonte externa: cada célula pendente de idioma SHALL continuar listada como
pendente, sem candidatos, com a indicação de que os instrumentos não foram consultados e a
remissão a `termos sugerir`. As demais verificações e o código de saída SHALL ser os da
listagem com consulta, exceto o que dependa da resposta dos instrumentos. `--sem-consulta`
MUST NOT se combinar com `--gravar` nem com `--versao`.

#### Scenario: Célula pendente sem consulta
- **WHEN** se executa `termos validar --sem-consulta` com a célula `en` pendente
- **THEN** nenhuma requisição é feita, a célula aparece como pendente com a remissão a
  `termos sugerir`, e o registro e o protocolo ficam idênticos

#### Scenario: Sem consulta com gravar
- **WHEN** se executa `termos validar --sem-consulta --gravar`
- **THEN** a saída tem o código USO, e nada é consultado nem gravado

#### Scenario: Autoteste sem rede
- **WHEN** o autoteste executa `termos validar --sem-consulta` com uma célula pendente e uma
  rede que falha a qualquer requisição
- **THEN** a listagem termina sem FONTE_EXTERNA; se a coleta fosse feita, o caso falharia

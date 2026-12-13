## MODIFIED Requirements

### Requirement: Elos da cadeia
A cadeia SHALL ser considerada defasada quando qualquer um destes elos está defasado:
- uma STR do protocolo não é a gerada do quadro da sua faceta;
- o procedimento gravado de uma base lida não é o gerado da sua fonte;
- uma execução lida tem texto registrado diferente do texto vigente da expressão na fonte da
  base, ou não tem texto registrado.

#### Scenario: Quadro editado, STRs ainda não regeneradas
- **WHEN** o pesquisador acrescenta um termo ao quadro da FCT3 e não regenera as STRs
- **THEN** todo comando da lista prossegue e registra a STR3 defasada com `termos validar
  --gravar`, mesmo que o texto das execuções seja igual ao da STR antiga

#### Scenario: STRs regeneradas, buscas não reexecutadas
- **WHEN** as STRs e os procedimentos foram regenerados depois da mudança do quadro e as
  execuções não foram refeitas
- **THEN** todo comando da lista prossegue e registra as execuções com o motivo "texto
  diferente do vigente" e a reexecução com importação

#### Scenario: Mudança do quadro que não altera a STR
- **WHEN** a mudança do quadro não altera a STR gerada (termo subsumido)
- **THEN** nenhuma execução fica defasada; só o procedimento das bases fica defasado, pelo
  selo do quadro, e os comandos registram só esse elo

### Requirement: Autoteste prova o relato, não a interrupção
O autoteste SHALL provar, para cada comando da lista, que a defasagem por cada elo não o
interrompe e fica registrada no relato, com o elo, a base e o motivo, e que o código é OK.
SHALL provar também que a mudança do quadro que não altera a STR deixa defasado só o
procedimento, pelo selo do quadro, sem execução defasada. Cada
caso MUST falhar quando o relato da defasagem é retirado da leitura das execuções.

#### Scenario: Relato retirado
- **WHEN** o autoteste desliga o relato da defasagem na leitura das execuções
- **THEN** os casos de relato falham, nomeando o comando

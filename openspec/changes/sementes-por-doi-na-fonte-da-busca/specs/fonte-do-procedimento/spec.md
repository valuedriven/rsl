## ADDED Requirements

### Requirement: Semente citada pelo DOI na fonte
Cada `[[sementes]]` do `estrategia.toml` SHALL trazer `doi` e `observacao`, e não `id`, e o
procedimento gerado SHALL mostrar a observação na linha da semente de mesmo DOI, com o `id`
vigente.

#### Scenario: Semente renumerada
- **WHEN** a fonte da WoS traz a observação do DOI `10.5771/9783956507762-484`, e o arquivo
  de sementes passa esse DOI de SE10 para SE8
- **THEN** o procedimento regenerado da WoS mostra a observação na linha da SE8, e nenhuma
  outra linha a mostra

### Requirement: DOI da fonte casado com o arquivo de sementes
O `doi` de cada `[[sementes]]` da fonte SHALL casar, em caixa baixa e sem prefixo de URL, com
uma semente cuja lista `bases` contém a sigla da base. Tabela com `id`, DOI ausente do arquivo
de sementes, DOI de semente sem a base e DOI repetido na fonte MUST reprovar a base com
PROTOCOLO_ILEGIVEL, nomeando o DOI.

#### Scenario: Semente retirada
- **WHEN** a fonte da ERIC traz a observação de um DOI que saiu do arquivo de sementes
- **THEN** a leitura da ERIC reprova, nomeando o DOI

#### Scenario: Tabela pelo id
- **WHEN** um `[[sementes]]` da fonte traz `id`
- **THEN** a leitura da base reprova, dizendo que a semente se cita pelo `doi`

### Requirement: Semente citada pelo DOI na prosa
A prosa da fonte SHALL citar semente por `{semente:DOI}`, que a geração troca pelo `id`
vigente. Marcador com DOI fora do arquivo de sementes, ou de semente sem a base em `bases`,
e identificador de semente escrito por extenso (`SE` seguido de número) MUST reprovar a base
com PROTOCOLO_ILEGIVEL, nomeando o campo de prosa e o trecho.

#### Scenario: Marcador resolvido
- **WHEN** `notas_sementes` da BRAPCI traz `{semente:10.5433/1981-8920.2018v23n1p271}` e o
  DOI é da SE4
- **THEN** o procedimento da BRAPCI traz `SE4` no lugar do marcador

#### Scenario: Id por extenso
- **WHEN** `notas_sementes` da WoS traz `SE10`
- **THEN** a leitura da WoS reprova, nomeando `notas_sementes` e `SE10`

### Requirement: Autoteste prova a citação pelo DOI
O autoteste SHALL, numa cópia, renumerar as sementes e exigir que o procedimento gerado leve
cada observação e cada marcador ao `id` novo; e SHALL injetar cada defeito da citação (tabela
com `id`, DOI ausente, DOI de outra base, DOI repetido, `SEn` na prosa, marcador com DOI
ausente) e exigir PROTOCOLO_ILEGIVEL.

#### Scenario: Defeito injetado
- **WHEN** o autoteste injeta `SE3` em `notas_sementes` de uma cópia da fonte
- **THEN** a leitura da cópia reprova com PROTOCOLO_ILEGIVEL

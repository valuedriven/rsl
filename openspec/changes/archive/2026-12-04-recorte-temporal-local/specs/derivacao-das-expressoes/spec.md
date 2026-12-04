## ADDED Requirements

### Requirement: Recorte local na leitura das exportações
Na base que declara o recorte temporal com `destino = "local"`, toda leitura das exportações
registradas da base SHALL retirar os registros com ano fora do intervalo do protocolo antes do
uso, em `busca derivar`, `aderencia medir`, `aderencia diagnosticar`, `conferencia
fidelidade`, `conferencia sensibilidade`, `conferencia simular` e `busca indicadores`.
Registro sem ano legível MUST ser mantido e marcado, como na regra geral. Nas demais bases, a
leitura não muda.

#### Scenario: Perda da sonda sem registros antigos
- **WHEN** a EB5 da ERIC exportada sem filtro de data traz registros de 2005 que a EB4 não
  traz
- **THEN** `conferencia sensibilidade eric` não os conta na perda nem os põe na amostra

#### Scenario: Aderência com recorte local
- **WHEN** uma semente esperada na ERIC está na exportação da EB4 com ano 2019
- **THEN** `aderencia medir` a conta como recuperada, e registro de 2010 da mesma exportação
  não entra no corpus da derivação

#### Scenario: Ano ilegível
- **WHEN** um registro da exportação da ERIC não tem ano legível
- **THEN** ele é mantido e marcado `ano ausente`, como nas demais bases

#### Scenario: Base com filtro na busca
- **WHEN** a WoS declara CE1 com `destino = "consulta"`
- **THEN** a leitura das exportações da WoS não retira registro, e registro fora do intervalo
  segue relatado pela conferência do recorte

### Requirement: Recorte local relatado à parte da conferência
`busca derivar` SHALL relatar, por base, os registros retirados pelo recorte local, separados
da linha de conferência do recorte, que nas bases com filtro na busca continua esperando zero
e pedindo investigação quando não é zero.

#### Scenario: ERIC com recorte local e WoS com filtro
- **WHEN** a exportação da ERIC traz registros anteriores a 2017 e a da WoS não
- **THEN** o relato da derivação mostra os retirados da ERIC como recorte local, e a linha de
  conferência do recorte mostra zero, sem pedido de investigação

#### Scenario: Divergência numa base com filtro
- **WHEN** a exportação da WoS traz um registro de 2015
- **THEN** a linha de conferência do recorte o mostra e pede investigação, como antes

### Requirement: Autoteste prova o recorte local
O autoteste SHALL provar, com exportações sintéticas, que o recorte local retira o registro
fora do intervalo na derivação, na aderência, na fidelidade, na sensibilidade, na simulação e
nos indicadores, mantém o registro sem ano e não age em base sem o destino `local`; cada caso
MUST falhar com o recorte local desligado.

#### Scenario: Recorte local desligado
- **WHEN** o recorte local é desligado
- **THEN** o caso da perda da sonda com registro anterior ao intervalo falha

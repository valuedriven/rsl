## MODIFIED Requirements

### Requirement: Adaptador aplica capacidades declaradas
O adaptador SHALL traduzir a string genérica na string executável usando só as capacidades
que a fonte da base declara: campo, frase, truncamento, número, vocabulário controlado,
filtros, execução e partição. Capacidade não declarada MUST NOT ser aplicada.

#### Scenario: Campo e frase
- **WHEN** a fonte declara a faceta dos artefatos de representação e organização do conhecimento com campo `title:` e `aspas = "locucao"`
- **THEN** o adaptador escreve o bloco com o campo e as aspas declarados

#### Scenario: Capacidade não declarada
- **WHEN** a fonte não declara `vocabulario_controlado` e o adaptador tenta usar `descriptor:`
- **THEN** a geração reprova a base, nomeando a capacidade ausente

### Requirement: Vocabulário controlado é capacidade, não padrão
O adaptador SHALL separar termo de vocabulário controlado de termo livre, usando campo de
descritor para o primeiro e campo de palavra-chave ou texto para o segundo, só quando a base
declarar a capacidade e a medição. Sem medição e decisão do ReT, todos os termos continuam
tratados como livres.

#### Scenario: ERIC não medida
- **WHEN** a fonte da ERIC declara `vocabulario_controlado` com estado `nao_verificado`
- **THEN** o adaptador trata todos os termos como livres e não usa `descriptor:`

#### Scenario: Separação adiada
- **WHEN** `vocabulario_controlado` está `nao_verificado`
- **THEN** o adaptador trata todos os termos como livres; a separação por termo dos cenários
  `Descritor medido` e `Termo livre` fica condicionada às sondagens de vocabulário controlado
  medidas e à decisão do ReT

#### Scenario: Descritor medido
- **WHEN** a base declara o campo de descritor medido e o termo é descritor autorizado
- **THEN** o adaptador usa o campo de descritor para esse termo

#### Scenario: Termo livre
- **WHEN** o termo não é descritor autorizado
- **THEN** o adaptador usa o campo livre declarado pela base

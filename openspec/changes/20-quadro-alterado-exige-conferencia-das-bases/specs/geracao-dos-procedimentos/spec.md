## ADDED Requirements

### Requirement: Selo do quadro no procedimento
O procedimento gerado de cada base SHALL registrar, no aviso de geração, o selo do quadro
terminológico de que foi gerado. O selo SHALL ser calculado dos dados lidos: os termos de cada
faceta, linha e idioma do quadro e as contagens de flexão do arquivo de termos. Mudança só de
comentário, espaço ou ordem das tabelas MUST NOT mudar o selo. `buscas validar` MUST reprovar
o procedimento sem selo ou com selo diferente do atual, nomeando a base e mandando gerar com
`buscas gerar --base <base> --gravar`.

#### Scenario: Procedimento recém-gerado
- **WHEN** se executa `buscas gerar --base eric --gravar`
- **THEN** o aviso do procedimento traz o selo do quadro atual, e `buscas validar --base eric`
  não acusa o selo

#### Scenario: Comentário no quadro
- **WHEN** o pesquisador acrescenta só um comentário ao arquivo do quadro
- **THEN** o selo não muda, e nenhuma validação acusa o quadro alterado

#### Scenario: Procedimento sem selo
- **WHEN** o procedimento gravado de uma base não traz selo
- **THEN** `buscas validar` reprova, nomeando a base e mandando gerar o procedimento

### Requirement: Quadro alterado desde a geração reprova o protocolo
`protocolo validar`, sem atributo ou com `--termos`, MUST reprovar quando o selo atual do
quadro difere do selo registrado no procedimento de alguma base da tabela de bases. A mensagem
SHALL nomear cada base defasada e mandar executar `buscas gerar --gravar` e, em seguida,
`buscas validar`. A conferência SHALL ler só o selo registrado, sem gerar o procedimento.
`protocolo validar` com outro atributo MUST NOT fazer essa conferência. Base sem procedimento
gravado SHALL ser nomeada como defasada.

#### Scenario: Termo retirado do quadro
- **WHEN** o pesquisador retira `learning` do quadro da FCT2 em en e não regenera as bases
- **THEN** `protocolo validar` termina com REPROVADO, nomeando as bases cujo procedimento foi
  gerado do quadro anterior, e manda executar `buscas gerar --gravar` e `buscas validar`

#### Scenario: Bases regeneradas
- **WHEN** depois da edição se executa `buscas gerar --gravar`
- **THEN** `protocolo validar` não acusa o quadro alterado

#### Scenario: Contagem alterada
- **WHEN** o pesquisador muda a contagem de `educacional` de `nao_contavel` para `irregular`
- **THEN** `protocolo validar --termos` reprova, nomeando as bases defasadas

#### Scenario: Outro componente
- **WHEN** o quadro foi alterado e se executa `protocolo validar --criterios`
- **THEN** a saída não acusa o quadro alterado

#### Scenario: Conferência desligada no autoteste
- **WHEN** o autoteste desliga a comparação do selo e altera o quadro sem regenerar
- **THEN** o caso do quadro alterado falha, e o autoteste prova que, com a comparação,
  `protocolo validar` reprova

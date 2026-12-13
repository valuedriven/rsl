## MODIFIED Requirements

### Requirement: Esquema do arquivo de dados
Cada arquivo da fonte SHALL seguir o esquema que a gramática declara para ele, com as tabelas
e os campos de cada uma, e com o tipo, a exigência e o domínio de cada campo. Os casos abaixo
MUST reprovar a base com PROTOCOLO_ILEGIVEL, nomeando a base, o arquivo, a tabela e o campo:
- TOML inválido;
- campo obrigatório ausente;
- campo de tipo errado;
- valor fora do domínio;
- campo desconhecido.

#### Scenario: Situação fora do domínio
- **WHEN** um elemento de `[[sintaxe]]` do `adaptador.toml` da WoS tem `situacao = "medido"`
- **THEN** a leitura da WoS reprova com PROTOCOLO_ILEGIVEL, nomeando o arquivo, `sintaxe`,
  `situacao` e os valores admitidos; as demais bases não são afetadas

#### Scenario: Campo desconhecido
- **WHEN** `[cobertura]` do `estrategia.toml` da Scopus traz `plurais = "explícito"`
- **THEN** a leitura da Scopus reprova, nomeando o arquivo e o campo desconhecido

#### Scenario: Tabelas do esquema
- **WHEN** se executa `projeto mostrar --gramatica`
- **THEN** o contrato traz, distribuídas pelos três arquivos editáveis, as tabelas
  `[[sintaxe]]`, `[[criterios]]`, `[cobertura]`, `[composicao]`,
  `[[consultas_de_campo]]`, `[[subconjuntos]]`, `[[radical]]`, `[execucao]`,
  `[[regras_de_montagem]]`, `[[curadas]]`, `[[sementes]]`, `ressalvas`, `[[sondagens]]`,
  `[adaptador]` e `[prosa]`

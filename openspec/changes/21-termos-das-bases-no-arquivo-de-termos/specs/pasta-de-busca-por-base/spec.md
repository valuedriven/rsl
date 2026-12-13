## MODIFIED Requirements

### Requirement: Natureza de cada arquivo
Cada tabela da fonte SHALL pertencer a um único arquivo da pasta, como a gramática declara.
`adaptador.toml` guarda o que a base faz; `sondagens.toml`, os roteiros e os resultados
registrados; `estrategia.toml`, o que se decide fazer na base; `execucoes.toml`, as execuções
registradas. Tabela no arquivo errado MUST reprovar a base com PROTOCOLO_ILEGIVEL, nomeando a
tabela e o arquivo onde ela pertence.

#### Scenario: Distribuição das tabelas
- **WHEN** se executa `projeto mostrar --gramatica`
- **THEN** `adaptador.toml` traz `[[sintaxe]]`, `[[regras_de_montagem]]`, `[adaptador]` e
  `[prosa] notas_sintaxe`; `sondagens.toml` traz `[[sondagens]]` e o bloco de resultados;
  `estrategia.toml` traz `[[criterios]]`, `[cobertura]`, `[composicao]`,
  `[[consultas_de_campo]]`, `[[subconjuntos]]`, `[[radical]]`, `[execucao]`,
  `[[curadas]]`, `[[sementes]]`, `ressalvas` e os demais campos de `[prosa]`;
  `execucoes.toml` traz `[[execucoes]]`

#### Scenario: Critério no adaptador
- **WHEN** o `adaptador.toml` da pasta `wos` de `[execucao] buscas` traz `[[criterios]]`
- **THEN** a leitura da WoS reprova, nomeando `[[criterios]]` e `estrategia.toml`

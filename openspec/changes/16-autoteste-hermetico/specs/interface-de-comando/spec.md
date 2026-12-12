## ADDED Requirements

### Requirement: Autoteste independente do estado local
`python3 -m rsl projeto validar --autoteste` SHALL executar sem ler nem gravar arquivo das
pastas `[temporarios]` e `[saidas]` do projeto, sem ler o registro das execuções do projeto e
sem acessar o Zotero nem outra fonte externa. Sementes, execuções registradas, cópias das
execuções e respostas de metadados SHALL ser sintéticas, geradas pelo autoteste numa pasta
temporária própria, coerentes com o protocolo corrente. O estado dessas pastas e desse
registro MUST NOT mudar o resultado de nenhum caso nem a conclusão.

#### Scenario: Pasta de temporários ausente
- **WHEN** se executa `python3 -m rsl projeto validar --autoteste` com a pasta
  `[temporarios] pasta` do projeto ausente
- **THEN** todos os grupos executam os seus casos, a conclusão não é DADOS e nenhum arquivo é
  criado na pasta do projeto

#### Scenario: Registro real alterado
- **WHEN** o registro das execuções do projeto ganha, perde ou muda uma execução
- **THEN** o resultado de cada caso do autoteste é o mesmo de antes

#### Scenario: Execuções sintéticas
- **WHEN** um caso precisa de execução registrada e da sua cópia
- **THEN** ele as recebe sintéticas, com o marcador, sem acesso ao Zotero e sem copiar cache do
  projeto

#### Scenario: Metadados sintéticos
- **WHEN** um caso precisa de resposta da OpenAlex ou do Crossref
- **THEN** ele a lê da pasta temporária do autoteste, com resposta sintética ou marcador de
  404, sem requisição

#### Scenario: Dependência reintroduzida
- **WHEN** um módulo do autoteste volta a ler o instantâneo, o cache, os metadados ou o
  registro das execuções do projeto
- **THEN** o caso da independência reprova, nomeando o módulo e a linha

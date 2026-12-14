## ADDED Requirements

### Requirement: Forma textual dos blocos de achados
Na forma textual de `protocolo validar` e de `buscas validar`, cada bloco de achados (RELATOS e
PROBLEMAS) SHALL:
- listar primeiro os achados sem base e depois os de cada base, sob um cabeçalho com a sigla,
  na ordem das bases do protocolo, sem repetir a sigla no texto de cada achado;
- em cada grupo, listar os achados que pedem ação antes dos que são só medida;
- quebrar com recuo, sem cortar texto, a linha que passar de 100 caracteres.

A forma textual MUST NOT omitir achado nem alterar o código de saída. Com `--json`, cada achado
SHALL sair com o texto integral, com a sigla da base, como antes desta forma.

#### Scenario: Agrupamento por base
- **WHEN** `buscas validar` relata o teto e a cobertura da WoS e da Scopus
- **THEN** a saída traz um cabeçalho `wos` e um `scopus`, e nenhum achado sob eles começa
  pela sigla

#### Scenario: Ação antes da medida
- **WHEN** uma base tem uma sondagem de sintaxe sem elemento e o relato da cobertura
- **THEN** o relato da sondagem vem antes do relato da cobertura no grupo da base

#### Scenario: Linha longa
- **WHEN** um achado tem 180 caracteres
- **THEN** a forma textual o mostra em mais de uma linha, nenhuma com mais de 100 caracteres,
  e o texto completo é recuperável juntando as linhas

#### Scenario: JSON com texto integral
- **WHEN** se executa `buscas validar --json`
- **THEN** cada relato da WoS sai com o texto integral, começando por `wos:`

### Requirement: Autoteste prova a forma textual dos blocos
O autoteste SHALL provar o agrupamento por base, a ordem ação antes de medida, a largura máxima
da linha e a preservação do texto, e SHALL falhar se a forma textual omitir um achado.

#### Scenario: Achado omitido
- **WHEN** a forma textual é alterada para descartar o último achado de um grupo
- **THEN** o autoteste falha, nomeando o achado ausente

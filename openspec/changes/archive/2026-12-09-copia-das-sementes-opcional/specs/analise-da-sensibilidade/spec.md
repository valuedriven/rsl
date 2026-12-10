## MODIFIED Requirements

### Requirement: Ordem de leitura por semelhança com as sementes
As entradas de `[[amostra]]` SHALL ser gravadas em ordem decrescente de semelhança com as
sementes do conjunto-semente, medida sobre título, resumo e palavras-chave pela maior
semelhança a uma semente lida do Zotero — viva por padrão, ou do instantâneo de
`[temporarios] zotero` com `--copia`. O arquivo MUST NOT trazer a medida nem marca de
"provável". Falhando a leitura viva sem `--copia`, o subcomando MUST sair com FONTE_EXTERNA;
com `--copia` e sem o instantâneo, MUST sair com DADOS, nomeando `sementes sincronizar
--gravar`. Em nenhum caso a amostra é gravada em ordem de título por falta das sementes.

#### Scenario: Amostra ordenada
- **WHEN** as sementes são lidas do Zotero e se executa `sensibilidade medir wos`
- **THEN** as entradas do arquivo seguem a ordem decrescente de semelhança, e nenhuma traz a
  medida

#### Scenario: Sem cópia das sementes
- **WHEN** a leitura é feita com `--copia` e o instantâneo de `[temporarios] zotero` não existe
- **THEN** o subcomando sai com DADOS, nomeando `sementes sincronizar --gravar`, e nenhuma
  amostra é gravada

#### Scenario: Ordem com o instantâneo
- **WHEN** se executa `sensibilidade medir wos --copia` com o instantâneo presente e o Zotero
  desligado
- **THEN** as entradas seguem a ordem decrescente de semelhança às sementes do instantâneo, sem
  acesso à rede

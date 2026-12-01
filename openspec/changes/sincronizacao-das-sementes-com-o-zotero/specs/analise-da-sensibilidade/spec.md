# Spec Delta

## MODIFIED Requirements

### Requirement: Ordem de leitura por semelhança com as sementes
As entradas de `[[amostra]]` SHALL ser gravadas em ordem decrescente de semelhança com as
sementes do conjunto-semente, medida sobre título, resumo e palavras-chave pela maior
semelhança a uma semente da cópia de `[dados] zotero`. O arquivo MUST NOT trazer a medida nem
marca de "provável". Sem a cópia, a ordem SHALL ser a do título, e a saída SHALL dizer que a
ordem por semelhança não foi aplicada, nomeando `sementes sincronizar --gravar`.

#### Scenario: Amostra ordenada
- **WHEN** a cópia das sementes existe e se executa `conferencia sensibilidade wos`
- **THEN** as entradas do arquivo seguem a ordem decrescente de semelhança, e nenhuma traz a
  medida

#### Scenario: Sem cópia das sementes
- **WHEN** a cópia de `[dados] zotero` não existe
- **THEN** a amostra é gravada em ordem de título, e a saída nomeia `sementes sincronizar --gravar`

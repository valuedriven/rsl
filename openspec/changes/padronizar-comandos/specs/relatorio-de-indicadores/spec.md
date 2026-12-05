# Spec Delta

## MODIFIED Requirements

### Requirement: Comando do relatório
`python3 -m rsl indicadores gerar [<base>] [--force]` SHALL conferir com o Zotero as cópias
das execuções que lê e a cópia das sementes, baixando só as desatualizadas, ou todas com
`--force`. Em seguida SHALL calcular os indicadores, imprimi-los e gravar o relatório em
`[saidas] indicadores`, de forma atômica. Sem sigla, cobre todas as bases da tabela do
protocolo e a união. Com sigla, só a base. O comando MUST NOT acessar fonte externa além do
Zotero. Ele lê também:
- o registro das execuções;
- o arquivo de sementes;
- a amostra classificada.

O relatório SHALL nomear, para cada biblioteca, a versão conferida e a data e hora da
conferência.

#### Scenario: Relatório de todas as bases
- **WHEN** se executa `indicadores gerar`
- **THEN** a saída e `tmp/indicadores_busca.md` trazem uma seção por base e a seção da união,
  com a versão de cada biblioteca do Zotero conferida e a hora da conferência

#### Scenario: Cache ausente
- **WHEN** a cópia de uma execução registrada não está em `[dados] execucoes`
- **THEN** o comando a baixa do Zotero, com marcador, e calcula

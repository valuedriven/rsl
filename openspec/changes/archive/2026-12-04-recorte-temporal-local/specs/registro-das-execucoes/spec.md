## MODIFIED Requirements

### Requirement: Mínimo do PRISMA-S
O conjunto das execuções SHALL permitir relatar, para cada uma, a base e a plataforma, a data
da execução, o texto completo da consulta, os filtros aplicados — ainda que nenhum — e o
número de resultados exibido pela base. A falta de qualquer desses dados MUST ser tratada
como defeito do registro, e não suprida por memória ou por outro documento. `busca importar`
SHALL exigir `--filtro CHAVE=VALOR` ou `--sem-filtro`; sem nenhum dos dois, sai com USO e nada
é registrado. `--sem-filtro` junto de `--filtro` também sai com USO. Com `--sem-filtro`, a
entrada grava `filtros` vazio, e `dados conferir` o aceita como declaração de execução sem
filtro.

#### Scenario: Relato a partir do registro
- **WHEN** o relatório precisa da string completa e dos filtros de uma execução
- **THEN** os dois valores são lidos da entrada da execução, sem reconstituição

#### Scenario: Sem filtro declarado
- **WHEN** `busca importar` é executado sem nenhum `--filtro` e sem `--sem-filtro`
- **THEN** o subcomando sai com USO e nenhuma execução é registrada

#### Scenario: Execução sem filtro
- **WHEN** `busca importar` registra uma execução da ERIC com `--sem-filtro`
- **THEN** a entrada traz `filtros` vazio, e `dados conferir` não a reprova por isso

#### Scenario: Filtros em forma estruturada
- **WHEN** a execução aplica recorte de ano, idioma e tipo documental
- **THEN** a entrada traz `filtros` com uma chave e um valor para cada dimensão aplicada

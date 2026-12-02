# Spec Delta

## MODIFIED Requirements

### Requirement: Início da pasta de uma base nova
`python3 -m rsl busca iniciar <sigla>` SHALL criar, de forma atômica, a pasta da base
com os três arquivos editáveis. O derivável do protocolo, do quadro e do arquivo de sementes
vem preenchido; o que exige apuração ou decisão vem `PENDENTE`. O comando MUST NOT criar
`procedimento.md`.

#### Scenario: O que vem em cada arquivo
- **WHEN** se executa `busca iniciar lisa` para base registrada no protocolo
- **THEN** `adaptador.toml` traz um elemento de `[[sintaxe]]` por categoria mínima, com
  `sondagem = "PENDENTE"`, e as capacidades de `[adaptador]` com o elemento `PENDENTE`;
  `sondagens.toml` vem sem sondagem e sem bloco de resultados;
  `estrategia.toml` traz uma linha de `[[criterios]]` por critério do protocolo, os idiomas
  do quadro por faceta, `plural = "explícito"` e uma linha de `[[sementes]]` por semente com
  `lisa` em `bases`

#### Scenario: Pasta já existente
- **WHEN** se executa `busca iniciar wos` e `buscas/wos/` existe
- **THEN** o comando nada grava, sai com USO e nomeia a pasta existente

#### Scenario: Base fora do protocolo
- **WHEN** se executa `busca iniciar lisa` e o protocolo não tem a sigla `lisa`
- **THEN** o comando nada grava, sai com USO e diz que a base precisa primeiro ser
  registrada no protocolo

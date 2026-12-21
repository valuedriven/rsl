# Proposta

## Why

O ERIC exporta no formato MEDLINE (`.nbib`), e o leitor das exportações só reconhece RIS, CSV,
TSV e o texto plano da WoS. Um arquivo `.nbib` sai com zero registros, e `buscas importar`
recusa a execução por divergência de retorno. Isso impede o registro da rodada de 21/12/2026,
cujas 21 exportações do ERIC vieram nesse formato.

## What Changes

- O leitor das exportações passa a ler `.nbib`, extraindo título, resumo, palavras-chave,
  autores, ano, veículo, DOI, identificador da base, idioma e tipo documental.
- O tipo documental do ERIC é levado à forma canônica que os demais leitores usam.
- `buscas importar` aceita `.nbib` como qualquer outra exportação, com a mesma conferência
  do retorno.

Fora de escopo: outros formatos; mudar a recomendação do procedimento do ERIC, que segue
pedindo RIS; aplicar critério de tipo documental no ERIC; a importação da rodada de
21/12/2026, que é passo posterior.

## Capabilities

### New Capabilities

### Modified Capabilities
- `derivacao-das-expressoes`: novo requisito de leitura da exportação MEDLINE do ERIC.

## Impact

`src/rsl/adaptadores/leitores.py` (novo leitor e despacho pela extensão) e o grupo `busca` do
autoteste. Sem nova dependência.

# Proposta

## Why

A postura entre revocação e precisão está implícita e dispersa (CE1, plano §3.3, tabela de
parâmetros), e cada base escreve as suas variantes em prosa livre, com nomes e gatilhos
próprios — "retorno alto demais para a triagem" não tem número. O ajuste da busca não se
reproduz nem se compara entre bases.

## What Changes

- Protocolo: subseção "Objetivos da pesquisa e nível de revocação" em "Fontes de
  informação", antes de "Bases de dados", com a tabela das dimensões A–E, a orientação geral,
  a escada de ajuste comum e a regra de decisão.
- Parâmetro `capacidade_triagem` (inteiro, registros únicos da EB4 na união).
- **BREAKING**: `[prosa] variantes` sai; entram `[[variantes]]` estruturadas, com classe,
  degrau da escada, disparo e forma. O `NOT` é degrau admitido.
- O procedimento gerado ordena as variantes pela escada e acrescenta a regra de medição.
- `busca indicadores` relata o volume da união contra `capacidade_triagem`.

## Capabilities

### New Capabilities

### Modified Capabilities
- `gramatica-do-protocolo`: subseção nova e chave nova na tabela de parâmetros.
- `leitura-do-protocolo`: leitura e validação da orientação, da escada e da capacidade.
- `fonte-do-procedimento`: `[[variantes]]` no lugar de `[prosa] variantes`.
- `geracao-dos-procedimentos`: §6 gerada da escada.
- `relatorio-de-indicadores`: indicador de volume.

## Impact

`src/rsl/gramatica.py`, leitores, `procedimentos.py`, indicadores, autoteste,
`busca iniciar`; os quatro `estrategia.toml`; protocolo; histórico (emenda).

**Fora de escopo**: executar a busca ou qualquer degrau; alterar expressões, strings ou
limiares existentes; mudar as categorias do `adaptador.toml`; decidir ou medir o efeito de
cada variante.

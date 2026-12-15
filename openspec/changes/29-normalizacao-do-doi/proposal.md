## Why

A chave de deduplicação compara o DOI só em caixa baixa, enquanto a junção das sementes, a
recuperação e a anatomia o comparam também sem o prefixo de URL e sem `doi:`. O mesmo estudo,
exportado com DOI prefixado numa base e sem prefixo noutra, conta como dois na deduplicação, nos
indicadores e na amostra de sensibilidade, mas como um na recuperação das sementes.

## What Changes

- A chave de deduplicação passa a usar a normalização única do DOI (caixa baixa, sem
  `https://doi.org/`, `http://dx.doi.org/` nem `doi:`), a mesma das sementes.
- Todos os comandos que usam a chave seguem a regra nova, sem opção por comando.
- O identificador já gravado das execuções não muda: ele não é recalculado.

Fora de escopo: normalizar o DOI gravado nos registros ou no Zotero; mudar a chave por título;
mover a normalização para outro módulo (fica para a change 30).

## Capabilities

### New Capabilities

### Modified Capabilities
- `controle-de-duplicatas`: o DOI normalizado da chave passa a ser definido, com prefixo de URL.

## Impact

`src/rsl/busca/registro.py` (`chave_dedup`); consumidores em `busca/` herdam a regra. Contagens de
duplicatas e indicadores podem mudar se alguma exportação trouxer DOI prefixado.

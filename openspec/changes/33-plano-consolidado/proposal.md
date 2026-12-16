# Proposal

## Why

O plano da revisão está em oito arquivos de `[gestao.plano]`, um por seção. O pesquisador quer
lê-lo e relatá-lo como um documento só, como foi o antigo `docs/plano.md`, sem manter uma
cópia à mão, e com a forma do documento editável num modelo, como a do protocolo.

## What Changes

- `projeto gerar --plano` monta `[relato] plano` (`docs/relato/plano.md`) a partir do modelo
  de `[gestao] modelo_plano`: texto fixo e um marcador por chave de `[gestao.plano]`, que se
  expande no texto do arquivo, sem alteração. Chave sem marcador, marcador repetido ou
  desconhecido reprovam.
- Sem `--gravar`, mostra a diferença e reprova o gravado defasado; com `--gravar`, grava de
  forma atômica depois de reler as fontes e o modelo.
- Nenhum subcomando lê valor de `[relato] plano`.
- `projeto mostrar --gramatica` lista os marcadores do modelo do plano.
- O ensaio entra no guia como conferência, e `projeto validar --tudo` passa a executá-lo.

- No plano gerado, `` `[gestao.plano] <chave>` `` vira o primeiro título do arquivo da chave
  ("2. Escopo"), pela mesma substituição do protocolo; as demais chaves ficam.

Fora de escopo: mudar a redação de qualquer arquivo; escrever caminho configurado no plano.

## Capabilities

### New Capabilities
- `plano-legivel`: o plano consolidado gerado dos arquivos de `[gestao.plano]` e do modelo.

### Modified Capabilities
- `gramatica-do-protocolo`: marcadores do modelo do plano no contrato.

## Impact

`src/rsl/tabela_de_comandos.py` (`projeto gerar`), módulo do gerador, `src/rsl/modelo.py`
(da change 32), `src/rsl/config.py`, `src/rsl/contrato.py`, `config.toml`,
`docs/gestao/modelo_plano.md` (novo), `src/rsl/protocolo_legivel.py` (ensaio e gravação em
ponto único), autoteste, `guia/conferencias_transversais.md`, `guia/catalogo.md`, README.
Depende da change 32.

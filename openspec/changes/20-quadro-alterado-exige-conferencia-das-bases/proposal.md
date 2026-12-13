# Proposal

## Why

Editar o quadro terminológico deixa defasadas as listas da estratégia e os procedimentos das
bases, e `protocolo validar` continua aprovando. Só `buscas validar` acusa a defasagem, mas
nada obriga a rodá-lo depois da edição: no commit `fa5aedf`, `learning` saiu do quadro e
ficou na forma radical do ERIC e nos procedimentos de quatro bases. O defeito é detectado,
mas não impedido.

## What Changes

- Cada procedimento gerado passa a registrar o selo do quadro de que foi gerado: os termos de
  cada faceta, linha e idioma e as contagens de flexão, calculados dos dados lidos, e não do
  texto.
- `protocolo validar`, sem atributo ou com `--termos`, reprova quando o selo atual do quadro
  difere do registrado no procedimento de alguma base. A mensagem nomeia as bases e manda
  rodar `buscas gerar --gravar` e, em seguida, `buscas validar`.
- `buscas validar` reprova o procedimento sem selo ou com selo diferente do atual.

Fora de escopo: regenerar automaticamente na edição do quadro, hook de git, selo de outras
entradas do protocolo (expressões, critérios, sementes) e a centralização dos termos das
bases (change 21).

## Capabilities

### New Capabilities

### Modified Capabilities
- `geracao-dos-procedimentos`: selo do quadro no procedimento; quadro alterado desde a geração
  reprova a validação do protocolo.
- `vigencia-das-execucoes`: a mudança do quadro que não altera a STR deixa defasado só o
  procedimento, pelo selo do quadro.

## Impact

`src/rsl/adaptadores/procedimento.py` e `esquema.py` (aviso do procedimento), `coerencia.py`
(`cmd_validar_protocolo`), autoteste (`--grupo geracao` e `--grupo validacao`), e os quatro
`procedimento.md`, que passam a ter o selo depois de serem regenerados.

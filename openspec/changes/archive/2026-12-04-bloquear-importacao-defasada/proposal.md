# Proposta

## Why

`busca importar` registra uma execução sem conferir se a STR e o procedimento da base estavam
defasados em relação à fonte. Em 2026-12-03, depois de o quadro ser corrigido (B1 da revisão do
projeto), a STR3 e os procedimentos da WoS e da Scopus seguiram com o termo antigo, e nada
impediria importar uma execução feita com eles. Hoje o defeito só aparece depois, como métrica
"defasada". A garantia deve vir por construção.

## What Changes

- `busca importar`, individual e `--lote`, recusa com REPROVADO, antes de acessar o Zotero e
  sem gravar, a execução da base cuja STR difere da gerada do quadro ou cujo procedimento
  gravado difere da geração.
- A recusa nomeia a divergência e o comando que a corrige.
- Casos de autoteste demonstram que a guarda reprova e que deixa passar o caso coerente.

## Fora de escopo

- Sem opção de dispensa: a guarda não tem desvio.
- Problemas do documento alheios à defasagem (relatos, registro da validação) não bloqueiam.
- Não muda `busca sondar` nem as conferências existentes.

## Capabilities

### New Capabilities

### Modified Capabilities
- `registro-das-execucoes`: a importação passa a exigir STR e procedimento da base iguais à geração.

## Impact

`src/rsl/busca/execucao.py` (preparação da importação), autoteste da importação, skill
`executar-busca` (uma frase).

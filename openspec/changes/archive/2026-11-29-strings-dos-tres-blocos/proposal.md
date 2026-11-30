# Proposal

## Why

A STR hoje exclui, por decisão explícita, a linha "Termos sinônimos ou relacionados" do
controle terminológico. O pesquisador decidiu que os três blocos são vocabulário de busca e
que a STR é apenas uma transformação básica do CT, para validação visual, e não uma string
de uso efetivo. A exclusão precisa ser retirada do código, da spec, das skills e do
autoteste, para que a STR volte a representar o quadro inteiro.

## What Changes

- **BREAKING** para quem contava com a linha de sinônimos fora da busca: a STR passa a ser
  a união dos três blocos do CT — "Termo livre", "Descritores correspondentes" e "Termos
  sinônimos ou relacionados" —, nos idiomas do protocolo, na ordem do CT.
- A STR passa a ser declarada como **transformação básica para validação visual**, não como
  string executável. Singularização, variantes de padrão, ordenação operacional e composição
  genérica ficam para a change `engine-e-adaptador`.
- `strings gerar` deixa de ter a exceção que impedia o termo de "Termos sinônimos ou
  relacionados" de entrar; a mensagem e o ensaio passam a tratar os três blocos.
- `documentos conferir` e o autoteste passam a exigir que a STR seja a união dos três
  blocos, sem a reprovação específica de termo de sinônimos posto na STR.
- Skills e documentação deixam de dizer que a linha de sinônimos é só documentação: ela
  passa a ser vocabulário de busca, e acrescentar termo nela muda a STR.

Não faz parte desta change: engine, adaptador, singularização, variantes de padrão,
ordenação operacional, expansão de plural/truncamento/lematização, proveniência com data e
bloqueio entre camadas.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `geracao-das-strings`: a STR é a união dos três blocos do CT, com a linha de sinônimos
  incluída; deixa de existir a exceção que a excluía.
- `leitura-do-protocolo`: a conferência de coerência e o autoteste passam a referir as
  linhas do CT que compõem a STR, sem fixar duas linhas.

## Impact

- Código: `src/rsl/gramatica.py` (`LINHAS_STR`), `src/rsl/geracao.py` (docstring, ordem,
  mensagens e remoção de `fora_da_str` para sinônimos), `src/rsl/coerencia.py` (mensagem e
  quadro de termos), `src/rsl/autoteste/geracao.py` e `src/rsl/autoteste/protocolo.py`.
- Specs: `openspec/specs/geracao-das-strings/spec.md` e
  `openspec/specs/leitura-do-protocolo/spec.md`.
- Skills: `destacar-termos-da-questao`, `gerar-strings-de-busca` e
  `gerar-procedimento-de-busca` (a linha de sinônimos entra na STR).
- Documentos: `README.md` (Precedência) e `docs/procedimentos.md` (passo de geração das
  strings), sem repetir a regra.
- Dados: o protocolo corrente tem as células de sinônimos vazias; não há mudança imediata
  na STR. A cobertura das bases passa a esperar os termos de sinônimos quando eles existirem.
- Change em andamento: a delta de `protocolo-busca-cinco-colunas` já foi ajustada para não
  fixar duas linhas; esta change atualiza a regra de `geracao-das-strings`.

# Tasks

## 1. Importação da execução de retorno zero

- [ ] 1.1 Guarda de argumentos e manifesto. ARQUIVO individual e `arquivo` de manifesto passam a ser dispensados só com retorno zero; sem eles e com retorno positivo, a saída é USO. Ajuda (`-h`) e sinopse mostram ARQUIVO opcional. Verificação: casos do autoteste "sem arquivo e retorno positivo" (individual e lote), cada um falhando com a guarda desligada.
- [ ] 1.2 `prepara` e importação da vazia. Sem arquivo e com retorno zero, valem regs vazios, `registros_lidos` 0 e o identificador calculado com o texto no lugar das chaves (design, decisão 4). A guarda de defasagem e a exigência de texto continuam valendo. A importação grava a entrada com `colecao_zotero` vazio, sem cliente do Zotero e sem cache; no lote, a entrada vazia não abre cliente. Arquivo sem registro legível continua DADOS. Verificação: autoteste com cliente falso que reprova qualquer chamada. Casos: vazia registrada sem chamada ao cliente; duas vazias da mesma expressão e data e hora com textos diferentes registradas com identificadores distintos (falha com o texto fora do identificador); arquivo vazio com `--retorno 0` sai DADOS; identificador de execução com registros inalterado.

## 2. Leitura da execução vazia

- [ ] 2.1 `registros_da_consulta(c)` em `registro.py`, devolvendo `[]` para `registros_lidos` 0 sem tocar o disco. `coleta` e `registros_da_expressao` passam a usá-la. Verificação: `grep` sem `le_arquivo(exige_exportacao(` fora dela; autoteste com uma execução vazia da executada sem cache, em que `busca derivar`, a aderência, a fidelidade registrada, a sensibilidade e os indicadores não saem DADOS e as contagens listam a execução com zero; o caso falha com o atalho desligado.
- [ ] 2.2 `deduplicar` e `obter`. A deduplicação não abre coleção da consulta vazia; `obter` da vazia sai OK, informando a ausência de exportação, sem criar cliente. Verificação: casos do autoteste com cliente falso que reprova qualquer chamada.
- [ ] 2.3 `dados.py`. `colecao_zotero` vazio é aceito só com `registros_lidos` 0, na conferência do registro e na detecção de pendências. Verificação: casos "coleção vazia em execução com registros" (reprova) e "coleção vazia em execução de retorno zero" (aceita); `python3 -m rsl dados conferir` sem reprovação no registro real.

## 3. Documentação e fechamento

- [ ] 3.1 Skill `executar-busca` (uma frase: consulta com retorno zero se registra com `--retorno 0`, sem arquivo e com `--texto`) e `docs/procedimentos.md` (sinopse de `busca importar` e campos do manifesto). Verificação: `python3 -m rsl catalogo gerar` e `documentos conferir` sem reprovação.
- [ ] 3.2 `python3 -m rsl projeto autoteste` sem falha nova e `openspec validate registrar-execucao-sem-registros --strict` sem erro.

## Workflow follow-up

- Registrar a consulta 4d da EB4 na ERIC (retorno 0, com o texto da consulta 4d) e fechar a PD48.
- Sincronizar o delta em `openspec/specs/registro-das-execucoes/spec.md` e arquivar a change.

# Design

## Context

O registro de uma execução pressupõe exportação com registros em cinco pontos:
- `prepara` recusa arquivo sem registro legível;
- `importa_preparada` cria a coleção e grava o cache;
- os leitores das análises chamam `exige_exportacao`, que sai com DADOS sem cache. Isso
  vale para `coleta` (derivação, contagens, aderência, indicadores) e para
  `registros_da_expressao` (fidelidade da execução registrada, sensibilidade, simulação);
- `deduplicar` abre a coleção de cada execução do corpus;
- `dados conferir` e `projeto pendencias` reprovam execução sem `colecao_zotero`.

A execução de retorno zero precisa passar pelos cinco sem cache e sem coleção.

## Goals / Non-Goals

**Goals:** um único predicado decide que a execução é vazia (`registros_lidos` igual a zero),
e todo leitor passa por um único ponto que devolve zero registros para ela.

**Non-Goals:** nenhuma marca nova no registro (nem `status`, nem campo `vazia`); nenhuma
mudança no cálculo do identificador das execuções com registros.

## Decisions

1. **Vazia é `registros_lidos == 0`, sem campo novo.** O esquema fechado do registro não ganha
   chave. Alternativa recusada: `status = "vazia"`, que misturaria a conferência do retorno
   com a natureza da execução e exigiria tratar o status em todo filtro de `STATUS_VALIDOS`.

2. **Ausência de ARQUIVO só com `--retorno 0`.** A guarda de argumentos aceita a falta de
   ARQUIVO apenas quando o retorno é zero, e o mesmo vale para `arquivo` no manifesto. Arquivo
   vazio continua DADOS, porque pode ser falha de exportação, e não retorno zero. Alternativa
   recusada: aceitar arquivo vazio com `--retorno 0`. Isso deixaria passar, sem aviso, a
   exportação que falhou numa consulta com resultados.

3. **Leitura num único ponto.** `registros_da_consulta(c)` devolve `[]` para a consulta vazia
   e lê o cache nas demais. `coleta` e `registros_da_expressao` passam a usá-la, e
   `exige_exportacao` deixa de ser chamada diretamente pelos leitores. É garantia por
   construção: nenhum leitor novo pode esquecer o caso vazio.

4. **Identificador com o texto quando não há registros.** Sem registros, o identificador
   seria só sigla, expressão e data e hora, e duas consultas vazias da mesma expressão, na
   mesma rodada, colidiriam. Para a execução vazia, o texto submetido entra no lugar da lista
   de chaves. As execuções com registros mantêm a função atual, e o identificador das
   execuções já registradas não muda.

5. **Deduplicação e reobtenção pulam a vazia.** `_entradas` não abre coleção para a consulta
   vazia, e `obter` sai com OK antes de criar o cliente do Zotero.

6. **Guarda de defasagem e exigência de texto mantidas.** Na base com várias consultas por
   expressão, o texto vigente não se resolve e `--texto` continua necessário, como na
   importação com arquivo.

## Risks / Trade-offs

- [Retorno zero declarado por engano numa consulta com resultados] → O importador não tem
  como conferir o zero contra arquivo. A declaração explícita sem ARQUIVO é o freio, e o
  julgamento do zero continua sendo regra do procedimento.
- [Conflito com `recorte-temporal-local`, que altera os mesmos leitores] → Quem for aplicada
  depois faz o recorte local dentro de `registros_da_consulta`, onde a lista vazia passa sem
  efeito.

# Tasks

## 1. Destino `local`

- [x] 1.1 `gramatica.py`: `local` em `DESTINOS` e em `DESTINO_TEXTO` ("**Localmente**, pelo ano do registro exportado"); `documentos gramatica` lista o novo valor. Verificação: `documentos gramatica` mostra o domínio com `local`.
- [x] 1.2 Leitura da fonte: `local` só em critério da dimensão `dimensao_recorte`; nos demais reprova nomeando o critério. Verificação: casos do autoteste da fonte (aceita CE1/CE2; reprova CE3), cada um falhando com a restrição desligada.

## 2. Recorte nos leitores

- [x] 2.1 `Busca.bases_recorte_local` e `registro.recorta_local(b, sigla, regs)` com `ano_de` e a janela do protocolo; sem ano, mantido. Verificação: coberta pelo grupo 3.
- [x] 2.2 `coleta` e `registros_da_expressao` recebem `b` e aplicam o recorte local por consulta da base que o declara, depois da conferência de `registros_lidos`; atualizar todos os chamadores (derivação, aderência, fidelidade, sensibilidade, simulação, anatomia, indicadores). Verificação: `grep` sem chamada sem `b`; `projeto autoteste` sem falha nova.
- [x] 2.3 Fidelidade com ARQUIVO: o arquivo dado passa pelo recorte local da base. Verificação: caso do grupo 3.
- [x] 2.4 `busca derivar`: relato "retirados pelo recorte local" por base, separado da conferência do recorte; contagens com o bruto, os retirados e os que seguem. Verificação: caso do grupo 3 com ERIC local e WoS com filtro.

## 3. Prova

- [x] 3.1 Autoteste com exportações sintéticas de uma base de recorte local e de uma com filtro: registro fora do intervalo retirado na derivação, na aderência, na fidelidade (registrada e com ARQUIVO), na sensibilidade, na simulação e nos indicadores; registro sem ano mantido; base com filtro intocada e com a conferência do recorte como antes. Cada caso demonstrado com o recorte local desligado (o caso passa a falhar). `projeto autoteste` sem falha.

## 4. Fonte da ERIC e documentação

- [x] 4.1 `buscas/eric/estrategia.toml`: CE1/CE2 com `destino = "local"` e `como` sem filtro de data; `como_executar` sem o passo do filtro de data, com o retorno anotado sem filtro e a importação com `--sem-filtro`; `busca gerar eric --gravar`. Verificação: `documentos conferir` sem reprovação; §2 do procedimento mostra o recorte local e §6 usa `--sem-filtro`.
- [x] 4.2 Skills `adaptar-base` (o destino `local` e quando cabe) e `executar-busca` (base de recorte local executa sem filtro de data, importada com `--sem-filtro`). Verificação: `catalogo gerar` sem reprovação.
- [x] 4.3 `dados conferir` e `openspec validate recorte-temporal-local --strict` sem reprovação.

## 5. Execução sem filtro

- [x] 5.1 `busca importar`: `--sem-filtro`, exclusiva de `--filtro`, grava `filtros` vazio; manifesto aceita `sem_filtro = true`; `dados conferir` aceita `filtros` vazio; ajuda atualizada. Verificação: autoteste do registro e do manifesto, com o caso de recusa e o de `dados conferir`.
- [x] 5.2 Autoteste do registro e do manifesto: `--sem-filtro` grava e `dados conferir` aceita; `--sem-filtro` com `--filtro` reprova; manifesto com `filtros` vazio sem `sem_filtro` reprova; manifesto com `sem_filtro = true` importa. Verificação: `projeto autoteste` sem falha.

## Workflow follow-up

- Depois do apply: atualizar a PD47 (resta executar a EB4 e a EB5 da ERIC) e seguir a skill `executar-busca`.

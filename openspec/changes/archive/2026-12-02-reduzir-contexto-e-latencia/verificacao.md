# Verificação de integração

Evidência da tarefa 6.1: os comandos do projeto devolvem os mesmos códigos de saída do estado
anterior, com as mesmas causas. A medição de custo e latência (linha de base e comparação)
ficou na change `medir-uso-depois-do-ajuste`.

## Como foi comparado

O estado anterior foi medido num worktree de `f53b49d`, com `tmp/execucoes`,
`tmp/linha_de_base`, `tmp/metadados` e `tmp/zotero_sementes.json` copiados. Sem esses dados o
autoteste acusa exportação ausente e 25 casos não executados — um primeiro ensaio nessas
condições deu exit 1 e foi **descartado como comparação**, porque o ambiente não era o mesmo.

| Comando | Antes (`f53b49d`) | Depois | Mesma causa |
| --- | --- | --- | --- |
| `projeto autoteste` | 6 PARCIAL — 1.530 casos ok, 2 não executados | 6 PARCIAL — 1.530 ok, 2 não executados | Sim: os 2 dependem de proposta de padronização no quadro |
| `documentos conferir` | 4 PROTOCOLO_ILEGIVEL | 4 PROTOCOLO_ILEGIVEL | Sim: ERIC (SD10) e BRAPCI (SD2–SD4) sem medição — PD10/PD44 |
| `dados conferir` | 4 PROTOCOLO_ILEGIVEL | 4 PROTOCOLO_ILEGIVEL | Sim, os mesmos dois problemas |
| `catalogo gerar` | 0 | 0 | — |

Nenhuma falha nova: os códigos e as causas são os mesmos do estado anterior. As reprovações
são do estado do projeto (capacidades de ERIC e BRAPCI ainda sem sondagem registrada), não da
mudança.

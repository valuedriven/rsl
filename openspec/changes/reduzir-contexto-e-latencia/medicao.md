# Medição de uso e latência

Consulta repetível para a tarefa 6.2 e para a comparação da 6.3. O número é calculado pelo
script, nunca transcrito de conversa.

## Fonte e recorte

- Fonte: `~/.local/share/opencode/opencode.db`, aberta em modo somente leitura.
- Projeto: `28279107ce036208d196dc8683e717f1e7e6a25b` (pasta deste repositório).
- Recorte: sessões criadas **antes** do instante de corte formam a linha de base; as criadas
  depois formam o período da mudança. O corte da linha de base é `2026-12-02T12:00Z`
  (`1796215200000` ms), quando o `opencode.jsonc` passou a valer.
- Passo de modelo: mensagem de tipo `assistant` em `session_message`; tokens e tempos vêm do
  `data` dela. Saída de ferramenta: `content` das partes de tipo `tool`.

## Como repetir

```bash
python3 openspec/changes/reduzir-contexto-e-latencia/medicao.py            # tudo
python3 openspec/changes/reduzir-contexto-e-latencia/medicao.py 1796215200000  # até o corte
```

Na comparação da 6.3, rodar sem argumento e comparar com a tabela abaixo; se quiser separar
os dois períodos, rodar com o corte e subtrair.

## Linha de base (sessões criadas até 2026-12-02T12:00Z)

| Medida | Valor |
| --- | ---: |
| Sessões | 73 |
| Mensagens do usuário | 215 |
| Passos de modelo | 7.703 |
| Tokens de entrada | 23.537.785 |
| Cache lido | 1.213.982.848 |
| Tokens de saída | 2.477.669 |
| Tokens de raciocínio | 3.731.632 |
| Tokens por passo | 160.654 |
| Passos por mensagem | 35,8 |
| TTFT mediano | 3,10 s |
| Latência total mediana | 7,83 s |
| Latência total p90 | 31,18 s |
| Passos com contexto acima de 200k | 2.380 |
| Passos acima de 60 s | 314 |
| Passos acima de 120 s | 117 |
| Saída de ferramenta | 17,60 MB em 6.250 chamadas |
| Leituras de arquivo (truncadas) | 753 (311) |
| `projeto autoteste`: execuções | 195 |
| `projeto autoteste`: tempo | 239,5 min |

A revisão exploratória citou 7.574 passos e 182 execuções de autoteste; a diferença é de
recorte e de regex, não de comportamento. **A linha de base válida é esta**, porque sai do
script e se repete.

Critério de aceite da 6.3: passos por mensagem e tokens por passo caem ao menos 20%, o p90 de
latência cai ao menos 25% e nenhuma sessão nova falha por configuração.

## Verificação de integração (tarefa 6.1)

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

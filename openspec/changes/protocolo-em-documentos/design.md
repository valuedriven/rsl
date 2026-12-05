# Design

## Context

O esquema da configuração (`ESQUEMA` em `config.py`) é plano: seção → chaves, e a raiz é a
seção `""`. A validação percorre esse esquema em um nível e reprova chave desconhecida. A
conferência de documento ausente (`coerencia.problemas_documentos`) percorre
`ESQUEMA["documentos"]`, pulando os padrões com marcador. Ela roda dentro de
`documentos validar`, que lê o protocolo antes. `config.carrega` recusa com CONFIGURACAO o
protocolo apontado inexistente.

## Goals / Non-Goals

**Goals:** subseção `[documentos.protocolo]` no esquema; toda folha de `[documentos]` sob
uma das duas conferências de arquivo ausente, por construção.

**Non-Goals:** esquema genérico de profundidade arbitrária; outras subseções.

## Decisions

1. **Subseção no esquema.** `ESQUEMA["documentos"]` passa a admitir uma entrada aninhada
   `protocolo: ("busca", "analise")`, e a validação de chaves faltantes e desconhecidas
   desce um nível nessa seção. A raiz fica sem chaves (`""` vazio). Alternativa descartada:
   chaves com ponto (`"protocolo.busca"`) numa tupla plana — exigiria tratamento especial
   na reprovação de chave desconhecida, que compara nomes de primeiro nível.

2. **Uma lista de documentos, duas conferências.** Uma função de `config` devolve as folhas
   de `[documentos]` (chave completa), derivadas do esquema, sem os padrões de
   `MARCADORES`. `carrega` confere `documentos.protocolo.busca`; `problemas_documentos`
   confere as demais. Ambas usam a mesma forma de mensagem (chave e caminho). Assim uma
   chave nova no esquema entra na conferência sem edição dela, e nenhuma fica fora.
   Alternativa descartada: incluir `busca` também em `documentos validar` — o caso nunca
   seria alcançado (a carga recusa antes), e verificação inalcançável não protege nada.
   Alternativa descartada: tirar a recusa da carga e deixar o protocolo ausente cair em
   PROTOCOLO_ILEGIVEL — mudaria o código de saída de todos os subcomandos.

3. **Chaves antigas em `RETIRADAS`.** `protocolo` (raiz) e `documentos.protocolo_analise`,
   cada uma com mensagem "renomeá-la para `[documentos.protocolo] …`, mantendo o valor". A
   verificação de `RETIRADAS` roda antes da de esquema, e por isso a mensagem específica
   prevalece sobre "chave desconhecida". Não há conflito de nome: a retirada de raiz é
   `protocolo`, e a nova é `documentos.protocolo`.

4. **Autoteste derivado do esquema.** O caso de documento ausente itera a função da decisão
   2 e prova, para cada folha, a recusa no ponto certo (carga para `busca`, `documentos
   validar` para as demais), mais o controle com a conferência desligada. O estado mínimo
   (W3 em `autoteste/avaliacao.py`) mantém `busca` presente e torna ausentes as demais
   folhas, inclusive `analise`.

## Risks / Trade-offs

- [`config.toml` de ensaio via `RSL_CONFIG` passa a reprovar] → mensagem de `RETIRADAS`
  diz a correção exata.
- [Texto de outros documentos cita os nomes antigos] → varredura por `protocolo_analise` e
  "chave `protocolo`" fora de `openspec/changes/archive/`, skills incluídas, na última
  tarefa.

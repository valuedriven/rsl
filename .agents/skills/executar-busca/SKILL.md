---
name: executar-busca
description: "Executa as expressões de busca nas bases (M3/E2, passos 6 e 7 do fluxo de busca) — Web of Science, Scopus, ERIC e BRAPCI — sob as regras de segurança do acesso institucional federado, confere a exportação, importa cada execução (`busca importar`) e planeja a deduplicação (`busca deduplicar`). Use quando o pesquisador for executar busca numa base, reportar contagens de execução, anexar ou importar exportação, recompor o cache de uma execução, deduplicar as coleções de execução, ou tratar de acesso CAFe e registro de execução."
---

# Executar a busca e importar os resultados

Esta skill cobre os passos 6 e 7 do fluxo de busca: a execução pelo pesquisador e a
importação dos resultados. Os indicadores que se calculam depois (passo 8) são de
`avaliar-busca`.

## REGRAS DE SEGURANÇA — antes de tudo

Violar qualquer uma pode suspender o acesso de **toda a instituição**, não só o do
pesquisador. Não há exceção, não há urgência que justifique.

- **Nunca** pedir, ler, armazenar, digitar, repetir ou inferir a senha CAFe/UFMG/PUC/CAPES.
  A autenticação federada é feita **pelo pesquisador, no navegador dele**. Um agente não
  autentica em nome dele, nem "só para testar".
- **Nenhuma requisição em paralelo.** Nenhum rastejamento. **Nenhuma nova tentativa
  automática** depois de erro.
- **Parada imediata e completa** diante de captcha, aviso de atividade atípica, bloqueio ou
  limite excedido. Parar, relatar ao pesquisador, **não** tentar outra rota, outro IP, outra
  base ou outro horário.
- A sessão CAFe **não** autentica chamadas de API: a da Scopus exige IP institucional ou
  `insttoken`, a da Web of Science exige licença contratada. A rota padrão é busca e
  exportação feitas pelo pesquisador na interface.
- Chave de API, havendo, só a emitida em nome do pesquisador, em `.env` no `.gitignore`,
  **nunca impressa** — em log, só os quatro últimos caracteres.

## O que executar

As expressões vivem nos procedimentos de busca, um por base, no `procedimento.md` da pasta
da base (`[documentos] buscas`, `buscas/<sigla>/procedimento.md`), §4; as instruções de
execução, exportação e registro, na §6. **Nunca ditar uma expressão de memória nem
reescrevê-la na conversa.** Se o procedimento de busca estiver defasado, corrigir a fonte (os
arquivos editáveis da pasta da base) e regenerar; só a mudança que altere a recuperação é
emenda e vai ao histórico. Base cujo procedimento não se gera por capacidade sem lastro não
se executa até a sondagem que a sustenta ter resultado.

Só **EB4** é busca definitiva nas bases. EB1 tem a pertinência calculada localmente sobre os
registros exportados; EB2 e EB3 vão à base apenas no teste de fidelidade da derivação; e
**EB5** roda uma única vez como sonda de sensibilidade, fora do corpus.

## Antes da primeira execução numa base

**Sondagem de sintaxe obrigatória.** Nunca supor que a base aceita o que a documentação
diz: as sondagens do roteiro da base se executam e se registram antes da primeira execução —
`sondar-base`.

## Ao receber as contagens

1. **Anotar como vieram**, sem arredondar e sem reordenar, com base, data, edição da
   base e o texto efectivamente submetido.

2. **Incoerência não se explica por hipótese.** Perguntar ao pesquisador o que foi
   submetido, com o texto da consulta. Hipóteses operacionais inventadas custaram uma
   rodada inteira; quatro respostas dele eliminaram todas.

3. **Nunca afirmar o que uma execução não pode ter feito.** Um argumento de teoria dos
   conjuntos vale sob a premissa, não medida, de que o motor aplica o operador como
   documentado. Já foi preciso retratar exactamente isso.

A conferência das contagens entre si — contenção, fidelidade da derivação, cobertura
de campo — é de `avaliar-busca`, e **não dispensa esta anotação**: ela é o
insumo daquela.

## Exportação

Exportar em RIS ou CSV, com todos os campos que a base oferecer. Onde houver API pública de
exportação, preferi-la à exportação pela interface, conferindo os parâmetros na documentação
vigente e registrando-os. Conferir que a exportação traz o que se espera **antes** de a tratar
como corpus:

- **o filtro de ano confere-se no RETORNO, não na consulta.** Uma exportação da
  Scopus trouxe 8 registros de 2027 sob filtro que se supunha fechado.
- **a contagem da exportação bate com a contagem da tela?** Não batendo, há teto de
  retorno — a BRAPCI tem 1.000 — ou a exportação foi parcial.

O que vem depois não é desta skill:

| Tarefa | Skill |
| --- | --- |
| critérios de duplicata e controle das duplicatas entre bases | `controlar-duplicatas` |
| medir recall contra o conjunto-semente | `avaliar-busca` |
| coerência entre expressões, fidelidade, cobertura de campo | `avaliar-busca` |

## Importar e registrar

Contagens, data, base, texto efetivamente submetido, filtros e exportação vão para
`data/consulta_bases.json`, na base e na execução correspondentes. A edição da base não entra
no registro de cada execução: quando o relato exigir reprodução exata, ela se anota nas
contagens da busca. O comando
`busca importar` confere o retorno declarado contra o arquivo, importa os registros para a
coleção da execução no Zotero e grava o cache da exportação original em `[dados] execucoes`.
`--retorno` e ao menos um `--filtro CHAVE=VALOR` são obrigatórios; `--texto` registra o texto
submetido quando difere do vigente na fonte da base. Se o cache se perder, `busca obter`
recompõe a partir da coleção e dos itens movidos pela deduplicação.

**Deduplicação das coleções de execução.** `busca deduplicar` planeja, sem mover nem gravar;
com `--gravar`, move as duplicatas para a subcoleção `duplicatas` e grava as contagens. O
`--gravar` altera o Zotero: só depois de o pesquisador conferir o plano e de consultadas as
pendências do projeto (`projeto pendencias`), que podem impedi-lo. O critério de duplicata é
de `controlar-duplicatas`.

Troca de vínculo institucional vai para as **contagens da busca**, por poder alterar o que a
base entrega. Os procedimentos de busca (`procedimento.md` da pasta de cada base) são operacionais: carregam a sintaxe
verificada, as strings, as expressões, a forma de execução e as variantes vigentes — sem
registro, estado, histórico nem justificativa de decisão.

Medida nova que entre em documento é **calculada a partir dos dados**, nunca transcrita da
conversa — ver `AGENTS.md` §7. Retenção de proximidade medida em par mínimo é **limite inferior**:
11,0% na sonda contra 15,4% e 18,1% nas facetas completas.

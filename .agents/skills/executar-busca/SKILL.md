---
name: executar-busca
description: "Executa as expressões nas bases (passos 6 e 7) sob as regras de acesso institucional, confere e importa a exportação e planeja a deduplicação. Use ao executar busca, importar exportação ou registrar execução."
---

# Executar a busca e importar os resultados

Esta skill cobre os passos 6 e 7 do fluxo de busca: a execução pelo pesquisador e a
importação dos resultados. Os indicadores que se calculam depois (passo 8) são de
`avaliar-busca`.

## Regras de segurança

Valem as do `AGENTS.md` §9, sem exceção: violá-las pode suspender o acesso de **toda a
instituição**. A via de acesso de cada base — CAPES com autenticação federada CAFe pelo
vínculo com a UFMG ou a PUC Minas; ERIC e BRAPCI livres — está no protocolo, §Fontes de
informação. A autenticação federada é feita pelo pesquisador, no navegador dele.

## O que executar

As expressões vivem nos procedimentos de busca, um por base, no `procedimento.md` da pasta
da base (`[execucao] buscas`, `procedimento.md` da pasta da base (`[execucao] buscas`)), §4; as instruções de
execução, exportação e registro, na §6. **Nunca ditar uma expressão de memória nem
reescrevê-la na conversa.** Se o procedimento de busca estiver defasado, corrigir a fonte (os
arquivos editáveis da pasta da base) e regenerar; só a mudança que altere a recuperação é
emenda e vai à mensagem do commit. Base cujo procedimento não se gera por capacidade sem lastro não
se executa até a sondagem que a sustenta ter resultado.

Só **EB4** é busca definitiva nas bases. EB1 tem a pertinência calculada localmente sobre os
registros exportados; EB2 e EB3 vão à base apenas no teste de fidelidade da derivação; e
**EB5** roda uma única vez como expressão de controle de sensibilidade, fora do corpus.

**Recorte local.** A base cujo procedimento declara o critério de intervalo temporal com
`destino = "local"` executa a consulta e a página **sem filtro de data**: o recorte se aplica
sobre a exportação, pelo ano do registro, antes da derivação e das conferências. Por isso a
importação usa `--sem-filtro` e o retorno da base é anotado sem filtro; a conferência do
recorte não espera zero nela, porque o registro anterior ao intervalo é retirado pelo leitor
e relatado à parte.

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

Exportar em RIS ou CSV, com todos os campos que a base oferecer; o leitor também aceita o texto
plano da WoS (`.txt`) e o MEDLINE do ERIC (`.nbib`). Onde houver API pública de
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

## Cópia conferida e `--rebaixar`

As coleções das execuções e a coleção de sementes são a fonte dos dados: a cópia em
`[temporarios] execucoes` e `[temporarios] zotero` é cache de leitura, com marcador `.versao.json`. Antes
de ler, os subcomandos de análise conferem a cópia contra a coleção viva em dois níveis — a
versão da biblioteca e o mapa de versões da coleção — e só baixam o que mudou; mudança em
outra coleção não baixa a cópia. `--rebaixar` baixa de novo mesmo com a cópia atualizada. Se a
coleção mudar a contagem em relação a `registros_lidos`, a conferência para com DADOS e não
aceita a cópia nova em silêncio: investigar antes de prosseguir.

`corpus complementar` completa no item do Zotero o resumo, as palavras-chave e o idioma vazios,
com fonte externa só para o campo vazio (OpenAlex; Crossref só para o resumo) e proveniência
no `Extra`. Sem `--gravar`, imprime o plano sem consultar fonte externa nem gravar; com
`--gravar`, guarda o ponto de restauração e grava com controle de versão. O item com qualquer
etiqueta não recebe as palavras-chave da OpenAlex.

## Importar e registrar

Contagens, data, base, texto efetivamente submetido, filtros e exportação vão para o
`execucoes.toml` da pasta da base (TOML, `[[execucoes]]`, com a consulta gravada como foi
submetida, sem escape de aspas), na execução correspondente. A edição da base não entra
no registro de cada execução: quando o relato exigir reprodução exata, ela se anota nas
contagens da busca. O comando
`buscas importar` confere o retorno declarado contra o arquivo, importa os registros para a
coleção da execução no Zotero e grava o cache com a cópia baixada da coleção, conferindo
`registros_lidos`.
`--retorno` e ao menos um `--filtro CAMPO=VALOR` — ou `--sem-filtro`, quando a base se
executa sem filtro — são obrigatórios; `--texto` registra o texto
submetido quando difere do vigente na fonte da base. Consulta com retorno zero se registra
com `--retorno 0`, sem ARQUIVO e com `--texto`; a execução fica com `registros_lidos` zero,
sem coleção no Zotero e sem cache, e as análises a leem como zero registros. Se o cache se
perder, `buscas obter` recompõe a partir da coleção e dos itens movidos pela deduplicação. A
importação recusa, antes do Zotero e sem gravar, a execução cuja STR do protocolo ou cujo
procedimento da base esteja defasado em relação à geração; a correção é regenerar a fonte
(`termos validar --gravar` para a STR, `buscas gerar --base <sigla> --gravar` para o procedimento).

**Rodada inteira por manifesto.** Exportadas as execuções de uma rodada, anota-se cada uma
num manifesto TOML (uma `[[execucoes]]` por exportação, com `base`, `expressao`, `arquivo`,
`retorno`, `data_hora` e `filtros`, e `texto` e `justificar` quando couber), no momento da
exportação, com o retorno que a base exibiu e a data e hora da consulta, não as do registro.
`buscas importar --lote <manifesto>` confere todas as entradas antes de tocar o Zotero — uma
recusa (arquivo ausente, retorno divergente sem justificativa) impede todas — e importa uma
por vez, sem paralelismo. Na falha do Zotero para sem nova tentativa (regra de segurança) e
lista as que faltam; repetir o mesmo manifesto depois retoma, pulando as já registradas pelo
identificador calculado. Retorno divergente se justifica no manifesto, entrada a entrada,
nunca afrouxando a conferência.

**Deduplicação das coleções de execução.** `corpus deduplicar` planeja, sem mover nem gravar;
com `--gravar`, move as duplicatas para a subcoleção `duplicatas` e grava as contagens. O
`--gravar` altera o Zotero: só depois de o pesquisador conferir o plano e de consultadas as
pendências do projeto (`projeto mostrar --pendencias`), que podem impedi-lo. O critério de duplicata é
de `controlar-duplicatas`.

Troca de vínculo institucional vai para as **contagens da busca**, por poder alterar o que a
base entrega. Os procedimentos de busca (`procedimento.md` da pasta de cada base) são operacionais: carregam a sintaxe
verificada, as strings, as expressões, a forma de execução e as variantes vigentes — sem
registro, estado, histórico nem justificativa de decisão.

Medida nova que entre em documento é **calculada a partir dos dados**, nunca transcrita da
conversa — ver `AGENTS.md` §7. Retenção de proximidade medida em par mínimo é **limite inferior**:
11,0% na expressão de controle contra 15,4% e 18,1% nas facetas completas.

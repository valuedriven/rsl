# Design

## Context

`[guia] conferencias` tem a tabela das conferências transversais (comando · quando executar
· o que relata), e `catalogo.py` já lê a primeira coluna como citações conferidas contra o
parser (`le_guia`, `transversais`). A spec `interface-de-comando`, em "Repartição das
conferências", proíbe os agregados `documentos validar` e `dados validar`. Medido em
2026-12-15 no projeto real com `--copia`: as dez citações de leitura, fora o autoteste,
somam cerca de 15 s; o autoteste, cerca de 117 s. Sem `--copia`, com o Zotero fechado, as que
leem as sementes terminam FONTE_EXTERNA.

## Goals / Non-Goals

**Goals:** uma chamada que rode o que o guia declara; um relato que leve de cada reprovação
ao comando que a conserta; a lista mantida num lugar só.

**Non-Goals:** mover ou reescrever regra de conferência; executar conserto; esconder relato de
conferência reprovada.

## Decisions

**1. A lista vem do guia, numa coluna nova, e não do código.** A skill diz que os comandos
"estão no guia e mudam com o projeto". Uma lista em código seria a mesma informação em dois
lugares. Com a coluna, toda linha nova do guia precisa ser classificada: `projeto gerar
--catalogo` reprova a linha sem classificação, e é a mesma conferência que já pega citação
inexistente. A alternativa (lista em código mais uma conferência de paridade com o guia)
manteria dois lugares, só que conferidos.

**2. É orquestrador, não agregado de regras.** `--tudo` não tem conferência própria: executa
as citações e repassa o que elas relatam. Cada regra continua no comando do componente que
ela pode reprovar, como exige "Repartição das conferências". Por isso o nome é atributo de
`projeto validar`, e não volta `documentos validar`.

**3. Execução por subprocesso** (`sys.executable -m rsl <citação>`, mesma raiz e mesmo
ambiente), em sequência e sem nova tentativa (AGENTS.md §9). Isso isola o estado em memória e
os caches de cada comando, captura a saída sem depender de que cada handler aceite um destino
e não deixa a falha de uma citação derrubar as demais. O custo do processo é desprezível
diante do autoteste. A alternativa em processo exigiria redirecionar stdout e stderr
de handlers que imprimem direto e aninhar `em_json`. O executor é uma função injetável
`(citação) → (código, saída, segundos)`, e o autoteste a substitui por executores de código
fixo.

**4. O conserto vem de duas fontes fechadas.** (a) Do guia: as linhas cuja coluna "Quando
executar" cita, em crase, a citação reprovada (por exemplo, `termos padronizar` e
`expressoes gerar` a partir de `termos validar`), lidas pelo mesmo `citacao()` do catálogo.
(b) Do código de saída: uma tabela fechada `Saida → orientação` (FONTE_EXTERNA: a mensagem
nomeia a fonte, e com o Zotero, abri-lo com o acesso local ou repetir com `--copia`, nunca
repetir automaticamente; PROTOCOLO_ILEGIVEL: `projeto mostrar --gramatica`; CONFIGURACAO:
`projeto validar --configuracao`; DADOS: o arquivo nomeado; REPROVADO: a orientação da
própria saída; PARCIAL: os casos não executados). Um código sem entrada reprova na montagem,
como em `achados.ORIENTACAO`. A orientação por tipo de achado continua na saída de cada
comando (`→ …`), que se repassa integral.

**5. `--sem-autoteste` termina PARCIAL.** Conferência não executada não é conferência
aprovada (skill, §2). PARCIAL já significa "sem falha, com caso não executado".

**6. `--copia` e `--json` se repassam pelo parser.** A citação recebe `--copia` ou `--json`
só se o caminho a aceitar (`catalogo.Entradas.comandos`). Com `--json`, a saída de cada
citação que o aceita entra como documento. Sem isso, entra como texto.

**7. Classificação inicial proposta** (o pesquisador pode trocar no guia; a classificação é
dele):

| Linha | Valor |
| --- | --- |
| `protocolo validar`, `buscas validar`, `corpus validar`, `projeto avaliar` | conferência |
| `projeto validar --configuracao`, `--dependencias`, `--autoteste`, `projeto gerar --catalogo` | conferência |
| `termos validar --sem-consulta` (linha nova) | conferência |
| `projeto mostrar --falhas` (linha nova), `projeto atualizar` | leitura |
| `projeto mostrar` | não — panorama inteiro; o que exige ação sai em `--falhas` |
| `projeto mostrar --pendencias` | não — contidas em `projeto mostrar --falhas` |
| `projeto mostrar --gramatica`, `--configuracao` | não — consulta de contrato ou parâmetro, não confere |
| `projeto mostrar --dependencias` | não — exige `--componente` |
| `expressoes gerar`, `termos padronizar`, `termos validar --versao` | não — conserto apontado por `termos validar` |
| `termos buscar`, `termos sugerir` | não — consulta fonte externa |
| `projeto validar --tudo` (linha nova) | não — é a própria validação agregada |

`termos validar` entra como linha porque várias linhas o citam em "Quando executar", mas ele
mesmo não tinha linha. `projeto mostrar --falhas` entra como linha própria para que a leitura
rode a vista que só traz o que exige ação.

**8. `termos validar` roda sem rede.** Com célula pendente de idioma, `termos validar`
consulta o TemaTres (`termos/validacao.py`, `coleta_das_celulas`), e a revisão não acessa
fonte externa (skill `revisar-projeto`, regra 3; AGENTS.md §9). A opção `--sem-consulta` pula
só essa coleta: a célula continua listada como pendente, com a remissão a `termos sugerir`, e
as demais verificações não mudam. Ela não se combina com `--gravar` nem com `--versao`, que
dependem da consulta. Alternativas descartadas pelo pesquisador: deixar `termos validar` fora
do agregado, ou executá-lo com rede.

**9. O conserto casa pelo caminho e pelo atributo.** A linha que, em "Quando executar", cita
`termos validar` casa com a citação executada `termos validar --sem-consulta`, porque
`--sem-consulta` não é atributo. `termos validar --versao` não casaria, porque `--versao` é
atributo e escolhe outro objeto.

## Risks / Trade-offs

- [Saída longa quando muita coisa reprova] → aprovadas só na tabela; reprovações da mais grave
  para a menos grave; nada se omite da reprovada (AGENTS.md §11).
- [Zotero fechado gera FONTE_EXTERNA em série] → a orientação do código aponta `--copia`; o
  comando não troca de via sozinho, porque isso seria contornar a fonte.
- [Mudança na forma da tabela do guia] → a coluna nova é a quarta; a leitura das citações usa
  só a primeira, e a gramática exibida em `projeto mostrar --gramatica` ganha a coluna.
- [Autoteste dentro do agregado chama o próprio agregado] → a autoinclusão reprova no
  catálogo, e o autoteste do agregado usa executores fixos, sem subprocesso.

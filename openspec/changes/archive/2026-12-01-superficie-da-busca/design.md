# Design

## Context

Ver `proposal.md` (Why). Restrições que condicionam a abordagem:

- O parser é único (`src/rsl/__main__.py`), com grupos `grupo ação`. A recusa de nome antigo
  já existe para os nomes de `namespace-de-comandos-e-skills`, sem tabela de correspondência
  (decisão de `remocao-dos-aliases-de-transicao`).
- O catálogo de apoio (`catalogo-de-apoio`) exige que cada skill `principal` seja principal
  em exatamente um passo do guia, que cada subordinada declare a principal que complementa e
  que toda skill e todo comando do parser sejam citados.
- No guia vigente, `testar-aderencia-das-expressoes` e `avaliar-resultados-da-busca` são
  principais de passos distintos de M3/E2; `declarar-flexao-por-base` é subordinada de
  `gerar-procedimento-de-busca`.
- Três changes tocam os mesmos requisitos: `sincronizacao-das-sementes-com-o-zotero` (ativa,
  completa), `buscas-por-base` e esta. Os deltas desta foram escritos sobre o texto das duas
  primeiras onde elas já modificam o requisito ("Ponto de entrada único", "Arquivos de
  entrada e de saída lidos da configuração" e os requisitos de `sondagens-por-base`,
  `geracao-dos-procedimentos`, `leitura-do-protocolo`, `gramatica-do-protocolo` e
  `registro-das-execucoes` que `buscas-por-base` modifica).

## Goals / Non-Goals

**Goals:**
- Um comando por passo do fluxo, no grupo `busca`, e uma skill por grupo de passos.
- Nenhum nome antigo aceito, e nenhum comportamento mudado além da junção de roteiro e
  registro em `busca sondar`.

**Non-Goals:**
- Renomear `aderencia` e `conferencia` (são instrumentos dos indicadores; a reunião deles é
  de `relatorio-de-indicadores`).
- Mudar o conteúdo metodológico das skills além de juntar o que estava em duas.

## Decisions

### D1. `busca sondar` junta roteiro e registro pela presença de `--retorno`
Sem `--retorno`, imprime o roteiro e não grava; com `--retorno`, registra. Opção de registro
sem `--retorno` sai com USO, para que um registro incompleto nunca vire impressão silenciosa.
*Alternativa*: duas ações (`busca roteiro` e `busca sondar`). Rejeitada: o pesquisador pede o
roteiro e depois informa o resultado da mesma sondagem; um verbo só reflete o passo.

### D2. `busca registrar` vira `busca importar`
O passo 7 é "o agente importa os resultados". `registrar` também era ambíguo com o registro
das sondagens. Argumentos e efeitos não mudam.

### D3. Papéis das skills no guia
- `adaptar-base`: principal do passo "Gerar o procedimento de busca de cada base"; o conteúdo
  de `declarar-flexao-por-base` entra como seção dela, e a subordinada deixa de existir.
- `sondar-base`: principal de "Executar as sondagens de sintaxe".
- `executar-busca`: principal de "Executar expressões de busca"; apoio em "Acessar as
  fontes", "Exportar metadados" e "Criar alertas".
- `avaliar-busca`: principal de "Avaliar a pertinência e a relevância dos resultados"; no
  passo "Realizar teste de aderência", fica como `Skill:` (apoio), com `aderencia medir`
  como `Script principal:`. Assim a regra "principal em exatamente um passo" continua
  satisfeita sem afrouxá-la.
*Alternativa*: fundir os dois passos do guia. Rejeitada: os passos vêm do modelo RS Banyan
(origem `modelo`), e o catálogo exige a contagem dos passos do modelo.

### D4. Skill nova recebe o conteúdo das antigas
Cada skill nova é escrita a partir das que absorve: regras, verificações e armadilhas
preservadas, redundância retirada, referências a comandos e caminhos atualizadas. As pastas
antigas saem no mesmo commit. Nenhuma skill nova ensina ferramenta (AGENTS §2): os comandos
aparecem como forma de execução.

### D5. Requisitos criados por `buscas-por-base`
"Início da pasta de uma base nova" (`pasta-de-busca-por-base`), "Adaptador aplica só
capacidade com lastro" (`estado-calculado-da-sintaxe`), e "Bloco de resultados delimitado…"
e "Resultado selado pelo comando" (`sondagens-por-base`) citavam `procedimentos iniciar`,
`procedimentos gerar` e `sondagens registrar`. Com `buscas-por-base` arquivada, os deltas
deles fazem parte desta change.

### D6. Recusa dos nomes novos no requisito existente
Os quatro nomes retirados entram em "Nomes antigos recusados" (`interface-de-comando`), que
já recusa os nomes de `namespace-de-comandos-e-skills`, e não em requisito próprio.
*Alternativa*: requisito novo só para a busca. Rejeitada: dois requisitos com o mesmo papel.

### D7. Marcador do bloco de resultados renomeado, com migração
O marcador de início do bloco de resultados, declarado na gramática, cita o comando que grava
o bloco e é conferido por igualdade exata. Ele passa a citar `busca sondar`, e os
`sondagens.toml` que já têm o bloco recebem o marcador novo no mesmo commit; sem isso, a
leitura acusaria marcador ausente com resultado presente (DADOS). Só a linha do marcador
muda: os resultados e os selos não são tocados.
*Alternativa*: manter o texto antigo do marcador. Rejeitada: o arquivo citaria para sempre
um comando inexistente.

## Risks / Trade-offs

- [Ordem de arquivamento] Os deltas desta change partem do texto de
  `sincronizacao-das-sementes-com-o-zotero` e de `buscas-por-base`, já arquivadas. → A
  tarefa 1.1 revalida a change contra as specs vigentes antes da implementação.
- [Procedimentos reprovados depois da renomeação] O aviso do topo de cada `procedimento.md`
  cita o comando de geração, e `documentos conferir` compara o procedimento com a geração. →
  Os procedimentos das bases são regenerados com `busca gerar <sigla> --gravar` no mesmo
  commit.
- [Referência solta a nome antigo em skill, guia ou pendência] → Varredura única na
  implementação, com o resultado no relato; sem varredura permanente (mesma decisão de
  `remocao-dos-aliases-de-transicao`).
- [Perda de conteúdo ao juntar skills] → A tarefa de cada skill lista as seções da antiga e
  confere que cada uma tem destino na nova ou motivo de retirada.

## Migration Plan

Num commit: parser, mensagens, gramática, skills, guia, catálogo, README e pendências; e,
nos dados:
- a linha do marcador de início do bloco de resultados nos `sondagens.toml` que o têm (D7);
- os cabeçalhos e a prosa dos arquivos editáveis de `buscas/<sigla>/` e os comentários do
  `config.toml` que citam os comandos antigos;
- a regeneração do `procedimento.md` de cada base com `busca gerar <sigla> --gravar`.

Reversão: reverter o commit.

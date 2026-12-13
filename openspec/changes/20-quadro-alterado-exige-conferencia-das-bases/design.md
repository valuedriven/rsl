# Design

## Context

`buscas validar` compara cada procedimento com a geração e, por isso, acusa a defasagem
deixada por uma edição do quadro. A repartição das conferências (`interface-de-comando`)
deixa o procedimento fora de `protocolo validar`, que é o comando que o pesquisador roda
depois de editar o protocolo. O grafo de `cascata-dos-artefatos` já declara as arestas
quadro → procedimento, e `projeto atualizar --gravar` as regenera, mas nada obriga a
regeneração. O quadro agora é um arquivo próprio (`[protocolo] controle_terminologico`), e as
contagens de flexão ficam no arquivo de termos.

## Goals / Non-Goals

**Goals:** a edição do quadro sem regenerar as bases reprova a validação do protocolo; a
conferência é barata (não gera procedimento); edição só de comentário não dispara.

**Non-Goals:** regenerar automaticamente; cobrir outras entradas do protocolo; mudar a regra
de `buscas validar` sobre o texto do procedimento.

## Decisions

- **D1. Selo calculado dos dados, gravado no aviso.** O selo é um resumo (hash) da forma
  canônica dos dados que a geração lê do quadro: termos por faceta, linha e idioma, e as
  contagens de `[[termos]]` e `[[palavras]]` do arquivo de termos. Vai na linha de aviso do
  procedimento, que já é texto fixo do esqueleto. Alternativa descartada: hash do texto do
  arquivo, que dispararia em comentário e, depois da change 19, em cada consulta gravada no
  arquivo de termos.
- **D2. `protocolo validar` acusa o quadro, e não o procedimento.** A conferência é do
  componente quadro: "o quadro mudou desde a geração das bases X". O texto do procedimento
  continua só em `buscas validar`, e o cenário "Procedimento gravado defasado" da repartição
  continua valendo para o procedimento editado à mão. Alternativa descartada: incluir
  `buscas validar` inteiro em `protocolo validar`, que desfaria a repartição e o tornaria
  lento.
- **D3. Mensagem com as ações.** A reprovação manda executar `buscas gerar --gravar` e
  `buscas validar`, na ordem; o ensaio do `buscas gerar` já mostra a sincronia das listas da
  estratégia.

## Risks / Trade-offs

- Os quatro procedimentos atuais não têm selo → `buscas validar` e `protocolo validar`
  reprovam até a regeneração, que fica como passo do pesquisador no último bloco.
- A forma canônica do selo muda se a geração passar a ler outro dado do quadro → a mudança no
  cálculo do selo é mudança da geração e se prova no autoteste.

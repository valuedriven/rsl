# Tasks

## 1. Interface e leitura da bateria

- [x] 1.1 Acrescentar `--tempo` a `autoteste executar`, cronometrando cada grupo com
  `time.perf_counter` e imprimindo o total sem alterar contagem nem código; verificar com
  `python3 -m rsl autoteste executar --tempo` e com o caso novo do grupo de interface.
- [x] 1.2 Fazer a saída padrão listar só falhas, casos não executados e resumo por grupo, e
  `--detalhado` listar também os aprovados; verificar que a execução sem a opção não contém
  `[ok]`, que com a opção contém, e que a contagem por grupo é a mesma nos dois modos.
- [x] 1.3 Dar a cada grupo uma chave de área estável (`protocolo`, `validacao`, `gramatica`,
  `busca`, `indicadores`, …) e imprimi-la no resumo; acrescentar `--grupo CHAVE`, com chave
  inexistente saindo USO e execução sem falha saindo PARCIAL com o número de grupos fora;
  verificar os três cenários no grupo de interface e na linha de comando.
- [x] 1.4 Declarar o placeholder de `--grupo` no parser e atualizar a ajuda de
  `autoteste executar` com `--detalhado`, `--grupo` e `--tempo`; verificar que
  `garantia por construção da interface de comando` passa e que `autoteste executar -h`
  mostra as três opções e a regra do PARCIAL.
- [x] 1.5 Atualizar o README e a fonte do guia onde `autoteste executar` é descrito, e
  regenerar o bloco gerado com `python3 -m rsl catalogo gerar --gravar`; verificar que
  `catalogo gerar` aprova as citações e que `documentos validar` não reprova o texto novo.

## 2. Cache das primitivas puras

- [x] 2.1 Cachear o casamento de termos da base por registro e vocabulário, com memo criado
  no cálculo e descartado ao fim, e provar que um registro novo ou alterado muda o
  resultado; verificar nos grupos `indicadores da busca`, `análise da sensibilidade` e
  `casamento local pelos termos da base`.
- [x] 2.2 Cachear cobertura e derivação de base por digest de facetas, strings, fonte da base
  e exceções de flexão, e provar que mudar um termo da faceta ou a fonte muda a cobertura;
  verificar nos grupos `defeitos injetados no protocolo`, `conferência estrutural do CT` e
  `cobertura por base, sobre a fonte`.
- [x] 2.3 Cachear a leitura de exportação por caminho, tamanho e mtime dentro do mesmo
  cálculo, e provar que reescrever o arquivo faz o cálculo ler o conteúdo novo; verificar
  nos grupos de importação, recuperação e leitura de execução, inclusive o caso de cache
  ausente.
- [x] 2.4 Compartilhar a calibração entre a medida da avaliação e o relatório de indicadores,
  em vez de recalculá-la no mesmo `coletar`, e provar que o valor e o estado continuam os
  mesmos; verificar no grupo `linha esperada pelo aceite do ReT` e em `projeto avaliar`.
- [x] 2.5 Registrar no autoteste a prova de invalidação de cada cache novo, no grupo da
  primitiva correspondente, e verificar que desligar a chave de propósito faz o caso falhar.

## 3. Reúso de estado por grupo

- [x] 3.1 Em `panorama: resumo e falhas`, coletar uma vez e renderizar `--resumo` e
  `--falhas` sobre o mesmo estado, contando as chamadas para provar o reúso; verificar que o
  grupo passa, que o código continua comparado ao estado e que a contagem de coletas é 1.
- [x] 3.2 Em `panorama e degradação`, partir de um estado base e recalcular só o que cada
  degradação muda (rubrica, registro, cache), contando as coletas completas; verificar que
  os casos de degradação continuam passando e que o número de coletas completas caiu.
- [x] 3.3 Em `contrato de --json`, fazer uma avaliação completa e derivar as variantes de
  renderização, `--secao` e guarda de escrita do mesmo resultado, mantendo uma invocação
  real por caminho de comando; verificar que o stdout continua JSON puro e que o número de
  avaliações completas caiu.
- [x] 3.4 Em `indicadores da busca`, manter uma ou duas execuções reais e provar as marcas
  desligadas sobre corpus sintético mínimo; verificar que cada valor esperado continua
  coberto e que o número de cálculos sobre a base inteira caiu.
- [x] 3.5 Medir os quatro grupos antes e depois, com `--tempo`, e registrar a diferença no
  próprio `tasks.md`; verificar que nenhum caso foi removido e que o total de casos só
  cresceu com as provas de invalidação.
  - Medição controlada (seção anterior restaurada e o grupo rodado de novo no mesmo
    minuto, porque o baseline da sessão variou de 16,5 s a 28,5 s no mesmo grupo):

    | Grupo | Antes | Depois | Casos |
    | --- | --- | --- | --- |
    | `panorama: resumo e falhas` | 25,2 s | 13,9 s | 9 → 10 |
    | `panorama e degradação` | 27,2 s | 21,5 s | 32 → 33 |
    | `contrato de --json` | 53,4 s | 15,2 s | 11 → 11 |
    | `indicadores da busca` | 28,2 s | 27,6 s | 74 → 75 |

  - Nenhum caso removido; os três casos novos são as provas de reúso (uma coleta no grupo,
    uma avaliação completa, um cálculo da base inteira). O ganho menor em `indicadores da
    busca` vem de a segunda execução completa já estar com o memo quente; o que caiu foi o
    número de cálculos da base inteira (2 → 1), provado pelo contador do próprio grupo.

## 4. Verificação de integração

- [x] 4.1 Rodar `python3 -m rsl autoteste executar --tempo` no documento coerente e registrar
  casos, tempo total e tempo por grupo; verificar que o total fica próximo da meta de 5 min e
  que nenhum grupo regrediu em relação ao baseline.
  - Resultado: **2.137 casos em 317,0 s** (5 min 17 s), contra o baseline do design de
    2.068 casos em ~11 min 20 s. Saída 1 REPROVADO por **2 falhas pré-existentes**, ambas do
    mesmo dado: o protocolo corrente não tem célula vazia no CT, e os casos
    `célula vazia no CT não reprova` (`validacao`) e `mutação não aplicada: nenhuma célula
    vazia de idioma que não é o nativo` (`versao`) exigem uma. Nesta primeira execução,
    `validacao.py`, `versao.py` e `protocolo.md` não estavam modificados pela change; a
    decisão do pesquisador registrada abaixo altera os dois primeiros. Também 6 casos não
    executados (pré-existente: nenhuma base com execução da executada e de expressão
    derivável).
  - Decisão do pesquisador (opção b, 2026-12-08): os dois casos constroem a célula vazia
    sobre uma cópia sintética do protocolo — uma coluna de idioma (`xx`) sem termo, em
    `validacao.com_celula_vazia`. A coluna vazia não muda STR, procedimentos nem registro,
    então a cópia continua coerente; `protocolo.md` não foi tocado.
  - Segunda execução completa, já com a cópia sintética: **2.157 casos em 325,0 s**, 6 não
    executados (mesma causa pré-existente) e **0 falhas**. Saída 6 PARCIAL pelos 6 casos não
    executados; os casos antes reprovados agora executam e aprovam (o grupo `marcador sem
    equivalente na leitura` passa de 1 para 21 casos). Nessa execução, esse grupo entra na
    faixa acima de 5 s, com 9,0 s; na primeira ele parou na falha, com 1 caso. O total passa
    de 317,0 s para 325,0 s (+8,0 s) com os 20 casos novos.
  - Primeira execução (317,0 s): grupos acima de 5 s (os outros 58 grupos somam o restante;
    a soma dos 76 é 317,0 s):

    | Grupo | Casos | Tempo |
    | --- | --- | --- |
    | `gramática do protocolo` | 171 | 48,6 s |
    | `indicadores da busca` | 75 | 25,5 s |
    | `arquivo de sementes` | 56 | 21,2 s |
    | `trava da etapa 1 do --gravar` | 25 | 21,1 s |
    | `edição do quadro pelo --gravar` | 20 | 19,4 s |
    | `linha esperada pelo aceite do ReT` | 32 | 19,3 s |
    | `contrato de --json` | 11 | 15,3 s |
    | `comandos validar e buscar do controle terminológico` | 25 | 13,0 s |
    | `defeitos injetados no protocolo` | 89 | 11,8 s |
    | `geração das strings` | 19 | 10,7 s |
    | `listagem por termo e busca separada` | 25 | 10,6 s |
    | `panorama e degradação` | 33 | 10,1 s |
    | `manifesto da consulta manual e origem` | 19 | 8,8 s |
    | `configuração` | 158 | 6,0 s |
    | `atualização das saídas defasadas` | 9 | 5,9 s |
    | `sondagens por base` | 71 | 5,8 s |
    | `análise da sensibilidade` | 89 | 5,7 s |
    | `atribuição da reprovação na cascata` | 11 | 5,5 s |

  - Os quatro grupos otimizados aparecem mais rápidos aqui do que isolados (`panorama e
    degradação` 10,1 s contra 21,5 s; `panorama: resumo e falhas` 2,8 s contra 13,9 s)
    porque o memo é compartilhado entre os grupos dentro do mesmo comando. A comparação
    equivalente está na tarefa 3.5.
  - Regressão: verificada nos quatro grupos que o bloco 3 toca (tarefa 3.5, todos com queda).
    Os demais grupos não têm código alterado neste bloco, então a verificação de não
    regressão fica limitada ao total e aos quatro grupos; não foi capturado baseline
    por grupo dos outros 72 neste bloco.
- [x] 4.2 Rodar `python3 -m rsl documentos validar`, `python3 -m rsl dependencias validar` e
  `openspec validate --change otimizacao-do-autoteste`; verificar que os três aprovam e que a
  nova opção aparece no grafo e na ajuda.
  - `documentos validar`: exit 0.
  - `openspec validate otimizacao-do-autoteste`: `Change ... is valid` (o openspec 2.1.0
    instalado usa o nome do item como posicional, não `--change`).
  - `dependencias validar`: exit 1 REPROVADO por **defasagem pré-existente** da recuperação
    das sementes (1/15 na união; `wos EB4` com texto diferente do vigente). Não é efeito
    desta change; a decisão de remedir ou de manter a defasagem é do pesquisador.
  - Ajuda de `autoteste executar -h`: mostra `--detalhado`, `--grupo CHAVE` (com a regra do
    PARCIAL) e `--tempo`; o grafo de dependências segue nomeando a prova `engine_autoteste`.
- [x] 4.3 Conferir a sobreposição com `refatoracao-terminologica` e registrar a ordem de
  aplicação; verificar que os arquivos de autoteste e de interface não ficam com duas
  versões concorrentes.
  - Ordem: **`otimizacao-do-autoteste` antes de `refatoracao-terminologica`**, como o
    `design.md` decidiu. A refatoração toca `src/rsl/autoteste/*` e a interface nos mesmos
    arquivos; a tarefa 4.1 dela (renomear casos existentes) rebaseia sobre os testes já
    otimizados, e as chaves de `--grupo` são de área (`busca`, `avaliacao`, …), não de nome
    de comando, então sobrevivem à renomeação `busca`→`base` e `sonda`→`controle`.
  - Não há duas versões concorrentes: esta change não renomeia nada; a refatoração parte dos
    arquivos como estão depois dela.

## Workflow follow-up

- Arquivar a change depois da revisão do pesquisador.
- Repetir a medição completa depois da refatoração para confirmar que o ganho se mantém.

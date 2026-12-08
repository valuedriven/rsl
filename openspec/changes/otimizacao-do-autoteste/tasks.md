# Tasks

## 1. Interface e leitura da bateria

- [ ] 1.1 Acrescentar `--tempo` a `autoteste executar`, cronometrando cada grupo com
  `time.perf_counter` e imprimindo o total sem alterar contagem nem código; verificar com
  `python3 -m rsl autoteste executar --tempo` e com o caso novo do grupo de interface.
- [ ] 1.2 Fazer a saída padrão listar só falhas, casos não executados e resumo por grupo, e
  `--detalhado` listar também os aprovados; verificar que a execução sem a opção não contém
  `[ok]`, que com a opção contém, e que a contagem por grupo é a mesma nos dois modos.
- [ ] 1.3 Dar a cada grupo uma chave de área estável (`protocolo`, `validacao`, `gramatica`,
  `busca`, `indicadores`, …) e imprimi-la no resumo; acrescentar `--grupo CHAVE`, com chave
  inexistente saindo USO e execução sem falha saindo PARCIAL com o número de grupos fora;
  verificar os três cenários no grupo de interface e na linha de comando.
- [ ] 1.4 Declarar o placeholder de `--grupo` no parser e atualizar a ajuda de
  `autoteste executar` com `--detalhado`, `--grupo` e `--tempo`; verificar que
  `garantia por construção da interface de comando` passa e que `autoteste executar -h`
  mostra as três opções e a regra do PARCIAL.
- [ ] 1.5 Atualizar o README e a fonte do guia onde `autoteste executar` é descrito, e
  regenerar o bloco gerado com `python3 -m rsl catalogo gerar --gravar`; verificar que
  `catalogo gerar` aprova as citações e que `documentos validar` não reprova o texto novo.

## 2. Cache das primitivas puras

- [ ] 2.1 Cachear o casamento de termos da base por registro e vocabulário, com memo criado
  no cálculo e descartado ao fim, e provar que um registro novo ou alterado muda o
  resultado; verificar nos grupos `indicadores da busca`, `análise da sensibilidade` e
  `casamento local pelos termos da base`.
- [ ] 2.2 Cachear cobertura e derivação de base por digest de facetas, strings, fonte da base
  e exceções de flexão, e provar que mudar um termo da faceta ou a fonte muda a cobertura;
  verificar nos grupos `defeitos injetados no protocolo`, `conferência estrutural do CT` e
  `cobertura por base, sobre a fonte`.
- [ ] 2.3 Cachear a leitura de exportação por caminho, tamanho e mtime dentro do mesmo
  cálculo, e provar que reescrever o arquivo faz o cálculo ler o conteúdo novo; verificar
  nos grupos de importação, recuperação e leitura de execução, inclusive o caso de cache
  ausente.
- [ ] 2.4 Compartilhar a calibração entre a medida da avaliação e o relatório de indicadores,
  em vez de recalculá-la no mesmo `coletar`, e provar que o valor e o estado continuam os
  mesmos; verificar no grupo `linha esperada pelo aceite do ReT` e em `projeto avaliar`.
- [ ] 2.5 Registrar no autoteste a prova de invalidação de cada cache novo, no grupo da
  primitiva correspondente, e verificar que desligar a chave de propósito faz o caso falhar.

## 3. Reúso de estado por grupo

- [ ] 3.1 Em `panorama: resumo e falhas`, coletar uma vez e renderizar `--resumo` e
  `--falhas` sobre o mesmo estado, contando as chamadas para provar o reúso; verificar que o
  grupo passa, que o código continua comparado ao estado e que a contagem de coletas é 1.
- [ ] 3.2 Em `panorama e degradação`, partir de um estado base e recalcular só o que cada
  degradação muda (rubrica, registro, cache), contando as coletas completas; verificar que
  os casos de degradação continuam passando e que o número de coletas completas caiu.
- [ ] 3.3 Em `contrato de --json`, fazer uma avaliação completa e derivar as variantes de
  renderização, `--secao` e guarda de escrita do mesmo resultado, mantendo uma invocação
  real por caminho de comando; verificar que o stdout continua JSON puro e que o número de
  avaliações completas caiu.
- [ ] 3.4 Em `indicadores da busca`, manter uma ou duas execuções reais e provar as marcas
  desligadas sobre corpus sintético mínimo; verificar que cada valor esperado continua
  coberto e que o número de cálculos sobre a base inteira caiu.
- [ ] 3.5 Medir os quatro grupos antes e depois, com `--tempo`, e registrar a diferença no
  próprio `tasks.md`; verificar que nenhum caso foi removido e que o total de casos só
  cresceu com as provas de invalidação.

## 4. Verificação de integração

- [ ] 4.1 Rodar `python3 -m rsl autoteste executar --tempo` no documento coerente e registrar
  casos, tempo total e tempo por grupo; verificar que o total fica próximo da meta de 5 min e
  que nenhum grupo regrediu em relação ao baseline.
- [ ] 4.2 Rodar `python3 -m rsl documentos validar`, `python3 -m rsl dependencias validar` e
  `openspec validate --change otimizacao-do-autoteste`; verificar que os três aprovam e que a
  nova opção aparece no grafo e na ajuda.
- [ ] 4.3 Conferir a sobreposição com `refatoracao-terminologica` e registrar a ordem de
  aplicação; verificar que os arquivos de autoteste e de interface não ficam com duas
  versões concorrentes.

## Workflow follow-up

- Arquivar a change depois da revisão do pesquisador.
- Repetir a medição completa depois da refatoração para confirmar que o ganho se mantém.

## Conferências transversais

Valem em qualquer etapa. A regra de cada conferência está nas specs e no código; aqui, só
quando executar e o que relatam.

| Comando | Quando executar | O que relata | Na validação agregada |
| --- | --- | --- | --- |
| `protocolo validar` | após alterar o protocolo ou o arquivo de sementes, e antes de qualquer execução | problemas de coerência do protocolo, das expressões, dos critérios, das fontes, das questões e das sementes | conferência |
| `buscas validar` | após alterar um procedimento de busca ou uma execução | coerência do procedimento e da execução com o protocolo, a pasta de cada base e as sondagens | conferência |
| `projeto mostrar --gramatica` | ao redigir ou reestruturar qualquer instrumento | contrato de forma do protocolo, da fonte dos procedimentos de busca, do arquivo de sementes, do arquivo de termos (consultas e decisões), do resultado de sondagem e do arquivo de avaliação | não — consulta de contrato ou parâmetro, não confere |
| `termos validar --sem-consulta` | ao revisar o controle terminológico, antes de corrigir o que aponta | consistência do quadro e do registro, padronização da forma, completude de idiomas, STRs divergentes e relato da classificação | conferência |
| `expressoes gerar` | ao detalhar uma STR divergente apontada por `termos validar` | termos a acrescentar, a retirar e subsumidos, por faceta, com o motivo de cada retirada; é diagnóstico detalhado e reparo manual, e não grava | não — conserto apontado por `termos validar` |
| `termos padronizar` | quando `termos validar` aponta, no Bloco 1, repetição, duplicata, forma base ou caixa a corrigir; antes de `termos buscar --gravar`, que pula os termos com proposta pendente | trocas e retiradas que aplicaria ao quadro e as que ficam a decidir à mão; com `--gravar`, edita o quadro, regenera as STRs e sincroniza o registro, sem rede | não — conserto apontado por `termos validar` |
| `termos buscar` | quando `termos validar` aponta termo aguardando consulta | busca de descritor e sinônimo nos instrumentos e termos em outros idiomas; com `--gravar`, grava só o registro | não — consulta fonte externa |
| `termos sugerir` | quando `termos validar` aponta célula pendente de idioma | candidatos no idioma da célula, uma requisição por vez; não grava | não — consulta fonte externa |
| `termos validar --versao` | quando `termos validar` aponta parecer a dar sobre candidato a versão | instrumento, termo encontrado, linha sugerida, forma base e caixa baixa; não grava | não — conserto apontado por `termos validar` |
| `corpus validar` | após alimentar um registro da execução ou registrar uma execução | arquivos do corpus confrontados com o protocolo | conferência |
| `projeto validar --configuracao` | após alterar o `config.toml` ou a configuração do projeto | correspondência entre o `config.toml` e os arquivos; pasta fechada de cada entidade | conferência |
| `projeto mostrar` | ao começar ou retomar a revisão | etapa inferida com a evidência, artefatos, execuções, métricas, pendências e próximo passo, num comando só; não grava arquivo. `--resumo` agrupa os artefatos por chave e estado; `--falhas` mostra só o que exige ação | não — panorama inteiro; o que exige ação sai em `--falhas` |
| `projeto mostrar --falhas` | ao retomar a revisão, para ver só o que exige ação | artefato ausente que não é saída regenerável, métrica defasada, conferência reprovada, pendências e próximo passo | leitura |
| `projeto avaliar` | ao revisar a consistência pela rubrica | índice por seção e global, cobertura, achados propostos e o que não foi medido | conferência |
| `projeto validar --dependencias` | ao revisar o estado das arestas do grafo | estado de cada aresta; a reprovação marca só a aresta cujo componente ela nomeia (`ok na aresta` nas demais) e sai uma vez, sob o componente, ou como `reprovado, não localizado`; `manual` não detectável e código provado no autoteste | conferência |
| `projeto atualizar` | após alterar o quadro, uma STR ou a fonte de uma base; `--gravar` executa a regeneração | arestas de construção regeneráveis defasadas, em ordem topológica, com o comando de cada uma; com `--gravar`, para na primeira falha e lista as ações `remedir` e `revisar` pendentes | leitura |
| `projeto mostrar --dependencias` | antes de registrar uma emenda que altere componente do grafo | fecho dos dependentes, com o tipo de aresta e a ação exigida | não — exige `--componente` |
| `projeto validar --autoteste` | após alterar o código, a configuração ou a gramática | se cada conferência reprova os defeitos injetados com o código esperado; por padrão só as falhas, os casos não executados e o resumo por grupo, com `--detalhado` os aprovados, com `--grupo CHAVE` só uma área (sem falha, PARCIAL) e com `--tempo` o custo de cada grupo | conferência |
| `projeto mostrar --configuracao` | antes de citar um parâmetro ou limiar | o que foi lido e os parâmetros em uso, com a origem | não — consulta de contrato ou parâmetro, não confere |
| `projeto mostrar --pendencias` | ao revisar o estado do projeto | pendências encontradas nos artefatos, sem escrever | não — contidas em `projeto mostrar --falhas` |
| `projeto gerar --plano` | após alterar um arquivo de `[gestao.plano]` ou o modelo do plano | completude dos marcadores do modelo, diferença do plano gerado em `[relato] plano` e recusa da edição à mão; com `--gravar`, regrava o arquivo `[relato] plano` | conferência |
| `projeto gerar --catalogo` | após alterar este guia, uma skill ou um comando; `--gravar` regrava o arquivo `[guia] catalogo` | citações de skill e de comando, cobertura de apoio, contagem de passos e arquivo do catálogo defasado | conferência |
| `projeto validar --tudo` | ao revisar o projeto inteiro | resultado, tabela das citações executadas ou puladas com código e tempo, cada reprovação com a saída integral, a orientação do código, as linhas do guia que a consertam e o comando para repetir, a saída de cada linha `leitura`, as linhas `não` e as puladas com a razão | não — é a própria validação agregada |

Decisão que altere questão, facetas, critérios ou busca é emenda: altera-se a fonte e
registra-se na mensagem do commit (skill `registrar-decisao`).

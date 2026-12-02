# Índice das specs

Uma linha por capacidade: o que ela garante e quanto custa ler. Serve para abrir **só** a
spec que a mudança toca — `openspec show <capacidade> --no-scenarios` dá a visão sem os
cenários, e o `grep` acha o requisito dentro do arquivo. As contagens e os tamanhos foram
medidos nos arquivos em 2026-12-02 (KB = 1.000 bytes); a autoridade é sempre a spec.

| Capacidade | Propósito | Req. | Cen. | KB |
| --- | --- | ---: | ---: | ---: |
| `acesso-ao-zotero` | Acesso único ao Zotero, fonte das referências, por via local ou web escolhida na configuração. | 14 | 38 | 15,3 |
| `adaptador-de-base` | Traduzir a string genérica na string executável de cada base, com capacidades declaradas e sem levar regra de uma base para outra. | 7 | 17 | 5,4 |
| `analise-da-sensibilidade` | Explicar a perda da sonda de sensibilidade: o que a amostra alcança, quais termos a alcançariam e quanto custaria ampliar o vocabulário. | 16 | 41 | 15,9 |
| `anatomia-da-perda` | Atribuir a cada semente não recuperada a causa da perda, por consultas de nível e pelas exportações obtidas no navegador. | 10 | 28 | 9,7 |
| `avaliacao-do-projeto` | Dossiê de avaliação do projeto, com índice de consistência por seção, a partir de rubrica declarada. | 11 | 37 | 11,2 |
| `cascata-dos-artefatos` | Grafo declarado do que cada componente arrasta, para análise de impacto e estado das arestas. | 7 | 21 | 6,2 |
| `catalogo-de-apoio` | Catálogo de skills e scripts por passo, com a integridade das citações e a cobertura de apoio de cada passo. | 15 | 47 | 14,2 |
| `cobertura-por-base` | Conferir a string de cada procedimento contra o vocabulário vigente: termo retirado não volta, termo vigente não falta sem redução declarada. | 25 | 70 | 26,9 |
| `controle-de-duplicatas` | Decidir o que é o mesmo estudo, separar as repetições e fornecer a contagem de duplicatas do PRISMA. | 9 | 21 | 7,2 |
| `derivacao-das-expressoes` | Derivar localmente as expressões não executadas e montar o instrumento de aderência do que o protocolo e a configuração declaram. | 20 | 48 | 18,7 |
| `engine-de-derivacao` | Transformar a STR visual na string genérica independente de base, com as derivações de forma que qualquer adaptador usa. | 6 | 13 | 4,5 |
| `estado-calculado-da-sintaxe` | Calcular a situação de cada elemento de sintaxe e o estado de cada capacidade a partir das sondagens e das fontes documentais. | 6 | 17 | 6,3 |
| `flexao-dos-termos` | Dar a cada termo as formas de número por regra regular de pt, en e es, e por exceção declarada. | 6 | 14 | 5,4 |
| `fonte-do-procedimento` | Guardar, por base, numa fonte editável, o conhecimento próprio da base que o procedimento expõe. | 11 | 22 | 9,9 |
| `geracao-das-strings` | Calcular as STRs do quadro terminológico, de modo reprodutível e sem divergir do quadro sem reprovar. | 5 | 22 | 7,1 |
| `geracao-dos-procedimentos` | Compor o procedimento de cada base a partir do protocolo, das sementes, da fonte da base e da flexão, de forma reprodutível. | 13 | 30 | 14,4 |
| `gramatica-do-protocolo` | Contrato de forma que o leitor exige do protocolo e dos procedimentos, numa fonte única. | 12 | 27 | 12,0 |
| `interface-de-comando` | Ponto de entrada único, com códigos de saída que distinguem reprovação de falha de leitura e nomes previsíveis. | 18 | 69 | 24,5 |
| `leitura-do-protocolo` | Ler o protocolo como fonte única de verdade, com padrões na configuração, e conferir a coerência interna sem fixar valores no código. | 44 | 138 | 49,2 |
| `metadados-das-sementes` | Obter e guardar os dados bibliográficos e textuais das sementes pelo Zotero e pela OpenAlex, ligados ao arquivo de sementes pelo DOI. | 24 | 60 | 23,0 |
| `panorama-do-projeto` | Visão geral do estado do projeto num comando único e somente leitura. | 9 | 24 | 8,3 |
| `pasta-de-busca-por-base` | Uma pasta por base, com um arquivo por natureza de conteúdo e um só autor para cada. | 6 | 15 | 5,9 |
| `registro-das-execucoes` | Registrar cada execução com o mínimo do PRISMA-S e o vínculo à coleção do Zotero. | 8 | 22 | 8,2 |
| `relatorio-de-indicadores` | Reunir num relatório regenerável os indicadores da busca, por base e na união, com numerador, denominador, limiar e origem. | 14 | 21 | 10,1 |
| `sondagens-por-base` | Descrever, por base, cada teste de sintaxe e recurso como roteiro executável, ligado ao elemento verificado e ao resultado registrado. | 23 | 71 | 29,6 |
| `validacao-terminologica` | `termos validar` confere o quadro e aplica as decisões do ReT com `--gravar`; `termos buscar` consulta os instrumentos e grava o resultado. | 52 | 160 | 59,6 |

**Total:** 26 capacidades, 391 requisitos, 1.093 cenários, 408,6 KB.

Ao criar ou remover capacidade, atualizar a linha correspondente — nenhuma conferência do
projeto mede a defasagem deste índice, ao contrário do bloco do guia.

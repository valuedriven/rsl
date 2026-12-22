# Índice das specs

Uma linha por capacidade: o que ela garante e quanto custa ler. Serve para abrir **só** a
spec que a mudança toca — `openspec show <capacidade> --no-scenarios` dá a visão sem os
cenários, e o `grep` acha o requisito dentro do arquivo. As contagens e os tamanhos foram
medidos nos arquivos em 2026-12-12 (KB = 1.000 bytes); a autoridade é sempre a spec.

| Capacidade | Propósito | Req. | Cen. | KB |
| --- | --- | ---: | ---: | ---: |
| `acesso-ao-zotero` | Acesso único ao Zotero, fonte das referências, por via local ou web escolhida na configuração. | 20 | 66 | 25,9 |
| `adaptador-de-base` | Traduzir a string genérica na string executável de cada base, com capacidades declaradas e sem levar regra de uma base para outra. | 7 | 18 | 5,7 |
| `analise-da-sensibilidade` | Explicar a perda da restrição às complementares: o que a amostra alcança, quais termos a alcançariam e quanto custaria ampliar o vocabulário. | 22 | 73 | 30,1 |
| `anatomia-da-perda` | Atribuir a cada semente não recuperada a causa da perda, por consultas de nível e pelas exportações obtidas no navegador. | 10 | 28 | 9,9 |
| `arquivos-do-protocolo` | Guardar o protocolo de busca em arquivos TOML por entidade, cada um com esquema declarado na gramática. | 6 | 12 | 5,2 |
| `avaliacao-do-projeto` | Dossiê de avaliação do projeto, com índice de consistência por seção, a partir de rubrica declarada. | 11 | 37 | 11,2 |
| `cascata-dos-artefatos` | Grafo declarado do que cada componente arrasta, para análise de impacto e estado das arestas. | 9 | 31 | 11,3 |
| `catalogo-de-apoio` | Catálogo de skills e scripts por passo, com a integridade das citações e a cobertura de apoio de cada passo. | 12 | 50 | 16,2 |
| `cobertura-por-base` | Conferir a string de cada procedimento contra o vocabulário vigente: termo retirado não volta, termo vigente não falta sem redução declarada. | 25 | 70 | 26,9 |
| `complemento-dos-registros` | Completar resumo, palavras-chave e idioma vazios dos itens do Zotero por fontes abertas, com a origem registrada no item. | 5 | 13 | 5,5 |
| `controle-de-duplicatas` | Decidir o que é o mesmo estudo, separar as repetições e fornecer a contagem de duplicatas do PRISMA. | 10 | 25 | 8,4 |
| `derivacao-das-expressoes` | Derivar localmente as complementares sobre a exportação da geral e montar o instrumento de recuperação das sementes do que o protocolo e a configuração declaram. | 26 | 68 | 26,7 |
| `engine-de-derivacao` | Transformar a STR visual na string genérica independente de base, com as derivações de forma que qualquer adaptador usa. | 6 | 13 | 4,5 |
| `estado-calculado-da-sintaxe` | Calcular a situação de cada elemento de sintaxe e o estado de cada capacidade a partir das sondagens e das fontes documentais. | 6 | 17 | 6,6 |
| `flexao-dos-termos` | Dar a cada termo as formas de número por regra regular de pt, en e es, e por exceção declarada. | 6 | 16 | 6,5 |
| `fluxograma-prisma` | Dar ao fluxograma PRISMA contagens calculadas do registro das execuções e do mapeamento das etapas no Zotero, repetíveis sem ele. | 9 | 17 | 7,4 |
| `fonte-do-procedimento` | Guardar, por base, numa fonte editável, o conhecimento próprio da base que o procedimento expõe. | 18 | 37 | 16,3 |
| `geracao-das-strings` | Calcular as STRs do quadro terminológico, de modo reprodutível e sem divergir do quadro sem reprovar. | 5 | 22 | 7,3 |
| `geracao-dos-procedimentos` | Compor o procedimento de cada base a partir do protocolo, das sementes, da fonte da base e da flexão, de forma reprodutível. | 15 | 33 | 16,4 |
| `gestao-dos-termos` | Arquivo de termos sincronizado com o quadro, com contagem, padronização e equivalência, e listas da estratégia presas ao quadro. | 9 | 21 | 11,0 |
| `gramatica-do-protocolo` | Contrato de forma que o leitor exige do protocolo e dos procedimentos, numa fonte única. | 14 | 34 | 16,0 |
| `gravacao-das-fontes` | Impedir que um comando grave um arquivo-fonte sobre uma edição do pesquisador feita depois da leitura, e que deixe as fontes gravadas pela metade. | 4 | 7 | 3,4 |
| `interface-de-comando` | Ponto de entrada único, com códigos de saída que distinguem reprovação de falha de leitura e nomes previsíveis. | 34 | 109 | 40,2 |
| `leitura-do-protocolo` | Ler o protocolo como fonte única de verdade, com padrões na configuração, e conferir a coerência interna sem fixar valores no código. | 42 | 139 | 50,5 |
| `metadados-das-sementes` | Obter e guardar os dados bibliográficos e textuais das sementes pelo Zotero e pela OpenAlex, ligados ao arquivo de sementes pelo DOI. | 25 | 74 | 28,5 |
| `organizacao-por-entidades` | Organizar os artefatos pela entidade a que pertencem, com o `config.toml` como único lugar dos caminhos. | 6 | 21 | 7,4 |
| `panorama-do-projeto` | Visão geral do estado do projeto num comando único e somente leitura. | 9 | 32 | 11,7 |
| `pasta-de-busca-por-base` | Uma pasta por base, com um arquivo por natureza de conteúdo e um só autor para cada. | 6 | 15 | 6,4 |
| `protocolo-legivel` | Gerar dos arquivos do protocolo um documento Markdown legível, que não é fonte de nenhum valor. | 3 | 5 | 2,3 |
| `registro-das-execucoes` | Registrar cada execução com o mínimo do PRISMA-S e o vínculo à coleção do Zotero. | 20 | 63 | 24,7 |
| `relatorio-de-indicadores` | Reunir num relatório regenerável os indicadores da busca, por base e na união, com o conjunto medido, o numerador, o denominador, o limiar e a origem. | 18 | 34 | 16,3 |
| `sondagens-por-base` | Descrever, por base, cada teste de sintaxe e recurso como roteiro executável, ligado ao elemento verificado e ao resultado registrado. | 34 | 97 | 42,4 |
| `validacao-terminologica` | `termos validar` confere o quadro e aplica as decisões do ReT com `--gravar`; `termos buscar` consulta os instrumentos e grava o resultado. | 72 | 235 | 93,1 |
| `vigencia-das-execucoes` | Garantir que a defasagem da cadeia (STR, procedimento, execução) é registrada no relato e nunca interrompe o comando que consome execuções. | 6 | 11 | 5,9 |

**Total:** 34 capacidades, 530 requisitos, 1.543 cenários, 607,8 KB.

Ao criar ou remover capacidade, atualizar a linha correspondente — nenhuma conferência do
projeto mede a defasagem deste índice, ao contrário do bloco do guia.

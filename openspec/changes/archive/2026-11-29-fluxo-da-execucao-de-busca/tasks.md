# Tasks

## 1. Sondagem da criação de item (só com autorização do pesquisador)

- [x] 1.1 Com o Zotero aberto e a via de `[zotero] acesso`, criar um item mínimo de teste numa coleção de teste e apagá-lo ao fim, um pedido por vez, parando em qualquer recusa. Verificação: status HTTP, via e corpo relevante registrados em `design.md`, em "Resultados das sondagens"; nenhuma coleção de teste fica para trás sem o pesquisador saber.
- [x] 1.2 Se a via local recusar `POST items`, apresentar ao pesquisador a alternativa da via `web` e registrar a decisão dele em `design.md`. Verificação: `configuracao mostrar` exibe a via escolhida para a importação, e o design diz que a troca não é automática.

## 2. Configuração e registro das execuções

- [x] 2.1 Trocar `[dados] registro` para `data/execucoes.json`, manter `[dados] sondagens` em `data/sondagens.json`, atualizar `ESQUEMA` em `src/rsl/config.py` e `config.toml`, e confirmar que `sondagens registrar` grava em `dados.sondagens`. Verificação: `configuracao mostrar` exibe as duas chaves; o caso de `sondagens registrar` do autoteste continua passando e nomeia o arquivo de sondagens.
- [x] 2.2 Reescrever o registro em `src/rsl/busca/execucao.py` com os campos de D2 (`id`, `identificador`, `expressao`, `texto`, `filtros`, `data_hora`, `retorno`, `registros_lidos`, `colecao_zotero`, `duplicatas_removidas`, `duplicatas`, `status`, `justificativa_divergencia`) e escrita atômica, sem `forma`, `mede`, `origem`, `arquivo`, `vinculo`, `edicao` nem `observacao`. Verificação: autoteste grava uma execução em arquivo temporário e exige os campos novos e a ausência dos retirados.
- [x] 2.3 Ajustar `src/rsl/busca/registro.py` para ler o registro novo: `le_registro`, `consultas_do_registro`, `coleta` e `exportacao` usam `identificador` e o cache; a leitura do campo `arquivo` fica só como compatibilidade temporária com o registro antigo durante a migração, e o registro novo não a grava. Verificação: autoteste com uma execução sem `identificador` e sem `arquivo` reprova com DADOS; `dados conferir` reprova `arquivo` no registro novo; `grep -rn "arquivo" src/rsl/busca/registro.py` mostra só o trecho de compatibilidade.
- [x] 2.4 Ajustar `src/rsl/dados.py`: `problemas_registro` confere os campos de D2, a existência do cache e a chave da coleção. Verificação: `dados conferir` reprova ausência de `filtros` e execução sem cache, e passa com o registro correto.
- [x] 2.5 Fechar o esquema da base do registro das execuções: chave diferente de `base` e `execucoes` reprova, nomeando-a, sem regra própria para as sondagens; `id` de execução na forma de resultado de sondagem reprova. Verificação: `dados conferir` reprova uma base com a chave `sondagens` e outra com uma chave qualquer fora do esquema, e cada caso do autoteste reprova com a conferência ligada e passa com ela desligada.

## 3. Importação automática e cache

- [x] 3.1 Implementar a conversão de registro RIS em item JSON do Zotero, com os campos que `le_arquivo` lê e o tipo canônico de `TIPOS_RIS`. Verificação: autoteste converte uma exportação de amostra e exige título, resumo, palavras-chave, ano, DOI, autores, veículo, idioma e tipo no item, sem campo inventado.
- [x] 3.2 Implementar a importação da execução: localizar ou criar a coleção da base e a coleção `<identificador> <sigla> <expressão> <data>`, importar só os itens que faltam e conferir a contagem e as chaves de deduplicação. Verificação: autoteste com servidor simulado prova a importação completa, a parcial (FONTE_EXTERNA sem registro) e a retomada sem duplicar item.
- [x] 3.3 Gravar o cache da exportação original em `<[dados] execucoes>/<sigla>/<identificador>.ris` no registro, de forma atômica, e fazer as análises lerem esse arquivo sem consultar o Zotero. Verificação: autoteste com cliente simulado que reprova se for chamado durante `busca derivar`, e cache lido por `le_arquivo` com a contagem do original.
- [x] 3.4 Implementar `busca obter <base> <expressao>`: reobter a exportação da coleção pela via configurada, buscar pela chave os itens movidos que `duplicatas` registra e recompor o cache com os dois conjuntos, exigindo `registros_lidos` registros. Verificação: autoteste cobre antes da deduplicação, depois dela (recomposição) e item movido ausente (DADOS sem alterar o arquivo).
- [x] 3.5 Acrescentar `--filtro CHAVE=VALOR` repetível e obrigatório ao `busca registrar`, manter `--retorno` obrigatório e atualizar a ajuda. Verificação: `busca registrar -h` mostra `--filtro` e `--retorno`; sem `--filtro` a saída é USO e o registro não muda; `projeto autoteste` passa.

## 4. Deduplicação por script próprio

- [x] 4.1 Implementar a coleta dos itens das coleções de execução na ordem do corpus e o plano de duplicatas por `chave_dedup`, sem escrever. Verificação: autoteste com itens simulados prova a ordem das bases e das execuções, o item mantido e os que seriam movidos; `busca deduplicar` sem `--gravar` não faz pedido de escrita.
- [x] 4.2 Implementar `--gravar`: criar a subcoleção `duplicatas`, mover cada item por `PATCH` de `collections` com controle de versão, preservar as outras pertenças e gravar `duplicatas` e `duplicatas_removidas` por execução. Verificação: autoteste com servidor simulado prova o movimento, a preservação de outra coleção e a parada na primeira recusa sem nova tentativa.
- [x] 4.3 Garantir a repetição sem mover de novo e a conferência posterior: nenhuma chave repetida entre as coleções de execução; par de mesmo título com DOI diferente é relatado e não reprovado. Verificação: segunda execução de `busca deduplicar --gravar` não move item e não soma contagem; a conferência reprova só a duplicata remanescente.
- [x] 4.4 Relatar a contagem de únicos como soma de `registros_lidos` menos soma de `duplicatas_removidas`, com as parcelas. Verificação: autoteste com duas execuções e 3 + 5 removidas exige o total e a subtração corretos; a ajuda de `busca deduplicar` mostra `--gravar` e o ensaio seco.

## 5. Conferências e análises

- [x] 5.1 Ajustar a conferência de citações de `cobertura-por-base` ao registro novo: `BDn/<id>` cujo `id` não tem a forma de sondagem resolve só em `bases.BDn.execucoes` de `data/execucoes.json`; a citação de sondagem é da change `recursos-das-sondagens`. Verificação: os casos de citação válida, de execução inexistente e de registro ausente do autoteste passam; uma citação de execução cujo `id` só existe no arquivo de sondagens reprova; o autoteste sem `data/execucoes.json` marca só os casos de execução como não executados.
- [x] 5.2 Ajustar `busca derivar`, `conferencia fidelidade` e `conferencia sensibilidade` ao registro novo e ao cache, mantendo `identifica` e a coluna `duplicata_de`. Verificação: autoteste de derivação e de fidelidade passa com o registro novo, e `busca derivar` sobre uma execução registrada em arquivo temporário produz as contagens esperadas.
- [x] 5.3 Atualizar mensagens e orientações de `projeto pendencias` para `data/execucoes.json` e `busca registrar`, e retirar as menções ao arquivo misto. Verificação: sem o registro, a linha nomeia `busca registrar` e não contém "reconstitua"; `grep -rn "registro_execucao" src/rsl` não mostra nada.

## 6. Migração das 8 execuções atuais

- [x] 6.1 Registrar as 8 execuções (WoS e Scopus, EB2 a EB5) com `busca registrar`, usando o `data_hora` e os filtros do registro antigo e os arquivos de `data/execucoes/`. Verificação: as 8 entradas existem em `data/execucoes.json`, com `registros_lidos` igual ao do registro antigo e coleção no Zotero.
- [x] 6.2 Conferir a migração contra a derivação atual: contagens por base, identificadores e soma das duplicatas. Verificação: `busca derivar` (ensaio) e `dados conferir` passam; a diferença contra o resultado anterior é zero ou está explicada por um caso concreto.
- [x] 6.3 Depois de 6.1 e 6.2, remover `data/execucoes/` e apagar `data/registro_execucao.json`, o arquivo misto, que deixa de existir. As sondagens já foram migradas para `data/sondagens.json` pela change `recursos-das-sondagens`, e este passo não toca nesse arquivo. Verificação: `dados conferir` não relata problema do registro das execuções; `sondagens registrar` continua funcionando; `git status` mostra os dois removidos e `data/sondagens.json` intacto.

## 7. Skills, README e guia

- [x] 7.1 Reescrever `executar-expressoes-de-busca` para o fluxo novo: registro com filtros, importação para a coleção da execução, conferência de retorno e de contagem, e as regras de segurança inalteradas. Verificação: a skill cita `busca registrar`, `busca obter` e `data/execucoes.json`, e não cita `data/registro_execucao.json` nem `data/sondagens.json` como registro das execuções.
- [x] 7.2 Reescrever `controlar-duplicatas` para a deduplicação por script: chave exata, movimento para `duplicatas`, contagem de removidas, par duvidoso e conferência posterior. Verificação: a skill cita `busca deduplicar`, e não atribui a deduplicação ao Zoplicate nem à classificação automática de semelhança.
- [x] 7.3 Atualizar o mapa e as seções do `README.md` (`data/execucoes.json`, `[dados] sondagens`, origem do cache, comandos) e os comandos citados em `docs/procedimentos.md`. Verificação: `python3 -m rsl catalogo gerar` não relata comando inexistente, e as chaves citadas são as de `configuracao mostrar`.

## 8. Integração

- [x] 8.1 Rodar `projeto autoteste`, `documentos conferir`, `dados conferir` e `busca derivar` com a configuração do projeto. Verificação: os quatro passam, sem caso não executado por falta de registro.
- [x] 8.2 Rodar `openspec validate fluxo-da-execucao-de-busca --strict`. Verificação: sem erro nem aviso.

## Workflow follow-up

- Arquivar a change depois da revisão do pesquisador e sincronizar as specs `registro-das-execucoes`, `controle-de-duplicatas`, `cobertura-por-base`, `derivacao-das-expressoes`, `interface-de-comando` e `leitura-do-protocolo`.
- Revalidar as changes dependentes (`fluxo-das-sementes`, `avaliacao-dos-resultados-da-busca`, `recursos-das-sondagens`) contra `data/execucoes.json` e `[dados] sondagens`.
- Sem entrada em `data/historico.md` (decisão de ferramenta).

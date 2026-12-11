# 8\. Utilização de inteligência artificial
| :---: |

| Regra geral: a IA ordena, sugere e pré-preenche; o pesquisador decide, confere e assina. A IA acelera operações verificáveis e nunca substitui julgamento metodológico. Ferramentas e condições de uso: protocolo (`[protocolo] instrumentos`). |
| :---- |

## 8.1 Aplicações

| Módulo | Etapa | Aplicação da IA | Ferramenta de IA e versão | Verificação humana obrigatória |
| :---- | :---- | :---- | :---- | :---- |
| M3 | E1 — estratégias | Expansão de sinônimos e variantes para o controle terminológico | Claude.ai — modelo e versão registrados no commit que incorpora o resultado, a cada uso | Cada termo confrontado com o instrumento de referência antes de entrar na string. Enquanto a conferência não ocorrer, o termo é termo livre |
| M3 | E1 — estratégias | Consulta automatizada aos instrumentos declarados no protocolo (TBCI, UNESCO Thesaurus, ERIC Thesaurus e Brased/INEP), todos por cliente automatizado | `python3 -m rsl termos buscar` — pacote próprio do projeto; versão identificada pelo commit | A ferramenta recupera e registra; a classificação final e a incorporação de termos relacionados e específicos são do ReT com o VT |
| M3 | E2 — localização | Deduplicação semântica dos remanescentes, após a passagem por DOI e título | Claude.ai — modelo e versão registrados no commit que incorpora o resultado | Conferência dos pares marcados como duplicata; pares duvidosos não são fundidos |
| M3 | E3 — 1ª filtragem | Classificação assistida, em paralelo ao avaliador humano — não é avaliação independente | Claude.ai — modelo e versão registrados no commit que incorpora o resultado | O revisor não vê a saída da IA antes de registrar a sua decisão. Toda divergência vai a leitura humana; exclusões conferidas. A IA não exclui: o termo “avaliadores independentes” fica reservado aos revisores humanos |
| M3 | E4 — extração | Pré-preenchimento dos campos do formulário de fichamento a partir do texto completo | Claude.ai — modelo e versão registrados no commit que incorpora o resultado | Cada campo conferido no texto-fonte; os passos de citação e de analítica são integralmente humanos |
| M4 | E1 — interpretação | Agrupamento preliminar de conceitos para o glossário e coocorrência de termos | Claude.ai — modelo e versão registrados no commit que incorpora o resultado | Definições e fontes validadas pelo pesquisador |
| M4 | E2 — redação | Revisão de clareza, coesão e consistência terminológica | Claude.ai — modelo e versão registrados no commit que incorpora o resultado | O texto e os argumentos são de autoria humana |
| Todos | Transversal | Automação dos procedimentos repetitivos da revisão, segundo instruções versionadas no repositório do projeto | Agente de IA, com instruções versionadas, skills e MCPs próprios; versão identificada pelo commit | Cada execução registrada no histórico do repositório (commit ou change), com a saída conferida antes de ser incorporada |

## 8.2 Orientações gerais de uso

| Condições de uso, não recomendações. |
| :---- |

| Fronteira | O que significa na prática |
| :---- | :---- |
| Nenhuma exclusão só por IA | A IA marca um item como provavelmente irrelevante; a exclusão só se efetiva por decisão humana registrada. Nenhum estudo sai do portfólio sem alguém ter decidido que sai |
| Dupla avaliação humana preservada | As três filtragens são feitas por dois revisores humanos independentes, e o índice kappa é calculado NAS TRÊS, entre eles, nunca com a IA, e sempre antes do desbloqueio do modo cego de cada rodada. A 3ª filtragem é, além disso, feita sem assistência de IA na decisão. A concordância entre a IA e o humano, se reportada, é métrica auxiliar e aparece em separado |
| Independência do julgamento humano | O revisor registra a sua decisão sem acesso à classificação da IA e sem acesso à decisão do outro revisor. A saída da IA só se abre depois do desbloqueio da rodada, e serve à conferência das divergências, não à formação da decisão |
| Nenhuma referência sem verificação | Toda referência sugerida ou normalizada por IA é conferida no registro da base ou no próprio documento |
| Nenhum resultado sem evidência | Nenhuma extração entra no procedimento de busca sem conferência no texto-fonte, e nenhum termo é apresentado como descritor autorizado sem o registro da consulta que o confirmou. Falha de consulta não é registrada como ausência: a linha permanece pendente |
| Rastreabilidade registrada | Ferramenta, modelo, data e finalidade de cada uso ficam no histórico do repositório (seção 8.3) |
| Autoria e declaração | A IA não é autora nem co-autora, conforme as diretrizes do ICMJE e do COPE. O uso é declarado na seção de métodos do relatório, na forma exigida pelo periódico-alvo |
| Licenciamento e confidencialidade | Não se submetem a serviços de terceiros textos completos cujas licenças o proíbam, nem dados pessoais porventura presentes nos documentos. Preferem-se ferramentas que não retenham o conteúdo submetido para treinamento. As cláusulas de uso dos metadados das bases com ferramentas de IA são conferidas antes das buscas |

## 8.3 Forma de registro — exigência de rastreabilidade

| Todo uso de IA fica registrado no histórico do repositório do projeto (git), e não em artefato próprio: o commit que incorpora um resultado produzido ou conferido com assistência de IA declara a ferramenta, o modelo, a finalidade e a conferência humana; a alteração de comportamento passa pela change do OpenSpec, que guarda proposta, desenho e tarefas. O uso fora do repositório (Claude.ai, ChatGPT, Gemini) registra-se no commit que incorpora o seu resultado. A decisão sobre a política de uso de IA, e não cada uso, registra-se na mensagem do commit que a introduz (skill `registrar-decisao`). |
| :---- |

| Regras de operação. (1) O registro é feito no momento da incorporação, não reconstituído depois. (2) Os registros específicos — o da validação terminológica e o das execuções das buscas — não duplicam ferramenta e versão: a versão é a do commit. (3) A declaração de uso de IA na seção de métodos do relatório é redigida a partir do histórico do repositório. |
| :---- |

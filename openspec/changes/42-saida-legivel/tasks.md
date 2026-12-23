# Tarefas

Grupos do autoteste: `PYTHONPATH=src python3 -m rsl projeto validar --autoteste --grupo CHAVE`.

Regras que valem para todos os blocos:
- não reescrever o texto das mensagens além do necessário para a quebra, o resumo ou o modo;
- caso do autoteste que casava texto da saída e quebrou: passar `--verbose`, ler pela junção
  das linhas ou pela forma JSON. Nunca afrouxar a conferência (AGENTS.md §8);
- arquivos gravados e documento `--json` não mudam, salvo ganhar `resumo` e deixar de trazer
  `acoes`;
- os blocos 4 a 6 só acrescentam `registra_resumo` e `detalhe`; a mecânica é dos blocos 1 a 3.

## 1. Largura configurável e quebra por construção

- [x] 1.1 `config.py`: seção `apresentacao` no `ESQUEMA`, chave `largura` em `OPCIONAIS`,
  padrão 80, domínio inteiro 40–200; fora do domínio, `ConfiguracaoInvalida` nomeando
  `[apresentacao] largura`. Acessor `Configuracao.largura`. `projeto mostrar --configuracao`
  exibe valor e origem. `config.toml`: seção comentada com o padrão. Pronto: grupo
  `configuracao`, com casos novos para ausente (80), 100 e 20 (CONFIGURACAO).
- [x] 1.2 `saida.py`: largura em uso num estado empilhável (padrão 80) e fluxo de quebra
  (decisão 1 do design), com recuo de continuação e exceção da palavra indivisível.
  `LARGURA_DA_ACAO` (`saida.py`) e `LARGURA_DO_BLOCO` (`achados.py`) leem a largura em uso;
  `le_bloco_acoes` continua desfazendo a quebra.
- [x] 1.3 `__main__.py`: depois da carga do `Contexto`, fixar a largura da configuração;
  envolver stdout e stderr do subcomando no fluxo, fora do destino reservado por `em_json`.
  `_Parser`/`tabela_de_comandos.monta`: formatter da ajuda com `width` = largura (80 antes da
  carga). Pronto: `buscas importar -h` e `protocolo validar` sem linha acima de 80, salvo
  palavra indivisível; `protocolo validar --json` é JSON válido.
- [x] 1.4 Autoteste (grupo `interface`): caso que injeta impressão de 120 caracteres em
  largura 80 e prova a quebra; caso que planta escrita que contorna o fluxo e prova que a
  conferência de largura a acusa, nomeando a linha. Atualizar os casos de "forma textual dos
  blocos de achados" (grupo `validacao`) de 100 para a largura em uso.
- [x] 1.5 Rodar o autoteste completo e commitar o bloco.

## 2. Fecho único: RESUMO, ações e código

- [x] 2.1 `saida.py`: coletor de resumo empilhável (`em_resumo`, `registra_resumo`,
  `bloco_resumo`), no máximo cinco linhas; sem resumo, linha de defeito do script análoga a
  `ACAO_NAO_DECLARADA`. `imprime_json` injeta `resumo`; ações corretivas não entram no JSON.
- [x] 2.2 `__main__._fecha`/`main`: imprimir sempre `RESUMO`; em código ≠ OK, `AÇÕES
  CORRETIVAS` e a linha do código; `garante_acao` em todo código ≠ OK. Com `--json`, nada
  textual no stdout.
- [x] 2.3 Ações das exceções tipadas (`erros.py`): `ConfiguracaoInvalida` (chave e arquivo),
  `ProtocoloInvalido` (documento e seção), `DadosInvalidos` (arquivo e comando que o produz),
  `FonteExterna` (abrir o Zotero ou repetir com `--copia`; execução do pesquisador).
  `_Parser.error` e a falta de subcomando registram `python3 -m rsl <componente> <ação> -h`
  e o resumo do erro de uso. PARCIAL do autoteste e do `--tudo` registram a ação de repetir
  o comando completo.
- [x] 2.4 Autoteste (grupo `interface`): comando injetado sem resumo é acusado, nomeando o
  comando; comando que termina DADOS sem ação é acusado; ordem `RESUMO`, ações, código;
  JSON com `resumo`. Cada conferência prova que reprova o defeito
  injetado e falha quando desligada.
- [x] 2.5 Rodar o autoteste completo e commitar o bloco. Nesta altura, comandos ainda sem
  resumo mostram a linha de defeito; os blocos 4 a 6 os resolvem.

## 3. Modo enxuto e `--verbose` em todo comando

- [x] 3.1 `tabela_de_comandos.py`: `--verbose` acrescentado a todo comando e aceito com
  qualquer atributo pela montagem (sai das `restritas` de `projeto validar`), com ajuda
  única. `--detalhado` implica `--verbose` no autoteste e em `projeto avaliar`.
- [x] 3.2 `saida.py`: modo verboso empilhável, fixado pelo `main`, e `detalhe(*linhas)`, que
  só imprime no modo verboso. As chamadas aninhadas (autoteste, `projeto validar --tudo`)
  herdam o modo do comando.
- [x] 3.3 `achados.py`: achados de tipo em `SEM_ACAO` só no modo verboso; o bloco que fica
  vazio no modo enxuto não imprime cabeçalho.
- [x] 3.4 Autoteste (grupo `interface`): todo comando da tabela aceita `--verbose`, provado
  pela montagem; numa cópia da tabela, comando sem `--verbose` reprova a montagem. Grupo
  `validacao`: relato de medida ausente sem `--verbose` e presente com ele; código igual nos
  dois modos.
- [x] 3.5 Rodar o autoteste completo e commitar o bloco.

## 4. Resumo e enxugamento: projeto, protocolo, termos, expressões e sementes

Em cada comando: `registra_resumo` com o desfecho (conferido, gerado ou medido, contagens, e
se gravou); item aprovado ou sem mudança, tabela de conferência e caminho de fonte por
`detalhe`; tabela de largura fixa que não cabe sai como `chave: valor` (decisão 2).

- [x] 4.1 `projeto mostrar` (só resumo; a vista sai inteira), `projeto avaliar`, `projeto
  gerar`, `projeto atualizar`, `projeto validar` (atributos fora de `--tudo` e
  `--autoteste`; o autoteste já tem conclusão, que vira o resumo).
- [x] 4.2 `protocolo validar` (tabela das execuções como lista) e `protocolo gerar`
  (`coerencia.py`, `protocolo_legivel.py`).
- [x] 4.3 `termos validar`, `termos padronizar`, `termos buscar`, `termos sugerir`, `termos
  ensaiar` (`termos/`), `expressoes gerar`, `expressoes contar`, `sementes sincronizar`
  (`sincronizacao_sementes.py`).
- [x] 4.4 Pronto: nenhum desses comandos mostra a linha de defeito do resumo; grupos
  `protocolo`, `validacao`, `versao`, `sementes`, `geracao` e `configuracao` aprovam.
- [x] 4.5 Rodar o autoteste completo e commitar o bloco.

## 5. Resumo e enxugamento: buscas

- [x] 5.1 `buscas iniciar`, `buscas gerar`, `buscas sondar`, `buscas validar`
  (`adaptadores/`, `sondagens.py`).
- [x] 5.2 `buscas importar`, `buscas obter`, `buscas versionar`, `buscas expurgar`
  (`busca/execucao.py`, `busca/registro.py`).
- [x] 5.3 Pronto: nenhum desses comandos mostra a linha de defeito do resumo; grupos
  `procedimentos`, `lote`, `busca` e `zotero` aprovam.
- [x] 5.4 Rodar o autoteste completo e commitar o bloco.

## 6. Resumo e enxugamento: indicadores e corpus

- [x] 6.1 `indicadores gerar`, `indicadores medir` (as execuções "atualizada" vão para
  `detalhe`, e o resumo traz a contagem), `indicadores diagnosticar`, `indicadores simular`
  (`busca/indicadores.py`, `busca/recuperacao.py`, `busca/fidelidade.py`,
  `busca/sensibilidade.py`, `busca/anatomia.py`, `busca/simulacao.py`).
- [x] 6.2 `corpus deduplicar`, `corpus complementar`, `corpus derivar`, `corpus filtrar`,
  `corpus contar`, `corpus validar` (`busca/deduplicacao.py`, `busca/complemento.py`,
  `busca/derivacao.py`, `auditoria_corpus/`).
- [x] 6.3 Pronto: nenhum dos 33 comandos mostra a linha de defeito do resumo; grupos
  `indicadores`, `busca` e `corpus` aprovam.
- [x] 6.4 Rodar o autoteste completo e commitar o bloco.

## 7. Validação agregada

- [x] 7.1 `avaliacao/agregada.py`: tabela das citações só com `--verbose`; seções das
  citações com código ≠ OK, com as ações de cada uma; o resultado (rodaram, aprovaram,
  reprovaram, puladas) vai para o `RESUMO`; o bloco final reúne as ações de todas as
  citações com código ≠ OK, cada uma com as suas citações. As citações rodam no modo do
  comando.
- [x] 7.2 Autoteste (grupo `avaliacao`, caso da validação agregada): resultado no
  resumo; ação de citação DADOS no bloco final; tabela ausente no modo enxuto. Pronto: o
  grupo aprova.
- [x] 7.3 Rodar o autoteste completo e commitar o bloco.

## 8. Documentação

- [x] 8.1 `README.md`: códigos de saída e fecho (`RESUMO`, ações em todo código ≠ OK),
  `--verbose` e `[apresentacao] largura`. `.agents/skills/revisar-projeto/SKILL.md`: onde
  cita o bloco só na REPROVADO ou `--verbose` só no autoteste. AJUDA de `__main__.py`
  coerente com o fecho.
- [x] 8.2 Medir de novo, sem `--gravar`, `protocolo validar`, `projeto mostrar`, `buscas
  validar` e `indicadores medir --recuperacao`: nenhuma linha acima da largura fora da
  palavra indivisível; relatar as contagens antes e depois no relatório do bloco.
- [x] 8.3 Rodar o autoteste completo e commitar o bloco.

## 9. Correção — achados da verificação

- [x] 9.1 `avaliacao/agregada.py`: capturar o stderr da citação com `--json` e ler dele o
  bloco `AÇÕES CORRETIVAS`, mantendo `saida` só com o stdout; registrar as ações anotadas com
  as citações também nesse modo; atualizar os casos do autoteste que ainda simulam `acoes`
  no JSON. Pronto: `projeto validar --tudo --json`, `projeto avaliar --json` e
  `projeto validar --dependencias --json` não produzem `ACAO_NAO_DECLARADA`.
- [x] 9.2 `avaliacao/estado.py` / `avaliacao/comandos.py`: `projeto mostrar --json` não
  exporta `acoes` no topo, mantendo-o no estado para a forma textual, com caso que reprove
  o campo.
- [x] 9.3 Autoteste (grupo `interface`): aplicar `confere_largura`, `confere_resumo`,
  `confere_acao`, `confere_ordem_fecho` e `confere_json_resumo` à saída real de subcomandos
  da tabela (casos herméticos/representativos) e provar que defeito real injetado faz o
  autoteste falhar nomeando comando e linha.
- [x] 9.4 Autoteste (grupo `configuracao`): caso que executa comando ou relato sob config com
  largura 100 e exige a linha única de 95 caracteres, reprovando a remoção da aplicação da
  largura do contexto.
- [x] 9.5 `busca/recuperacao.py` e `avaliacao/agregada.py`: refluir literais já quebrados em
  ~90 colunas para que a quebra ocorra só no fluxo; na agregação, não reenvelopar linhas do
  filho já quebradas (ou executar o filho na largura descontado o recuo). Pronto: sem
  linhas órfãs em `indicadores medir --recuperacao` e `projeto validar --tudo`.
- [x] 9.6 Rodar o autoteste completo e commitar o bloco.

## 10. Correção — segunda verificação

- [x] 10.1 `achados.py`: `registra_acoes` registra `acoes_de(resultado, cfg)` para qualquer
  `resultado.codigo != Saida.OK` (não só `REPROVADO`), atualizando a docstring; caso em DADOS
  ou PROTOCOLO_ILEGIVEL não sai com `ACAO_NAO_DECLARADA`.
- [x] 10.2 `avaliacao/agregada.py` (`acoes_da_citacao`): ler `le_bloco_acoes` do stdout, ou
  do stderr no modo `--json`, para todo código ≠ OK; usar `orientacao(e.codigo)` só como
  fallback quando não houver bloco.
- [x] 10.3 `avaliacao/comandos.py` (`projeto atualizar --gravar`): registrar a ação já montada
  antes de retornar `Saida(codigo)`, qualquer que seja o código do filho.
- [x] 10.4 `__main__.py`: ler `[apresentacao] largura` do `config.toml` antes de montar o
  parser (80 se ausente ou ilegível), para a ajuda e o erro de uso respeitarem a largura
  configurada (caso com largura 40); ajustar a decisão 6 do `design.md`.
- [x] 10.5 `avaliacao/agregada.py` (`_argv`): só acrescentar `--json` quando a opção for
  aceita com o atributo já presente na citação (como `--catalogo` em `projeto gerar`);
  `projeto validar --tudo --json` deve ter código, reprovações e resumo iguais aos do textual.
- [x] 10.6 Rodar o autoteste completo e commitar o bloco.

## 11. Correção — terceira verificação

- [x] 11.1 `avaliacao/comandos.py:585,639,858`: em `projeto avaliar`, `projeto mostrar
  --dependencias --componente` (`cmd_impacto`) e `projeto validar --dependencias`
  (`_rubrica_valida`), registrar a ação (`e.relata()` ou `registra_acao(e.acao_corretiva())`)
  antes de retornar `Saida.DADOS` ao capturar `DadosInvalidos`.
- [x] 11.2 `busca/registro.py:1274,1281`: dar `tipo=A.REGISTRO_DE_EXECUCAO` (ou `acao`
  própria, nomeando `execucoes.toml` e o comando) aos dois `Problema(..., Saida.DADOS)` de
  `_problemas_lotes`, para `acoes_de` devolver ação.
- [x] 11.3 `busca/sensibilidade.py:606`: registrar com `registra_acao` a ação de registrar a
  consulta da geral da base pulada e repetir `indicadores medir --sensibilidade` antes do
  `continue`, para a base sem geral em DADOS não sair com `ACAO_NAO_DECLARADA`.
- [x] 11.4 Autoteste (grupo `validacao`): acrescentar caso de `Problema(..., Saida.DADOS)`
  sem `tipo`/`acao` que reprove a saída em DADOS sem ação e caso de comando que retorna
  DADOS por `DadosInvalidos` capturado, exigindo o bloco de ações com ação real.
- [x] 11.5 Rodar o autoteste completo e commitar o bloco.

## 12. Correção — quarta verificação

- [x] 12.1 `config.py:566`: `largura_do_arquivo` devolve 80 quando a configuração não valida,
  conferindo a validade do dado antes de aceitar a chave `largura`; em `__main__.py:153,158`,
  quando `Contexto.carrega` falhar, usar `S.LARGURA_PADRAO` (80) para a mensagem, o resumo, a
  ação, o erro de uso e a ajuda.
- [x] 12.2 Autoteste (grupo `configuracao`): caso de configuração inválida com
  `[apresentacao] largura = 100` provando que mensagem, resumo, ação, erro de uso e ajuda
  saem na largura 80.
- [x] 12.3 Rodar o autoteste completo e commitar o bloco.

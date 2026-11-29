# Tasks

## 1. Configuração e gramática

- [x] 1.1 Acrescentar `sondagens` ao `ESQUEMA["dados"]` de `src/rsl/config.py` e `sondagens = "data/sondagens.json"` ao `[dados]` do `config.toml`, com o comentário do conteúdo (uma entrada por base e sondagem, escrita só por `sondagens registrar`). Verificação: `python3 -m rsl configuracao mostrar` exibe a chave com o valor e a origem.
- [x] 1.2 Em `src/rsl/gramatica.py`, renomear o grupo `SONDAGEM` para "resultado de sondagem no arquivo de sondagens" e declarar `T_RES_SONDAGEM` com `leitura` do tipo inteiro e a descrição "uma por base e sondagem", retirando `resultado` e `estado` do esquema. Verificação: `python3 -m rsl documentos gramatica` traz o grupo com `leitura` inteiro e não traz `resultado` nem `estado`.
- [x] 1.3 Ajustar `src/rsl/autoteste/gramatica.py` e `src/rsl/autoteste/fontes.py` ao esquema novo: o resultado montado tem `leitura` inteira e o caso de campo retirado percorre o esquema novo. Verificação: `python3 -m rsl projeto autoteste` reprova o caso de campo retirado e de valor fora do domínio, e passa quando a validação correspondente é desligada.

## 2. Escrita e leitura do resultado

- [x] 2.1 Em `src/rsl/sondagens.py`, gravar em `dados.sondagens` (criando o arquivo com a base registrada quando ausente), substituir a entrada da mesma sondagem em vez de acrescentar, gravar `leitura` como número e manter a saída com a citação e a mudança a aplicar. Verificação: `python3 -m rsl projeto autoteste` prova o arquivo criado com uma base, a substituição no mesmo dia (mesmo `id`) e no dia seguinte (`id` novo), e a recusa sem evidência, sem data e com número de retornos errado.
- [x] 2.2 Em `src/rsl/procedimentos.py`, trocar `registro_de_execucao` por `sondagens_registradas`, que lê `dados.sondagens`, e `_resultados` por `_resultado`, que devolve a entrada única; a linha "Resultados registrados" mostra citação, data e número da leitura. Verificação: `python3 -m rsl procedimentos gerar wos` mostra uma linha por sondagem com resultado; com `data/sondagens.json` ausente, o roteiro sai sem essa linha e o comando não falha.
- [x] 2.3 Em `src/rsl/dados.py`, fazer `problemas_sondagens_registradas` ler o arquivo de sondagens, reprovar campo ausente, `id` repetido, sondagem repetida, leitura não inteira ou fora do intervalo e resultado não incorporado (inclusive citação diferente na `medicao`), e relatar a evidência sob `data/evidencia/sondagens/` que nenhum resultado cita; `_ids_do_registro` passa a receber os dois arquivos; arquivo de sondagens ilegível sai com DADOS. Verificação: cada caso novo do autoteste reprova com a conferência ligada e passa com ela desligada; `dados conferir` sai com REPROVADO enquanto a fonte não aplica o resultado.
- [x] 2.4 Em `problemas_registro`, retirar a tolerância `[] if "sondagens" in base else None`, de modo que a base sem `execucoes` reprove. A recusa da chave `sondagens` no registro passa ao esquema fechado da base do registro, que é da change `fluxo-da-execucao-de-busca` (D10). Verificação: `dados conferir` reprova um registro em que uma base só tem `sondagens`; as demais bases não são afetadas.
- [x] 2.5 Ajustar `src/rsl/autoteste/procedimentos.py` e `src/rsl/autoteste/dados.py`: substituir o caso de sufixo `-2` pelo de substituição, o de "registro criado traz todas as bases" pelo de criação com a base registrada, e transformar o relato do resultado não incorporado em problema. Verificação: `python3 -m rsl projeto autoteste` sem falha, com cada caso novo reprovando quando a validação correspondente é desligada.

## 3. Migração dos dados e das saídas

- [x] 3.1 Migrar `bases.BDn.sondagens` de `data/registro_execucao.json` para `data/sondagens.json`, guardando por (base, sondagem) só a entrada de maior `data_hora` e convertendo `leitura` para o número; remover a chave `sondagens` de cada base do registro. Verificação: BD1 fica com 8 entradas, BD2 com 9 (SD1 e SD3 com o `id` `-2`), BD3 com 21 (SD8 com o `id` `-2`) e BD4 com 0; `dados conferir` não reprova citação sem lastro nem resultado repetido. Depois da migração, o pesquisador decidiu dividir a SD3 da Scopus por idioma (SD3, SD11 e SD12, com os retornos e a evidência de 2026-11-25T20:05): BD2 passa a 11 entradas, e o `id` `sd3-2026-11-25-2` sai; só SD1 da BD2 e SD8 da BD3 ficam com o sufixo.
- [x] 3.2 Regenerar os quatro procedimentos de busca com `procedimentos gerar --gravar` e conferir a igualdade. Verificação: `python3 -m rsl documentos conferir` passa; os procedimentos da WoS, da Scopus e da ERIC mostram uma única linha de resultado nas sondagens que foram refeitas.
- [x] 3.3 Rodar o relato de evidência órfã e expurgar o que ele nomear, sem remover arquivo citado por qualquer entrada vigente. Verificação: `python3 -m rsl dados conferir` não relata evidência órfã, e cada arquivo removido não consta de nenhuma evidência do arquivo de sondagens; a evidência das três refeitas continua no disco, porque é compartilhada.

## 4. Skill, notas e documentação

- [x] 4.1 Revisar `.agents/skills/executar-sondagens-de-sintaxe/SKILL.md`, retirando o que a gramática, o gerador e a sinopse do comando já declaram (esquema dos campos, forma do roteiro, sintaxe de `sondagens registrar`, tabela de evidência por situação) e mantendo o método: o que apurar por categoria, desenho de controle e teste, leituras distinguíveis, limites do que uma sondagem autoriza e revisão de roteiro. Verificação: a skill não repete nome de campo nem a forma do bloco; não menciona `data/registro_execucao.json` como lugar do resultado; `python3 -m rsl catalogo gerar` não acusa a skill ausente do guia.
- [x] 4.2 Revisar as `notas_sintaxe.md` das quatro fontes, deixando só a ressalva própria da base que a tabela de sintaxe e o roteiro não trazem, sem repetir medição já registrada em `[[sintaxe]]`. Verificação: cada nota não cita `BDn/<id>` nem repete o resultado de uma sondagem; `python3 -m rsl documentos conferir` e `procedimentos gerar` passam nas quatro bases.
- [x] 4.3 Atualizar `README.md` (mapa: linha de `data/sondagens.json` e retirada de `sondagens` da linha do registro; "Três registros"; precedência da fonte sobre o resultado registrado) e a sinopse de `docs/procedimentos.md`, que passa a nomear o arquivo gravado por `sondagens registrar`. Verificação: o mapa nomeia os dois arquivos com o conteúdo certo e `python3 -m rsl configuracao mostrar` não aponta chave citada no README que não exista.
- [x] 4.4 Regenerar o catálogo de apoio, que lê o guia de procedimentos. Verificação: `python3 -m rsl catalogo gerar --gravar` e, em seguida, `python3 -m rsl catalogo gerar` sem diferença.

## 5. Isolamento entre sondagens e execuções (D10)

- [x] 5.1 Declarar em `src/rsl/gramatica.py` a forma do `id` de resultado de sondagem (`sd<n>-<data>`, com o sufixo `-<k>` admitido só nos migrados) e exibi-la no grupo do arquivo de sondagens. Verificação: `python3 -m rsl documentos gramatica` mostra a forma; `sondagens registrar` gera `id` nessa forma.
- [x] 5.2 Em `src/rsl/dados.py`, separar a conferência das citações por dono: a citação cujo `id` tem a forma de sondagem resolve só no arquivo de sondagens, e a menção ao arquivo de sondagens sem citação reprova; a conferência das sondagens não recebe o registro das execuções. `problemas_sondagens_registradas` reprova `id` fora da forma. Verificação: cada caso novo reprova com a conferência ligada e passa com ela desligada; a citação de sondagem existente só no registro das execuções reprova.
- [x] 5.3 Retirar de `problemas_registro` a reprovação específica da chave `sondagens`, substituída pelo esquema fechado da change `fluxo-da-execucao-de-busca` (tarefa 2.5 dela). Verificação: a conferência do registro das execuções não lê nem nomeia o arquivo de sondagens (a única relação é a forma de `id` reservada, declarada na gramática), e `grep -n sondag src/rsl/busca` não mostra nada; as skills não põem as sondagens no registro de execução.
- [x] 5.4 Pôr os casos de citação de sondagem no grupo "sondagens por base" do autoteste, sobre dados sintéticos e sem o registro das execuções. Verificação: com `data/execucoes.json` ausente, esses casos rodam, e nenhum caso não executado é de sondagem.

## 6. Integração

- [x] 6.1 Rodar as conferências do projeto com a configuração real: `projeto autoteste`, `documentos conferir`, `dados conferir` e `procedimentos gerar` (ensaio). Verificação: `projeto autoteste` sem falha e sem caso de sondagem não executado; `documentos conferir` com OK; `dados conferir` sem problema de sondagem (o problema do registro das execuções é da change `fluxo-da-execucao-de-busca`); ensaio de geração sem diferença nas quatro bases.
- [x] 6.2 Rodar `openspec validate recursos-das-sondagens --strict` e reler os deltas contra o implementado. Verificação: sem erro nem aviso, e cada requisito MODIFIED corresponde ao comportamento observado.

## 7. Correções da verificação

- [x] 7.1 Restringir em `src/rsl/gramatica.py` o sufixo `-<k>` aos `id` migrados, enumerados e congelados (`IDS_MIGRADOS_COM_SUFIXO`), em vez de admiti-lo em qualquer resultado. Verificação: `projeto autoteste` reprova `id` com sufixo fora dos migrados e aceita os migrados; `dados conferir` não reprova o arquivo real.
- [x] 7.2 Nomear as validações que o autoteste desliga (`dados.nao_incorporado`, `sondagens.exige_evidencia`, `gramatica.e_id_de_sondagem`) e acrescentar os casos "desligada". Verificação: com cada uma desligada, o defeito correspondente passa (o caso falharia).
- [x] 7.3 Em `sondagens_registradas`, recusar com DADOS o arquivo de sondagens que existe e é ilegível, em vez de gerar o roteiro sem os resultados. Verificação: `projeto autoteste` prova a recusa com o arquivo ilegível e a geração com o arquivo ausente.

## 8. Correções da segunda verificação

- [x] 8.1 Em `problemas_sondagens_registradas`, reprovar o campo fora do esquema do resultado de sondagem pelo predicado nomeado `dados.campos_fora_do_esquema`, que lê os campos de `T_RES_SONDAGEM`. Verificação: `projeto autoteste` reprova o campo retirado `estado` e o campo desconhecido gerado da declaração, e, com o predicado desligado, o defeito passa.
- [x] 8.2 Corrigir a descrição de `leitura` em `T_RES_SONDAGEM`, que repetia a regra da tabela. Verificação: `documentos gramatica` descreve `leitura` como o número de uma das leituras declaradas.
- [x] 8.3 Declarar `observacao` exigido em `T_RES_SONDAGEM`, como o requisito "Forma do resultado registrado" pede e `sondagens registrar` já grava. Verificação: `projeto autoteste` gera o caso de `observacao` ausente; `dados conferir` não reprova o arquivo real.
- [x] 8.4 Reescrever a `observacao` das entradas SD3, SD11 e SD12 da BD2 em `data/sondagens.json`, que citava, na forma de citação, o `id` extinto `sd3-2026-11-25-2`. Verificação: o `id` não consta do arquivo.

## Workflow follow-up

- Arquivar a change depois da revisão do pesquisador e sincronizar as specs `sondagens-por-base`, `fonte-do-procedimento`, `gramatica-do-protocolo`, `geracao-dos-procedimentos` e `cobertura-por-base`.
- Sem entrada em `data/historico.md`: a change registra decisão de ferramenta e de curadoria de artefato, e o resultado das conferências vai ao relato da change (README, "Três registros").

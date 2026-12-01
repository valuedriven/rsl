# Tasks

## 1. Marcador "sem equivalente" na leitura

- [x] 1.1 Declarar o literal do marcador em `src/rsl/gramatica.py` (design 5) e exibi-lo em `documentos gramatica`; verificar que a saída de `python3 -m rsl documentos gramatica` mostra o marcador e onde ele é admitido
- [x] 1.2 Em `src/rsl/leitura.py`, ler a célula que traz só o marcador como célula sem equivalente, numa estrutura própria, fora das listas de termos. Reprovar com PROTOCOLO_ILEGIVEL o marcador ao lado de termo, o marcador na coluna nativa e a célula só com outro traço. Verificar com autoteste sobre cópia em memória: cada recusa com caso que falha quando a regra é desligada, e o caso "marcador sozinho" com quadro, STR esperada e registro sincronizado idênticos aos da célula vazia
- [x] 1.3 Fazer a conferência estrutural entre idiomas de `documentos conferir` contar as células com marcador à parte das vazias; verificar com autoteste em memória e com `documentos conferir` no protocolo real, que não muda de código

## 2. Trava da etapa 1

- [x] 2.1 Implementar o cálculo das pendências da etapa 1 em `src/rsl/termos/validacao.py`: língua nativa = primeiro de `d["idiomas"]`; célula vazia de outro idioma com termo na célula nativa, nas três linhas; e reprovação da consistência do quadro (não a que depende do registro). Verificar com autoteste em memória: linha nativa vazia, "Termo livre" sem versão, marcador libera, célula parcial não é pendência, padronização não bloqueia
- [x] 2.2 Pôr a trava em `cmd_validar` antes da criação da `Rede` (design 3). Com pendência, o `--gravar` lista e sai com REPROVADO, sem requisição, sem gravar o registro e sem editar o protocolo. Verificar com autoteste que injeta `chamar` e falha se houver qualquer requisição ou arquivo alterado com a trava ligada, e demonstrar a falha com a trava desligada
- [x] 2.3 Incluir na listagem a seção das pendências da etapa 1, com cada célula (CT, linha, idioma), as duas saídas (versão ou marcador) e a declaração de que a completude é conferida por célula; verificar com `python3 -m rsl termos validar` no protocolo real, que lista as seis células vazias de "Termos sinônimos ou relacionados" sem rede e sem alterar arquivo

## 3. Conferência efêmera `--versao`

- [x] 3.1 Acrescentar `--versao FACETA IDIOMA TERMO...` em `src/rsl/__main__.py`, recusando com USO: faceta inexistente, idioma fora do cabeçalho ou nativo, nenhum termo, combinação com `--gravar` ou `--listar`. Atualizar a ajuda (não grava). Verificar com autoteste de cada recusa, sem requisição, e com `python3 -m rsl termos validar -h`
- [x] 3.2 Implementar a conferência (design 2), reusando o planejamento, a precedência e a pré-checagem da busca, e imprimindo por candidato o instrumento, o termo encontrado, a linha sugerida, a faceta e a linha em que o candidato já consta do quadro, e a validação manual quando não houver instrumento `Automático`. Verificar com autoteste sobre respostas em memória: descritor, entrada não preferida, só prefixo (sem linha), já no quadro, idioma só manual, FONTE_EXTERNA sem nova tentativa
- [x] 3.3 Provar no autoteste que o `--versao` não grava nada e nunca sugere "Termo livre". O autoteste deve falhar se o registro ou o protocolo mudarem, se aparecer linha sugerida por prefixo ou se aparecer "Termo livre" como linha
- [x] 3.4 Rodar os grupos do autoteste do controle terminológico (marcador, trava, versão, padronização, comando único) e verificar que saem sem falha e nomeiam os casos novos. O `projeto autoteste` completo depende de `documentos conferir`, cuja flexão por base e sincronia dos procedimentos não são escopo de `termos validar`; verificar que as falhas restantes são só essas, as mesmas da linha de base

## 4. Skill e documentos

- [x] 4.1 Atualizar `.agents/skills/estabelecer-controle-terminologico/SKILL.md`. Mudar a tabela de fases para as duas etapas, com a trava, e a ordem de trabalho. Incluir uma seção de versão: partir do conceito definido no protocolo e não da palavra; grau de equivalência (exata, parcial ou sem equivalente); conferir com `--versao`; nunca propor para "Termo livre"; o marcador só com autorização do ReT; a autoridade não atravessa a língua. Verificar que a skill não contradiz as specs da change, relendo os requisitos novos de `validacao-terminologica` e de `leitura-do-protocolo`
- [x] 4.2 Atualizar o passo de `docs/procedimentos.md` e, se citar as fases, o `README.md`; regenerar o bloco do catálogo com `python3 -m rsl catalogo gerar --gravar`; verificar com `documentos conferir`, que não reprova pelo catálogo
- [x] 4.3 Registrar a decisão de método no `data/historico.md` pela skill `registrar-decisao`: duas etapas com trava, versão pelo agente e conferida pelo `--versao`, "Termo livre" sem recomendação e o marcador. A entrada deve conter só a decisão, sem contagem nem constatação de estado

## 5. Quadro na forma sem flexão

- [x] 5.1 Em `src/rsl/termos/padronizacao.py`, recomendar a forma base de todo termo flexionado, sem a condição de maioria no singular; verificar com autoteste em memória (plural isolado, que a regra da maioria não apontaria, e termo na forma base, que não é relatado) e com `termos validar` no protocolo real
- [x] 5.2 No `--versao`, recomendar a forma base do candidato flexionado; verificar com autoteste sobre respostas em memória, sem gravar
- [x] 5.3 Atualizar a skill, o passo de `docs/procedimentos.md` e o histórico: o quadro prioriza a forma sem flexão, o plural é derivado por base (adaptador e procedimento), e a sincronia dos procedimentos é de `documentos conferir`

## 6. Dois comandos, listagem por termo e caixa baixa

- [x] 6.1 Separar `termos buscar` (etapa 2: `--gravar` sob a trava, `--sugerir`, `--versao`) de `termos validar` (etapa 1 e listagem, sem rede; `--gravar` sincroniza sem busca) em `src/rsl/termos/validacao.py` e `src/rsl/__main__.py`; atualizar as mensagens de `coerencia.problemas_sincronia` e de `dados.py`; verificar com autoteste (sincronização sem requisição; no mesmo estado, `termos buscar --gravar` travado) e com `termos validar` e `termos buscar --gravar --sugerir` (USO) no protocolo real
- [x] 6.2 Listar por bloco de verificação (consistência do quadro, sincronia do registro, validação nos instrumentos), CT e termo, cada ocorrência com a sugestão (`Arvore`); verificar com autoteste (ocorrência sob a fase, o CT e o termo; a forma plana seria detectada) e com `termos validar` no protocolo real
- [x] 6.3 Sugerir para a célula pendente a tabela órfã do registro do mesmo CT e idioma, em caixa baixa, com o aviso de que sai no próximo `--gravar`, e os candidatos dos instrumentos por `termos buscar --sugerir`; verificar com autoteste (filtro do idioma; `--sugerir` imprime no idioma da célula e não grava)
- [x] 6.4 Incluir o termo livre nativo na fase de outros idiomas de `termos buscar --gravar` (`idiomas.coleta`)
- [x] 6.5 Caixa baixa: recomendar a caixa baixa de todo termo com inicial maiúscula; adotar e substituir em caixa baixa; dispensar a substituição pelo plural; não recomendar `thesauru`; verificar com autoteste, cada regra com contraprova
- [x] 6.6 Atualizar a skill, o passo de `docs/procedimentos.md`, o `README.md`, o catálogo e o histórico

- [x] 6.7 Aceitar o hífen `-` sozinho como grafia do marcador "sem equivalente" (`gramatica.SEM_EQUIVALENTE_ALTERNATIVOS`); verificar com autoteste (hífen lido como o travessão; sem a grafia alternativa, reprovaria; `--` e hífen ao lado de termo reprovam; termo com hífen interno continua termo)
- [x] 6.8 Casamento pela forma base na consulta (`consulta.variante_de_numero`), depois do casamento pela grafia; não adotar o termo recomendado que é só o plural; apontar a reconsulta da tabela consultada antes da regra; verificar com autoteste, com contraprova da regra desligada
- [x] 6.9 `termos buscar --gravar` só consulta e grava o registro, sem a sincronização nem a listagem de `termos validar` (a trava imprime só as pendências da etapa 1); a substituição e a adoção pelo termo que já consta do mesmo CT não são propostas (`quadro.ja_no_mesmo_ct`); verificar com autoteste, com contraprova
- [x] 6.10 Comparar as formas entre idiomas com os acentos (`coerencia.grafia_entre_idiomas`): `taxonomia` (pt) e `taxonomía` (es) não são relatadas; verificar com autoteste em cópia do quadro, com contraprova da comparação sem acentos

## Workflow follow-up

- Sincronizar as specs e arquivar a change depois da verificação (`openspec-verify-change`).

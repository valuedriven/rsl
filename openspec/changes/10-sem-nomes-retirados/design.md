# Design

## Context

Estado no `main` em 2026-12-11, com a 06 arquivada:

- `config.py` mantém a tabela de chaves retiradas e o mapa das seções que mudaram de lugar,
  aplicados antes do esquema; o esquema de cada seção já recusa chave desconhecida, e a raiz
  recusa seção desconhecida.
- `coerencia.py` usa o mapa das seções que mudaram para reprovar caminho de seção retirada
  em arquivo versionado.
- Os esquemas de tabela (`dominio/esquema.py`) têm `retirados`: campo retirado reprova com
  mensagem própria antes da recusa genérica de campo desconhecido. Usos: capacidade
  `citacao`, `id` das sementes da fonte, `evidencia` das sondagens e dos resultados,
  `variantes` da prosa, `responsavel` dos procedimentos, `caminho` dos componentes da
  avaliação, campos do script nos termos e campos de decisão nos quadros.
- A conferência do `execucoes.toml` (hoje em `dados.py`; a 07 a move para o dono do registro)
  tem lista de campos retirados, mas a execução **não** tem esquema fechado: campo desconhecido passa.
- Outros pontos: opção oculta `--evidencia`; parâmetro renomeado do protocolo
  (`capacidade_triagem`); nomes antigos e renomeados no registro de consultas dos termos;
  recusa do CSV antigo de sensibilidade; nota de leitor retirado em `gramatica mostrar`;
  o autoteste dos nomes antigos de comando e os casos de "recusa desligada".
- A 06 reescreve quase todas as specs (deltas de citação) e acrescenta requisitos de recusa
  ("Nomes retirados…", "Ações retiradas…", "Prova da recusa…"): é a única pré-condição.
- 07 e 08 são refatorações sem spec que movem código que a 10 também toca (registro das
  execuções, resultados de sondagem, `coerencia.py`, `termos/*`); a 09 deixa à 10 a tabela
  de chaves retiradas e o requisito "Chaves retiradas pela organização por entidade". As três
  podem entrar antes ou depois da 10.

## Goals / Non-Goals

**Goals:** nenhum item retirado nomeado em spec, código ou autoteste; nenhuma migração nem
leitura de formato anterior; todo item fora do esquema continua reprovando, pela recusa
genérica.

**Non-Goals:** mudar regra vigente; só sai o que trata de item, formato ou estado anterior.

## Decisions

1. **A recusa genérica é a garantia.** Cada recusa específica sai só onde já existe a
   recusa genérica do mesmo item (comando fora da lista, opção desconhecida, chave ou seção
   fora do esquema, campo desconhecido, arquivo fora das chaves, parâmetro desconhecido).
   Onde não existe, fecha-se o esquema antes de tirar a recusa específica. Garantia por
   construção: o item antigo não passa em silêncio, só perde a mensagem que aponta o
   substituto.
2. **Execução com esquema fechado.** Cada execução do `execucoes.toml` passa a ter conjunto
   fechado de campos (os exigidos, entre eles `duplicatas`, e os opcionais `status` e
   `justificativa_divergencia`); campo fora dele reprova com
   DADOS, nomeando a execução e o campo. Substitui a lista de campos retirados.
3. **Regra de lugar vigente fica.** Campo que reprova porque o dado mora hoje em outro
   artefato — campos de decisão nos quadros (o quadro é só da forma) e campos do script nos
   termos (o registro de consultas é o lugar) — não é item retirado: a mensagem aponta a regra
   atual. Ficam, e o mecanismo dos esquemas passa a servir só a elas, com nome de "campo de
   outro lugar". Todos os demais usos de `retirados` saem.
4. **Deltas MODIFIED geradas do `main` no início da apply.** A 06 reescreve quase todas as
   specs atingidas; escrever as deltas agora produziria texto defasado. As deltas REMOVED,
   que dependem só do título, estão na change; as MODIFIED se geram na apply (tarefa 1),
   sobre o texto do `main` naquele momento, tirando de cada requisito só a frase ou o cenário
   do item retirado:
   - `arquivos-do-protocolo` "Protocolo de busca em arquivos por entidade": chave
     `[protocolo] busca` e cenário "Chave antiga"; a comparação com o Markdown anterior.
   - `acesso-ao-zotero` "Biblioteca e coleção das buscas na configuração": cenário da chave
     antiga.
   - `analise-da-sensibilidade` "Entrada da análise": cenário do arquivo no lugar antigo.
   - `cobertura-por-base` "Vocabulário vigente é a string do protocolo": cenário "Campo
     camadas declarado".
   - `derivacao-das-expressoes` "Arquivos de entrada e de saída lidos da configuração":
     cenário da chave antiga.
   - `catalogo-de-apoio` "Itens aninhados sob rótulo": rótulos retirados e os dois cenários.
   - `fonte-do-procedimento`: "Fonte localizada pela sigla" (pasta antiga), "Fragmentos de
     prosa com nome fixo" (`variantes`), "DOI da fonte casado com o arquivo de sementes"
     (tabela pelo `id`).
   - `organizacao-por-entidades` "Caminho escrito só na configuração": caminho de seção
     retirada, a lista de seções retiradas e o cenário dela.
   - `leitura-do-protocolo`: "Resultado parcial do autoteste declarado", "Parâmetros
     estruturais só do protocolo", "Autoteste prova as reprovações do controle
     terminológico", "Sem mínimo de termos por STR", "Arquivo mínimo de sementes fora do
     esquema reprova" e "Autoteste prova a reprovação do esquema mínimo": as frases e os
     cenários de chave, campo, forma ou chamada antigos; o cenário genérico de campo
     desconhecido fica.
   - `gramatica-do-protocolo` "Tabela de parâmetros de qualidade no contrato": cenário do
     limiar antigo; e a forma Markdown no cenário do título do controle terminológico.
   - `interface-de-comando`: "Ponto de entrada único" (parágrafo de nomes, scripts,
     subcomandos e grupos retirados e os cenários dele) e "Configuração dos registros da
     validação" (chaves e seção retiradas e os três cenários).
   - `relatorio-de-indicadores` "Volume da filtragem": parâmetro com o nome antigo.
   - `sondagens-por-base`: "Sondagem declarada como roteiro executável", "Registro recusado
     sem lastro", "Resultado registrado conferido", "Autoteste prova o roteiro e o registro"
     e "Resultado de sondagem em arquivo próprio": `evidencia`, `--evidencia` e o arquivo
     antigo.
   - `registro-das-execucoes`: "Registro das execuções em arquivo próprio" (a lista de campos
     proibidos passa a esquema fechado, decisão 2) e "Consulta registrada sem escape"
     (`[execucao] registro`).
   - `validacao-terminologica` "Registro por termo em TOML": campos retirados, nome antigo e
     novo juntos, layout anterior migrado e formato anterior; o cenário genérico de campo
     desconhecido fica. "Origem exigida com consulta": a tabela anterior lida como
     automática e o cenário "Layout anterior" (decisão 7).
   - `analise-da-sensibilidade` "Arquivo de sensibilidade versionado em analise/": cenário
     "Arquivo anterior à classificação por faceta" (decisão 7).
   - `gestao-dos-termos` "Autoteste prova a gestão dos termos": o caso da migração
     (decisão 6).
   - `interface-de-comando` "Lista fechada de ações": o verbo `migrar`, se nenhum outro
     comando o usar; "Configuração dos registros da validação" e "Chave de flexões fora de
     documentos" (se ainda existir): as menções a `termos migrar` (decisão 6).

   Ajuste, por decisão do pesquisador ao executar o bloco 1 (2026-12-11): o requisito cujo
   cenário, no `main`, tem título com item retirado ou com "retirado", "retirada", "antigo" ou
   "anterior" não sai por MODIFIED, que obrigaria a manter o cenário de título retirado. Sai por
   REMOVED, com o título do `main`, e volta por ADDED, com título de requisito novo, o texto
   vigente sem a frase do item retirado e as recusas reescritas como casos da recusa genérica,
   com título limpo. Seguem por MODIFIED, com título igual, só os requisitos cujos cenários já
   têm título limpo ("Arquivo mínimo de sementes fora do esquema reprova", "Autoteste prova a
   reprovação do esquema mínimo", "Lista fechada de ações" e "Autoteste prova a gestão dos
   termos"). Título antigo → título novo, por spec:

   - `arquivos-do-protocolo`: "Protocolo de busca em arquivos por entidade" → "Protocolo de busca lido dos arquivos por entidade"
   - `acesso-ao-zotero`: "Biblioteca e coleção das buscas na configuração" → "Biblioteca e coleção das buscas lidas da configuração"
   - `analise-da-sensibilidade`: "Entrada da análise" → "Entrada da análise de sensibilidade"
   - `analise-da-sensibilidade`: "Arquivo de sensibilidade versionado em analise/" → "Arquivo de sensibilidade em analise/ sob versionamento"
   - `cobertura-por-base`: "Vocabulário vigente é a string do protocolo" → "Vocabulário da cobertura é a string do protocolo"
   - `derivacao-das-expressoes`: "Arquivos de entrada e de saída lidos da configuração" → "Arquivos de entrada e de saída da derivação lidos da configuração"
   - `catalogo-de-apoio`: "Itens aninhados sob rótulo" → "Itens aninhados sob rótulo da gramática"
   - `fonte-do-procedimento`: "Fonte localizada pela sigla" → "Fonte localizada pela sigla da base"
   - `fonte-do-procedimento`: "Fragmentos de prosa com nome fixo" → "Fragmentos de prosa com nome do conjunto"
   - `fonte-do-procedimento`: "DOI da fonte casado com o arquivo de sementes" → "DOI da fonte casado com as sementes"
   - `organizacao-por-entidades`: "Caminho escrito só na configuração" → "Caminho de artefato escrito só na configuração"
   - `gramatica-do-protocolo`: "Tabela de parâmetros de qualidade no contrato" → "Tabela de parâmetros de qualidade no contrato da gramática"
   - `relatorio-de-indicadores`: "Volume da filtragem" → "Volume da filtragem do protocolo"
   - `leitura-do-protocolo`: "Resultado parcial do autoteste declarado" → "Autoteste parcial declarado como parcial"
   - `leitura-do-protocolo`: "Parâmetros estruturais só do protocolo" → "Parâmetros estruturais lidos só do protocolo"
   - `leitura-do-protocolo`: "Autoteste prova as reprovações do controle terminológico" → "Autoteste prova a reprovação do controle terminológico"
   - `leitura-do-protocolo`: "Sem mínimo de termos por STR" → "Sem mínimo de termos na STR"
   - `interface-de-comando`: "Ponto de entrada único" → "Ponto de entrada único dos comandos"
   - `interface-de-comando`: "Configuração dos registros da validação" → "Configuração dos registros de validação"
   - `geracao-dos-procedimentos`: "Composição dos blocos a partir da STR" → "Composição dos blocos de string por faceta"
   - `interface-de-comando`: "Nome de comando gravado em arquivo" → "Nome de comando escrito em arquivo"
   - `sondagens-por-base`: "Sondagem declarada como roteiro executável" → "Sondagem declarada em roteiro executável"
   - `sondagens-por-base`: "Registro recusado sem lastro" → "Registro de sondagem recusado sem lastro"
   - `sondagens-por-base`: "Resultado registrado conferido" → "Resultado de sondagem registrado e conferido"
   - `sondagens-por-base`: "Autoteste prova o roteiro e o registro" → "Autoteste prova o roteiro e o registro da sondagem"
   - `sondagens-por-base`: "Resultado de sondagem em arquivo próprio" → "Resultado de sondagem em arquivo da base"
   - `registro-das-execucoes`: "Registro das execuções em arquivo próprio" → "Registro das execuções em arquivo da base"
   - `registro-das-execucoes`: "Consulta registrada sem escape" → "Consulta registrada em forma literal"
   - `validacao-terminologica`: "Registro por termo em TOML" → "Registro por termo em arquivo TOML"
   - `validacao-terminologica`: "Origem exigida com consulta" → "Origem exigida com a consulta"

   Requisito criado ou reescrito por change arquivada antes da apply com cláusula de item
   retirado entra na mesma regra.
5. **Autoteste.** Sai todo caso de recusa específica e de "recusa desligada" de item
   retirado. Onde a decisão 1 ou 2 fecha um esquema que estava aberto, entra um caso da
   recusa genérica, com demonstração de que reprova quando o fechamento é desligado.
6. **Sem migração dos termos.** Decisão do pesquisador, em 2026-12-11: `termos migrar` sai,
   com o código, o autoteste, o verbo `migrar` da lista fechada de ações (se nenhum outro
   comando o usar) e os requisitos. A migração foi feita, e os arquivos de destino existem
   desde 2026-12-09, de modo que o comando só recusaria. A leitura do registro de consultas
   deixa de sugerir `termos migrar`.
7. **Sem leitura de formato anterior.** Decisão do pesquisador, em 2026-12-11: sai toda
   tolerância que aceita formato antigo e o converte na leitura — tabela de consulta sem
   `origem_da_consulta` lida como automática, amostra de sensibilidade sem `facetas`,
   reconsulta da tabela anterior ao casamento pela forma base, estado `nao executado` lido
   como `vencido` — e o que a 1.2 achar da mesma natureza. O formato antigo passa a reprovar
   pela regra vigente do arquivo. Antes de remover, a apply confere nos dados do projeto
   que nada cai na tolerância (em 2026-12-11, nada caía: 217 tabelas de consulta, 219
   entradas de sensibilidade, nenhum `nao executado`); se algo cair, para e relata.
8. **"Saídas preservadas" sai inteiro.** Decisão do pesquisador, em 2026-12-11 (alternativa
   a): o requisito compara com o estado anterior a uma change passada, sem como ser
   verificado. As exceções que ele lista não migram para outro requisito.
9. **Citação de `autoteste executar` na spec principal.** Decisão do pesquisador, ao executar
   o bloco 1: a spec principal `interface-de-comando` cita a ação retirada `autoteste executar`
   no requisito "Ações retiradas pela organização por entidade". Esse requisito é inteiro de
   item retirado e sai pela delta REMOVED (decisão 1); com ele sai a citação. Se alguma
   delta MODIFIED mantiver requisito que cite o nome, usa o vigente
   (`projeto validar --autoteste`) ou deixa o item, sem citação de change passada.
10. **Ajustes da verificação.** Decisões do pesquisador, ao executar a verificação:
   - `duplicatas` continua obrigatório no registro das execuções, como antes da change; só
     `status` e `justificativa_divergencia` são opcionais no esquema fechado (decisão 2).
   - As opções sem comando vigente que as specs ainda citavam (`--conferir`, `--mostrar`,
     `--autoteste` solto) trocam-se pelos comandos vigentes (`protocolo validar`,
     `projeto mostrar --configuracao`, `projeto validar --autoteste`) por deltas próprias;
     com isso a remoção da correspondência com os nomes das specs fica verdadeira.
   - O requisito sobre arquivo de decisões e de pendências sai por REMOVED+ADDED, com título
     novo e só a regra genérica, sem nomear as chaves de `[gestao]` que saíram.
   - `leitura_origem` é opcional no resultado de sondagem gravado (resultado sem ele continua
     aceito e os selados não mudam); o registro novo MUST gravá-lo. Exceção da decisão 7: a
     tolerância fica, e o requisito «Forma do resultado registrado» a diz sem citar formato
     anterior (delta MODIFIED).
   - Os dois ids de resultado de sondagem com sufixo (`IDS_COM_SUFIXO_ACEITOS`) continuam
     aceitos, enumerados e congelados; dados não mudam. Exceção da decisão 7, como
     `leitura_origem`: só a constante, o comentário e a mensagem de forma deixam de dizer
     «migrados».
   - O cenário «Procedimento gerado sem camadas» sai pelo mapeamento da decisão 4:
     `geracao-dos-procedimentos`: "Composição dos blocos a partir da STR" → "Composição dos
     blocos de string por faceta" (REMOVED+ADDED, sem o cenário).

## Risks / Trade-offs

- Configuração ou arquivo antigo reprova sem dizer o que substituiu o item; quem precisar
  consulta `git log`.
- Comportamento vigente descrito só nas exceções de "Saídas preservadas" (forma estrita de
  `facetas_exigidas`, semente recuperada pelo DOI, prefixo como indício, sigla do protocolo)
  perde o contrato se não houver outro requisito que o diga; o pesquisador aceitou o risco
  (decisão 8).
- Arquivo em formato antigo que reapareça (cópia de backup, restauração) reprova em vez de
  ser lido.
- Fechar o esquema da execução pode reprovar `execucoes.toml` hoje aceitos com campo extra:
  a apply roda `corpus validar` no projeto antes e depois e relata cada reprovação nova, sem
  editar o dado por conta própria.
- A lista da decisão 4 vem de um inventário de 2026-12-11; a tarefa 1 refaz o inventário no
  `main` do início da apply, por `grep`, antes de gerar as deltas.
- Com a 07 ou a 08 em paralelo, o mesmo arquivo muda nas duas branches: quem arquivar por
  último resolve o conflito de texto no `git merge main`, ou para e relata, conforme o
  `OPENCODE.md`. Nenhuma das duas muda regra, então o conflito é só de lugar.

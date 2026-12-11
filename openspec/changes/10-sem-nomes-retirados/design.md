# Design

## Context

Estado no `main` em 2026-12-11, com a 06 em verificação na branch dela:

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

**Goals:** nenhum item retirado nomeado em spec, código ou autoteste; todo item fora do
esquema continua reprovando, pela recusa genérica.

**Non-Goals:** `termos migrar` e as leituras de formato anterior; "Saídas preservadas" de
`derivacao-das-expressoes`; a pasta `openspec/changes/archive/`; a inconsistência de
"Convenção de nomes" (`busca`, `triagem`), que a 06 resolve.

## Decisions

1. **A recusa genérica é a garantia.** Cada recusa específica sai só onde já existe a
   recusa genérica do mesmo item (comando fora da lista, opção desconhecida, chave ou seção
   fora do esquema, campo desconhecido, arquivo fora das chaves, parâmetro desconhecido).
   Onde não existe, fecha-se o esquema antes de tirar a recusa específica. Garantia por
   construção: o item antigo não passa em silêncio, só perde a mensagem que aponta o
   substituto.
2. **Execução com esquema fechado.** Cada execução do `execucoes.toml` passa a ter conjunto
   fechado de campos (os exigidos e os opcionais declarados); campo fora dele reprova com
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
     novo juntos e formato anterior; o cenário genérico de campo desconhecido fica.

   Requisito criado ou reescrito por change arquivada antes da apply com cláusula de item
   retirado entra na mesma regra.
5. **Autoteste.** Sai todo caso de recusa específica e de "recusa desligada" de item
   retirado. Onde a decisão 1 ou 2 fecha um esquema que estava aberto, entra um caso da
   recusa genérica, com demonstração de que reprova quando o fechamento é desligado.

## Risks / Trade-offs

- Configuração ou arquivo antigo reprova sem dizer o que substituiu o item; quem precisar
  consulta `git log`.
- Fechar o esquema da execução pode reprovar `execucoes.toml` hoje aceitos com campo extra:
  a apply roda `dados validar` no projeto antes e depois e relata cada reprovação nova, sem
  editar o dado por conta própria.
- A lista da decisão 4 vem de um inventário de 2026-12-11; a tarefa 1 refaz o inventário no
  `main` do início da apply, por `grep`, antes de gerar as deltas.
- Com a 07 ou a 08 em paralelo, o mesmo arquivo muda nas duas branches: quem arquivar por
  último resolve o conflito de texto no `git merge main`, ou para e relata, conforme o
  `OPENCODE.md`. Nenhuma das duas muda regra, então o conflito é só de lugar.

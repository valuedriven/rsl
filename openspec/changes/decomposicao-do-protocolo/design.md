# Design

## Contexto

Situação verificada no repositório em 2026-12-09:

- `[protocolo] busca` aponta o protocolo de busca em Markdown, lido por `leitura.py` com a
  forma declarada em `gramatica.py` (títulos, níveis, cabeçalhos, rótulos de linha). A forma do
  Markdown é contrato: `leitura-do-protocolo` e `gramatica-do-protocolo` exigem cabeçalho exato,
  `### QTn (FCTn)`, célula separada por vírgula etc.
- `[protocolo] termos` aponta `controle_terminologico.toml`, com as decisões do pesquisador sobre
  cada termo (`[[termos]]`, `[[palavras]]`). O nome colide com o arquivo do quadro que o
  pesquisador quer.
- `[execucao] registro` é um JSON de 103 KB com 43 execuções; 70 % do volume é o campo `texto`
  (a consulta), em que toda aspa vira `\"`. Leitura medida: 1,7 ms.
- `problemas_caminho_literal` (`coerencia.py`) procura só o caminho resolvido de chave vigente.
  Passam sem aviso `tmp/perda_<base>.csv` (skill `avaliar-busca`) e
  `analise/sensibilidade_<base>.toml` (`[protocolo] glossario`), este de uma pasta que já não
  existe.

## Objetivos

- Cada entidade do protocolo de busca num TOML próprio, com esquema na gramática.
- Os valores que o leitor entrega aos subcomandos não mudam: a decomposição troca a forma, não
  o conteúdo.
- O protocolo legível continua existindo, como saída gerada.

Fora dos objetivos: `[protocolo] analise`, `geral` e `guia` (continuam em Markdown); `src/rsl`;
extração, busca retrospectiva, PRISMA e mapeamento do Zotero.

## Mapeamento

| Seção atual do protocolo de busca | Chave | Arquivo |
| --- | --- | --- |
| Questão geral (com o parágrafo PCC), questões específicas, facetas | `[protocolo] questoes` | `protocolo/questoes.toml` |
| QT1..QTn e Instrumentos para controle terminológico | `[protocolo] controle_terminologico` | `protocolo/controle_terminologico.toml` |
| Strings por faceta, expressões, notas operacionais, parâmetros de qualidade | `[protocolo] expressoes` | `protocolo/expressoes_busca.toml` |
| Critérios de elegibilidade | `[protocolo] criterios` | `protocolo/criterios_elegibilidade.toml` |
| Objetivos da pesquisa e nível de revocação; Escada de ajuste (com ordem e regra de decisão) | `[protocolo] revocacao` | `protocolo/niveis_revocacao.toml` |
| Bases de dados (com ordem e via), acervos especiais e pessoais, conjunto-semente (regras da taxa) | `[protocolo] fontes` | `protocolo/fontes_informacao.toml` |
| Procedimentos P1..P12 (sem a coluna Responsável; decisão 9) | `[protocolo] procedimentos` | `protocolo/procedimentos.toml` |
| Instrumentos, ferramentas, extração dos dados | `[protocolo] instrumentos` | `protocolo/instrumentos_ferramentas.toml` |
| decisões sobre termos (arquivo atual) | `[protocolo] termos` | `protocolo/termos.toml` |
| (saída) protocolo de busca legível | `[relato] protocolo` | `docs/protocolo_busca.md` |
| registro das execuções | `[execucao] registro` | `execucao/auditoria_corpus/registro_coleta.toml` |

`[relato]` é seção nova, versionada, com `pasta = "docs"` fechada como as demais: as saídas
finais da revisão.

## Decisões

1. **Nome do elemento preservado.** Cada tabela TOML leva na gramática o nome de exibição da
   tabela Markdown de que vem ("Expressões de busca", "Parâmetros de qualidade da busca",
   "Bases de dados"...). As mensagens e os requisitos que nomeiam o elemento continuam
   válidos; só mudam os que descrevem a forma Markdown (cabeçalho, nível de título, separador
   de célula). Alternativa descartada: renomear os elementos pelos nomes dos arquivos, que
   obrigaria a reescrever quase todas as specs sem ganho de comportamento.
2. **Quadro em listas por idioma.** Cada faceta é uma tabela `[[quadros]]` com `faceta` e as
   três linhas (`livre`, `descritores`, `relacionados`), cada uma uma tabela de listas por
   idioma. O separador por vírgula e o título `QTn (FCTn)` deixam de existir: o idioma é a
   chave, a faceta é o campo. O marcador "sem equivalente" continua sendo o único elemento da
   lista. O arquivo não aceita campo de decisão: decisão fica em `[protocolo] termos`.
3. **Prosa em campo declarado.** Os trechos de texto humano (parágrafo PCC, ordem e via das
   bases, acervos, regras do conjunto-semente, notas operacionais, ordem e regra de decisão da
   escada, extração) viram campos de texto declarados na gramática. A regra de hoje vale: o
   leitor não extrai parâmetro de prosa, salvo os trechos que já remetem aos parâmetros de
   qualidade pelo nome, que continuam conferidos.
4. **Migração com prova de equivalência.** Um script da change (`scripts/migra_protocolo.py`)
   converte o Markdown em TOMLs. Antes de retirar o Markdown, o leitor atual (Markdown) e o
   novo (TOML), executados sobre o protocolo real, têm de produzir a mesma estrutura lida; a
   diferença em qualquer campo impede a retirada. Garantia por construção: a perda na migração
   não passa em silêncio. O leitor Markdown permanece no projeto (decisão do pesquisador,
   2026-12-09): sai o `busca.md` como fonte configurada, não o leitor.
5. **Protocolo legível gerado.** `protocolo gerar [--gravar]` monta o Markdown na ordem do
   protocolo atual, com títulos e tabelas, só a partir dos TOMLs. O gerado não se edita;
   `documentos validar` reprova o defasado, como o procedimento por base. Não inclui
   `[protocolo] geral` nem `analise`, que já são legíveis.
6. **Registro de coleta em TOML.** Mesmo esquema lógico (`[bases.BDn]`,
   `[[bases.BDn.execucoes]]`), com `texto` em string literal multilinha (`'''`), que guarda a
   consulta sem escape. Escrito só por `execucoes importar`, com o escritor textual que o
   projeto já usa. O JSON passa a reprovar, nomeando a chave e o formato novo. A conversão é
   script da change, conferida pela igualdade das estruturas lidas.
7. **Caminho literal por pasta, não só por valor.** A conferência passa a reprovar também todo
   caminho relativo escrito em arquivo versionado cujo primeiro segmento seja a pasta de uma
   seção vigente (entidades, `[relato]`, `[temporarios]`, `[saidas]`) ou de uma seção retirada
   (as que a configuração já recusa nomeando a nova), com ou sem marcador (`<base>`, `{base}`,
   `*`). Assim pega o marcador genérico e o caminho antigo. Nomes fixos dentro da pasta da
   base continuam citáveis sozinhos (`adaptador.toml`), porque não começam por pasta.
8. **Deltas das demais specs por transformação.** Os requisitos que descrevem forma Markdown
   do protocolo ou o JSON do registro em `anatomia-da-perda`, `cobertura-por-base`,
   `derivacao-das-expressoes`, `geracao-das-strings`, `geracao-dos-procedimentos`,
   `interface-de-comando`, `sondagens-por-base`, `validacao-terminologica`,
   `relatorio-de-indicadores` e no resto de `leitura-do-protocolo` e `gramatica-do-protocolo`
   recebem MODIFIED na implementação, com o mesmo procedimento da change anterior (script de
   seleção, redação conferida, `openspec validate`). Os requisitos que só nomeiam o elemento
   ficam como estão (decisão 1).

9. **Alocação de pessoas fora do protocolo.** O procedimento não traz `responsavel`: quem
   executa cada atividade fica no plano (`tarefas.md`, a criar em `[gestao.plano]`), por decisão
   do pesquisador (2026-12-09). O campo reprova como retirado, nomeando o plano. A migração
   descarta a coluna Responsável e relata as células descartadas; a cobertura de texto da prova
   as exclui. Onde o Markdown não declarava Registro ou Ferramenta (P3–P7), o TOML declara
   `A definir`, que só vale como único elemento da lista.
10. **Gravadores e autoteste sobre o TOML.** `strings gerar --gravar` e `termos validar|padronizar
   --gravar` passam a editar os arquivos TOML, trocando só o valor afetado; os casos do
   autoteste que mutavam o Markdown passam a mutar o dado TOML. Sem isso, trocar a fonte
   configurada deixaria esses fluxos sem gravação e sem prova.

## Riscos e compromissos

- [Volume de reescrita em `leitura.py` e `gramatica.py`] → a prova de equivalência (decisão 4)
  e o autoteste por elemento exigido da gramática, que já existe e passa a cobrir os TOMLs.
- [O pesquisador edita o `busca.md` durante a change] → a migração roda sobre a versão
  corrente no momento da retirada, e a prova de equivalência é refeita ali.
- [Duas fontes para o termo continuam: o quadro e `[protocolo] termos`] → a sincronia atual
  (`termos validar --gravar`) não muda; agora as duas são TOML.
- [Conferência por pasta pode pegar texto que não é caminho] → só tokens com `/` e primeiro
  segmento igual a uma pasta configurada ou retirada; o autoteste traz o caso que não deve
  reprovar (URL, `src/rsl/...`).
- Memórias e skills citam `controle_terminologico.toml` no sentido antigo → atualizar no
  passo de referências.

## Plano de migração

1. Esquema novo na configuração e na gramática; leitores TOML ao lado do leitor Markdown.
2. Script de migração em ensaio; prova de equivalência sobre o protocolo real.
3. Gravadores e autoteste portados para o TOML (decisão 10).
4. `git mv` de `controle_terminologico.toml` para `termos.toml`; gravação dos TOMLs; retirada
   do `busca.md` como fonte configurada (o leitor Markdown fica); `protocolo gerar --gravar`.
5. Conversão do registro para TOML, com a igualdade das estruturas lidas.
6. Skills, README e guia citando as chaves novas; `documentos validar`, `dados validar` e
   `autoteste executar` sem reprovação.

Rollback: até o passo 4, o Markdown continua sendo a fonte; depois, `git revert` do commit
da retirada.

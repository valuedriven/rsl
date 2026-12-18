# Guia de procedimentos — módulos, etapas e passos

A revisão segue o **RS Banyan** (`[gestao.plano] introducao` §1.4): quatro módulos, catorze etapas e 63 passos do modelo.
As quatro adaptações do projeto — a definição do conjunto-semente, a geração dos
procedimentos de busca, as sondagens de sintaxe e a medição da recuperação das sementes do
conjunto-semente — não são passos próprios: estão descritas na Ordem do passo "Montar o
protocolo de revisão (IO 1)" (M3/E1), que concentra a montagem e a conferência do protocolo.
Os títulos de módulo e de etapa são os do `[gestao.plano] introducao` §1.4.

Cada passo é uma linha na forma genérica, válida para o modelo e para a prática do
projeto. O que é específico do projeto não está aqui: está na fonte indicada sob o passo.
A forma deste guia — títulos de módulo, etapa e prosa, passo e subitens — e o
significado de cada rótulo estão em `projeto mostrar --gramatica`; a
sinopse e os parâmetros de cada comando estão na ajuda (`-h`). Como executar, o mapa dos
caminhos e os códigos de saída: `README.md`.

Os passos não são numerados, e os demais documentos citam um passo pelo módulo, pela etapa
e pelo nome da atividade, nunca pelo ordinal. Valores de parâmetro e
limiar não se transcrevem: o valor em uso e a origem saem de `projeto mostrar --configuracao`.

Antes de qualquer etapa, e ao retomá-la, a primeira leitura do estado é
`projeto mostrar`: etapa inferida com a evidência, artefatos, execuções,
métricas, pendências e próximo passo, num comando só, sem gravar. A consistência pela rubrica
e o grafo da cascata são de `projeto avaliar`, `projeto validar --dependencias`
e `projeto mostrar --dependencias`; o grafo é `[gestao] avaliacao`.
Tratar um achado e registrar emenda continuam sendo decisão do pesquisador
(`registrar-decisao`).

---

## M1 — Planejamento (exequibilidade da revisão)

### E1 — Definição dos objetivos

- Realizar pesquisas preliminares sobre o tema de interesse
  - Documento: `[gestao.plano] introducao` §1.1
- Consultar professores e pesquisadores da área e discutir as intenções iniciais
- Elaborar o escopo da revisão e discutir com a orientação da pesquisa
  - Documento: `[gestao.plano] escopo` §2.1 a §2.4
- Elaborar os objetivos da revisão
  - Documento: `[gestao.plano] introducao` §1.2 e §1.3

### E2 — Avaliação da necessidade

- Pesquisar revisões sistemáticas anteriores
- Consultar biblioteca especializada no tema da pesquisa
  - Documento: `[protocolo] geral` §Bibliotecas especializadas; papel VT
    no `[gestao.plano] recursos` §4.2
- Decidir quanto à execução da revisão
  - Documento: `[gestao.plano] introducao` §1.1 e §2.2
  - Skill: `registrar-decisao`

### E3 — Viabilização dos instrumentos operacionais

- Preparar o protocolo de revisão sistemática (IO 1)
  - Documento: `[protocolo] geral`; `[protocolo] questoes`
- Preparar a tabela de composição do portfólio (IO 2)
  - Documento: `[gestao.plano] escopo` §2.3
- Preparar o fluxograma para revisão (IO 3)
  - Documento: `[gestao.plano] introducao` §1.4 (método de apresentação) e §6.3
- Preparar o formulário de fichamento (IO 4)
  - Documento: `[protocolo] instrumentos` §Instrumentos
- Preparar o glossário (IO 5)
  - Documento: `[gestao.plano] escopo` §2.3
- Definir a ferramenta de gestão de dados bibliográficos
  - Documento: `[protocolo] instrumentos` §Ferramentas; `[gestao.plano] recursos` §4.1
- Definir as ferramentas de visualização da informação

### E4 — Definição da equipe

- Relacionar os agentes potencialmente aptos a auxiliar na revisão
  - Documento: `[gestao.plano] recursos` §4.2
- Discutir e validar a proposta de equipe com a orientação
  - Documento: `[gestao.plano] recursos` §4.2
- Preparar a planilha de competências (IO 6)
  - Documento: `[gestao.plano] recursos` §4.2

### E5 — Elaboração do cronograma

- Relacionar a lista de tarefas inerentes a cada etapa
  - Documento: `[gestao.plano] cronograma` §3.2 e §3.3
- Discutir e validar a estimativa de prazos com a orientação
  - Documento: `[gestao.plano] cronograma` §3.1
- Preparar o cronograma (IO 7)
  - Documento: `[gestao.plano] cronograma` §3.2
  - Script: `projeto mostrar` — leitura do estado antes de decidir: etapa inferida com a evidência, artefatos, execuções, métricas, pendências e próximo passo; não grava
  - Skill: `revisar-projeto`

---

## M2 — Questão de revisão (direcionamento)

### E1 — Identificação de tópicos preliminares

- Consultar obras de referência da área
  - Dicionários e tesauros
  - Enciclopédias e manuais
  - Documento: `[protocolo] geral` §Obras de referência a consultar
- Consultar biblioteca especializada no tema
  - Documento: `[protocolo] geral` §Bibliotecas especializadas
- Verificar estudos iniciais acerca do tema
  - Documento: `[protocolo] geral` §Estudos inicialmente consultados acerca do tema da revisão

### E2 — Delimitação do assunto

- Especificar a temática da revisão
  - Documento: `[protocolo] geral` §Especificação da temática da revisão
- Delimitar a abordagem sobre a temática
  - Documento: `[protocolo] geral` §Delimitação da abordagem sobre a temática
- Identificar o objeto de estudo da revisão
  - Documento: `[protocolo] geral` §Objeto de estudo da revisão
- Especificar o objeto de estudo da revisão
  - Documento: `[protocolo] geral` §Objeto da revisão
- Redigir as questões de revisão e registrá-las no protocolo (IO 1)
  - Documento: `[protocolo] questoes` §Questão de revisão
  - Skill: `redigir-questoes-de-revisao`

---

## M3 — Pesquisa bibliográfica (busca e avaliação da evidência)

### E1 — Elaboração das estratégias de pesquisa

- Destacar as palavras significativas da questão de revisão
  - Destacar artigos e preposições
  - Documento: `[protocolo] questoes` §Facetas da questão de revisão
  - Skill: `destacar-termos-da-questao`
- Estabelecer o controle terminológico
  - Realizar levantamento da terminologia representativa da área de cobertura da revisão
  - Mapear de palavras-chave em linguagem natural para descritores em linguagem controlada
  - Declarar os termos excluídos da busca em `[excluidos]` do controle terminológico, fora das facetas, com lista por idioma do quadro; o termo excluído recebe tabela própria em `[protocolo] termos` (`faceta = "excluidos"`, só identificação, contagem e nota), sem consulta nem padronização, e compõe a `STRX`
  - Documentos: 
    - `[protocolo] controle_terminologico` §Controle terminológico, §Instrumentos para controle terminológico
  - Scripts:
    - `termos validar` - pendências do controle terminológico
    - `termos buscar` - pendências do controle terminológico
    - `expressoes gerar` - caso necessário
  - Skills:
    - `estabelecer-controle-terminologico`
    - `gerar-strings-de-busca`
- Elaborar as expressões de busca
  - Montar strings combinando palavras-chave e descritores
  - Compor a expressão de busca geral
  - Compor as expressões de busca complementares
  - Com a `STRX` presente, toda expressão vale como a composição seguida de `AND NOT (STRX)`, sem citar a `STRX` na composição
  - Documentos: 
    - `[protocolo] expressoes` §Strings de busca por faceta, §Expressões de busca e §Notas operacionais
  - Skills:
    - `elaborar-expressoes-de-busca`
- Definir os critérios de elegibilidade
  - Destacar intervalo temporal, idioma, tipo documental, fator de impacto de periódico, autor e artigo
  - Documentos:
    - `[protocolo] criterios` §Critérios de elegibilidade
  - Skills:
    - `definir-criterios-de-elegibilidade`
- Avaliar e definir as fontes de pesquisa
  - Definir bases de dados
  - Definir acervos especiais
  - Definir acervos pessoais
  - Documentos:
    - `[protocolo] fontes` §Fontes de informação (§Bases de dados, §Acervos especiais, §Acervos pessoais)
- Definir a ferramenta de gestão bibliográfica
  - Documentos:
    - `[protocolo] instrumentos` §Ferramentas; `[protocolo] procedimentos` §Procedimentos
- Montar o protocolo de revisão (IO 1)
  - Havendo termo excluído, declarar e verificar a negação da base em `[composicao] negacao` da estratégia (operador `AND NOT`, `NOT` ou prefixo `-`, campo e forma) e no `[[sintaxe]]` de categoria `negacao` do adaptador, oficial ou medida por sondagem; `buscas gerar` reprova a base sem negação verificada
  - Documentos:
    - `[protocolo] sementes`
    - `[protocolo] termos`
  - Scripts:
    - `sementes sincronizar` — plano entre o arquivo de sementes e a coleção do Zotero
    - `termos ensaiar` — cobertura lexical (dry run) das sementes
    - `buscas iniciar` — cria a pasta da base nova, sem sobrescrever
    - `buscas sondar` — roteiro completo da sondagem, sem gravar; com `--retorno`, registra o resultado no bloco do `sondagens.toml`; com `--folha`, grava a folha de sessão antes da sessão; com `--lote`, registra as sondagens preenchidas da folha ao fim da sessão
    - `buscas gerar` — ensaio da diferença para o procedimento gravado, sem gravar; com `--gravar`, substitui o procedimento inteiro, de forma atômica
    - `protocolo gerar` — ensaio da diferença para o protocolo consolidado legível (`[relato] protocolo`), sem gravar; com `--gravar`, substitui-o inteiro, de forma atômica, a partir dos arquivos de `[protocolo]` e do modelo de `[gestao] modelo_protocolo`
    - `protocolo validar` e `buscas validar` — conferem o protocolo e o procedimento gravado contra a geração
  - Skills: 
    - `revisar-projeto`, `definir-conjunto-semente`; `adaptar-base`; `sondar-base`; `executar-busca`; `avaliar-busca`
- Validar o protocolo
  - Enviar protocolo para validação do especialista
  - Documento: `[gestao.plano] qualidade` §6.1 (validação do protocolo por revisor expert)
  - Skill:
    - `revisar-projeto`
  - Script: 
    - `projeto validar --tudo`
  
### E2 — Localização dos estudos

- Realizar teste de aderência
  - Executar expressões de busca aleatoriamente
- Acessar fontes de pesquisa
  - Documentos: `[protocolo] fontes` §Bases de dados (ordem e via de acesso); 
    - procedimento de busca de cada base §1 (estado de verificação da sintaxe);
  - Skill: `executar-busca`
- Executar expressões de busca
  - Documento: 
    - `[protocolo] expressoes` §Expressões de busca e §Notas operacionais; 
    - procedimento de busca de cada base §4 (expressões e consultas) e §6 (Como executar, Variantes previstas e Ressalvas)
  - Scripts:
    - `buscas importar --retorno` — importa a exportação e registra a execução
    - `buscas importar --lote` — importa as execuções da rodada, uma por vez
    - `buscas obter` — recompõe o cache da execução
    - `buscas versionar` — plano da versão ativa por par; com `--gravar`, materializa o `estado` e move a coleção vencida para `obsoletas`
    - `buscas expurgar` — planeja o expurgo das versões vencidas, com a regra de segurança dos itens; com `--gravar`, apaga itens e coleções
  - Skill: `executar-busca`
- Avaliar resultados da fonte
  - Avaliar pertinência - relação entre perguntas de revisão e estudos
  - Avaliar relevância - capacidade do sistema de retornar estudos relevantes em relação à pergunta
  - Documento: `[protocolo] expressoes` §Notas operacionais
  - Scripts:
    - `indicadores medir --recuperacao` — recuperação das sementes na executada, contra o limiar, e na expressão de controle, informativa
    - `indicadores diagnosticar --recuperacao` — anatomia da perda, com atribuição de causa
    - `indicadores gerar` — indicadores de qualidade da busca; grava o relatório
    - `expressoes contar` — contagens das expressões derivadas, para a pertinência
    - `indicadores medir --fidelidade` — conjunto derivado contra a execução direta
    - `indicadores medir --sensibilidade` — perda da expressão de controle e amostra a classificar
    - `indicadores diagnosticar --sensibilidade` — analisa a perda da sensibilidade
    - `indicadores simular --sensibilidade` — simula a executada ampliada pelos termos escolhidos
  - Skill: `avaliar-busca`; índices na tabela abaixo
- Exportar metadados dos estudos 
  - Documento: `[protocolo] procedimentos` §Procedimentos; exportações intactas
    no caminho `[temporarios] execucoes` (mapa no `README.md`)
  - Script: `buscas obter` — recompõe o cache, exigindo os `registros_lidos`
  - Script: `corpus complementar` — planeja o preenchimento do resumo, das palavras-chave e do idioma no Zotero; com `--gravar`, preenche só os campos vazios
  - Skill: `executar-busca`
- Criar alertas de busca nas bases
  - Documento: `[gestao.plano] cronograma` §3.1
  - Skill: `executar-busca`
- Registrar os resultados quantitativos na tabela de composição do portfólio (IO 2)
  - Documento: `[gestao.plano] qualidade` §6.2; contagens em `[saidas] contagens`, gravadas por `expressoes contar`
  - Script: `expressoes contar` — grava as contagens em `[saidas] contagens`
  - Skill: `redigir-relatorio`

Índices da localização dos estudos: `[guia] indices`.

### E3 — Seleção dos estudos

- Realizar controle de duplicatas
  - Documento: `[protocolo] procedimentos` §Procedimentos; `[gestao.plano] qualidade` §6.2 (dupla
    passagem de deduplicação); marca `duplicata_de` em `[saidas] registros`
  - Skill: `controlar-duplicatas`
  - Script: `corpus deduplicar` — planeja a deduplicação; `--gravar` move e grava
  - Script: `corpus derivar` — registros com a marca `duplicata_de` da primeira passagem
- Filtrar estudos a partir da análise de títulos (1ª filtragem)
  - Realizar leitura exploratória
  - Destacar os títulos escolhidos
  - Localizar resumos, dados de identificação e links de acesso
  - Documento: `[protocolo] procedimentos` §Procedimentos; ordem de leitura em
    `[saidas] ordem_filtragem`
  - Skill: `filtrar-estudos`
  - Script: `corpus filtrar` — ordem de leitura em `[saidas] ordem_filtragem`
- Filtrar estudos a partir da análise de resumos (2ª filtragem)
  - Avaliar resposta as questões de revisão
  - Documento: `[protocolo] procedimentos` §Procedimentos
  - Skill: `filtrar-estudos`
- Filtrar estudos a partir da análise de textos completos (3ª filtragem)
  - Refinar lista de resumos selecionados
  - Documento: `[protocolo] procedimentos` §Procedimentos; `[gestao.plano] qualidade` §6.3
  - Skill: `filtrar-estudos`
- Aplicar os critérios de elegibilidade definidos
  - Documento: `[protocolo] criterios` §Critérios de elegibilidade
  - Skill: `definir-criterios-de-elegibilidade`; `filtrar-estudos`
- Realizar análise das listas de referências dos estudos selecionados
  - Documento: `[protocolo] procedimentos` §Procedimentos; `[protocolo] fontes` §Acervos especiais;
    `[gestao.plano] cronograma` §3.3 e §7
  - Skill: `conferir-referencia`
- Incluir estudos de acervos especiais e pessoais
  - Documento: `[protocolo] fontes` §Acervos especiais e §Acervos pessoais
    (nenhum dos dois é fonte autônoma de inclusão: o acervo pessoal compõe o conjunto-semente;
    a ausência de busca nos acervos especiais é limitação declarada no relato)
  - Skill: `definir-conjunto-semente`; `redigir-relatorio`
- Confirmar a seleção dos estudos
  - Análise dos textos completos
  - Avaliação dupla de revisores
  - Tratamento de divergências entre revisores
  - Documento: `[protocolo] procedimentos` §Procedimentos (concordância e
    terceiro revisor); `[gestao.plano] qualidade` §6.1 e §6.2 (kappa)
  - Skill: `filtrar-estudos`
  - Script: `corpus contar` — contagens do fluxograma PRISMA: a identificação e as duplicatas vêm do registro das execuções, e as etapas seguintes do mapeamento das coleções e etiquetas do Zotero; `--gravar` fixa o instantâneo das chaves

### E4 — Extração de dados

- Organizar os estudos arquivos do portfólio definitivo
  - Documento: convenção de nomeação no `README.md` §Convenções
  - Apoio: manual — gestão de arquivos pela convenção do `README.md`
- Padronizar os arquivos de fichamento
  - Documento: `README.md` §Convenções
  - Apoio: manual — gestão de arquivos pela convenção do `README.md`
- Coletar dados com o formulário de fichamento (IO 4)
  - Documento: `[protocolo] procedimentos` §Procedimentos; `[protocolo] instrumentos` §Instrumentos; uso de IA no `[gestao.plano] uso_ia` §8
  - Skill: `coletar-dados-dos-estudos`
  - Skill: `conferir-referencia`

---

## M4 — Discussão e redação

### E1 — Interpretação do conhecimento

- Realizar a análise bibliométrica dos estudos
  - Documento: `[gestao.plano] cronograma` §3.1; `[protocolo] fontes` §Bases de dados
  - Skill: `analisar-conteudo-dos-estudos`
- Realizar a análise de conteúdo dos estudos
  - Documento: `[protocolo] analise`;
    `[protocolo] procedimentos` §Procedimentos
  - Skill: `analisar-conteudo-dos-estudos`

### E2 — Registro e validação do conteúdo

- Redigir o texto final
  - Skill: `redigir-relatorio`
  - Skill: `analisar-conteudo-dos-estudos`
- Formatar as seções do relatório
  - Documento: `[gestao.plano] introducao` §1.4 (método de apresentação) e §6.3; declaração de uso de IA a partir do
    histórico do repositório, `[gestao.plano] uso_ia` §8.3
  - Skill: `redigir-relatorio`
- Revisar o conteúdo do texto final
  - Script: `projeto avaliar --gravar` — grava o retrato datado do dossiê em `[relato] avaliacao`, com o conteúdo de `--detalhado` e a data e a hora da avaliação; o código de saída é o do dossiê
  - Skill: `redigir-relatorio`; `conferir-referencia`

### E3 — Preparação textual e divulgação

- Revisar a língua e o estilo do texto final
  - Apoio: manual — revisão textual do pesquisador
- Traduzir o resumo do relatório
  - Apoio: manual — tradução pelo pesquisador
- Normalizar e formatar o relatório
  - Documento: `README.md` §Convenções
  - Skill: `conferir-referencia`; `redigir-relatorio`
- Registrar e publicar o relatório
  - Documento: `[gestao.plano] escopo` §2.3
  - Apoio: manual — submissão e registro fora do repositório

---

Conferências transversais: `[guia] conferencias`.

Catálogo de apoio: `[guia] apoio`.

# Guia de procedimentos — módulos, etapas e passos

A revisão segue o **RS Banyan** (`[gestao.plano] introducao` §1.4): quatro módulos, catorze etapas e 63 passos do modelo.
As quatro adaptações do projeto — a definição do conjunto-semente, a geração dos
procedimentos de busca, as sondagens de sintaxe e a medição da recuperação das sementes do
conjunto-semente — não são passos próprios: estão descritas na Ordem do passo "Montar o
protocolo de revisão (IO 1)" (M3/E1), que concentra a montagem e a conferência do protocolo.
Os títulos de módulo e de etapa são os do `[gestao.plano] introducao` §1.4.

Cada passo é uma linha na forma genérica, válida para o modelo e para a prática do
projeto. O que é específico do projeto não está aqui: está na fonte indicada sob o passo.
A forma deste guia — títulos de módulo, etapa e prosa, passo, subitens e marcadores do bloco
gerado — e o significado de cada rótulo estão em `gramatica mostrar`; a
sinopse e os parâmetros de cada comando estão na ajuda (`-h`). Como executar, o mapa dos
caminhos e os códigos de saída: `README.md`.

Os passos não são numerados, e os demais documentos citam um passo pelo módulo, pela etapa
e pelo nome da atividade, nunca pelo ordinal. Valores de parâmetro e
limiar não se transcrevem: o valor em uso e a origem saem de `configuracao mostrar`.

Antes de qualquer etapa, e ao retomá-la, a primeira leitura do estado é
`projeto mostrar`: etapa inferida com a evidência, artefatos, execuções,
métricas, pendências e próximo passo, num comando só, sem gravar. A consistência pela rubrica
e o grafo da cascata são de `projeto avaliar`, `dependencias validar`
e `dependencias mostrar`; o grafo é `[gestao] avaliacao`.
Promover um achado a `PDnn` e registrar emenda continuam sendo decisão do pesquisador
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
  - Script: `projeto mostrar` — leitura do estado antes de decidir: etapa inferida com a evidência, artefatos, execuções, métricas, pendências e próximo passo; não grava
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
  - Skill: `redigir-questoes-de-revisao`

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
  - Documentos: 
    - `[protocolo] controle_terminologico` §Controle terminológico, §Instrumentos para controle terminológico
  - Scripts:
    - `termos validar` - pendências do controle terminológico
    - `termos buscar` - pendências do controle terminológico
    - `strings gerar` - caso necessário
  - Skills:
    - `estabelecer-controle-terminologico`
    - `gerar-strings-de-busca`
- Elaborar as expressões de busca
  - Montar strings combinando palavras-chave e descritores
  - Compor a expressão de busca geral
  - Compor as expressões de busca complementares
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
  - Documentos:
    - `[protocolo] sementes`
    - `[protocolo] termos`
  - Scripts:
    - `sementes sincronizar` — plano entre o arquivo de sementes e a coleção do Zotero
    - `cobertura ensaiar` — cobertura lexical (dry run) das sementes
    - `base iniciar` — cria a pasta da base nova, sem sobrescrever
    - `sondagem executar` — roteiro completo da sondagem, sem gravar; com `--retorno`, registra o resultado no bloco do `sondagens.toml`; com `--folha`, grava a folha de sessão antes da sessão; com `--lote`, registra as sondagens preenchidas da folha ao fim da sessão
    - `base gerar` — ensaio da diferença para o procedimento gravado, sem gravar; com `--gravar`, substitui o procedimento inteiro, de forma atômica    
    - `protocolo gerar` — ensaio da diferença para o protocolo de busca legível (`[relato] protocolo`), sem gravar; com `--gravar`, substitui-o inteiro, de forma atômica, só a partir dos arquivos de `[protocolo]`
    - `documentos validar` — confere o protocolo e o procedimento gravado contra a geração    
  - Skills: 
    - `revisar-projeto`, `definir-conjunto-semente`; `adaptar-base`; `sondar-base`; `executar-busca`; `avaliar-busca`
- Validar o protocolo
  - Enviar protocolo para validação do especialista
  - Documento: `[gestao.plano] qualidade` §6.1 (validação do protocolo por revisor expert)
  - Skills:
    - `validar-protocolo` (pode usar outra IA para fazer revisão e incluir o relatório para análise)
    - `registrar-decisao`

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
    - `execucoes importar --retorno` — importa a exportação e registra a execução
    - `execucoes importar --lote` — importa as execuções da rodada, uma por vez
    - `execucoes obter` — recompõe o cache da execução
    - `execucoes versoes` — plano da versão ativa por par; com `--gravar`, materializa o `estado` e move a coleção vencida para `obsoletas`
    - `execucoes expurgar` — planeja o expurgo das versões vencidas, com a regra de segurança dos itens; com `--gravar`, apaga itens e coleções
  - Skill: `executar-busca`
- Avaliar resultados da fonte
  - Avaliar pertinência - relação entre perguntas de revisão e estudos
  - Avaliar relevância - capacidadade do sistema em retornar estudos relevantes em relação a pergunta
  - Documento: `[protocolo] expressoes` §Notas operacionais
  - Scripts:
    - `recuperacao medir` — recuperação das sementes na executada, contra o limiar, e na expressão de controle, informativa
    - `recuperacao diagnosticar` — anatomia da perda, com atribuição de causa
    - `indicadores gerar` — indicadores de qualidade da busca; grava o relatório
    - `expressoes derivar` — contagens das expressões derivadas, para a pertinência
    - `fidelidade medir` — conjunto derivado contra a execução direta
    - `sensibilidade medir` — perda da expressão de controle e amostra a classificar
    - `sensibilidade diagnosticar` — analisa a perda da sensibilidade
    - `sensibilidade simular` — simula a executada ampliada pelos termos escolhidos
  - Skill: `avaliar-busca`; índices na tabela abaixo
- Exportar metadados dos estudos 
  - Documento: `[protocolo] procedimentos` §Procedimentos; exportações intactas
    no caminho `[temporarios] execucoes` (mapa no `README.md`)
  - Script: `execucoes obter` — recompõe o cache, exigindo os `registros_lidos`
  - Script: `registros complementar` — planeja o preenchimento do resumo, das palavras-chave e do idioma no Zotero; com `--gravar`, preenche só os campos vazios
  - Skill: `executar-busca`
- Criar alertas de busca nas bases
  - Documento: `[gestao.plano] cronograma` §3.1
  - Skill: `executar-busca`
- Registrar os resultados quantitativos na tabela de composição do portfólio (IO 2)
  - Documento: `[gestao.plano] qualidade` §6.2; contagens em `[saidas] contagens`, gravadas por `expressoes derivar`
  - Script: `expressoes derivar` — grava as contagens em `[saidas] contagens`
  - Skill: `redigir-relatorio`

#### Índices da localização dos estudos

Medidos sobre as execuções registradas nos `execucoes.toml` das pastas das bases (TOML). Limiar e origem: o protocolo
prevalece onde declara; o padrão está em `[padroes]` do `config.toml`; o valor em uso e a
origem saem de `configuracao mostrar`. Saídas em `[saidas]`, na pasta `[saidas] pasta`.

| Índice | O que mede | Numerador / denominador | Limiar e origem | Script ou manual | Saída |
| --- | --- | --- | --- | --- | --- |
| Retorno declarado × lido | se a exportação traz o número de registros que a base exibiu | igualdade entre `--retorno` e os registros lidos do arquivo | igualdade; divergência só com `--justificar` (ressalva no procedimento de busca da base) | `execucoes importar`; `expressoes derivar` reconfere e para com DADOS se o arquivo mudou | `execucoes.toml` da base (`registros_lidos`, `estado`) |
| Contagens bruta e única | registros por base e por expressão, executada e derivadas | contagem, com e sem duplicatas; a expressão de controle fica fora | sem limiar; derivada só se aceita após a fidelidade | `expressoes derivar` | `[saidas] contagens` |
| Duplicatas | registros repetidos no mesmo DOI ou título normalizado, entre as execuções registradas da executada | contagem; nada é apagado | sem limiar | `registros derivar` | `[saidas] registros`, coluna `duplicata_de` |
| Recorte temporal | registros dentro, fora e sem ano | contagem por situação | linha "fora" igual a zero; recorte no critério de intervalo temporal do protocolo, padrão `recorte_ano_min` | `registros derivar` (terminal) | `[saidas] registros`, coluna `recorte` |
| Âncoras não confirmadas | registros únicos em que o casamento local não confirma as âncoras | sem âncora confirmada / registros únicos | sem limiar: aviso, nenhum registro descartado | `registros derivar` (terminal) | `[saidas] registros`, coluna `ancoras_confirmadas` |
| Ordem de filtragem | ordem de leitura da 1ª filtragem, não critério | riqueza das expressões atingidas, recência e ano | `[busca] ano_recencia` | `filtragem derivar` | `[saidas] ordem_filtragem` |
| Recuperação das sementes | recall da busca sobre o conjunto-semente, que decide a passagem | sementes recuperadas pela executada / sementes indexadas na base (campo `bases` do arquivo de sementes); na união, recuperadas em ao menos uma base / sementes com ao menos uma base; sem intervalo | `limiar_recuperacao_sementes`, da tabela "Parâmetros de qualidade da busca" | `indicadores gerar` (relatório); `recuperacao medir` (detalhe) | `[saidas] indicadores`; terminal em `recuperacao medir` |
| Recuperação das sementes na expressão de controle | recall da expressão de controle sobre o conjunto-semente, informativo | sementes recuperadas pela expressão de controle / sementes do conjunto, com o mesmo casamento da executada, na execução mais recente de cada base; sem execução da expressão de controle, não medida | sem limiar: não decide a passagem nem muda o código de saída | `recuperacao medir` | terminal |
| Indício por prefixo | semente com título casado só por prefixo e sem o DOI dela na exportação | contagem; fora do numerador | conferência humana obrigatória | `recuperacao medir` (terminal) e manual | terminal |
| Calibração | registros da executada que o casamento local reconhece na EB1, a interseção das quatro facetas | registros que casam a EB1 / registros únicos da executada, por base | sem limiar: descritiva; a EB1 é caracterização, nunca exclusão | `indicadores gerar` | `[saidas] indicadores` |
| Divergência da fidelidade | quanto a derivação local difere da execução direta da mesma expressão | (só na direta + só na derivada) / união | `divergencia_fidelidade`, da tabela de parâmetros | `indicadores gerar` (relatório); `fidelidade medir` (detalhe) | `[saidas] indicadores`; `[saidas] fidelidade` |
| Perda da expressão de controle | registros da expressão de controle que a executada não recupera, por base | só na expressão de controle / registros da expressão de controle | sem limiar: tamanho da perda, não decide | `indicadores gerar` (relatório); `sensibilidade medir` (detalhe) | `[saidas] indicadores`; terminal; `[saidas] perda` |
| Fração elegível da amostra | quanto da perda da expressão de controle seria elegível | elegíveis / registros classificados da amostra sistemática (tamanho-alvo `[busca] amostra_sensibilidade`); sem intervalo, lida pela estimativa | `sensibilidade`, da tabela de parâmetros | manual (campo `elegivel` de `[[amostra]]`); `indicadores gerar` calcula e lê | `[execucao] sensibilidade`; `[saidas] indicadores` |
| Lacuna de representação | registros da amostra que tratam todas as âncoras e nenhuma faceta não âncora | lacuna / entradas com todas as facetas classificadas, por base, com a contagem de `true` por faceta; fração classificada à parte | sem limiar: descritiva, dentro da expressão de controle e da literatura alcançada | termos sugeridos pelo casamento local no campo `facetas` de `[[amostra]]`, trocados por `true`/`false` na revisão manual; `indicadores gerar` calcula e lê | `[execucao] sensibilidade`; `[saidas] indicadores` |
| Fração cega | registros da exportação sem resumo **e** sem palavras-chave, que cegam o casamento além do título | registros sem os dois campos / registros da exportação, por base; contagens por campo à parte | `fracao_cega`, da tabela de parâmetros | `indicadores gerar` | `[saidas] indicadores`; relato, como limitação da base |
| Coerência entre expressões | se as relações de continência do protocolo se verificam no retorno de cada base | relações de `[protocolo] expressoes` §Expressões de busca, só entre expressões executadas; derivada localmente é não medido | relações do protocolo (`[gestao.plano] qualidade` §6.2) | `indicadores gerar` (integridade) | `[saidas] indicadores`; registro de execução |

Concordância entre revisores e contagens do fluxo PRISMA são da seleção (M3/E3).

### E3 — Seleção dos estudos

- Realizar controle de duplicatas
  - Documento: `[protocolo] procedimentos` §Procedimentos; `[gestao.plano] qualidade` §6.2 (dupla
    passagem de deduplicação); marca `duplicata_de` em `[saidas] registros`
  - Skill: `controlar-duplicatas`
  - Script: `registros deduplicar` — planeja a deduplicação; `--gravar` move e grava
  - Script: `registros derivar` — registros com a marca `duplicata_de` da primeira passagem
- Filtrar estudos a partir da análise de títulos (1ª filtragem)
  - Realizar leitura exploratória
  - Destacar os títulos escolhidos
  - Localizar resumos, dados de identificação e links de acesso
  - Documento: `[protocolo] procedimentos` §Procedimentos; ordem de leitura em
    `[saidas] ordem_filtragem`
  - Skill: `filtrar-estudos`
  - Script: `filtragem derivar` — ordem de leitura em `[saidas] ordem_filtragem`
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

## Conferências transversais

Valem em qualquer etapa. A regra de cada conferência está nas specs e no código; aqui, só
quando executar e o que relatam.

| Comando | Quando executar | O que relata |
| --- | --- | --- |
| `documentos validar` | após alterar o protocolo, um procedimento de busca ou o arquivo de sementes, e antes de qualquer execução | problemas de coerência do protocolo e dos procedimentos de busca |
| `gramatica mostrar` | ao redigir ou reestruturar qualquer instrumento | contrato de forma do protocolo, da fonte dos procedimentos de busca, do arquivo de sementes, do arquivo de termos e do registro de consultas, do resultado de sondagem e do arquivo de avaliação |
| `strings gerar` | ao detalhar uma STR divergente apontada por `termos validar` | termos a acrescentar, a retirar e subsumidos, por faceta, com o motivo de cada retirada; é diagnóstico detalhado e reparo manual, e não grava |
| `termos padronizar` | quando `termos validar` aponta, no Bloco 1, repetição, duplicata, forma base ou caixa a corrigir; antes de `termos buscar --gravar`, que pula os termos com proposta pendente | trocas e retiradas que aplicaria ao quadro e as que ficam a decidir à mão; com `--gravar`, edita o quadro, regenera as STRs e sincroniza o registro, sem rede |
| `termos buscar` | quando `termos validar` aponta termo aguardando consulta | busca de descritor e sinônimo nos instrumentos e termos em outros idiomas; com `--gravar`, grava só o registro |
| `termos sugerir` | quando `termos validar` aponta célula pendente de idioma | candidatos no idioma da célula, uma requisição por vez; não grava |
| `versoes validar` | quando `termos validar` aponta parecer a dar sobre candidato a versão | instrumento, termo encontrado, linha sugerida, forma base e caixa baixa; não grava |
| `dados validar` | após alimentar um registro da execução ou registrar uma execução | arquivos alimentados confrontados com o protocolo; arquivo ou pasta fora das chaves de uma entidade |
| `termos migrar` | uma vez, ao passar do registro da validação e das exceções de flexão antigos para o arquivo de termos e o registro de consultas; `--gravar` grava | divisão dos campos, exceções migradas, exceção fora do quadro não migrada, formas da base acrescentadas e palavras candidatas; recusa se o destino existe |
| `projeto mostrar` | ao começar ou retomar a revisão | etapa inferida com a evidência, artefatos, execuções, métricas, pendências e próximo passo, num comando só; não grava arquivo. `--resumo` agrupa os artefatos por chave e estado; `--falhas` mostra só o que exige ação |
| `projeto avaliar` | ao revisar a consistência pela rubrica | índice por seção e global, cobertura, achados propostos e o que não foi medido |
| `dependencias validar` | ao revisar o estado das arestas do grafo | estado de cada aresta; a reprovação marca só a aresta cujo componente ela nomeia (`ok na aresta` nas demais) e sai uma vez, sob o componente, ou como `reprovado, não localizado`; `manual` não detectável e código provado no autoteste |
| `dependencias atualizar` | após alterar o quadro, uma STR ou a fonte de uma base; `--gravar` executa a regeneração | arestas de construção regeneráveis defasadas, em ordem topológica, com o comando de cada uma; com `--gravar`, para na primeira falha e lista as ações `remedir` e `revisar` pendentes |
| `dependencias mostrar` | antes de registrar uma emenda que altere componente do grafo | fecho dos dependentes, com o tipo de aresta e a ação exigida |
| `autoteste executar` | após alterar o código, a configuração ou a gramática | se cada conferência reprova os defeitos injetados com o código esperado; por padrão só as falhas, os casos não executados e o resumo por grupo, com `--detalhado` os aprovados, com `--grupo CHAVE` só uma área (sem falha, PARCIAL) e com `--tempo` o custo de cada grupo |
| `configuracao mostrar` | antes de citar um parâmetro ou limiar | o que foi lido e os parâmetros em uso, com a origem |
| `pendencias mostrar` | ao revisar o estado do projeto | pendências encontradas nos artefatos, sem escrever |
| `catalogo gerar` | após alterar este guia, uma skill ou um comando; `--gravar` regrava o bloco gerado do guia | citações de skill e de comando, cobertura de apoio, contagem de passos e bloco gerado defasado |

Promover um achado de `pendencias mostrar` a pendência registrada em `[gestao] pendencias` é
decisão do pesquisador. Decisão que altere questão, facetas, critérios ou busca é emenda:
altera-se a fonte e registra-se em `[gestao] decisoes` (skill `registrar-decisao`).

## Catálogo de apoio

Este guia é a fonte do mapeamento passo → skill e comando. No fim dele, entre os marcadores
do bloco gerado, ficam a contagem de passos e os índices por skill e por comando; o bloco é
saída de geração (`catalogo gerar --gravar`) e não se edita à mão: altera-se
este guia e regenera-se. A visão por passo, a cobertura por etapa e os passos sem skill nem
comando saem só na execução de `catalogo gerar`, que também confere as
citações; as regras da conferência estão na spec `catalogo-de-apoio`.
A forma do guia e o significado dos rótulos estão em `gramatica mostrar`.

<!-- catalogo: gerado por catalogo gerar --gravar; não editar -->

## Catálogo de apoio — índices por skill e por comando

Gerado do guia de procedimentos (`[protocolo] guia`) por `python3 -m rsl catalogo gerar --gravar`. **Não editar à mão**: altera-se o guia e regenera-se.

Passos: 63 do modelo + 0 de adaptação do projeto = 63.

### Por skill

| Skill | Passos que citam | Comandos dos mesmos passos | Estado |
| --- | --- | --- | --- |
| `adaptar-base` | M3/E1 › Montar o protocolo de revisão (IO 1) | `base gerar`; `base iniciar`; `cobertura ensaiar`; `documentos validar`; `protocolo gerar`; `sementes sincronizar`; `sondagem executar` | citada |
| `analisar-conteudo-dos-estudos` | M4/E1 › Realizar a análise bibliométrica dos estudos; M4/E1 › Realizar a análise de conteúdo dos estudos; M4/E2 › Redigir o texto final | — | citada |
| `avaliar-busca` | M3/E1 › Montar o protocolo de revisão (IO 1); M3/E2 › Avaliar resultados da fonte | `base gerar`; `base iniciar`; `cobertura ensaiar`; `documentos validar`; `expressoes derivar`; `fidelidade medir`; `indicadores gerar`; `protocolo gerar`; `recuperacao diagnosticar`; `recuperacao medir`; `sementes sincronizar`; `sensibilidade diagnosticar`; `sensibilidade medir`; `sensibilidade simular`; `sondagem executar` | citada |
| `coletar-dados-dos-estudos` | M3/E4 › Coletar dados com o formulário de fichamento (IO 4) | — | citada |
| `conferir-referencia` | M3/E3 › Realizar análise das listas de referências dos estudos selecionados; M3/E4 › Coletar dados com o formulário de fichamento (IO 4); M4/E2 › Revisar o conteúdo do texto final; M4/E3 › Normalizar e formatar o relatório | — | citada |
| `controlar-duplicatas` | M3/E3 › Realizar controle de duplicatas | `registros deduplicar`; `registros derivar` | citada |
| `definir-conjunto-semente` | M3/E1 › Montar o protocolo de revisão (IO 1); M3/E3 › Incluir estudos de acervos especiais e pessoais | `base gerar`; `base iniciar`; `cobertura ensaiar`; `documentos validar`; `protocolo gerar`; `sementes sincronizar`; `sondagem executar` | citada |
| `definir-criterios-de-elegibilidade` | M3/E1 › Definir os critérios de elegibilidade; M3/E3 › Aplicar os critérios de elegibilidade definidos | — | citada |
| `destacar-termos-da-questao` | M3/E1 › Destacar as palavras significativas da questão de revisão | — | citada |
| `elaborar-expressoes-de-busca` | M3/E1 › Elaborar as expressões de busca | — | citada |
| `estabelecer-controle-terminologico` | M3/E1 › Estabelecer o controle terminológico | `strings gerar`; `termos buscar`; `termos validar` | citada |
| `executar-busca` | M3/E1 › Montar o protocolo de revisão (IO 1); M3/E2 › Acessar fontes de pesquisa; M3/E2 › Executar expressões de busca; M3/E2 › Exportar metadados dos estudos; M3/E2 › Criar alertas de busca nas bases | `base gerar`; `base iniciar`; `cobertura ensaiar`; `documentos validar`; `execucoes expurgar`; `execucoes importar`; `execucoes obter`; `execucoes versoes`; `protocolo gerar`; `registros complementar`; `sementes sincronizar`; `sondagem executar` | citada |
| `filtrar-estudos` | M3/E3 › Filtrar estudos a partir da análise de títulos (1ª filtragem); M3/E3 › Filtrar estudos a partir da análise de resumos (2ª filtragem); M3/E3 › Filtrar estudos a partir da análise de textos completos (3ª filtragem); M3/E3 › Aplicar os critérios de elegibilidade definidos; M3/E3 › Confirmar a seleção dos estudos | `corpus contar`; `filtragem derivar` | citada |
| `gerar-strings-de-busca` | M3/E1 › Estabelecer o controle terminológico | `strings gerar`; `termos buscar`; `termos validar` | citada |
| `redigir-questoes-de-revisao` | M2/E1 › Verificar estudos iniciais acerca do tema | — | citada |
| `redigir-relatorio` | M3/E2 › Registrar os resultados quantitativos na tabela de composição do portfólio (IO 2); M3/E3 › Incluir estudos de acervos especiais e pessoais; M4/E2 › Redigir o texto final; M4/E2 › Formatar as seções do relatório; M4/E2 › Revisar o conteúdo do texto final; M4/E3 › Normalizar e formatar o relatório | `expressoes derivar` | citada |
| `registrar-decisao` | M1/E2 › Decidir quanto à execução da revisão; M3/E1 › Validar o protocolo | `projeto mostrar` | citada |
| `revisar-projeto` | M1/E5 › Preparar o cronograma (IO 7); M3/E1 › Montar o protocolo de revisão (IO 1) | `base gerar`; `base iniciar`; `cobertura ensaiar`; `documentos validar`; `protocolo gerar`; `sementes sincronizar`; `sondagem executar` | citada |
| `sondar-base` | M3/E1 › Montar o protocolo de revisão (IO 1) | `base gerar`; `base iniciar`; `cobertura ensaiar`; `documentos validar`; `protocolo gerar`; `sementes sincronizar`; `sondagem executar` | citada |
| `validar-protocolo` | M3/E1 › Validar o protocolo | — | citada |

### Por comando

Caminhos lidos do parser; a ajuda é a do próprio comando (`-h`).

| Comando | Ajuda | Passos que citam | Skills dos mesmos passos | Estado |
| --- | --- | --- | --- | --- |
| `autoteste executar` | injeta defeitos em cópias e exige que cada conferência os reprove com o código esperado; por padrão, lista só as falhas, os casos não executados e o resumo por grupo | — | — | transversal |
| `base gerar` | gera o procedimento de busca da base BASE (sem BASE, de todas as bases da tabela do protocolo) e exibe a diferença para o gravado, por seção, com as variantes do engine, as formas de número e a origem; sem --gravar, nada é gravado. O procedimento (`procedimento.md` da pasta da base, `[execucao] buscas`) é saída: editam-se adaptador.toml, sondagens.toml e estrategia.toml, nunca o procedimento | M3/E1 › Montar o protocolo de revisão (IO 1) | `adaptar-base`; `avaliar-busca`; `definir-conjunto-semente`; `executar-busca`; `revisar-projeto`; `sondar-base` | citado |
| `base iniciar` | cria a pasta de uma base já registrada no protocolo, com adaptador.toml, sondagens.toml e estrategia.toml, o derivável preenchido e os campos não deriváveis marcados PENDENTE; não cria o procedimento.md e não sobrescreve pasta existente | M3/E1 › Montar o protocolo de revisão (IO 1) | `adaptar-base`; `avaliar-busca`; `definir-conjunto-semente`; `executar-busca`; `revisar-projeto`; `sondar-base` | citado |
| `catalogo gerar` | deriva do guia de procedimentos o catálogo de skills e comandos por passo, imprime-o e confere as citações, a cobertura, a contagem de passos e o bloco gerado do guia; sem --gravar, nada é gravado | — | — | transversal |
| `cobertura ensaiar` | cobertura lexical (dry run) das sementes: imprime os termos de cada faceta no título, nas palavras-chave e no resumo de cada semente, com o campo onde apareceram, e as composições das facetas âncora, da executada e da expressão de controle; é dry run, não a recuperação das sementes de `recuperacao medir`, a única que se compara ao limiar; não grava arquivo | M3/E1 › Montar o protocolo de revisão (IO 1) | `adaptar-base`; `avaliar-busca`; `definir-conjunto-semente`; `executar-busca`; `revisar-projeto`; `sondar-base` | citado |
| `configuracao mostrar` | resume o que foi lido e os parâmetros em uso, com a origem | — | — | transversal |
| `corpus contar` | exibe os registros identificados por base e as duplicatas removidas (do registro das execuções ativas), os triados, os excluídos na triagem, os avaliados em texto completo, os excluídos no texto completo e os incluídos (das etapas mapeadas em `[execucao] mapeamento_zotero`); confere a inclusão de cada etapa na anterior e a triagem contra a identificação depurada, e sai REPROVADO sem corrigir nem gravar quando diverge; sem etapa mapeada, não acessa o Zotero | M3/E3 › Confirmar a seleção dos estudos | `filtrar-estudos` | citado |
| `dados validar` | confere os arquivos alimentados contra o protocolo | — | — | transversal |
| `dependencias atualizar` | lista, em ordem topológica, as arestas de construção com ação `regenerar` que `dependencias validar` relata defasadas, com o comando declarado de cada uma ou `regenerar à mão`; sem --gravar, nada é gravado. Com --gravar, executa na ordem o comando de cada aresta com --gravar e a confere de novo, parando no primeiro comando que falha, na primeira aresta que continua defasada ou na primeira sem comando. Só as ações `regenerar` com comando declarado são executadas: `remedir` e `revisar` ficam listadas como pendentes | — | — | transversal |
| `dependencias mostrar` | imprime o fecho transitivo dos dependentes do componente, em ordem topológica, com o tipo de cada aresta e a ação exigida | — | — | transversal |
| `dependencias validar` | relata o estado corrente de cada aresta do grafo, reusando as conferências existentes; aresta manual é declarada não detectável e componente de código é provado pelo autoteste, não executado por padrão | — | — | transversal |
| `documentos validar` | lê o protocolo e a fonte de cada procedimento de busca, confere o procedimento gravado contra a geração e relata problemas de coerência | M3/E1 › Montar o protocolo de revisão (IO 1) | `adaptar-base`; `avaliar-busca`; `definir-conjunto-semente`; `executar-busca`; `revisar-projeto`; `sondar-base` | citado; transversal |
| `execucoes expurgar` | planeja e, com --gravar, apaga os itens exclusivos e as coleções das execuções vencidas do escopo, preservando item compartilhado, de `duplicatas` e de sementes; sem --gravar, nada é apagado | M3/E2 › Executar expressões de busca | `executar-busca` | citado |
| `execucoes importar` | importa a exportação de uma execução para a coleção da execução no Zotero, grava o cache e registra a execução; confere o retorno declarado contra o arquivo. Sem ARQUIVO, registra a execução de retorno zero (--retorno 0) com `registros_lidos` zero, sem coleção e sem cache; sem ARQUIVO e com retorno diferente de zero, a saída é USO. Com --lote MANIFESTO, importa as execuções declaradas no manifesto (TOML, uma [[execucoes]] por exportação, com base, expressao, retorno, data_hora e filtros obrigatórios, arquivo obrigatório salvo na entrada de retorno zero, em que é dispensado, e texto, justificar e sem_filtro opcionais; com sem_filtro = true, filtros fica vazio), uma por vez: confere todas antes de acessar o Zotero (uma recusa impede todas), pula a já registrada e para, sem nova tentativa, na primeira falha de fonte externa, listando as que faltam; repetir o manifesto retoma | M3/E2 › Executar expressões de busca | `executar-busca` | citado |
| `execucoes obter` | recompõe o cache da execução a partir da coleção viva e dos itens que a deduplicação moveu, exigindo os `registros_lidos` do registro; a exportação é reobtida da coleção da execução e gravada no cache | M3/E2 › Executar expressões de busca; M3/E2 › Exportar metadados dos estudos | `executar-busca` | citado |
| `execucoes versoes` | calcula a versão ativa por base e expressão e lista as execuções ativas, vencidas e expurgadas, com data e identificador, e as divergências entre o estado gravado e o calculado; sem --gravar, nada é gravado no registro nem no Zotero | M3/E2 › Executar expressões de busca | `executar-busca` | citado |
| `expressoes derivar` | grava as contagens das expressões não executadas (`contagens_busca.csv`, em `[saidas] contagens`); os registros são de `registros derivar` e a ordem de filtragem é de `filtragem derivar` | M3/E2 › Avaliar resultados da fonte; M3/E2 › Registrar os resultados quantitativos na tabela de composição do portfólio (IO 2) | `avaliar-busca`; `redigir-relatorio` | citado |
| `fidelidade medir` | compara o conjunto derivado com a execução direta | M3/E2 › Avaliar resultados da fonte | `avaliar-busca` | citado |
| `filtragem derivar` | grava a ordem de leitura da 1ª filtragem (`ordem_filtragem.csv`, em `[saidas] ordem_filtragem`); as contagens são de `expressoes derivar` e os registros são de `registros derivar` | M3/E3 › Filtrar estudos a partir da análise de títulos (1ª filtragem) | `filtrar-estudos` | citado |
| `gramatica mostrar` | exibe o contrato de forma que o leitor exige do protocolo, da fonte dos procedimentos de busca, do arquivo de sementes, do arquivo de exceções de flexão, do resultado de sondagem e do arquivo de avaliação | — | — | transversal |
| `indicadores gerar` | calcula os indicadores de qualidade da busca (recuperação das sementes, calibração, sensibilidade, fração elegível, fidelidade, fração cega e integridade), com numerador, denominador, limiar e origem, imprime e grava o relatório regenerável em `[saidas] indicadores`; sem BASE, cobre todas as bases da tabela e a união. Confere com o Zotero cada cópia de execução de que precisa antes de calcular, sem consultar a OpenAlex nem o Crossref; com --force, baixa de novo | M3/E2 › Avaliar resultados da fonte | `avaliar-busca` | citado |
| `pendencias mostrar` | relata as pendências dos artefatos, sem escrever | — | — | transversal |
| `projeto avaliar` | imprime o dossiê de consistência pela rubrica, com índice, cobertura, achados propostos e o que não foi medido; não grava arquivo | — | — | transversal |
| `projeto mostrar` | imprime numa só execução o estado do projeto: etapa inferida com a evidência, artefatos, execuções, métricas, pendências e próximo passo; não grava arquivo e lê as sementes do Zotero vivo, ou do instantâneo com --copia | M1/E2 › Decidir quanto à execução da revisão | `registrar-decisao` | citado; transversal |
| `protocolo gerar` | monta o protocolo de busca legível (`[relato] protocolo`) só dos arquivos TOML de `[protocolo]`, na ordem da gramática, e exibe a diferença para o gravado; sem --gravar, nada é gravado. O gerado é saída: edita-se o arquivo de `[protocolo]`, nunca o gerado | M3/E1 › Montar o protocolo de revisão (IO 1) | `adaptar-base`; `avaliar-busca`; `definir-conjunto-semente`; `executar-busca`; `revisar-projeto`; `sondar-base` | citado |
| `recuperacao diagnosticar` | anatomia da perda: monta as consultas por nível com o DOI das sementes não recuperadas; sem --retorno, imprime o roteiro e não grava; com --retorno, --exportacao e --data-hora, confere, atribui a causa e grava as saídas | M3/E2 › Avaliar resultados da fonte | `avaliar-busca` | citado |
| `recuperacao medir` | mede a recuperação das sementes do conjunto-semente, pelo título e pelo DOI, na execução mais recente de cada base: a da executada contra o limiar do protocolo, que decide a passagem, e a da expressão de controle à parte, informativa | M3/E2 › Avaliar resultados da fonte | `avaliar-busca` | citado |
| `registros complementar` | planeja e, com --gravar, preenche no item do Zotero o resumo, as palavras-chave e o idioma vazios, a partir da OpenAlex (resumo, palavras-chave e idioma) e do Crossref (resumo), consultando só o campo vazio de cada DOI e gravando com proveniência no `Extra`; sem --gravar, nada consulta nem grava | M3/E2 › Exportar metadados dos estudos | `executar-busca` | citado |
| `registros deduplicar` | planeja a deduplicação por DOI ou título normalizado das coleções de execução; sem --gravar, nada é movido nem gravado | M3/E3 › Realizar controle de duplicatas | `controlar-duplicatas` | citado |
| `registros derivar` | grava os registros (`registros.csv`, em `[saidas] registros`), com as facetas, as expressões, a marca `duplicata_de` da primeira passagem e a ordem; as contagens são de `expressoes derivar` e a ordem de filtragem é de `filtragem derivar` | M3/E3 › Realizar controle de duplicatas | `controlar-duplicatas` | citado |
| `sementes sincronizar` | o arquivo de sementes comanda a coleção de sementes do Zotero: compara os dois e imprime o plano por semente e por item — acrescentar à coleção o item da biblioteca com o DOI, criar o item pelo registro do DOI (Crossref ou, na falta, OpenAlex), retirar da coleção (nunca da biblioteca) o item fora do arquivo, ou pendência. Sem --gravar, nada é gravado no Zotero nem na cópia, e nenhuma etapa encadeada roda. Com --gravar, alinha a coleção e encadeia, em ordem e parando na primeira falha: cópia da coleção em [temporarios] zotero → metadados pela OpenAlex → complemento do resumo pelo Crossref → complemento do Zotero (resumo onde está vazio e palavras-chave como etiquetas automáticas novas, só no item sem nenhuma etiqueta) | M3/E1 › Montar o protocolo de revisão (IO 1) | `adaptar-base`; `avaliar-busca`; `definir-conjunto-semente`; `executar-busca`; `revisar-projeto`; `sondar-base` | citado |
| `sensibilidade diagnosticar` | analisa a perda da sensibilidade: facetas reconhecidas na amostra classificada, termos candidatos (gravados em `[saidas] candidatos`) e palavras-chave excluídas; não altera string, protocolo nem fonte. A simulação de termos é de `sensibilidade simular` | M3/E2 › Avaliar resultados da fonte | `avaliar-busca` | citado |
| `sensibilidade medir` | mede a perda da expressão de controle para a executada e grava a amostra a classificar. A amostra fica em `[execucao] sensibilidade`, com `elegivel` vazio, `yes` ou `no`; o `resumo` é o link para a visão de leitura em temporários e permanece em toda entrada, inclusive classificada | M3/E2 › Avaliar resultados da fonte | `avaliar-busca` | citado |
| `sensibilidade simular` | simula a executada ampliada pelos termos de --termo sobre os registros da perda e relata, para o conjunto e para cada termo, os elegíveis e não elegíveis da amostra recuperados e o acréscimo; exige ao menos um --termo e não grava arquivo. A análise da perda é de `sensibilidade diagnosticar` | M3/E2 › Avaliar resultados da fonte | `avaliar-busca` | citado |
| `sondagem executar` | sem --retorno, imprime o roteiro completo da sondagem SDn da base BASE, com o resultado registrado vigente, e nada grava; com --retorno, grava o resultado, com selo, no bloco de resultados do sondagens.toml da pasta da base (só o bloco; o roteiro fica intacto), substituindo o resultado anterior da mesma sondagem e com o texto de cada consulta como está no roteiro (a consulta por referência a uma expressão, já resolvida), e exibe a citação e a situação e o estado calculados dos elementos e capacidades da sondagem. O resultado registrado é a evidência da sondagem: não há arquivo de transcrição, e não há mudança a levar à fonte — regenerar o procedimento. Opção de registro sem --retorno sai com USO. Quando toda leitura não inconclusiva declara `relacao`, a leitura é calculada pelos retornos e --leitura é dispensado. Sem SDn, exige --folha (grava a folha de sessão em [saidas] folha_sondagens, sem tocar a pasta da base) ou --lote ARQUIVO (registra as sondagens preenchidas da folha, tudo ou nada, numa só gravação) | M3/E1 › Montar o protocolo de revisão (IO 1) | `adaptar-base`; `avaliar-busca`; `definir-conjunto-semente`; `executar-busca`; `revisar-projeto`; `sondar-base` | citado |
| `strings gerar` | calcula cada STR a partir do quadro terminológico e exibe a diferença para a tabela do protocolo; sem --gravar, nada é gravado | M3/E1 › Estabelecer o controle terminológico | `estabelecer-controle-terminologico`; `gerar-strings-de-busca` | citado; transversal |
| `termos buscar` | etapa 2 do controle terminológico: busca de descritor e sinônimo nos instrumentos Automático (na ordem da tabela, parando no primeiro descritor) e termos em outros idiomas, inclusive sinônimos do termo livre da língua nativa. Com --gravar, a ocorrência do Bloco 1.1 da listagem de `termos validar` (consistência do quadro) ou do Bloco 2 (dessincronia do registro) trava toda a busca: termina com REPROVADO sem requisição e sem gravar, nomeando cada uma com o comando que a corrige. A dos Blocos 1.2 (célula vazia de idioma que não é o nativo, numa linha com termo na língua nativa), 1.3 (singular e plural) e 1.4 (caixa, hífen, forma entre idiomas) pula só os termos dela (na célula, os termos nativos da linha), que ficam aguardando consulta e são nomeados; os demais são consultados. Sem opção, imprime o plano do --gravar (o que trava, os termos que seriam consultados, com os instrumentos, e os pulados), sem rede, sem gravar e sem a listagem de `termos validar`; com --gravar, grava só o registro. Termo já consultado fica congelado; o registro não guarda o endereço consultado nem os instrumentos planejados na consulta, de modo que a mudança de Caminho e o acréscimo de instrumento a uma faceta não reabrem termo (para reconsultar, apagar os campos do script da tabela). Incluir e retirar termo continuam com o pesquisador. A sugestão para célula pendente é de `termos sugerir`, e a conferência de uma versão, de `versoes validar` | M3/E1 › Estabelecer o controle terminológico | `estabelecer-controle-terminologico`; `gerar-strings-de-busca` | citado; transversal |
| `termos migrar` | conversão única dos arquivos anteriores (registro da validação e arquivo de exceções de flexão) para o registro de consultas (`[execucao] consultas`) e o arquivo de termos (`[protocolo] termos`): os campos do script vão ao registro de consultas; os do pesquisador e as exceções, ao arquivo de termos; a forma fora do quadro das listas da `estrategia.toml` vai a `[[formas_da_base]]` do `adaptador.toml`. Preserva todo valor; lista a exceção de termo fora do quadro e não a migra; recusa se o destino já existe e nunca apaga os arquivos anteriores. Sem --gravar, só exibe. Ao fim, lista as palavras candidatas. Nenhuma requisição é feita | — | — | transversal |
| `termos padronizar` | aplica ao quadro as propostas de padronização com resposta única: retira o termo repetido na célula e a duplicata pela precedência e troca o termo pela forma base (o singular) e pela caixa baixa, preservando sigla e palavra com maiúscula interna. Não aplica a troca do termo com `recusa_padronizacao` nem a que resultaria em forma já constante do mesmo QT e idioma (a listagem diz que fica a decidir à mão); hífen, forma igual entre idiomas, célula pendente de idioma e atribuição única não são aplicados. Sem --gravar, imprime as trocas e retiradas que faria e não altera arquivo. Com --gravar, edita o quadro, regenera as STRs divergentes e sincroniza o registro (a troca só de caixa conserva a tabela; a de número põe a forma base aguardando consulta), sem adotar termo, gravar aceite nem consultar instrumento; termina com a listagem de `termos validar`. Nenhuma requisição é feita | — | — | transversal |
| `termos sugerir` | para cada célula pendente de idioma, consulta os instrumentos a partir dos termos nativos da linha e imprime os candidatos no idioma da célula, uma requisição por vez; nada é gravado (nem o registro nem o protocolo) e não depende da etapa 1 | — | — | transversal |
| `termos validar` | etapa 1 do controle terminológico: consistência do quadro e do registro, padronização da forma (a forma base e a caixa baixa) e completude de idiomas (célula vazia de idioma que não é o nativo, numa linha com termo na língua nativa, é pendência até ter a versão ou o marcador sem equivalente). Consulta os instrumentos só para as células pendentes de idioma, a partir dos termos nativos da linha, e imprime os candidatos no idioma da célula. A listagem das pendências é por bloco de verificação (consistência do quadro, sincronia do registro, validação nos instrumentos), QT e termo, cada ocorrência com a sugestão (o que reprova, inclusive a duplicata da mesma forma no QT, a dessincronia do registro, a célula pendente de idioma, o aceite a dar, o termo aguardando consulta e a ação sobre o quadro; o plural é derivado por base); depois dos blocos, a seção das STRs relata, por faceta, a diferença entre a STR do protocolo e a gerada do quadro, sem reprovar (o detalhe é de `strings gerar`); e a seção do relato da classificação, sempre presente, traz as mesmas divergências de `documentos validar` (o termo aceito sem recomendação não é relatado), sem reprovar, com a orientação ao fim. Sem --gravar, nada é gravado e nenhum arquivo é alterado | M3/E1 › Estabelecer o controle terminológico | `estabelecer-controle-terminologico`; `gerar-strings-de-busca` | citado |
| `versoes validar` | confere candidatos a versão de um termo nativo nos instrumentos Automático da faceta FACETA no idioma IDIOMA (que não é o nativo), com as regras da busca, e imprime o instrumento, o termo encontrado, a linha sugerida, a forma base e a caixa baixa; nada é gravado (nem o registro nem o protocolo) e não depende da etapa 1 | — | — | transversal |
<!-- catalogo: fim -->

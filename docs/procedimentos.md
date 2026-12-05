# Guia de procedimentos — módulos, etapas e passos

O que se faz, em que ordem e com que apoio. A revisão segue o **RS Banyan**
(`docs/plano.md` §1.4): quatro módulos, catorze etapas e 63 passos do modelo, totalizando 63.
As quatro adaptações do projeto — a definição do conjunto-semente, a geração dos
procedimentos de busca, as sondagens de sintaxe e a medição da recuperação das sementes do
conjunto-semente — não são passos próprios: estão descritas na Ordem do passo "Montar o
protocolo de revisão (IO 1)" (M3/E1), que concentra a montagem e a conferência do protocolo.
Os títulos de módulo e de etapa são os do `docs/plano.md` §1.4; os passos do modelo seguem a
ordem da estrutura fornecida pelo pesquisador, atribuída a Borges (2020). **Essa estrutura de
passos não foi conferida na tese.**

Cada passo é uma linha na forma genérica, válida para o modelo e para a prática do
projeto. O que é específico do projeto não está aqui: está na fonte indicada sob o passo.
A forma deste guia — títulos de módulo, etapa e prosa, passo, subitens e marcadores do bloco
gerado — e o significado de cada rótulo estão em `python3 -m rsl gramatica mostrar`; a
sinopse e os parâmetros de cada comando estão na ajuda (`-h`). Como executar, o mapa dos
caminhos e os códigos de saída: `README.md`.
O papel de cada skill — principal, subordinada ou transversal — está em
[Papel das skills](#papel-das-skills).

Os passos não são numerados, e os demais documentos citam um passo pelo módulo, pela etapa
e pelo nome da atividade, nunca pelo ordinal. Valores de parâmetro e
limiar não se transcrevem: o valor em uso e a origem saem de `python3 -m rsl configuracao mostrar`.

Antes de qualquer etapa, e ao retomá-la, a primeira leitura do estado é
`python3 -m rsl projeto mostrar`: etapa inferida com a evidência, artefatos, execuções,
métricas, pendências e próximo passo, num comando só, sem gravar. A consistência pela rubrica
e o grafo da cascata são de `python3 -m rsl projeto avaliar`, `python3 -m rsl dependencias validar`
e `python3 -m rsl dependencias mostrar`; o grafo é `docs/avaliacao.toml`.
Promover um achado a `PDnn` e registrar emenda continuam sendo decisão do pesquisador
(`registrar-decisao`).

---

## M1 — Planejamento (exequibilidade da revisão)

### E1 — Definição dos objetivos

- Realizar pesquisas preliminares sobre o tema
  - Fonte: `docs/plano.md` §1.1
  - Apoio: manual — pesquisa exploratória do pesquisador, anterior às expressões de busca e sem
    procedimento sistemático
- Consultar pesquisadores da área sobre as intenções iniciais
  - Apoio: manual — contato do pesquisador com especialistas, fora do repositório
- Elaborar o escopo da revisão e discuti-lo com a orientação
  - Fonte: `docs/plano.md` §2.1 a §2.4
  - Apoio: manual — decisão do pesquisador com a orientação
- Elaborar os objetivos da revisão
  - Fonte: `docs/plano.md` §1.2 e §1.3
  - Skill: `redigir-questoes-de-revisao`

### E2 — Avaliação da necessidade

- Pesquisar revisões sistemáticas anteriores
  - Apoio: manual — busca exploratória do pesquisador, anterior às expressões de busca e sem
    procedimento sistemático
- Consultar biblioteca especializada no tema
  - Fonte: `docs/informacoes_gerais.md` §Bibliotecas especializadas; papel VT
    no `docs/plano.md` §4.2
  - Apoio: manual — consulta do pesquisador às bibliotecas, fora do repositório
- Decidir sobre a execução da revisão
  - Fonte: `docs/plano.md` §1.1 e §2.2
  - Script: `python3 -m rsl projeto mostrar` — leitura do estado antes de decidir: etapa inferida com a evidência, artefatos, execuções, métricas, pendências e próximo passo; não grava
  - Skill: `registrar-decisao`

### E3 — Viabilização dos instrumentos operacionais

- Preparar o protocolo de revisão (IO 1)
  - Fonte: `docs/informacoes_gerais.md`; `docs/protocolo_busca.md`
  - Apoio: manual — redação dos instrumentos pelo pesquisador, com a conferência de coerência em [Conferências transversais](#conferências-transversais)
- Preparar a tabela de composição do portfólio (IO 2)
  - Fonte: `docs/plano.md` §2.3
  - Skill: `redigir-relatorio`
- Preparar o fluxograma da revisão (IO 3)
  - Fonte: `docs/plano.md` §1.4 (método de apresentação) e §6.3
  - Skill: `redigir-relatorio`
- Preparar o formulário de fichamento (IO 4)
  - Fonte: `docs/protocolo_busca.md` §Instrumentos
  - Skill: `coletar-dados-dos-estudos`
- Preparar o glossário (IO 5)
  - Fonte: `docs/plano.md` §2.3
  - Skill: `coletar-dados-dos-estudos`
- Definir a ferramenta de gestão de dados bibliográficos
  - Fonte: `docs/protocolo_busca.md` §Ferramentas; `docs/plano.md` §4.1
  - Apoio: manual — decisão de gestão do pesquisador
- Definir as ferramentas de visualização da informação
  - Apoio: manual — decisão de gestão do pesquisador

### E4 — Definição da equipe

- Relacionar os agentes aptos a auxiliar na revisão
  - Fonte: `docs/plano.md` §4.2
  - Apoio: manual — gestão da equipe, decisão do pesquisador
- Validar a proposta de equipe com a orientação
  - Fonte: `docs/plano.md` §4.2
  - Apoio: manual — decisão do pesquisador com a orientação
- Preparar a planilha de competências (IO 6)
  - Fonte: `docs/plano.md` §4.2 (a planilha está fora deste repositório)
  - Apoio: manual — instrumento mantido fora do repositório

### E5 — Elaboração do cronograma

- Relacionar as tarefas de cada etapa
  - Fonte: `docs/plano.md` §3.2 e §3.3
  - Apoio: manual — planejamento do pesquisador
- Validar a estimativa de prazos com a orientação
  - Fonte: `docs/plano.md` §3.1
  - Apoio: manual — decisão do pesquisador com a orientação
- Preparar o cronograma (IO 7)
  - Fonte: `docs/plano.md` §3.2 (o cronograma está fora deste repositório e é o único lugar das datas)
  - Skill: `revisar-projeto`

---

## M2 — Questão de revisão (direcionamento)

### E1 — Identificação de tópicos preliminares

- Consultar obras de referência da área
  - Fonte: `docs/informacoes_gerais.md` §Obras de referência a consultar
  - Apoio: manual — consulta do pesquisador às obras de referência, fora do repositório
- Consultar biblioteca especializada no tema
  - Fonte: `docs/informacoes_gerais.md` §Bibliotecas especializadas
  - Apoio: manual — consulta do pesquisador às bibliotecas, fora do repositório
- Verificar estudos iniciais sobre o tema
  - Fonte: `docs/informacoes_gerais.md` §Estudos inicialmente consultados acerca
    do tema da revisão
  - Apoio: manual — leitura dos estudos iniciais pelo pesquisador, fora do repositório

### E2 — Delimitação do assunto

- Especificar a temática da revisão
  - Fonte: `docs/informacoes_gerais.md` §Especificação da temática da revisão
  - Apoio: manual — decisão do pesquisador sobre a temática
- Delimitar a abordagem sobre a temática
  - Fonte: `docs/informacoes_gerais.md` §Delimitação da abordagem sobre a temática
  - Apoio: manual — decisão do pesquisador sobre a abordagem
- Identificar o objeto de estudo da revisão
  - Fonte: `docs/informacoes_gerais.md` §Objeto de estudo da revisão
  - Apoio: manual — decisão do pesquisador sobre o objeto de estudo
- Especificar o objeto de estudo da revisão
  - Fonte: `docs/informacoes_gerais.md` §Objeto da revisão
  - Apoio: manual — redação da especificação do objeto pelo pesquisador
- Redigir as questões de revisão e registrá-las no protocolo (IO 1)
  - Fonte: `docs/protocolo_busca.md` §Questão de revisão
  - Skill principal: `redigir-questoes-de-revisao`

---

## M3 — Pesquisa bibliográfica (busca e avaliação da evidência)

### E1 — Elaboração das estratégias de pesquisa

- Destacar as palavras significativas da questão de revisão
  - Fonte: `docs/protocolo_busca.md` §Facetas da questão de revisão
  - Skill principal: `destacar-termos-da-questao`
- Estabelecer o controle terminológico
  - Fonte: `docs/protocolo_busca.md` §Controle terminológico,
    §Instrumentos para controle terminológico e §Strings de busca por faceta; a tabela
    §Strings de busca por faceta é saída de geração e não se edita à mão: cada STR é a união
    das três linhas do CT, regra de `geracao-das-strings`, e é a **STR visual**, não a string
    executável
  - Script: `python3 -m rsl termos buscar` — consulta os termos aguardando consulta e, com `--gravar`, grava o registro; usar quando `termos validar` apontar termo aguardando consulta
  - Script: `python3 -m rsl termos sugerir` — candidatos para as células pendentes de idioma, sem gravar; usar quando `termos validar` apontar célula pendente
  - Script: `python3 -m rsl versoes validar` — confere candidatos a versão nos instrumentos, sem gravar; usar quando `termos validar` apontar parecer a dar
  - Script principal: `python3 -m rsl termos validar` — pendências do controle terminológico, sem rede e sem gravar, ao final do controle; com `--gravar`, sincroniza o registro, adota o termo recomendado e regenera as STRs
  - Skill principal: `estabelecer-controle-terminologico`
  - Skill: `gerar-strings-de-busca`
- Elaborar as expressões de busca
  - Fonte: `docs/protocolo_busca.md` §Strings de busca por faceta,
    §Expressões de busca e §Notas operacionais
  - Skill principal: `elaborar-expressoes-de-busca`
- Definir os critérios de elegibilidade
  - Fonte: `docs/protocolo_busca.md` §Critérios de elegibilidade
  - Skill principal: `definir-criterios-de-elegibilidade`
- Avaliar e definir as fontes de pesquisa
  - Fonte: `docs/protocolo_busca.md` §Fontes de informação (§Bases de
    dados, §Acervos especiais, §Acervos pessoais)
  - Apoio: manual — escolha das fontes pelo pesquisador, registrada no protocolo
- Definir a ferramenta de gestão bibliográfica
  - Fonte: `docs/protocolo_busca.md` §Ferramentas e §Procedimentos
  - Apoio: manual — decisão de gestão do pesquisador
- Montar o protocolo de revisão (IO 1)
  - Fonte: `docs/informacoes_gerais.md`; `docs/protocolo_busca.md` §Conjunto-semente,
    §Acervos pessoais e §Instrumentos; arquivo de sementes (`[documentos] sementes` do
    `config.toml`); coleção de sementes do Zotero (`[zotero]`), lida da cópia em
    `[dados] zotero`; pasta de cada base (`[documentos] buscas`, `buscas/<sigla>/`), com
    `adaptador.toml` (sintaxe, regras de montagem e capacidades em `[adaptador]`),
    `sondagens.toml` (roteiros e, no bloco do fim, os resultados registrados) e
    `estrategia.toml` (critérios, cobertura com as classes de derivação em
    `[cobertura] derivacoes`, composição, execução, sementes, ressalvas e a prosa); arquivo de
    exceções de flexão (`[dados] flexoes`); `docs/plano.md` §6.2; procedimento de busca de
    cada base §7, "Sondagens a executar". O procedimento de busca (`procedimento.md` da
    pasta) é saída de geração e não se edita à mão
  - Script principal: `python3 -m rsl sementes sincronizar` — plano entre o arquivo de sementes e a coleção do Zotero, sem gravar; com `--gravar`, alinha a coleção e completa os metadados, parando na primeira falha
  - Script principal: `python3 -m rsl busca iniciar` — cria a pasta da base nova, sem sobrescrever
  - Script principal: `python3 -m rsl busca gerar` — ensaio da diferença para o procedimento gravado, sem gravar; com `--gravar`, substitui o procedimento inteiro, de forma atômica
  - Script principal: `python3 -m rsl sondagem executar` — roteiro completo da sondagem, sem gravar; com `--retorno`, registra o resultado no bloco do `sondagens.toml`; com `--folha`, grava a folha de sessão antes da sessão; com `--lote`, registra as sondagens preenchidas da folha ao fim da sessão
  - Script principal: `python3 -m rsl cobertura ensaiar` — cobertura lexical (dry run) das sementes
  - Script principal: `python3 -m rsl recuperacao medir` — recuperação das sementes contra o limiar
  - Script principal: `python3 -m rsl recuperacao diagnosticar` — anatomia da perda, com atribuição de causa
  - Script: `python3 -m rsl documentos validar` — confere o protocolo e o procedimento gravado contra a geração
  - Script: `python3 -m rsl dados validar` — confere os arquivos alimentados contra o protocolo
  - Script: `python3 -m rsl autoteste executar` — injeta defeitos em cópias e exige que cada conferência os reprove (ver [Conferências transversais](#conferências-transversais))
  - Skill principal: `revisar-projeto`
  - Skill: `definir-conjunto-semente`; `adaptar-base`; `sondar-base`; `executar-busca`; `avaliar-busca`
  - Ordem: conjunto-semente (arquivo de sementes → `sementes sincronizar` → gravação → conferência do item contra a fonte, no Zotero → `verificacao` no arquivo de sementes → nova gravação, se algum item foi acertado) → fontes registradas no protocolo → pasta de cada base (`buscas/<sigla>/`) → sondagens registradas (`sondagem executar`) → `busca gerar` → gravação → `documentos validar` → `cobertura ensaiar` → `recuperacao medir` → `recuperacao diagnosticar`, se a recuperação ficar abaixo do limiar
    → `dados validar` → `autoteste executar`. A partir da STR visual, o engine deriva singular e
    variantes de padrão, e o adaptador de cada base escolhe as classes de `[cobertura] derivacoes`
    e aplica as capacidades de `[adaptador]`. Com a STR ou a fonte alterada, `dependencias atualizar`
    lista as saídas defasadas na ordem do grafo e, com `--gravar`, as regenera. A sondagem que
    sustenta capacidade usada sem lastro não integra o procedimento gerado — a base reprova na
    geração —, e o roteiro dela sai por `sondagem executar BASE SDn` ou pela folha de sessão
    (`--folha`); a sondagem já registrada está em "Sondagens registradas" do procedimento §7
- Validar o protocolo com pesquisador expert
  - Fonte: `docs/plano.md` §6.1 (validação do protocolo por revisor expert)
  - Skill principal: `validar-protocolo` (pode usar outra IA para fazer revisão e incluir o relatório para análise)
  - Skill: `registrar-decisao`

### E2 — Localização dos estudos

- Realizar teste de recuperação das sementes mediante execução aleatória das expressões
  - Fonte: modelo RS Banyan, M3/E2, 1º passo — estrutura fornecida pelo pesquisador,
    atribuída a Borges (2020); não conferida na tese
  - Apoio: lacuna — o projeto substitui a execução aleatória pela medição da recuperação das
    sementes do conjunto-semente, na Ordem de "Montar o protocolo de revisão (IO 1)"; a
    execução aleatória do modelo não é realizada
- Acessar as fontes de pesquisa na ordem predefinida
  - Fonte: `docs/protocolo_busca.md` §Bases de dados (ordem e via de
    acesso); procedimento de busca de cada base §1 (estado de verificação da sintaxe); `docs/plano.md` §7
  - Skill: `executar-busca`
- Executar expressões de busca
  - Fonte: `docs/protocolo_busca.md` §Expressões de busca e §Notas
    operacionais; procedimento de busca de cada base §4 (expressões e consultas) e §6 (Como
    executar, Variantes previstas e Ressalvas)
  - Script principal: `python3 -m rsl execucoes importar --retorno` — importa a exportação e registra a execução
  - Script principal: `python3 -m rsl execucoes importar --lote` — importa as execuções da rodada, uma por vez
  - Script: `python3 -m rsl execucoes obter` — recompõe o cache da execução
  - Skill principal: `executar-busca`
- Avaliar a pertinência e a relevância dos resultados
  - Fonte: `docs/protocolo_busca.md` §Notas operacionais; `docs/plano.md` §6.2
  - Script principal: `python3 -m rsl indicadores gerar` — indicadores de qualidade da busca; grava o relatório
  - Script principal: `python3 -m rsl expressoes derivar` — contagens das expressões derivadas, para a pertinência
  - Script principal: `python3 -m rsl fidelidade medir` — conjunto derivado contra a execução direta
  - Script principal: `python3 -m rsl sensibilidade medir` — perda da sonda e amostra a classificar
  - Script principal: `python3 -m rsl sensibilidade diagnosticar` — analisa a perda da sensibilidade
  - Script principal: `python3 -m rsl sensibilidade simular` — simula a executada ampliada pelos termos escolhidos
  - Skill principal: `avaliar-busca`; índices na tabela abaixo
- Exportar metadados dos resultados
  - Fonte: `docs/protocolo_busca.md` §Procedimentos; exportações intactas
    no caminho `[dados] execucoes` (mapa no `README.md`)
  - Script principal: `python3 -m rsl execucoes obter` — recompõe o cache, exigindo os `registros_lidos`
  - Script principal: `python3 -m rsl registros complementar` — planeja o preenchimento do resumo, das palavras-chave e do idioma no Zotero; com `--gravar`, preenche só os campos vazios
  - Skill: `executar-busca`
- Criar alertas de busca nas bases
  - Fonte: `docs/plano.md` §3.1
  - Skill: `executar-busca`
- Registrar os resultados quantitativos na tabela de composição do portfólio (IO 2)
  - Fonte: `docs/plano.md` §6.2; contagens em `[saidas] contagens`, gravadas por `expressoes derivar`
  - Script: `python3 -m rsl expressoes derivar` — grava as contagens em `[saidas] contagens`
  - Skill: `redigir-relatorio`

#### Índices da localização dos estudos

Medidos sobre as execuções registradas em `[dados] registro`. Limiar e origem: o protocolo
prevalece onde declara; o padrão está em `[padroes]` do `config.toml`; o valor em uso e a
origem saem de `python3 -m rsl configuracao mostrar`. Saídas em `[saidas]`, na pasta `[saidas] pasta`.

| Índice | O que mede | Numerador / denominador | Limiar e origem | Script ou manual | Saída |
| --- | --- | --- | --- | --- | --- |
| Retorno declarado × lido | se a exportação traz o número de registros que a base exibiu | igualdade entre `--retorno` e os registros lidos do arquivo | igualdade; divergência só com `--justificar` (ressalva no procedimento de busca da base) | `execucoes importar`; `expressoes derivar` reconfere e para com DADOS se o arquivo mudou | `[dados] registro` (`registros_lidos`, `status`) |
| Contagens bruta e única | registros por base e por expressão, executada e derivadas | contagem, com e sem duplicatas; a sonda fica fora | sem limiar; derivada só se aceita após a fidelidade | `expressoes derivar` | `[saidas] contagens` |
| Duplicatas | registros repetidos no mesmo DOI ou título normalizado, entre as execuções registradas da executada | contagem; nada é apagado | sem limiar | `registros derivar` | `[saidas] registros`, coluna `duplicata_de` |
| Recorte temporal | registros dentro, fora e sem ano | contagem por situação | linha "fora" igual a zero; recorte no critério de intervalo temporal do protocolo, padrão `recorte_ano_min` | `registros derivar` (terminal) | `[saidas] registros`, coluna `recorte` |
| Âncoras não confirmadas | registros únicos em que o casamento local não confirma as âncoras | sem âncora confirmada / registros únicos | sem limiar: aviso, nenhum registro descartado | `registros derivar` (terminal) | `[saidas] registros`, coluna `ancoras_confirmadas` |
| Ordem de triagem | ordem de leitura da 1ª filtragem, não critério | riqueza das expressões atingidas, recência e ano | `[busca] ano_recencia` | `triagem derivar` | `[saidas] ordem_triagem` |
| Recuperação das sementes | recall da busca sobre o conjunto-semente, que decide a passagem | sementes recuperadas pela executada / sementes indexadas na base (campo `bases` do arquivo de sementes); na união, recuperadas em ao menos uma base / sementes com ao menos uma base; sem intervalo | `limiar_recuperacao_sementes`, da tabela "Parâmetros de qualidade da busca" | `indicadores gerar` (relatório); `recuperacao medir` (detalhe) | `[saidas] indicadores`; terminal em `recuperacao medir` |
| Indício por prefixo | semente com título casado só por prefixo e sem o DOI dela na exportação | contagem; fora do numerador | conferência humana obrigatória | `recuperacao medir` (terminal) e manual | terminal |
| Calibração | registros da executada que o casamento local reconhece na EB1, a interseção das quatro facetas | registros que casam a EB1 / registros únicos da executada, por base | sem limiar: descritiva; a EB1 é caracterização, nunca exclusão | `indicadores gerar` | `[saidas] indicadores` |
| Divergência da fidelidade | quanto a derivação local difere da execução direta da mesma expressão | (só na direta + só na derivada) / união | `divergencia_fidelidade`, da tabela de parâmetros | `indicadores gerar` (relatório); `fidelidade medir` (detalhe) | `[saidas] indicadores`; `[saidas] fidelidade` |
| Perda da sonda | registros da sonda que a executada não recupera, por base | só na sonda / registros da sonda | sem limiar: tamanho da perda, não decide | `indicadores gerar` (relatório); `sensibilidade medir` (detalhe) | `[saidas] indicadores`; terminal; `[saidas] perda` |
| Fração elegível da amostra | quanto da perda da sonda seria elegível | elegíveis / registros classificados da amostra sistemática (tamanho-alvo `[busca] amostra_sensibilidade`); sem intervalo, lida pela estimativa | `sensibilidade`, da tabela de parâmetros | manual (campo `elegivel` de `[[amostra]]`); `indicadores gerar` calcula e lê | `[analise] sensibilidade`; `[saidas] indicadores` |
| Lacuna de representação | registros da amostra que tratam todas as âncoras e nenhuma faceta não âncora | lacuna / entradas com todas as facetas classificadas, por base, com a contagem de `true` por faceta; fração classificada à parte | sem limiar: descritiva, dentro da sonda e da literatura alcançada | termos sugeridos pelo casamento local no campo `facetas` de `[[amostra]]`, trocados por `true`/`false` na revisão manual; `indicadores gerar` calcula e lê | `[analise] sensibilidade`; `[saidas] indicadores` |
| Fração cega | registros da exportação sem resumo **e** sem palavras-chave, que cegam o casamento além do título | registros sem os dois campos / registros da exportação, por base; contagens por campo à parte | `fracao_cega`, da tabela de parâmetros | `indicadores gerar` | `[saidas] indicadores`; relato, como limitação da base |
| Coerência entre expressões | se as relações de continência do protocolo se verificam no retorno de cada base | relações do `docs/protocolo_busca.md` §Expressões de busca, só entre expressões executadas; derivada localmente é não medido | relações do protocolo (`docs/plano.md` §6.2) | `indicadores gerar` (integridade) | `[saidas] indicadores`; registro de execução |

Concordância entre revisores e contagens do fluxo PRISMA são da seleção (M3/E3).

### E3 — Seleção dos estudos

- Analisar os títulos dos registros (1ª filtragem) e registrar no IO 2
  - Fonte: `docs/protocolo_busca.md` §Procedimentos; ordem de leitura em
    `[saidas] ordem_triagem`
  - Skill principal: `filtrar-estudos`
  - Script principal: `python3 -m rsl triagem derivar` — ordem de leitura em `[saidas] ordem_triagem`
- Analisar os resumos (2ª filtragem) e registrar no IO 2
  - Fonte: `docs/protocolo_busca.md` §Procedimentos
  - Skill: `filtrar-estudos`
- Analisar os textos completos (3ª filtragem) e registrar no IO 2
  - Fonte: `docs/protocolo_busca.md` §Procedimentos; `docs/plano.md` §6.3
  - Skill: `filtrar-estudos`
- Aplicar os critérios de elegibilidade e registrar no IO 2
  - Fonte: `docs/protocolo_busca.md` §Critérios de elegibilidade
  - Skill: `definir-criterios-de-elegibilidade`; `filtrar-estudos`
- Controlar duplicatas e registrar no IO 2
  - Fonte: `docs/protocolo_busca.md` §Procedimentos; `docs/plano.md` §6.2 (dupla
    passagem de deduplicação); marca `duplicata_de` em `[saidas] registros`
  - Skill principal: `controlar-duplicatas`
  - Script principal: `python3 -m rsl registros deduplicar` — planeja a deduplicação; `--gravar` move e grava
  - Script principal: `python3 -m rsl registros derivar` — registros com a marca `duplicata_de` da primeira passagem
- Analisar as listas de referências dos estudos selecionados e registrar no IO 2
  - Fonte: `docs/protocolo_busca.md` §Procedimentos e §Acervos especiais;
    `docs/plano.md` §3.3 e §7
  - Skill: `conferir-referencia`
- Incluir estudos de acervos especiais e pessoais e registrar no IO 2
  - Fonte: `docs/protocolo_busca.md` §Acervos especiais e §Acervos pessoais
    (nenhum dos dois é fonte autônoma de inclusão: o acervo pessoal compõe o conjunto-semente;
    a ausência de busca nos acervos especiais é limitação declarada no relato)
  - Skill: `definir-conjunto-semente`; `redigir-relatorio`
- Confirmar a seleção por avaliação dupla independente e registrar no IO 2
  - Fonte: `docs/protocolo_busca.md` §Procedimentos (concordância e
    terceiro revisor); `docs/plano.md` §6.1 e §6.2 (kappa)
  - Skill: `filtrar-estudos`

### E4 — Extração de dados

- Organizar os arquivos do portfólio definitivo
  - Fonte: convenção de nomeação no `README.md` §Convenções
  - Apoio: manual — gestão de arquivos pela convenção do `README.md`
- Padronizar os arquivos de fichamento
  - Fonte: `README.md` §Convenções
  - Apoio: manual — gestão de arquivos pela convenção do `README.md`
- Coletar dados com o formulário de fichamento (IO 4)
  - Fonte: `docs/protocolo_busca.md` §Procedimentos e §Instrumentos; uso de IA no `docs/plano.md` §8
  - Skill principal: `coletar-dados-dos-estudos`
  - Skill: `conferir-referencia`

---

## M4 — Discussão e redação

### E1 — Interpretação do conhecimento

- Realizar a análise bibliométrica dos estudos
  - Fonte: `docs/plano.md` §3.1; `docs/protocolo_busca.md` §Bases de dados
  - Skill: `analisar-conteudo-dos-estudos`
- Realizar a análise de conteúdo dos estudos
  - Fonte: `docs/protocolo_analise.md` (`[documentos] protocolo_analise`);
    `docs/protocolo_busca.md` §Procedimentos
  - Skill principal: `analisar-conteudo-dos-estudos`

### E2 — Registro e validação do conteúdo

- Redigir o texto final
  - Skill principal: `redigir-relatorio`
  - Skill: `analisar-conteudo-dos-estudos`
- Formatar as seções do relatório
  - Fonte: `docs/plano.md` §1.4 (método de apresentação) e §6.3; declaração de uso de IA a partir do
    histórico do repositório, `docs/plano.md` §8.3
  - Skill: `redigir-relatorio`
- Revisar o conteúdo do texto final
  - Skill: `redigir-relatorio`; `conferir-referencia`

### E3 — Preparação textual e divulgação

- Revisar a língua e o estilo do texto final
  - Apoio: manual — revisão textual do pesquisador
- Traduzir o resumo do relatório
  - Apoio: manual — tradução pelo pesquisador
- Normalizar e formatar o relatório
  - Fonte: `README.md` §Convenções
  - Skill: `conferir-referencia`; `redigir-relatorio`
- Registrar e publicar o relatório
  - Fonte: `docs/plano.md` §2.3
  - Apoio: manual — submissão e registro fora do repositório

---

## Conferências transversais

Valem em qualquer etapa. A regra de cada conferência está nas specs e no código; aqui, só
quando executar e o que relatam.

| Comando | Quando executar | O que relata |
| --- | --- | --- |
| `python3 -m rsl documentos validar` | após alterar o protocolo, um procedimento de busca ou o arquivo de sementes, e antes de qualquer execução | problemas de coerência do protocolo e dos procedimentos de busca |
| `python3 -m rsl gramatica mostrar` | ao redigir ou reestruturar qualquer instrumento | contrato de forma do protocolo, da fonte dos procedimentos de busca, do arquivo de sementes, do arquivo de exceções de flexão, do resultado de sondagem e do arquivo de avaliação |
| `python3 -m rsl strings gerar` | ao detalhar uma STR divergente apontada por `termos validar` | termos a acrescentar, a retirar e subsumidos, por faceta, com o motivo de cada retirada; é diagnóstico detalhado e reparo manual, e não grava |
| `python3 -m rsl termos buscar` | quando `termos validar` aponta termo aguardando consulta | busca de descritor e sinônimo nos instrumentos e termos em outros idiomas; com `--gravar`, grava só o registro |
| `python3 -m rsl termos sugerir` | quando `termos validar` aponta célula pendente de idioma | candidatos no idioma da célula, uma requisição por vez; não grava |
| `python3 -m rsl versoes validar` | quando `termos validar` aponta parecer a dar sobre candidato a versão | instrumento, termo encontrado, linha sugerida, forma base e caixa baixa; não grava |
| `python3 -m rsl dados validar` | após alimentar `data/` ou registrar uma execução | arquivos alimentados confrontados com o protocolo |
| `python3 -m rsl projeto mostrar` | ao começar ou retomar a revisão | etapa inferida com a evidência, artefatos, execuções, métricas, pendências e próximo passo, num comando só; não grava arquivo. `--resumo` agrupa os artefatos por chave e estado; `--falhas` mostra só o que exige ação |
| `python3 -m rsl projeto avaliar` | ao revisar a consistência pela rubrica | índice por seção e global, cobertura, achados propostos e o que não foi medido |
| `python3 -m rsl dependencias validar` | ao revisar o estado das arestas do grafo | estado de cada aresta; a reprovação marca só a aresta cujo componente ela nomeia (`ok na aresta` nas demais) e sai uma vez, sob o componente, ou como `reprovado, não localizado`; `manual` não detectável e código provado no autoteste |
| `python3 -m rsl dependencias atualizar` | após alterar o quadro, uma STR ou a fonte de uma base; `--gravar` executa a regeneração | arestas de construção regeneráveis defasadas, em ordem topológica, com o comando de cada uma; com `--gravar`, para na primeira falha e lista as ações `remedir` e `revisar` pendentes |
| `python3 -m rsl dependencias mostrar` | antes de registrar uma emenda que altere componente do grafo | fecho dos dependentes, com o tipo de aresta e a ação exigida |
| `python3 -m rsl autoteste executar` | após alterar o código, a configuração ou a gramática | se cada conferência reprova os defeitos injetados com o código esperado |
| `python3 -m rsl configuracao mostrar` | antes de citar um parâmetro ou limiar | o que foi lido e os parâmetros em uso, com a origem |
| `python3 -m rsl pendencias mostrar` | ao revisar o estado do projeto | pendências encontradas nos artefatos, sem escrever |
| `python3 -m rsl catalogo gerar` | após alterar este guia, uma skill ou um comando; `--gravar` regrava o bloco gerado do guia | citações de skill e de comando, cobertura de apoio, contagem de passos e bloco gerado defasado |

Promover um achado de `pendencias mostrar` a pendência registrada em `data/pendencias.json` é
decisão do pesquisador. Decisão que altere questão, facetas, critérios ou busca é emenda:
altera-se a fonte e registra-se em `data/historico.md` (skill `registrar-decisao`).

## Catálogo de apoio

Este guia é a fonte do mapeamento passo → skill e comando. No fim dele, entre os marcadores
do bloco gerado, ficam a contagem de passos e os índices por skill e por comando; o bloco é
saída de geração (`python3 -m rsl catalogo gerar --gravar`) e não se edita à mão: altera-se
este guia e regenera-se. A visão por passo, a cobertura por etapa e os passos sem skill nem
comando saem só na execução de `python3 -m rsl catalogo gerar`, que também confere as
citações, os papéis e as âncoras; as regras da conferência estão na spec `catalogo-de-apoio`.
A forma do guia e o significado dos rótulos estão em `python3 -m rsl gramatica mostrar`.

## Papel das skills

Cada skill tem um papel, declarado aqui e não inferido do nome. Skill **principal** conduz a
atividade de um passo: é `Skill principal` em exatamente um passo e pode ser citada como apoio
em outros. Skill **subordinada** complementa a principal de um passo: é citada nesse passo e
nunca é principal. Skill **transversal** não tem passo próprio: nunca é principal e pode ser
citada como apoio em qualquer passo.

| Papel | Skills |
| --- | --- |
| principal | `redigir-questoes-de-revisao`; `destacar-termos-da-questao`; `estabelecer-controle-terminologico`; `elaborar-expressoes-de-busca`; `definir-criterios-de-elegibilidade`; `validar-protocolo`; `executar-busca`; `revisar-projeto`; `avaliar-busca`; `controlar-duplicatas`; `filtrar-estudos`; `coletar-dados-dos-estudos`; `analisar-conteudo-dos-estudos`; `redigir-relatorio` |
| subordinada | `gerar-strings-de-busca`; `definir-conjunto-semente`; `adaptar-base`; `sondar-base` |
| transversal | `registrar-decisao`; `conferir-referencia` |

### Skills subordinadas

O passo da subordinada é o passo em que a sua principal é principal.

| Subordinada | Principal que complementa |
| --- | --- |
| `gerar-strings-de-busca` | `estabelecer-controle-terminologico` |
| `definir-conjunto-semente` | `revisar-projeto` |
| `adaptar-base` | `revisar-projeto` |
| `sondar-base` | `revisar-projeto` |
<!-- catalogo: gerado por catalogo gerar --gravar; não editar -->

## Catálogo de apoio — índices por skill e por comando

Gerado de `docs/procedimentos.md` por `python3 -m rsl catalogo gerar --gravar`. **Não editar à mão**: altera-se o guia e regenera-se.

Passos: 63 do modelo + 0 de adaptação do projeto = 63.

### Por skill

| Skill | Papel | Principal em | Apoio em | Comandos dos mesmos passos | Estado |
| --- | --- | --- | --- | --- | --- |
| `adaptar-base` | subordinada de `revisar-projeto` | — | M3/E1 › Montar o protocolo de revisão (IO 1) | `autoteste executar`; `busca gerar`; `busca iniciar`; `cobertura ensaiar`; `dados validar`; `documentos validar`; `recuperacao diagnosticar`; `recuperacao medir`; `sementes sincronizar`; `sondagem executar` | citada |
| `analisar-conteudo-dos-estudos` | principal | M4/E1 › Realizar a análise de conteúdo dos estudos | M4/E1 › Realizar a análise bibliométrica dos estudos; M4/E2 › Redigir o texto final | — | citada |
| `avaliar-busca` | principal | M3/E2 › Avaliar a pertinência e a relevância dos resultados | M3/E1 › Montar o protocolo de revisão (IO 1) | `autoteste executar`; `busca gerar`; `busca iniciar`; `cobertura ensaiar`; `dados validar`; `documentos validar`; `expressoes derivar`; `fidelidade medir`; `indicadores gerar`; `recuperacao diagnosticar`; `recuperacao medir`; `sementes sincronizar`; `sensibilidade diagnosticar`; `sensibilidade medir`; `sensibilidade simular`; `sondagem executar` | citada |
| `coletar-dados-dos-estudos` | principal | M3/E4 › Coletar dados com o formulário de fichamento (IO 4) | M1/E3 › Preparar o formulário de fichamento (IO 4); M1/E3 › Preparar o glossário (IO 5) | — | citada |
| `conferir-referencia` | transversal | — | M3/E3 › Analisar as listas de referências dos estudos selecionados e registrar no IO 2; M3/E4 › Coletar dados com o formulário de fichamento (IO 4); M4/E2 › Revisar o conteúdo do texto final; M4/E3 › Normalizar e formatar o relatório | — | citada |
| `controlar-duplicatas` | principal | M3/E3 › Controlar duplicatas e registrar no IO 2 | — | `registros deduplicar`; `registros derivar` | citada |
| `definir-conjunto-semente` | subordinada de `revisar-projeto` | — | M3/E1 › Montar o protocolo de revisão (IO 1); M3/E3 › Incluir estudos de acervos especiais e pessoais e registrar no IO 2 | `autoteste executar`; `busca gerar`; `busca iniciar`; `cobertura ensaiar`; `dados validar`; `documentos validar`; `recuperacao diagnosticar`; `recuperacao medir`; `sementes sincronizar`; `sondagem executar` | citada |
| `definir-criterios-de-elegibilidade` | principal | M3/E1 › Definir os critérios de elegibilidade | M3/E3 › Aplicar os critérios de elegibilidade e registrar no IO 2 | — | citada |
| `destacar-termos-da-questao` | principal | M3/E1 › Destacar as palavras significativas da questão de revisão | — | — | citada |
| `elaborar-expressoes-de-busca` | principal | M3/E1 › Elaborar as expressões de busca | — | — | citada |
| `estabelecer-controle-terminologico` | principal | M3/E1 › Estabelecer o controle terminológico | — | `termos buscar`; `termos sugerir`; `termos validar`; `versoes validar` | citada |
| `executar-busca` | principal | M3/E2 › Executar expressões de busca | M3/E1 › Montar o protocolo de revisão (IO 1); M3/E2 › Acessar as fontes de pesquisa na ordem predefinida; M3/E2 › Exportar metadados dos resultados; M3/E2 › Criar alertas de busca nas bases | `autoteste executar`; `busca gerar`; `busca iniciar`; `cobertura ensaiar`; `dados validar`; `documentos validar`; `execucoes importar`; `execucoes obter`; `recuperacao diagnosticar`; `recuperacao medir`; `registros complementar`; `sementes sincronizar`; `sondagem executar` | citada |
| `filtrar-estudos` | principal | M3/E3 › Analisar os títulos dos registros (1ª filtragem) e registrar no IO 2 | M3/E3 › Analisar os resumos (2ª filtragem) e registrar no IO 2; M3/E3 › Analisar os textos completos (3ª filtragem) e registrar no IO 2; M3/E3 › Aplicar os critérios de elegibilidade e registrar no IO 2; M3/E3 › Confirmar a seleção por avaliação dupla independente e registrar no IO 2 | `triagem derivar` | citada |
| `gerar-strings-de-busca` | subordinada de `estabelecer-controle-terminologico` | — | M3/E1 › Estabelecer o controle terminológico | `termos buscar`; `termos sugerir`; `termos validar`; `versoes validar` | citada |
| `redigir-questoes-de-revisao` | principal | M2/E2 › Redigir as questões de revisão e registrá-las no protocolo (IO 1) | M1/E1 › Elaborar os objetivos da revisão | — | citada |
| `redigir-relatorio` | principal | M4/E2 › Redigir o texto final | M1/E3 › Preparar a tabela de composição do portfólio (IO 2); M1/E3 › Preparar o fluxograma da revisão (IO 3); M3/E2 › Registrar os resultados quantitativos na tabela de composição do portfólio (IO 2); M3/E3 › Incluir estudos de acervos especiais e pessoais e registrar no IO 2; M4/E2 › Formatar as seções do relatório; M4/E2 › Revisar o conteúdo do texto final; M4/E3 › Normalizar e formatar o relatório | `expressoes derivar` | citada |
| `registrar-decisao` | transversal | — | M1/E2 › Decidir sobre a execução da revisão; M3/E1 › Validar o protocolo com pesquisador expert | `projeto mostrar` | citada |
| `revisar-projeto` | principal | M3/E1 › Montar o protocolo de revisão (IO 1) | M1/E5 › Preparar o cronograma (IO 7) | `autoteste executar`; `busca gerar`; `busca iniciar`; `cobertura ensaiar`; `dados validar`; `documentos validar`; `recuperacao diagnosticar`; `recuperacao medir`; `sementes sincronizar`; `sondagem executar` | citada |
| `sondar-base` | subordinada de `revisar-projeto` | — | M3/E1 › Montar o protocolo de revisão (IO 1) | `autoteste executar`; `busca gerar`; `busca iniciar`; `cobertura ensaiar`; `dados validar`; `documentos validar`; `recuperacao diagnosticar`; `recuperacao medir`; `sementes sincronizar`; `sondagem executar` | citada |
| `validar-protocolo` | principal | M3/E1 › Validar o protocolo com pesquisador expert | — | — | citada |

### Por comando

Caminhos lidos do parser; a ajuda é a do próprio comando (`-h`).

| Comando | Ajuda | Principal em | Apoio em | Skills dos mesmos passos | Estado |
| --- | --- | --- | --- | --- | --- |
| `autoteste executar` | injeta defeitos em cópias e exige que cada conferência os reprove com o código esperado | — | M3/E1 › Montar o protocolo de revisão (IO 1) | `adaptar-base`; `avaliar-busca`; `definir-conjunto-semente`; `executar-busca`; `revisar-projeto`; `sondar-base` | transversal |
| `busca gerar` | gera o procedimento de busca da base BASE (sem BASE, de todas as bases da tabela do protocolo) e exibe a diferença para o gravado, por seção, com as variantes do engine, as formas de número e a origem; sem --gravar, nada é gravado. O procedimento (`procedimento.md` da pasta da base, `[documentos] buscas`) é saída: editam-se adaptador.toml, sondagens.toml e estrategia.toml, nunca o procedimento | M3/E1 › Montar o protocolo de revisão (IO 1) | — | `adaptar-base`; `avaliar-busca`; `definir-conjunto-semente`; `executar-busca`; `revisar-projeto`; `sondar-base` | principal |
| `busca iniciar` | cria a pasta de uma base já registrada no protocolo, com adaptador.toml, sondagens.toml e estrategia.toml, o derivável preenchido e os campos não deriváveis marcados PENDENTE; não cria o procedimento.md e não sobrescreve pasta existente | M3/E1 › Montar o protocolo de revisão (IO 1) | — | `adaptar-base`; `avaliar-busca`; `definir-conjunto-semente`; `executar-busca`; `revisar-projeto`; `sondar-base` | principal |
| `catalogo gerar` | deriva do guia de procedimentos o catálogo de skills e comandos por passo, imprime-o e confere as citações, a cobertura, a contagem de passos e o bloco gerado do guia; sem --gravar, nada é gravado | — | — | — | transversal |
| `cobertura ensaiar` | cobertura lexical (dry run) sobre a cópia do Zotero: imprime os termos de cada faceta no título, nas palavras-chave e no resumo de cada semente, com o campo onde apareceram, e as composições das facetas âncora, da executada e da sonda; é dry run, não a recuperação das sementes de `recuperacao medir`, a única que se compara ao limiar; não grava arquivo | M3/E1 › Montar o protocolo de revisão (IO 1) | — | `adaptar-base`; `avaliar-busca`; `definir-conjunto-semente`; `executar-busca`; `revisar-projeto`; `sondar-base` | principal |
| `configuracao mostrar` | resume o que foi lido e os parâmetros em uso, com a origem | — | — | — | transversal |
| `dados validar` | confere os arquivos alimentados contra o protocolo | — | M3/E1 › Montar o protocolo de revisão (IO 1) | `adaptar-base`; `avaliar-busca`; `definir-conjunto-semente`; `executar-busca`; `revisar-projeto`; `sondar-base` | transversal |
| `dependencias atualizar` | lista, em ordem topológica, as arestas de construção com ação `regenerar` que `dependencias validar` relata defasadas, com o comando declarado de cada uma ou `regenerar à mão`; sem --gravar, nada é gravado. Com --gravar, executa na ordem o comando de cada aresta com --gravar e a confere de novo, parando no primeiro comando que falha, na primeira aresta que continua defasada ou na primeira sem comando. Só as ações `regenerar` com comando declarado são executadas: `remedir` e `revisar` ficam listadas como pendentes | — | — | — | transversal |
| `dependencias mostrar` | imprime o fecho transitivo dos dependentes do componente, em ordem topológica, com o tipo de cada aresta e a ação exigida | — | — | — | transversal |
| `dependencias validar` | relata o estado corrente de cada aresta do grafo, reusando as conferências existentes; aresta manual é declarada não detectável e componente de código é provado pelo autoteste, não executado por padrão | — | — | — | transversal |
| `documentos validar` | lê o protocolo e a fonte de cada procedimento de busca, confere o procedimento gravado contra a geração e relata problemas de coerência | — | M3/E1 › Montar o protocolo de revisão (IO 1) | `adaptar-base`; `avaliar-busca`; `definir-conjunto-semente`; `executar-busca`; `revisar-projeto`; `sondar-base` | transversal |
| `execucoes importar` | importa a exportação de uma execução para a coleção da execução no Zotero, grava o cache e registra a execução; confere o retorno declarado contra o arquivo. Sem ARQUIVO, registra a execução de retorno zero (--retorno 0) com `registros_lidos` zero, sem coleção e sem cache; sem ARQUIVO e com retorno diferente de zero, a saída é USO. Com --lote MANIFESTO, importa as execuções declaradas no manifesto (TOML, uma [[execucoes]] por exportação, com base, expressao, retorno, data_hora e filtros obrigatórios, arquivo obrigatório salvo na entrada de retorno zero, em que é dispensado, e texto, justificar e sem_filtro opcionais; com sem_filtro = true, filtros fica vazio), uma por vez: confere todas antes de acessar o Zotero (uma recusa impede todas), pula a já registrada e para, sem nova tentativa, na primeira falha de fonte externa, listando as que faltam; repetir o manifesto retoma | M3/E2 › Executar expressões de busca | — | `executar-busca` | principal |
| `execucoes obter` | recompõe o cache da execução a partir da coleção viva e dos itens que a deduplicação moveu, exigindo os `registros_lidos` do registro; a exportação é reobtida da coleção da execução e gravada no cache | M3/E2 › Exportar metadados dos resultados | M3/E2 › Executar expressões de busca | `executar-busca` | principal |
| `expressoes derivar` | grava as contagens das expressões não executadas (`contagens_busca.csv`, em `[saidas] contagens`); os registros são de `registros derivar` e a ordem de triagem é de `triagem derivar` | M3/E2 › Avaliar a pertinência e a relevância dos resultados | M3/E2 › Registrar os resultados quantitativos na tabela de composição do portfólio (IO 2) | `avaliar-busca`; `redigir-relatorio` | principal |
| `fidelidade medir` | compara o conjunto derivado com a execução direta | M3/E2 › Avaliar a pertinência e a relevância dos resultados | — | `avaliar-busca` | principal |
| `gramatica mostrar` | exibe o contrato de forma que o leitor exige do protocolo, da fonte dos procedimentos de busca, do arquivo de sementes, do arquivo de exceções de flexão, do resultado de sondagem e do arquivo de avaliação | — | — | — | transversal |
| `indicadores gerar` | calcula os indicadores de qualidade da busca (recuperação das sementes, calibração, sensibilidade, fração elegível, fidelidade, fração cega e integridade), com numerador, denominador, limiar e origem, imprime e grava o relatório regenerável em `[saidas] indicadores`; sem BASE, cobre todas as bases da tabela e a união. Confere com o Zotero cada cópia de que precisa (das execuções e das sementes) antes de calcular, sem consultar a OpenAlex nem o Crossref; com --force, baixa de novo | M3/E2 › Avaliar a pertinência e a relevância dos resultados | — | `avaliar-busca` | principal |
| `pendencias mostrar` | relata as pendências dos artefatos, sem escrever | — | — | — | transversal |
| `projeto avaliar` | imprime o dossiê de consistência pela rubrica, com índice, cobertura, achados propostos e o que não foi medido; não grava arquivo | — | — | — | transversal |
| `projeto mostrar` | imprime numa só execução o estado do projeto: etapa inferida com a evidência, artefatos, execuções, métricas, pendências e próximo passo; não grava arquivo e não acessa rede | — | M1/E2 › Decidir sobre a execução da revisão | `registrar-decisao` | transversal |
| `recuperacao diagnosticar` | anatomia da perda: monta as consultas por nível com o DOI das sementes não recuperadas; sem --retorno, imprime o roteiro e não grava; com --retorno, --exportacao e --data-hora, confere, atribui a causa e grava as saídas | M3/E1 › Montar o protocolo de revisão (IO 1) | — | `adaptar-base`; `avaliar-busca`; `definir-conjunto-semente`; `executar-busca`; `revisar-projeto`; `sondar-base` | principal |
| `recuperacao medir` | mede a recuperação das sementes do conjunto-semente, pelo título e pelo DOI, contra o limiar do protocolo; lê só as execuções registradas da executada | M3/E1 › Montar o protocolo de revisão (IO 1) | — | `adaptar-base`; `avaliar-busca`; `definir-conjunto-semente`; `executar-busca`; `revisar-projeto`; `sondar-base` | principal |
| `registros complementar` | planeja e, com --gravar, preenche no item do Zotero o resumo, as palavras-chave e o idioma vazios, a partir da OpenAlex (resumo, palavras-chave e idioma) e do Crossref (resumo), consultando só o campo vazio de cada DOI e gravando com proveniência no `Extra`; sem --gravar, nada consulta nem grava | M3/E2 › Exportar metadados dos resultados | — | `executar-busca` | principal |
| `registros deduplicar` | planeja a deduplicação por DOI ou título normalizado das coleções de execução; sem --gravar, nada é movido nem gravado | M3/E3 › Controlar duplicatas e registrar no IO 2 | — | `controlar-duplicatas` | principal |
| `registros derivar` | grava os registros (`registros.csv`, em `[saidas] registros`), com as facetas, as expressões, a marca `duplicata_de` da primeira passagem e a ordem; as contagens são de `expressoes derivar` e a ordem de triagem é de `triagem derivar` | M3/E3 › Controlar duplicatas e registrar no IO 2 | — | `controlar-duplicatas` | principal |
| `sementes sincronizar` | o arquivo de sementes comanda a coleção de sementes do Zotero: compara os dois e imprime o plano por semente e por item — acrescentar à coleção o item da biblioteca com o DOI, criar o item pelo registro do DOI (Crossref ou, na falta, OpenAlex), retirar da coleção (nunca da biblioteca) o item fora do arquivo, ou pendência. Sem --gravar, nada é gravado no Zotero nem na cópia, e nenhuma etapa encadeada roda. Com --gravar, alinha a coleção e encadeia, em ordem e parando na primeira falha: cópia da coleção em [dados] zotero → metadados pela OpenAlex → complemento do resumo pelo Crossref → complemento do Zotero (resumo onde está vazio e palavras-chave como etiquetas automáticas novas, só no item sem nenhuma etiqueta) | M3/E1 › Montar o protocolo de revisão (IO 1) | — | `adaptar-base`; `avaliar-busca`; `definir-conjunto-semente`; `executar-busca`; `revisar-projeto`; `sondar-base` | principal |
| `sensibilidade diagnosticar` | analisa a perda da sensibilidade: facetas reconhecidas na amostra classificada, termos candidatos (gravados em `[saidas] candidatos`) e palavras-chave excluídas; não altera string, protocolo nem fonte. A simulação de termos é de `sensibilidade simular` | M3/E2 › Avaliar a pertinência e a relevância dos resultados | — | `avaliar-busca` | principal |
| `sensibilidade medir` | mede a perda da sonda para a executada e grava a amostra a classificar. A amostra fica em `[analise] sensibilidade`, com `elegivel` vazio, `yes` ou `no`; o `resumo` é o link para a visão de leitura em temporários e permanece em toda entrada, inclusive classificada | M3/E2 › Avaliar a pertinência e a relevância dos resultados | — | `avaliar-busca` | principal |
| `sensibilidade simular` | simula a executada ampliada pelos termos de --termo sobre os registros da perda e relata, para o conjunto e para cada termo, os elegíveis e não elegíveis da amostra recuperados e o acréscimo; exige ao menos um --termo e não grava arquivo. A análise da perda é de `sensibilidade diagnosticar` | M3/E2 › Avaliar a pertinência e a relevância dos resultados | — | `avaliar-busca` | principal |
| `sondagem executar` | sem --retorno, imprime o roteiro completo da sondagem SDn da base BASE, com o resultado registrado vigente, e nada grava; com --retorno, grava o resultado, com selo, no bloco de resultados do sondagens.toml da pasta da base (só o bloco; o roteiro fica intacto), substituindo o resultado anterior da mesma sondagem e com o texto de cada consulta como está no roteiro (a consulta por referência a uma expressão, já resolvida), e exibe a citação e a situação e o estado calculados dos elementos e capacidades da sondagem. O resultado registrado é a evidência da sondagem: não há arquivo de transcrição, e não há mudança a levar à fonte — regenerar o procedimento. Opção de registro sem --retorno sai com USO. Quando toda leitura não inconclusiva declara `relacao`, a leitura é calculada pelos retornos e --leitura é dispensado. Sem SDn, exige --folha (grava a folha de sessão em [saidas] folha_sondagens, sem tocar a pasta da base) ou --lote ARQUIVO (registra as sondagens preenchidas da folha, tudo ou nada, numa só gravação) | M3/E1 › Montar o protocolo de revisão (IO 1) | — | `adaptar-base`; `avaliar-busca`; `definir-conjunto-semente`; `executar-busca`; `revisar-projeto`; `sondar-base` | principal |
| `strings gerar` | calcula cada STR a partir do quadro terminológico e exibe a diferença para a tabela do protocolo; sem --gravar, nada é gravado | — | — | — | transversal |
| `termos buscar` | etapa 2 do controle terminológico: busca de descritor e sinônimo nos instrumentos Automático (na ordem da tabela, parando no primeiro descritor) e termos em outros idiomas, inclusive sinônimos do termo livre da língua nativa. O --gravar só corre sem pendência na etapa 1 e, com pendência (inclusive célula vazia de idioma que não é o nativo numa linha com termo na língua nativa), termina com REPROVADO sem requisição e sem gravar, até o ReT incluir a versão ou pôr o marcador `—` ou `-` (sem equivalente). Sem opção, só lista, sem rede e sem gravar; com --gravar, grava só o registro. Termo já consultado fica congelado; o registro não guarda o endereço consultado nem os instrumentos planejados na consulta, de modo que a mudança de Caminho e o acréscimo de instrumento a uma faceta não reabrem termo (para reconsultar, apagar os campos do script da tabela). Incluir e retirar termo continuam com o pesquisador. A sugestão para célula pendente é de `termos sugerir`, e a conferência de uma versão, de `versoes validar` | — | M3/E1 › Estabelecer o controle terminológico | `estabelecer-controle-terminologico`; `gerar-strings-de-busca` | transversal |
| `termos sugerir` | para cada célula pendente de idioma, consulta os instrumentos a partir dos termos nativos da linha e imprime os candidatos no idioma da célula, uma requisição por vez; nada é gravado (nem o registro nem o protocolo) e não depende da etapa 1 | — | M3/E1 › Estabelecer o controle terminológico | `estabelecer-controle-terminologico`; `gerar-strings-de-busca` | transversal |
| `termos validar` | etapa 1 do controle terminológico, sem rede: consistência do quadro e do registro, padronização da forma (a forma base e a caixa baixa) e completude de idiomas (célula vazia de idioma que não é o nativo, numa linha com termo na língua nativa, é pendência até ter a versão ou o marcador sem equivalente). A listagem das pendências é por bloco de verificação (consistência do quadro, sincronia do registro, validação nos instrumentos), CT e termo, cada ocorrência com a sugestão (o que reprova, a dessincronia do registro, a célula pendente de idioma, o parecer a dar, o termo aguardando consulta e a ação sobre o quadro; o plural é derivado por base); depois dos blocos, a seção das STRs relata, por faceta, a diferença entre a STR do protocolo e a gerada do quadro, sem reprovar (o detalhe é de `strings gerar`). Sem --gravar, nada é gravado; nunca faz requisição (a busca é de `termos buscar`) | M3/E1 › Estabelecer o controle terminológico | — | `estabelecer-controle-terminologico`; `gerar-strings-de-busca` | principal |
| `triagem derivar` | grava a ordem de leitura da 1ª filtragem (`ordem_triagem.csv`, em `[saidas] ordem_triagem`); as contagens são de `expressoes derivar` e os registros são de `registros derivar` | M3/E3 › Analisar os títulos dos registros (1ª filtragem) e registrar no IO 2 | — | `filtrar-estudos` | principal |
| `versoes validar` | confere candidatos a versão de um termo nativo nos instrumentos Automático da faceta FACETA no idioma IDIOMA (que não é o nativo), com as regras da busca, e imprime o instrumento, o termo encontrado, a linha sugerida, a forma base e a caixa baixa; nada é gravado (nem o registro nem o protocolo) e não depende da etapa 1 | — | M3/E1 › Estabelecer o controle terminológico | `estabelecer-controle-terminologico`; `gerar-strings-de-busca` | transversal |
<!-- catalogo: fim -->

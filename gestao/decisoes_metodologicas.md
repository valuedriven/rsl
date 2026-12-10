# Histórico

Linha do tempo das decisões arquiteturais da revisão (questão, escopo, critérios, método, estratégia de busca), inclusive as emendas, em entradas curtas com data, alcance e fundamento. Entradas mais recentes ao final. As ações por fazer ficam em `data/pendencias.json`; os resultados das consultas nas bases, em `data/consulta_bases.json` (execuções) e em `buscas/<sigla>/sondagens.toml` (sondagens).

## 2026-11-17 — Emenda de busca (versão 2 do protocolo)

A versão 1 executava EB4 = STR1 + STR2. A execução revelou volume incompatível com a triagem no prazo e baixo alinhamento às QER2 e QER3, constitutivas do escopo. A versão 2 adota:

- **EB4 = STR1 + STR2 + (STR3 OR STR4)** como busca definitiva: sem prática ou fator situacional, o registro não responde a QER2 nem a QER3;
- retirada de termos genéricos da STR1 e de termos de altíssima frequência da STR2, e entrada de termos compostos de alta precisão na STR1;
- **EB5 = STR1 + STR2** como sonda de sensibilidade, fora do corpus, com amostragem da perda `EB5 \ EB4`;
- triagem estratificada, E1 (EB1) antes de E2 (EB2 ou EB3);
- proximidade e restrição por campo onde a base suportar.

As contagens da execução da versão 1 não foram registradas, e o fundamento quantitativo fica **não registrado**. A emenda se sustenta pela justificativa conceitual. Alcance: **busca**.

## 2026-11-18 — Termos acrescentados às strings

Entram nas strings os termos do controle terminológico que a emenda de 2026-11-17 não retirou e que nelas faltavam: `ontological engineering` (STR1), `teaching practice` e `aprendiz` (STR2). Alcance: **busca**.

## 2026-11-18 — Instrumentos de controle terminológico por faceta

FCT1 se valida no TBCI e no UNESCO Thesaurus; FCT2 a FCT4, no ERIC Thesaurus, no Brased/INEP e no UNESCO Thesaurus. A FCT4 deixa de ser termo livre por decisão e passa a ser validada. Alcance: **método** (validação terminológica).

## 2026-11-18 — Limiar do teste de fidelidade

A divergência admitida no teste de fidelidade passa a ser de até 10% (`divergencia_fidelidade`), em vez da coincidência exata das contagens. Alcance: **método**.

## 2026-11-19 — Expressões executadas como bloco literal

Cada expressão executada é um bloco literal único, submetido como está, sem montagem por `#n`. Recusa por extensão vira emenda de partição: as mesmas âncoras em todas as partes e união por deduplicação. Alcance: **busca** (forma de execução); a composição das expressões não muda.

## 2026-11-19 — Critérios de elegibilidade no protocolo

O protocolo passa a enunciar sozinho o que a triagem aplica. A regra única de inclusão (formalização, no domínio educacional, de práticas do processo de ensino-aprendizagem e/ou dos fatores situacionais que as condicionam) vira critério, com a regra de exceção e a regra de borda. As revisões sistemáticas e de escopo vão para um conjunto suplementar, fora do portfólio de evidência primária. Alcance: **elegibilidade**.

## 2026-11-19 — Aderência decidida pelas sementes de validação

- Semente que motivou a inclusão, a manutenção ou a retirada de um termo é de **desenvolvimento**, e as demais são de **validação**. SE4 é de desenvolvimento, porque `modelo de domínio` foi mantido para recuperá-la.
- Só a aderência de validação, sobre a união das bases, é comparada ao limiar de **80%**. A de desenvolvimento é relatada à parte e não compensa a de validação.
- O relato traz o intervalo de Wilson a 95%.
- O casamento por prefixo não conta como recuperação sem conferência humana.
- O conjunto atual fica, e a ampliação é pendência.
- A conferência de indexação das sementes é declaração do pesquisador, e não verificação independente.

Alcance: **método** (aferição da aderência).

## 2026-11-20 — Critérios CE1 a CE9, STR2 reduzida e faixa da sonda

- **Critérios renumerados de CE1 a CE9.** CE6 é a regra única de inclusão por adequação temática. Os critérios de exclusão temática nomeados e o de localização de itens saíram da tabela, e a não pertinência e o contra-escopo se fundem no CE6. O fundamento dessa mudança de conteúdo não foi registrado. Alcance: **elegibilidade**.
- **STR2 alinhada ao quadro de FCT2**, depois de o pesquisador retirar termos do quadro. Alcance: **busca**.
- **Faixa da sonda (N3).** Fração elegível de EB5 − EB4 abaixo do limite inferior favorece a executada. Acima do superior, exige reconsideração. Entre os dois, é inconclusiva e requer análise qualitativa. Alcance: **método**.
- **Texto completo não restringe a busca.** A falta de texto completo se trata na triagem (P4). Alcance: **busca**.

## 2026-11-22 — Fator de impacto, ASReview, risco de viés e busca complementar

- **CE10 (fator de impacto), com ação "Não aplicável":** documentado e não aplicado na seleção. Alcance: **elegibilidade**.
- **ASReview fora do escopo**, com a calibração da triagem assistida. A classificação assistida por LLM na 1ª filtragem não muda. Alcance: **método** (triagem).
- **Avaliação de risco de viés incluída** no protocolo. O procedimento e o instrumento estão a definir (PD25). Alcance: **método**.
- **Busca complementar:** backward citation searching de uma geração, só sobre os estudos incluídos, sem forward (P11). Alcance: **método**.

## 2026-11-22 — Revisão das questões, das facetas e do controle terminológico

- **Escopo.** QER1 e OE1 passam a "propostos, especificados, aplicados ou avaliados". OE4, como a QER4, passa a "limitações, lacunas, incompatibilidades e insuficiências de integração entre práticas educacionais e fatores situacionais". O objetivo geral e o CE6 passam a "fatores situacionais associados à sua aplicação". Alcance: **escopo**.
- **"e" × "e/ou".** A QGR e o objetivo geral, com "e", tratam do recorte da revisão. O CE6 e a EB4, com "e/ou", tratam da inclusão de cada estudo.
- **STR gerada do quadro da faceta**, menos os termos subsumidos por outro da mesma STR. Cada termo fica numa só faceta. Alcance: **busca**.
- **Artefatos conceituais na FCT1** (`modelo conceitual`, `modelagem conceitual`, `esquema conceitual`, `modelo semântico`, `taxonomia` e equivalentes), revertendo parte da emenda v2. O risco aceito é a volta do ruído, como a taxonomia de Bloom. Alcance: **busca**.
- **Nível, modalidade, instituição, ambiente e infraestrutura de ensino passam da FCT4 à FCT2.** Amplia a âncora de domínio, e o efeito se mede na sonda. Alcance: **busca**.
- **População-alvo e recurso disponível saem do quadro** e passam a ser variáveis de extração (G4). Alcance: **busca**.
- **Formas por simetria entre idiomas**, propostas por IA e revisadas pelo pesquisador. Alcance: **busca**.

## 2026-11-23 — Plural explícito gerado por regra

Com plural explícito, a forma de número se gera por regra de pt, en e es, com exceções declaradas em `docs/flexoes.toml`. Os substantivos de processo ou de área são não contáveis em pt, es e en. `teaching-learning` entra no quadro da FCT2. Alcance: **busca**.

## 2026-11-24 — Controle terminológico pela natureza do termo

- **Critério.** A linha do termo resulta da `decisao_ReT` da planilha de validação, nos instrumentos planejados para a faceta e o idioma. Descritor em algum vai para "Descritores correspondentes". Senão, sinônimo ou relacionado em algum vai para "Termos sinônimos ou relacionados". Senão, vai para "Termo livre". A proposta da máquina não classifica.
- **Termo sem decisão do ReT vai para "Termo livre"**, pela regra do plano. As linhas de descritores e de sinônimos ou relacionados vazias significam "não validado", e não "inexistente".
- **A STR é composta só por "Termo livre" e "Descritores correspondentes".** "Termos sinônimos ou relacionados" não entra na STR.
- **En e es da linha "Termo livre" têm só os equivalentes dos termos pt.** Os equivalentes são tradução proposta pelo agente, não conferida em fonte de autoridade.
- **O teste de aderência será refeito**, porque as STRs mudaram de conteúdo.

Alcance: **método** e **busca**.

## 2026-11-25 — Descritores aceitos pelo ReT

- **Descritores correspondentes**, por correspondência exata nos instrumentos do protocolo: `representação do conhecimento`, `organização do conhecimento` e `ontologias` (TBCI); `ontology` e `ontología` (UNESCO); `educação` (Brased), `education` (UNESCO e ERIC) e `educación` (UNESCO); `métodos de ensino` (Brased), `educational practices` (ERIC), `teaching methods` (UNESCO e ERIC) e `método de enseñanza` (UNESCO); `educational environment` (UNESCO e ERIC) e `ambiente educacional`, em es (UNESCO).
- **A forma livre no singular permanece** ao lado do descritor no plural (`ontologia`, `método de ensino`, `educational practice`, `teaching method`).
- **`ambiente educacional` (pt) fica termo livre:** o Brased não tem o termo, e o candidato que sugere é outro conceito.
- **`contexto de aprendizaje` (es) fica termo livre:** na UNESCO é entrada não preferida de `Ambiente educacional`, e o descritor adotado é a forma preferida. O termo continua na STR4.
- **O teste de aderência será refeito.** Pela flexão, a única forma nova nas expressões é `ambientes educacionales`, na WoS e na Scopus. Na ERIC e na BRAPCI, só a ordem dos termos mudou.

Alcance: **busca**.

## 2026-11-26 — Limiar da fidelidade da derivação

O teste de fidelidade aceitava só a coincidência exata, pela skill de avaliação dos resultados, enquanto o comando aplicava a divergência simétrica máxima configurada. Passa a valer o limiar `divergencia_fidelidade`: o valor que o protocolo declarar, ou, na falta dele, o padrão do `config.toml`, comparado base a base. Toda divergência, mesmo abaixo do limiar, se examina registro a registro antes de aceitar as contagens derivadas. Encerra a PD37. Alcance: **método**.

## 2026-11-26 — Sem forward search

A busca por citação fica no que o protocolo já prevê: backward de uma geração, só sobre os estudos incluídos (P11). O forward search não entra no protocolo nem na ampliação do conjunto-semente, que segue procedimento independente da string. A ausência do forward search se declara como limitação no relato. Encerra a PD32. Alcance: **método**.

## 2026-11-26 — Conjunto-semente único

- **Todo o conjunto-semente é de validação.** Cai a divisão entre sementes de validação e de desenvolvimento, decidida em 2026-11-19: só a SE4 fora classificada por evidência registrada, e a divisão não garantia a independência do conjunto em relação à busca. A aderência que decide a passagem é a do conjunto, sobre a união das bases, comparada ao limiar de **80%** e relatada com o intervalo de Wilson a 95%.
- **Campos retirados do arquivo de sementes:** `papel`, `tipo`, `alinhamento`, `eric` e `observacoes`. O texto de `observacoes` passa ao campo `nota`. Encerra a PD01.

Alcance: **método**.

## 2026-11-26 — EB4 mantida, sem emenda

- **A EB4 fica como está.** A reconsideração foi aberta porque, na Scopus, a fração elegível da amostra da sonda ficou acima do limite superior da faixa `sensibilidade`, e a aderência ficou abaixo de `limiar_aderencia`. Nenhum termo entra no vocabulário: os candidatos da análise da sensibilidade (`conferencia simular`) foram examinados e recusados, entre eles os que contêm termo de âncora, que esvaziariam a exigência de FCT3 e FCT4.
- **Não se alteraram** a faixa `sensibilidade`, o `limiar_aderencia`, as facetas, as strings nem as expressões. Não há reexecução por esta decisão.
- **A regra de ajuste continua valendo:** se a aderência com o denominador definitivo ficar abaixo de `limiar_aderencia`, a revisão do controle terminológico volta a ser obrigatória.

Encerra a PD39. Alcance: **busca**.

## 2026-11-26 — Descritor `fatores de rendimento escolar`

`fatores de rendimento escolar` (FCT4, pt) entra como descritor correspondente do Brased. A STR4 passa a incluí-lo, e os procedimentos o buscam nas formas plural e singular, esta por exceção de flexão (`fator de rendimento escolar`). Alcance: **busca**.

## 2026-11-26 — Ampliação do conjunto-semente

- **Entram no conjunto-semente** SE11 (Quigley et al., 2017), SE12 (Ferreira et al., 2020), SE13 (Hernández-Carrasco et al., 2022), SE14 (Nunes Passos et al., 2024), SE15 (Griful-Freixenet et al., 2021), SE16 (Kokkinou e Kyriakides, 2022), SE17 (Čuka e Cindrić, 2025), SE18 (Nascimento et al., 2020) e SE19 (Lopes e Lima, 2021). O denominador muda, e o teste de aderência se refaz com o conjunto ampliado.
- **As sementes são indicadas pelos pesquisadores**, e esse é o caminho independente da busca; a origem não se registra semente a semente.
- **Não se alteraram** a FCT1 nem os critérios de elegibilidade: a FCT1 não exige que o estudo proponha o artefato de representação, basta que o use, como a QGR já prevê ("propostos, especificados, aplicados ou avaliados").

Encerra a PD18. Alcance: **método**.

## 2026-11-27 — Dados das sementes no Zotero

- **Os dados das sementes ficam no Zotero** — autoria, ano, título, veículo, volume, número, páginas, resumo e palavras-chave —, na coleção `sementes` da biblioteca de grupo; **o controle e o juízo ficam no arquivo de sementes**. O DOI, obrigatório, liga os dois.
- **A planilha de aderência sai.** A indexação declarada é o campo `bases`; a recuperação se calcula das exportações.
- **A semente conta como recuperada também pelo DOI**, além do casamento exato de título, como a fórmula do protocolo já prevê ("por identificador bibliográfico quanto por correspondência de referência"). O prefixo de título sem o DOI continua sendo só indício.
- **Resumo e palavras-chave vêm da OpenAlex**; o Crossref é complemento do resumo, e a semente sem resumo em fonte nenhuma tem o resumo preenchido pelo pesquisador no Zotero.
- **O alinhamento das facetas passa a ser por frase** (`alinhamento_facetas`): o motivo por que a semente pertence a cada faceta, juízo do pesquisador. Encerra a PD20.

Alcance: **método**.

## 2026-11-27 — Substituição de SE16, SE17 e SE18

- **Saem do conjunto-semente** SE16 (Kokkinou e Kyriakides, 2022), SE17 (Čuka e Cindrić, 2025) e SE18 (Nascimento et al., 2020), por não atenderem às facetas.
- **Entram, nos mesmos `id`**, SE16 (King et al., 2023), SE17 (Hickey e Riddle, 2024) e SE18 (Tondeur et al., 2024). Não há renumeração.
- **SE16 é aceita**, embora seja síntese de literatura, por propor um modelo. **A indexação da SE17 em Scopus e Web of Science é aceita** a partir de fonte secundária.
- A troca altera o conjunto: o recall anterior e o posterior não se comparam sem esta entrada.

Alcance: **método**.

## 2026-11-28 — Vocabulário novo da FCT2 e da FCT3, sem validação nos instrumentos

- **FCT2.** Entram como termos livres `ensino` e `aprendizagem` (pt), `teaching` e `learning` (en), `enseñanza` e `aprendizaje` (es). Saem `ensino e aprendizagem`, `teaching and learning` e `enseñanza y aprendizaje`.
- **FCT3.** Os termos livres passam a ser `prática de ensino`, `prática instrucional`, `prática docente`, `técnica de ensino`, `técnica instrucional` e `técnica docente` (pt); `teaching practice`, `instructional practice`, `teacher practice`, `teaching technique` e `instructional technique` (en); e os seis correspondentes em es. Saem `prática educacional`, `método de ensino`, `estratégia educacional`, `atividade de aprendizagem`, `intervenção educacional` e os equivalentes en e es.
- **Equivalentes en e es.** Prevalece a forma de maior potencial de busca sobre a correspondência um a um: `técnica docente` fica sem equivalente próprio em en, coberta por `teaching technique`.
- **Validação suprimida para esses termos.** Ficam termos livres e assim se declaram no relato; nenhum se apresenta como descritor autorizado. A busca não depende da autoridade do termo (plano, riscos). A validação fica por fazer (PD41).
- **Não se alteraram** as linhas de descritores da FCT2 e da FCT3, decididas em 2026-11-25, a FCT1, a FCT4 e as expressões. Na ERIC, `learner` e `learners` continuam na lista própria da STR2, como forma da base.
- **O teste de aderência e as execuções se refazem** com as STRs novas (PD31).

Alcance: **busca**.

## 2026-11-29 — A STR volta a incluir a linha de sinônimos ou relacionados

Reverte a exclusão da linha "Termos sinônimos ou relacionados" da STR, decidida em 2026-11-24: os três blocos do quadro são vocabulário de busca, e a STR é a transformação básica deles para validação visual, não string executável.

- **A STR é a união das três linhas do CT** — "Termo livre", "Descritores correspondentes" e "Termos sinônimos ou relacionados" —, nos idiomas do protocolo e na ordem do quadro, menos os subsumidos. Acrescentar termo em qualquer das três linhas muda a STR, e a linha de sinônimos deixa de ser só documentação.
- **Singularização, variante de padrão, ordenação operacional e composição por base continuam fora da STR**: pertencem ao engine e à forma de cada base, não à transformação visual.
- **Não há reexecução imediata por esta decisão.** Enquanto as células de sinônimos estiverem vazias, a STR e as expressões correntes não mudam; quando forem preenchidas, refazem-se as execuções e o teste de aderência com as STRs novas. Para quem contava com a linha fora da busca, a mudança é incompatível.

Alcance: **busca**.

## 2026-11-30 — TBCI restrito ao português

O TBCI não passa a valer em espanhol: a FCT1 em es e en continua validada no UNESCO Thesaurus, e o TBCI fica restrito ao português. O endereço `/tbci/en/` não foi confirmado, e a hipótese de vocabulário inglês não se adota. Não se alteram strings nem busca. Encerra a PD04. Alcance: **método** (validação terminológica).

## 2026-11-30 — Elementos não medidos da ERIC ficam como limitação

A lematização, o campo `descriptor`/`descriptorx`, a negação com `-`, a proximidade, `Include Synonyms`/`Dead terms` e a API de exportação da ERIC continuam sem medição; nenhuma expressão vigente depende deles, e a fonte do procedimento os declara `nao_verificado`. A medição só se faz se a variante que os usa for acionada. Encerra a PD09. Alcance: **método** (sintaxe).

## 2026-11-30 — Semente sem faceta âncora fica sem regra

A semente cujo `alinhamento_facetas` não inclui faceta âncora continua sem regra de inclusão: `projeto pendencias` relata o caso e não reprova. Não há semente nessa situação hoje. Encerra a PD21. Alcance: **método** (conjunto-semente).

## 2026-11-30 — Rastreabilidade da WoS sem os índices da Core Collection

A informação em falta é a **edição/índice** da Core Collection (SCI-EXPANDED, SSCI, A&HCI, ESCI, CPCI etc.), não a coleção do Zotero. A rastreabilidade da busca fica com base/interface, texto, filtros e data e hora; os índices ativos não se registram por execução e ficam como limitação declarada no relato. Se o relato exigir reprodução exata do conjunto de edições, ele se anota nas contagens da busca, não no registro de cada execução. Encerra a PD34. Alcance: **método** (rastreabilidade da busca).

## 2026-11-30 — Mesclagem no Zotero e autoridade do cache

O mesmo item pode pertencer a mais de uma coleção de execução depois da mesclagem feita no Zotero. A coleção viva deixa de ser retrato de execução; a deduplicação recusa com REPROVADO o item mesclado e nada move, e as análises continuam lendo o cache da exportação. A regra está em `openspec/specs/controle-de-duplicatas/spec.md`. Encerra a PD42. Alcance: **método** (deduplicação).

## 2026-11-30 — Classificação híbrida do quadro e recomendação entre idiomas

A linha do termo no controle terminológico deixa de ser tratada como derivada só da
`decisao_ReT`: "Termo livre" e "Termos sinônimos ou relacionados" são declarações editoriais
de proveniência — referências adotadas e prática de busca —, e só "Descritores
correspondentes" é estrita, porque é a única que afirma autoridade. A validação que
contradiz as linhas editoriais é relatada em `documentos conferir`, não reprovada; o termo
sem decisão não tem linha imposta e não é apresentado como "Termo livre".

- **Duplicidade.** O mesmo termo, na forma normalizada, não se repete na mesma célula nem em
  duas das três linhas do mesmo CT e idioma; a mesma forma em idiomas diferentes é admitida
  e vai ao relatório quando as linhas diferem.
- **Conferência entre idiomas.** `documentos conferir` relata, por faceta e idioma, a
  contagem por linha e as células vazias, e as formas normalizadas que aparecem em linhas
  diferentes entre idiomas. A conferência é **lexical**: não pareia formas diferentes do
  mesmo conceito, e a saída declara o limite.
- **Recomendação pela interface.** `termos recomendar` consulta as relações do termo de
  origem e os instrumentos `Automático` do idioma-alvo e imprime candidatos com
  identificador, tipo de relação (USE/UP, TG, TE ou TR) e grupo sugerido. USE/UP e TR
  recomendam "Termos sinônimos ou relacionados"; o rótulo preferido recomenda "Descritores
  correspondentes"; "Termo livre" não é recomendado. O comando não grava, não registra
  decisão e não altera o quadro: a inclusão é ato do pesquisador.
- **Não se alteraram** o quadro, a STR, os procedimentos de busca, nem as decisões e as
  evidências da validação por esta decisão. Nos registros técnicos, as únicas alterações
  são as migrações de `status_proposto` (nome do estatuto de não localização e entrada não
  preferida para equivalente USE/UP), sem reconsulta. A correspondência semântica entre
  idiomas continua não verificada, e a ausência de candidato não é ausência de equivalente.

Alcance: **método** (validação terminológica e conferência do quadro).

## 2026-11-30 — Controle terminológico em registro único por termo

O registro da validação era dividido em decisões do ReT por termo × instrumento (TOML) e
resultado técnico com a resposta bruta embutida (JSON), e a decisão podia recair sobre o que
um instrumento devolveu, e não sobre o termo. Passa a valer um registro único, uma tabela
por termo do quadro (faceta, idioma, termo), sincronizado com o quadro por construção:

- **Recomendação e parecer.** O script recomenda `descritor` ou `sinônimo`, nunca termo
  livre; o ReT dá o parecer `ok` ou `não` e, se quiser, o termo adotado. A linha esperada
  no CT resulta dos dois: `ok` + `descritor` exige "Descritores correspondentes" (estrito),
  `ok` + `sinônimo` recomenda "Termos sinônimos ou relacionados" (editorial), e o restante
  não impõe linha.
- **Precedência.** Os instrumentos são consultados na ordem da tabela do protocolo, e a
  busca para no primeiro que devolve o termo como descritor; sem descritor, o que cada um
  devolveu fica listado para o ReT. A similaridade nunca recomenda.
- **Congelamento.** Termo consultado não é consultado de novo; a reconsulta é pedida pelo
  pesquisador, apagando os campos do script. A mudança de instrumentos ou de `Caminho` não
  reabre termo: o congelado com resultado de instrumento que deixou de ser planejado é
  relatado, e o que o registro não permite detectar (mudança de endereço, acréscimo de
  instrumento) é declarado como limite.
- **Evidência temporária.** A resposta bruta não é versionada: a rastreabilidade exigida vai
  até o parecer do ReT e fica no registro (termos recomendados, cada um com o instrumento que o
  devolveu, e data).
- **Cobrança só com a validação completa.** A exigência de `ok` + `descritor` para a linha
  "Descritores correspondentes" só reprova depois que todo termo do quadro tem parecer; antes,
  enquanto a tabela é validada e ajustada (inclusive com a inclusão dos termos das outras
  línguas a partir da coluna pt), a divergência é relatada.
- **Termo adotado.** Com parecer `ok`, recomendação (`descritor` ou `sinônimo`) e
  `termo_adotado` vazio, adota-se o termo recomendado, o primeiro da lista, quando a forma
  dele difere da do termo pela normalização. Sem recomendação, a lista é só de sugestões por
  similaridade, ordenadas pela semelhança de grafia, e o `ok` não escolhe nenhuma: a escolha,
  se houver, é do ReT em `termo_adotado`. A substituição no quadro continua ato do
  pesquisador.
- **Termo sem sugestões.** Termo consultado em que nenhum instrumento devolveu nada recebe
  `parecer_ReT = "ok"` do script, sem sobrescrever parecer já dado; sem recomendação, o `ok`
  não impõe linha ao termo.
- **Pareceres anteriores descartados.** As decisões do ReT do formato anterior não foram
  transportadas; os resultados anteriores que reproduzem a precedência entraram congelados, e
  os demais termos aguardam consulta. Até o ReT dar os pareceres, os termos em "Descritores
  correspondentes" reprovam em `documentos conferir`.
- **Não se alteraram** o quadro, as STRs, os procedimentos de busca nem as regras de consulta
  ao serviço TemaTres (busca exata, consulta por prefixo, uma requisição por vez,
  interrupção por fonte externa sem nova tentativa). Os candidatos de outros idiomas não são
  gravados, porque ainda não são termos do quadro, e o comando não edita o protocolo.

Alcance: **método** (validação terminológica).

## 2026-12-01 — O `--gravar` do controle terminológico aplica as decisões ao quadro

O `termos validar --gravar` só listava as ações sobre o quadro (mover de linha, substituir pelo
termo adotado), e o pesquisador as aplicava à mão. Passa a valer, por decisão dele:

- **Aplicação pelo `--gravar`.** A substituição pelo `termo_adotado` (na mesma posição da
  célula, com a tabela do registro transferida ao termo adotado, sem nova consulta) e a mudança
  para a linha esperada pela recomendação e pelo parecer são aplicadas ao quadro do protocolo,
  e as STRs são regeneradas na mesma gravação.
- **O que fica com o pesquisador.** Incluir e retirar termo do quadro; a substituição cujo termo
  adotado já consta do quadro no mesmo idioma; e a linha do termo em "Descritores
  correspondentes" com parecer `não`. Essas ações são listadas como a decidir à mão.
- **Consequência na busca.** O `--gravar` que aplica ação altera o quadro e, por ele, as STRs,
  as expressões, o engine, o adaptador e os procedimentos (regenerar), a execução (revisar) e
  a aderência (remedir), como mostra `projeto impacto` do CT alterado. Cada aplicação é emenda
  de busca e exige o que a emenda de busca exige.
- **Listagem.** Passa a mostrar só as pendências, com o primeiro dos termos recomendados de
  cada termo; a lista inteira continua no registro.

Não se alteraram a consulta aos instrumentos, o congelamento, o registro por termo nem a regra
de adoção automática.

Alcance: **método** (validação terminológica), com efeito **de busca** em cada aplicação.

## 2026-12-01 — Versão dos termos nativos e trava do quadro completo

Os termos dos outros idiomas do quadro deveriam ser versões dos termos da língua nativa, e nada
no passo produzia nem conferia essa versão: a busca nos vocabulários controlados corria com o
quadro incompleto. Passa a valer, por decisão do pesquisador:

- **Duas etapas no `termos validar --gravar`.** A etapa 1 é a do quadro completo
  (consistência, padronização e completude de idiomas); a etapa 2, a dos vocabulários
  controlados (busca, outros idiomas, gravação e aplicação ao quadro). Com pendência na etapa
  1, o `--gravar` não consulta nem grava, e termina com REPROVADO.
- **O que trava.** A célula vazia de idioma que não é o nativo, numa linha em que a língua
  nativa (o primeiro idioma do quadro) tem termo, nas três linhas; e a reprovação da
  consistência do quadro (repetição, linha única, atribuição única). Não travam a reprovação
  que depende do registro (dessincronia e divergência estrita de "Descritores
  correspondentes"), que a etapa 2 corrige e cuja trava impediria a consulta da versão
  recém-incluída, nem a padronização, que é só proposta. A completude é por célula e não
  pareia termos.
- **A versão.** É proposta pelo agente a partir do conceito definido no protocolo, e não da
  palavra, com o grau de equivalência declarado, e conferida pela forma com `termos validar
  --versao`, que não grava. A inclusão no quadro é do pesquisador.
- **"Termo livre" sem recomendação** em qualquer idioma: é linha do ReT.
- **Marcador "sem equivalente" (`—`).** O ReT libera a célula sem versão pondo nele o
  marcador, que não é termo e não entra na STR, no registro nem na padronização.

Não se alteraram a fase de outros idiomas, a consulta ao serviço TemaTres, a precedência, o
congelamento nem a linha esperada. A decisão não altera o quadro nem as STRs: incluir a versão
ou pôr o marcador é emenda posterior do ReT, com o alcance de busca de toda alteração do
quadro.

Alcance: **método** (validação terminológica).

## 2026-12-01 — Quadro terminológico na forma sem flexão

A padronização só apontava o plural num CT e idioma de maioria no singular. Passa a valer, por
decisão do pesquisador:

- **Forma sem flexão no quadro.** O quadro prioriza a forma base (o singular). `termos
  validar` recomenda a forma base de todo termo flexionado, e o `--versao`, a do candidato. A
  recomendação é proposta e não trava a etapa 2.
- **Flexão por base.** O plural é derivado na composição de cada base, pelo adaptador e pelo
  procedimento. A flexão indecidível e a sincronia dos procedimentos com o quadro são
  conferidas por `documentos conferir`, e não por `termos validar`.

Não se alteraram o quadro nem as regras e exceções de flexão. Adotar a forma base de um termo
do quadro é emenda de busca do ReT; no descritor, a forma é a do instrumento, e a forma base
adotada é consultada como qualquer termo.

Alcance: **método** (validação terminológica).

## 2026-12-01 — Controle terminológico em dois comandos, listagem por termo e caixa baixa

A dessincronia do registro só se corrigia no mesmo `--gravar` que fazia a busca. Passa a
valer, por decisão do pesquisador, que reverte o comando único da change
`controle-terminologico-em-comando-unico`:

- **Dois comandos.** `termos validar` é a etapa 1 e a listagem, e nunca faz requisição; o
  `--gravar` dele sincroniza o registro com o quadro sem busca, adota o termo recomendado e
  aplica as ações ao quadro. `termos buscar` é a etapa 2: o `--gravar` consulta sob a trava
  da etapa 1, e o `--sugerir` e o `--versao` consultam sem gravar.
- **Listagem por bloco de verificação** (consistência do quadro, sincronia do registro,
  validação nos instrumentos), depois por CT e termo, cada ocorrência com a sugestão.
- **Sugestão para a célula pendente de idioma** só de fonte verificável: a tabela do registro
  da mesma faceta e idioma sem termo no quadro e os candidatos dos instrumentos
  (`--sugerir`), a partir dos termos nativos da linha.
- **Termo livre nativo com sinônimos nas demais línguas** na fase de outros idiomas, sem
  sugerir "Termo livre".
- **Caixa baixa no quadro.** A padronização a recomenda para todo termo com inicial maiúscula
  (fora de sigla), e a adoção e a substituição a escrevem. A substituição pelo termo adotado
  que é só o plural do termo do quadro é dispensada.

Não se alteraram o quadro, as STRs, a consulta ao serviço TemaTres, a precedência, o
congelamento nem a linha esperada.

Alcance: **método** (validação terminológica) e **interface** (subcomando `termos buscar`).

## 2026-12-01 — Hífen como grafia do marcador "sem equivalente"

Por decisão do pesquisador, o hífen `-` sozinho na célula passa a valer como o marcador
"sem equivalente", com o mesmo efeito do travessão `—`. O hífen dentro de um termo continua
termo, e os demais traços sozinhos (`--`, `–`) continuam a reprovar.

Alcance: **método** (validação terminológica).

## 2026-12-01 — Casamento pela forma base na consulta aos instrumentos

O quadro prioriza a forma sem flexão, mas o instrumento pode registrar o descritor no plural.
Passa a valer, por decisão do pesquisador, que o termo na forma base casa com o rótulo do
instrumento que é o plural dele, pelas regras e exceções de flexão do projeto, só quando não
há casamento pela grafia. O rótulo registrado é o do instrumento, e o plural não é adotado no
quadro. O termo consultado antes da regra continua congelado, e a listagem aponta a
reconsulta.

Alcance: **método** (validação terminológica).

## 2026-12-01 — `termos buscar` só consulta; sinônimo convive com o descritor

Por decisão do pesquisador:

- **`termos buscar --gravar` só consulta e grava o registro.** Não edita o protocolo nem
  imprime a listagem; essas são de `termos validar` e `termos validar --gravar`.
- **Termo adotado que já consta do mesmo CT.** A substituição e a adoção não são propostas:
  o termo é outra forma de um termo que o quadro já tem, e a troca o duplicaria. O sinônimo
  convive com o descritor dele. Em outro CT, a troca continua a decidir à mão.

Alcance: **método** (validação terminológica).

## 2026-12-01 — Acento distingue a forma entre idiomas

Por decisão do pesquisador, a conferência de formas iguais entre idiomas do mesmo CT compara a
grafia com os acentos: `taxonomia` (pt) e `taxonomía` (es) são formas diferentes, e o termo
pode constar das duas línguas. Caixa e pontuação continuam ignoradas. Não se alteraram a
repetição dentro da célula e do CT, que é por idioma, nem a atribuição única entre facetas.

Alcance: **método** (validação terminológica).

## 2026-12-01 — Passo das STRs absorvido pelo controle terminológico

O passo "Gerar as strings de busca por faceta a partir do quadro terminológico" existia
separado, mas a STR é a leitura visual do próprio quadro; a separação escondia a divergência,
porque `termos validar` não a relatava e só `strings gerar` a exibia e gravava. Passa a valer,
por decisão do pesquisador:

- **Passo absorvido.** O guia perde o passo próprio das STRs; a fonte, os comandos e a skill
  passam ao passo "Estabelecer o controle terminológico", e a contagem declarada no guia passa
  a ser a do bloco gerado.
- **Seção das STRs no `termos validar`.** Depois dos blocos, a listagem relata, por faceta, a
  diferença entre a STR do protocolo e a gerada do quadro. É relato: não cria pendência nem
  muda o código de saída.
- **Regeneração no `termos validar --gravar`.** O `--gravar` regenera as STRs divergentes mesmo
  sem ação sobre o quadro, de forma atômica, relata quantas regravou e não altera o quadro.
- **`strings gerar` como diagnóstico.** O comando continua com `--gravar`, mas sai do passo e
  entra nas conferências transversais como diagnóstico detalhado e reparo manual.
- **`gerar-strings-de-busca` subordinada.** A skill deixa de ser principal em passo próprio e
  passa a complementar `estabelecer-controle-terminologico`; os onze critérios e o julgamento
  da STR continuam nela.

Não se alteraram o quadro terminológico, as STRs vigentes, as expressões de busca nem os
procedimentos gerados; a absorção é de método e de documentação, e não exige reexecução nem
novo teste de aderência.

Alcance: **método** (validação terminológica) e **documentação** (guia, skills e README).

## 2026-12-02 — Parâmetros de qualidade na tabela do protocolo e fim do intervalo de Wilson

Por decisão do pesquisador, os limiares de qualidade da busca passam a ter uma fonte única no
protocolo, e o relatório deixa de exibir intervalo:

- **Tabela "Parâmetros de qualidade da busca" no protocolo**, com quatro linhas: limiar de
  aderência (80%), faixa de sensibilidade (5% a 15%), divergência máxima da fidelidade (10%) e
  fração cega máxima (15%). O valor do protocolo prevalece; o `config.toml` guarda o padrão.
- **A regra de ajuste, a nota da EB4 e a coluna "Uso dos resultados" da EB4 e da EB5 remetem à
  tabela**, sem repetir percentual. Percentual nesses trechos reprova na leitura.
- **Fração cega**: registros da exportação sem resumo **e** sem palavras-chave ÷ registros da
  exportação. O numerador é a ausência dos dois campos, e não de um ou de outro.
- **Fim do intervalo de Wilson**: nenhum comando exibe intervalo — nem o relatório, nem a
  aderência, nem a simulação. A leitura da faixa de sensibilidade usa a estimativa — abaixo do
  limite inferior, manter; acima do superior, reconsiderar; entre os dois, inconclusivo. Isso
  **reverte** a decisão de
  2026-11-19, que previa o intervalo de Wilson a 95% na aderência, e a de 2026-12-01, que
  mandava ler a faixa pelo intervalo.

Alcance: **método** (aferição e parâmetros de busca) e **documentação** (protocolo, guia,
README e skill `avaliar-busca`).

## 2026-12-03 — Uso de IA registrado no histórico do repositório

O LOG_IA deixa de existir como artefato. O uso de IA fica registrado no histórico do
repositório (git): o commit que incorpora o resultado declara ferramenta, modelo, finalidade e
conferência humana, e a alteração de comportamento passa pela change do OpenSpec. Este registro
de decisões não recebe cada uso, só a política. A declaração de uso de IA no relatório se redige
a partir do histórico do repositório (plano §8.3). Alcance: **método** e **documentação**
(plano, protocolo, README, guia e skills `coletar-dados-dos-estudos` e `redigir-relatorio`).

## 2026-12-03 — Lacuna de SOC educacional sem práticas medida na amostra da sonda

A EB5 com proximidade 3 foi considerada como busca definitiva, para que o portfólio incluísse
os sistemas de organização do conhecimento educacionais sem práticas nem fatores situacionais
e assim sinalizasse a lacuna. **A EB4 continua sendo a busca definitiva e o corpus**, e a
distância de proximidade não muda. A lacuna passa a ser **medida na amostra da diferença
EB5 − EB4**: a classificação humana da amostra registra, por faceta, se o registro a trata, e a
lacuna é a proporção dos que tratam todas as âncoras e nenhuma faceta não âncora, relatada com
numerador e denominador. Esses registros não entram
no corpus. **Não se alteraram** o CE6, o CE7, a QGR nem as expressões: a lacuna é medida, e não
inferida por ausência, como exige o CE7. Alcance: **método** (componente MET; a sensibilidade
se remede quando a amostra estiver classificada, sem reexecução).

## 2026-12-03 — Recorte temporal da ERIC aplicado localmente

Na ERIC, o CE1 e o CE2 seriam aplicados pelo filtro de data da página, mas a página não oferece
o intervalo a partir de 2017 (só a partir de 2018), e o filtro de ano na consulta não equivale
ao da página. Passa a valer: a EB4 e a EB5 da ERIC se executam **sem filtro de data**, e o
recorte 2017 até a data de execução se aplica **localmente, pelo ano do registro exportado**,
antes da derivação e das conferências. Registro sem ano legível segue a regra geral (mantido e
marcado para a 1ª filtragem). Alcance: **método** (componentes PROC da ERIC, que se regenera;
EXEC, a revisar na execução; MET, a remedir). **Não se alteraram** o CE1, o CE2, as expressões
nem o recorte das demais bases, que continuam aplicando o filtro na consulta ou na página.

## 2026-12-04 — Zotero como fonte única dos dados dos estudos

- **O Zotero é a fonte única** dos dados das sementes e dos registros das execuções. A cópia em
  `[dados] zotero` e em `[dados] execucoes` é cache de leitura, com marcador `.versao.json`;
  antes de ler, os subcomandos de análise conferem a cópia contra a coleção viva em dois níveis
  — versão da biblioteca e mapa de versões da coleção — e só baixam o que mudou. `--force`
  baixa de novo; `busca importar` e `busca obter` gravam a cópia baixada da coleção.
- **As palavras-chave do estudo são as etiquetas do item no Zotero**, automáticas ou de
  trabalho; o item com qualquer etiqueta conta como tendo palavras-chave. A OpenAlex só
  preenche campo vazio, e o Crossref só o resumo que continuar vazio, conforme `[metadados]
  campos`; cada campo gravado deixa a proveniência no `Extra`. `busca complementar` aplica a
  regra a uma base, uma coleção ou um item, e `sementes sincronizar` segue as mesmas regras.
- **Isso reverte**, para os dados dos estudos, a origem das palavras-chave na OpenAlex
  registrada em 2026-11-27, e muda o significado da fração cega e do casamento local, que
  passam a usar as palavras-chave da base e do Zotero.
- **A análise da busca passa a exigir a cópia conferida**: sem acesso ao Zotero, a saída é
  FONTE_EXTERNA, e a conferência de `registros_lidos` reprova com DADOS em vez de aceitar a
  cópia nova em silêncio.

Alcance: **método** (dados dos estudos e indicadores da busca), **busca** (conferência das
cópias, `--force` e complemento) e **documentação** (README, guia, glossário e skills
`executar-busca` e `avaliar-busca`). A decisão sobre `projeto panorama` e `projeto avaliar`,
que hoje não acessam rede, ficou para a entrada de 2026-12-05.

## 2026-12-05 — Fechamento das cópias conferidas

- **`projeto panorama` e `projeto avaliar` continuam offline.** Os dois leem a cópia existente
  sem conferir e sem acessar o Zotero, como exige o `MUST NOT acessar a rede` do panorama; o
  requisito da change foi redigido para excluí-los explicitamente. O custo aceito é que o
  dossiê pode repetir número de cópia desatualizada até uma execução conferida de `busca
  indicadores` ou de um subcomando com `--force`.
- **A execução BD2/EX5 (EB4 da Scopus, 281 registros, registrada em 2026-12-04) fica na
  entrega**, em `data/consulta_bases.json`: ela é real e sustenta a comparação de indicadores
  da tarefa 5.1.
- **A relação "executada ⊆ sonda" da Scopus passa a "violada" (142/374)**, porque a EB4 traz
  232 registros fora da sonda EB5. É pendência de decisão do pesquisador sobre os dados da
  execução; nada foi alterado por causa disso.

Alcance: **método** (leitura das cópias pelos comandos de projeto e dados das execuções) e
**busca** (indicadores da Scopus).

## 2026-12-05 — Fidelidade da derivação também na BRAPCI

A fonte da BRAPCI deixa de declarar EB2 e EB3 apenas como derivadas: elas passam ao estatuto de
fidelidade, e o procedimento gerado traz os dois blocos literais e a linha de fidelidade, como as
demais bases. EB4 e EB5 não mudam, e a recuperação das sementes não é reexecutada. Sem essa
execução direta, a fidelidade da BRAPCI ficava não medida. Alcance: **busca** (procedimento da
BRAPCI) e **documentação** (glossário e cenário da spec de geração dos procedimentos).

## 2026-12-05 — Orientação da busca e escada de ajuste

- **Orientação explícita.** A postura entre revocação e precisão estava implícita e dispersa,
  e cada base nomeava as suas variantes e gatilhos em prosa livre. O protocolo passa a ter a
  subseção "Objetivos da pesquisa e nível de revocação", com as dimensões A–E (finalidade,
  dispersão terminológica, capacidade de triagem, mecanismos compensatórios, inferência por
  ausência) e a orientação geral: Revocação.
- **Escada de ajuste comum** (R1–R5 de revocação, P1–P4 de precisão), na ordem do custo
  esperado. A ordem é juízo, não medida; cada degrau se confere pelas sementes. Ajuste que
  nenhum degrau descreve entra como degrau novo, por emenda, e não como especificidade da
  base.
- **Regra de decisão**: recuperação reprovada com volume dentro da capacidade → revocação;
  volume acima da capacidade com recuperação aprovada → precisão; os dois reprovados →
  conflito decidido por emenda. Degrau adotado é emenda.
- **`capacidade_triagem` = 2000** registros únicos da EB4 na união, após a primeira passagem
  de deduplicação; padrão também no `config.toml`. A recomendação era 3000; o valor menor
  torna o conflito mais provável.
- **`NOT` admitido** como degrau P4, o último da precisão, com inspeção dos registros que a
  negação retira antes da adoção. A negação do ERIC se desmembra em R3 (ampliação ao resumo)
  e P4 (negação), e não há seção de especificidades por base.

Não se alteram expressões, strings, limiares existentes nem categorias do `adaptador.toml`:
as variantes são previstas, não adotadas. Impacto (`projeto impacto PROC`): PROC → EXEC,
revisar; EXEC → MET, remedir — só quando um degrau for adotado. Alcance: **método**
(protocolo e indicador de volume) e **busca** (procedimentos regenerados, sem mudança de
consulta).

## 2026-12-08 — Versão ativa por par, `obsoletas` e expurgo das vencidas

Cada par (base, expressão) passa a ter uma só versão ativa: a execução de maior `data_hora`,
empates incluídos; as anteriores ficam vencidas, e a expurgada não disputa. O `estado`
(`ativa`, `vencido` ou `expurgada`) passa a ser obrigatório no registro e é conferido com o
cálculo, não presumido. Status inválido no grupo mais recente deixa o par sem versão ativa, e
nenhuma execução anterior é reativada: o defeito se corrige no status, não por promoção da
anterior. A execução de retorno zero concorre como as demais.

`execucoes versoes` mostra o plano e materializa o `estado` com `--gravar`, movendo a coleção
vencida para a subcoleção `obsoletas` da coleção das buscas; `execucoes importar` grava a
execução nova como ativa e aplica a mesma movimentação. `execucoes expurgar` apaga itens e
coleções das vencidas sob a regra de segurança: o item só sai quando todas as suas coleções
estão no expurgo, e não está em `duplicatas` de execução preservada nem na coleção de
sementes. Os itens vão em lotes de até 50, antes das coleções, com a versão da biblioteca
conferida a cada lote. O primeiro expurgo real é precedido de ensaio numa coleção descartável
pela via configurada. A migração do registro corrente é o plano de `execucoes versoes`,
conferido pelo pesquisador, seguido de `--gravar`.

Alcance: **método** (registro das execuções e leitura das análises) e **ferramenta**
(movimentação e expurgo no Zotero).

## 2026-12-09 — Leitura viva das sementes também no panorama e na avaliação

A entrada de 2026-12-05 mantinha `projeto panorama` e `projeto avaliar` offline; com a leitura
viva das sementes por padrão, os dois passam a ler a coleção viva pela via de `[zotero] acesso`
(ou o instantâneo com `--copia`), como os demais subcomandos. Continua valendo o que aquela
entrada fixou para as cópias de execução: não são conferidas nem baixadas. O `MUST NOT acessar
a rede` do panorama sai do requisito, e a ajuda e o autoteste passam a declarar a leitura viva
e a provar a ausência de rede com `--copia`. Não se alteram o conjunto-semente, as expressões
nem os limiares: a mudança é de leitura, não de busca.

Alcance: **método** (leitura das sementes pelos comandos de projeto) e **documentação** (ajuda,
specs, guia e skills).

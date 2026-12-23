---
name: revisar-projeto
description: "Revisão do projeto inteiro: panorama, dossiê, conferências transversais, correspondência entre componentes e auditoria das strings, com achados classificados. Use ao auditar o projeto ou preparar rodada de emendas."
---

# Revisar o projeto

A revisão **produz** achados percorrendo o estado do projeto inteiro: procura o que ninguém
apontou ainda. Parecer externo (de especialista ou de outra IA) entra como fonte adicional de
achados, que chegam prontos e são **hipótese sobre o documento**: cada um se confere no texto
corrente antes de ser aceito, pelas classes da seção Produto.

Ela não escreve, não acessa fonte externa e não decide. O produto é um relatório; a promoção
de um achado a pendência ou a change depende de pedido do pesquisador.

O princípio que orienta o conserto de cada achado é o do `AGENTS.md` §8: **garantia por
construção, não por conferência**, e verificação reprovada se corrige na causa, nunca
afrouxando a verificação.

## 1. Estado

Ler o `README.md` e `[guia] fluxo` e dizer em que módulo e etapa o projeto está.
A primeira leitura é **um comando só**, que não grava e lê as sementes do Zotero vivo (ou do
instantâneo com `--copia`):

```bash
python3 -m rsl projeto mostrar
```

Ele traz a etapa inferida com a evidência, os artefatos presentes e ausentes, as execuções,
as métricas medidas e não medidas, as pendências dos artefatos e as registradas, e o próximo
passo proposto. Para começar pelo que exige ação, `projeto mostrar --falhas` mostra só o
artefato ausente que não é saída regenerável, a métrica defasada, a conferência reprovada,
as pendências e o próximo passo; `--resumo` agrupa os artefatos por chave e estado. Nenhuma
das duas omite pendência, conferência reprovada nem métrica defasada, mas o parecer não se
apoia só nelas: o que está presente também se confere. Depois, ler o dossiê de consistência
pela rubrica:

```bash
python3 -m rsl projeto avaliar --detalhado
```

O panorama diz **estado**; o dossiê diz **consistência verificável**. Nenhum dos dois é nota
de qualidade científica, e o dossiê não substitui este parecer. Levantar o que está em curso:

- changes abertas, com as tarefas concluídas e as pendentes;
- arquivos modificados sem commit;
- pendências calculadas dos artefatos (`projeto mostrar --pendencias`) e o estado de cada uma.

Não inferir estado de memória: ler os artefatos, `git log`,
a lista de changes e o estado do repositório. Pendência que descreve estado já mudado é
achado, não contexto.

**Critérios manuais do dossiê.** O dossiê lista perguntas ao revisor (questão e objetivos,
validação do protocolo, decisão terminológica, pertinência dos resultados, relato PRISMA,
emendas). Responder cada uma contra o artefato citado, marcando o estatuto epistêmico; elas
não entram no índice e não se apresentam como verificadas por código.

Cada pergunta traz a skill que a responde (`pergunta ao revisor — skill X`). Acionar essa
skill antes de responder e seguir o procedimento dela; quando ela é esta, responder aqui. A
skill acionada continua sob a regra 3 de "Três regras próprias": sem gravar, sem fonte externa e sem decidir.
Pergunta que a skill não fecha sem ação do pesquisador sai como pendente, com a ação, e não
como respondida.

## 2. Conferências automáticas

Executar, **só em leitura**, as conferências e os autotestes que `[guia] conferencias`
declara. A execução começa por `python3 -m rsl projeto validar --tudo`, que roda na ordem da
tabela as linhas marcadas `conferência` ou `leitura`; a lista do que roda está na coluna `Na
validação agregada` do guia, e a skill não fixa comandos, porque eles estão no guia e mudam
com o projeto. `--sem-autoteste` serve só para revisão rápida: pula o autoteste e, sem
reprovação, termina PARCIAL. Para o estado das arestas e o impacto de uma emenda que se esteja
julgando, usar `python3 -m rsl projeto validar --dependencias` e
`python3 -m rsl projeto mostrar --dependencias <componente>`; o mesmo grafo de
`[gestao] avaliacao` alimenta a view `projeto mostrar --mapa`. Na cascata e no mapa, a reprovação
marca só a aresta cujo componente ela nomeia; as demais arestas da mesma verificação saem
`ok na aresta`, com remissão, e a reprovação que não nomeia componente sai como `reprovado,
não localizado` — achado a localizar, nunca aresta aprovada.

Saída defasada por fonte alterada se regenera, não se corrige à mão: `python3 -m rsl
projeto atualizar` lista, na ordem do grafo, as arestas regeneráveis defasadas e o comando de
cada uma, sem gravar. O `--gravar` regenera e confere aresta a aresta, parando na primeira
falha; a aresta que continua defasada depois do comando aponta defeito da fonte, que é
achado. Comando que regrava parte e falha em outra (uma base bloqueada) termina com o código
dela: a saída diz se a aresta continua defasada ou se o código vem de parte alheia a ela. As ações `remedir` e `revisar` que ficam pendentes ao fim não são executadas pelo
comando: entram no parecer. Na revisão, rodar `projeto atualizar --gravar` só com o acordo
do pesquisador, porque grava.

Relatar quantos casos rodaram, quantos **não** rodaram e por quê. Caso não executado não é
caso aprovado: a ausência de um arquivo alimentado deixa a conferência correspondente sem
prova, e isso se declara.

Todo comando termina com o bloco `RESUMO`; em código diferente de OK, depois dele e antes
da linha do código, sai o bloco `AÇÕES CORRETIVAS`, com o que corrigir e o comando quando
existe. Com `--json`, as ações corretivas são só da forma textual e o documento traz
`resumo`, sem `acoes`. Ler esse bloco como ponto de partida do achado e conferi-lo contra o
artefato; ele não decide escopo, método nem elegibilidade.

## 3. Lastro das afirmações

Toda afirmação de "verificado" ou "medido" tem de apontar para evidência que existe. Conferir
contra o artefato citado — arquivo, linha, execução, contagem.

- As pendências calculadas têm de descrever o estado corrente.
- Toda decisão quantitativa tem de ter números registrados; número não registrado se declara
  não registrado, nunca se reconstrói de memória.
- Falha de acesso ou de registro não é ausência de informação: fica pendência registrada.

## 4. Correspondência entre os componentes

### As correspondências que têm de valer

| De | Para | Garantida por |
| --- | --- | --- |
| questão secundária | objetivo específico | conferência manual: o objetivo nomeia o tema da questão, conferido contra o protocolo (`[protocolo] questoes`) |
| objeto | questão principal | conferência manual: as mesmas operações nomeadas |
| regra de inclusão | elegibilidade e 1ª filtragem | fonte única documental: a regra no protocolo e no critério da 1ª filtragem; o plano remete. Conferência manual |
| quadro terminológico | strings | construção: a seção das STRs de `termos validar` relata a diferença e `termos validar --gravar` regrava as STRs do quadro; `expressoes gerar` detalha, e `protocolo validar --expressoes` reprova STR divergente da gerada e termo em duas facetas |
| facetas | expressões de busca | construção: `buscas gerar` compõe os blocos das STRs, e `protocolo validar --expressoes` reprova composição que cite string inexistente ou omita âncora |
| seção do plano (`[gestao.plano]`) | remissão de outro instrumento | citação por chave; conferência manual ao alterar a seção |
| contra-escopo | critérios de exclusão | conferência manual: cada revisão autônoma com o seu critério |

Onde a coluna diz conferência manual, dizê-lo no registro — não apresentá-la como garantia
de construção.

### O método, em quatro passos

1. **Achar a fonte comum.** Duas coisas que precisam concordar ou saem da mesma
   fonte, ou vão divergir. Se não há fonte comum, criá-la é o conserto.
2. **Medir a divergência corrente**, com número. "Há divergência" não é achado;
   "84 termos nas strings ausentes do quadro, 47 por supressão de plural e 37 por
   introdução na qualificação" é.
3. **Perguntar: o que impede que volte?** Se a resposta for "reler", não está fechado.
4. **Escrever a regra que impede o retorno** — uma fonte única, uma conferência
   obrigatória, uma remissão por chave — e demonstrar que ela reprova o defeito que a
   motivou. **Regra que nunca reprova não protege nada.**

As divergências reais deste projeto tiveram a mesma forma — **a mesma informação escrita em
dois lugares**: quadro × strings, 84 termos, por ordem das operações (o quadro saía da lista
registrada, as strings da qualificada); remissão a seção errada do plano, dois meses sem
detecção, consertada com citação por chave; objeto × questão, duas operações perdidas,
consertada com harmonização e conferência objetivo↔questão.

### As correspondências críticas

- **Regra de inclusão** — problema que seja objeto desta revisão e carregue critério de
  exclusão; numeração descontínua; exclusão sem critério; recorte invertido; regra de
  inclusão que deixe de ser disjuntiva ou de alcançar a 1ª filtragem.
- **Quadro × strings** — quadro do protocolo montado a partir de vocabulário diferente do
  das strings.
- **Remissão de seção** — numeração do plano descontínua ou repetida; qualquer documento
  remetendo a seção extinta.
- **Notação compacta** — termo em notação de variante, com barra ou parêntese, sem
  desdobramento.

Some-se a defasagem: **documento coerente e velho em relação à fonte**. Nada o
denuncia senão a conferência.

### Conferir

1. Percorrer as correspondências da tabela e apontar, para cada uma, o documento que é
   fonte.
2. Medir a divergência corrente, com número.
3. Se a conferência motivar decisão arquitetural, registrá-la na mensagem do commit
   (skill `registrar-decisao`).

## 5. Facetas e strings

Examinar os pontos que a experiência do projeto mostra que se perdem, pelos critérios de
`gerar-strings-de-busca` (atribuição única, poder discriminante, correspondência faceta ↔
questão):

- termo que aparece em mais de uma faceta;
- termo genérico que satisfaz a faceta quase sempre;
- conceito da questão sem termo na string;
- operador que muda a definição operacional entre bases;
- perda da restrição ou complementar que não mede o que declara medir.

## 6. Conjunto-semente

Examinar: circularidade entre ajuste e aferição; tamanho e intervalo de confiança do limiar;
incidência esperada por base; estado da conferência dos metadados.

## 7. Critérios

A regra vive no instrumento que prevalece, segundo a precedência do `README.md`. Todo critério
tem justificativa, e a nomenclatura é a mesma entre os instrumentos.

## 8. Auditoria geral das strings

Quando o pedido é auditar ou otimizar as strings do protocolo inteiro. Os critérios e o
julgamento da seção das STRs de `termos validar` e do detalhe de `expressoes gerar` são de
`gerar-strings-de-busca`; aqui, o percurso da auditoria e o que ela entrega.

### Extrair a arquitetura antes de olhar os termos

Ler o protocolo e registrar: quantas facetas; quais são âncoras obrigatórias; qual expressão é a geral, a única que vai à base, e quais são as complementares, calculadas localmente por derivação; quais bases, em que ordem; qual o conjunto-semente; qual a regra de ajuste. Essa arquitetura decide o que cada critério pode e não pode mudar.

Atenção particular a protocolos que **executam a geral e derivam as complementares localmente**. Neles, a qualidade das facetas que só as complementares exigem afeta a classificação, não a recuperação — e por isso erros ali passam despercebidos e são os mais graves.

### Conferir contra o conjunto-semente, termo a termo

Montar tabela com uma linha por semente e uma coluna por faceta, anotando **qual termo ancora cada faceta naquela semente**, sobre título, resumo e palavras-chave publicados. É o teste que revela falha de sensibilidade real: num caso, uma semente dependia exclusivamente de `pedagog*` para a âncora de domínio, e esse termo estava apenas numa faceta que não compõe a expressão executada.

Se o protocolo propuser expressão alternativa ou contingência, rodar o mesmo teste contra ela e **relatar a perda em número de sementes**, não em impressão.

### Registrar as emendas

Uma linha por alteração, com quatro colunas: **emenda, razão, efeito esperado e risco**. A coluna de risco não é opcional: emenda sem custo declarado não é auditável, e é ela que se defende em banca. Toda alteração de protocolo é emenda e precisa constar do relato.

### Separar o que não se resolve em gabinete

Listar as pendências de verificação na execução, com o que fazer em cada resultado possível. Nunca afirmar comportamento de interface que não se confirmou. Se a documentação pública de uma base não disser o que se precisa saber, dizer isso e prescrever teste-piloto — não presumir.

### Entregáveis da auditoria

1. Protocolo revisado, **no mesmo layout do original** — mesmos títulos de seção, mesma ordem, mesmo formato de tabela. Conferir por comparação automática dos títulos, não a olho.
2. Tabela de emendas com razão, efeito esperado e risco.
3. Saída de `termos validar` (com a seção das STRs; `expressoes gerar` para o detalhe) e de `protocolo validar`, antes e depois.
4. Lista de pendências de verificação na execução.

Perguntar antes de produzir só se a arquitetura do protocolo for ambígua quanto a **qual expressão é a geral, a que vai à base**, porque disso depende todo o resto. As demais dúvidas resolvem-se propondo com a justificativa à vista e marcando o ponto para decisão.

Se for pedida versão enxuta, retirar a camada de justificativa — preâmbulo de versão, marcadores de alteração, linhas explicativas acrescentadas às tabelas, tabelas comparativas, teste de mesa e anexo de emendas — e preservar as otimizações no texto. Dizer depois, na resposta, o que a fidelidade ao layout original obrigou a descartar.

## Produto

Relatório com:

- o resultado primeiro;
- a tabela do que se executou — leitura ou conferência — e o resultado de cada item;
- os achados, cada um com a evidência (`arquivo:linha` ou comando), o estatuto epistêmico
  (verificado, inferido ou hipótese), a classe de conferência (abaixo), a natureza do conserto (unilateral, decisão do pesquisador ou código) e a
  garantia proposta;
- o que não se fez e por quê;
- as frentes sugeridas, com o impacto de cada uma.

Classes de conferência — aplicam-se ao achado da revisão e ao que vem de parecer:

| Classe | O que fazer |
| --- | --- |
| **Confirmado** | aplicar |
| **Confirmado, e mais grave do que se apontou** | aplicar, com o alcance corrigido |
| **Não reproduzível** — o trecho não existe no documento | não aplicar; dizer onde se procurou |
| **Já declarado** como pendência no próprio instrumento | não é achado; apontar a declaração |
| **Descreve estado já corrigido** | não aplicar; dizer quando foi corrigido |

Onde o achado admitir número, **medi-lo** em vez de raciocinar: a medição costuma mudar a
ação (vários sintomas com causa única). Recomendação certa no mérito e errada na forma se
declina com a razão — por exemplo, versão revisada à mão de instrumento gerado de fonte, que
a geração seguinte sobrescreveria. Do parecer, dizer também o que ele não alcançou
(pendências de execução, medições já feitas, limitações de base), para não o dar por exaustivo.

## Três regras próprias

1. **Comportamento de código só se afirma depois de ler o código.** O autoteste cobre o
   comportamento que exercita, não o que o código faz fora dele. Afirmação sobre o código
   sem leitura é hipótese, e se declara como tal.
2. **A varredura de um padrão abrange o projeto inteiro**, não só o lugar onde ele foi visto
   primeiro. Padrão encontrado num procedimento de busca se procura nas demais, nos documentos e no código.
3. **A revisão não escreve, não acessa fonte externa e não decide.** Indexação, dado
   bibliográfico e sintaxe de base ficam como inferência até a conferência pela skill própria
   (`conferir-referencia`, `sondar-base`). Achado que exige decisão vira
   alternativa apresentada ao pesquisador; promovê-lo a pendência ou a change depende de
   pedido dele.

## Remissões

Mapa e precedência: `README.md`; etapas e comandos: `[guia] fluxo`. Vocabulário, facetas e strings: `destacar-termos-da-questao`,
`gerar-strings-de-busca` e `elaborar-expressoes-de-busca`. Sementes: `definir-conjunto-semente`.
Critérios: `definir-criterios-de-elegibilidade`. Decisão e propagação: `registrar-decisao`.
Lacunas e síntese: `analisar-conteudo-dos-estudos`.

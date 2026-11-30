# Design

## Context

Ver `proposal.md` — Why. O projeto já tem as medidas: `configuracao mostrar`,
`documentos conferir`, `dados conferir`, `projeto autoteste`, `projeto pendencias`,
`catalogo gerar`, `aderencia medir`, `conferencia fidelidade`, `conferencia sensibilidade`,
`conferencia simular`, `busca derivar`. O pipeline vigente tem o engine de derivação e o
adaptador por base, além do procedimento gerado, das execuções registradas e das amostras de
sensibilidade em estados diferentes. O que falta é agregá-las num dossiê, declarar num lugar
só o que cada componente arrasta e dar uma visão geral que não exija cadeia.

Restrições que moldam a solução:

- **Uma fonte por dado.** Limiar, métrica, componente e caminho não se transcrevem; leem-se de
  onde já estão (protocolo, `config.toml`, registro de execução).
- **Nada de parâmetro no código.** A rubrica e o grafo são dados do projeto, não do script.
- **Garantia por construção.** Aresta que promete verificação tem de ser imposta por uma
  conferência que reprove o defeito; senão o grafo mente.
- **Sem dado não é aprovado.** Ausência de execução não pode elevar índice nem completar etapa.
- **Visão geral em comando único.** Nenhuma leitura de estado pode depender de o pesquisador
  executar uma cadeia e combinar as saídas à mão.

## Goals / Non-Goals

**Goals:**

- Uma visão geral em comando único, somente leitura, com views `--mapa`, `--etapas`,
  `--fluxo` e `--json`, que degrada quando um artefato falta.
- Um comando de leitura que produza o dossiê simples, detalhado e JSON.
- Um índice de consistência reproduzível, com fórmula e cobertura visíveis.
- Um grafo de dependências consultável antes da emenda e verificável depois, com componente
  de protocolo, de código e de artefato.
- Reuso das verificações existentes, sem reimplementar nenhuma.

**Non-Goals:**

- Medir qualidade científica, originalidade ou adequação da questão.
- Gravar o parecer ou o backlog em `data/pendencias.json`.
- Detectar automaticamente aresta `manual` (mudança de questão, de objetivo, de escopo).
- Rastrear passo a passo do guia; a etapa é inferida por evidência.
- Produzir painel HTML ou acessar rede.
- Substituir `revisar-projeto`; o comando entrega evidência, a skill entrega juízo.

## Diretriz: visão geral em comando único

Toda pergunta de estado — onde estou, o que existe, o que falta, o que está defasado, o que
foi medido — deve ser respondida por um comando único, somente leitura, que agrega as
verificações existentes. Nenhuma visão geral pode depender de o pesquisador executar uma
cadeia de comandos e combinar as saídas à mão. O comando degrada: artefato ausente vira
`ausente`/`não medido`, não erro fatal (salvo configuração inválida ou protocolo ilegível);
não grava, não acessa rede e não substitui o detalhe das conferências.

A diretriz vale para o projeto, não só para esta change: o `README.md` e o guia passam a
apontar `projeto panorama` como primeira leitura, e cada artefato novo tem de aparecer no
panorama ou ser declarado como não exibido.

## Decisions

### 1. Índice de consistência, não nota metodológica

O índice mede o que o projeto sabe verificar: verificações automáticas que passaram e métricas
medidas que atingiram o limiar. A nota qualitativa do exemplo (7,8/10) continua sendo juízo do
revisor, registrado no parecer.

- **Fórmula.** Por seção: `soma(peso do critério atendido) / soma(peso do critério com estado
  determinado)`. Global: média dos índices das seções avaliadas, ponderada pelo peso da seção.
- **Cobertura.** Fração do peso total com estado determinado, sempre exibida ao lado do índice.
- **Faixas.** Os nomes são fixos pelo esquema da gramática; os mínimos são declarados na
  rubrica (`[faixas]`), não no código. Mudar os nomes exige alterar a gramática.
- **Alternativas descartadas.** Nota única de especialista (precisão falsa, não reproduzível);
  ausência de nota (não atende à comparação entre rodadas).

### 2. Rubrica e grafo no mesmo arquivo

`docs/avaliacao.toml` (chave `[documentos] avaliacao`) reúne `versao`, `[faixas]`,
`[[componentes]]`, `[[arestas]]`, `[[secoes]]` e `[[secoes.criterios]]`. Cada componente
declara `id`, `nome`, `fonte` (`protocolo`, `codigo` ou `artefato`) e, quando houver, o
caminho ou a âncora que o localiza. Quando a apuração do estado não for a simples presença do
artefato, o componente declara `estado` (`procedimento`, `execucao` ou `metricas`), e o mapa
lê essa declaração em vez de comparar ids fixos.

- **Por quê.** Compartilham o vocabulário de componentes; um arquivo permite uma validação
  cruzada (critério cita componente que a aresta também cita) e uma versão só.
- **Alternativas.** Dois arquivos (vocabulários que divergem); derivar o grafo do código
  (esconde as arestas manuais e a intenção); `config.toml` (parâmetro estrutural não entra
  lá, pela regra do próprio arquivo).
- **Quem edita.** O pesquisador; nenhum subcomando grava.

### 3. Verificações referenciadas por identificador

Cada critério aponta para um `check` (verificação automática) ou uma `medida` (métrica), por
id. O registro de ids vive no código; a rubrica não contém comando, caminho nem limiar.

- **Por quê.** O dossiê agrega; não recalcula. Id inexistente reprova a rubrica, o que impede
  critério que finge verificação.
- **Alternativa descartada.** Comando de shell embutido no TOML: duplica a lógica, abre
  execução arbitrária e envelhece sem conferência.

### 4. `sem dado` e `não aplicável` fora do índice

- `sem dado`: a entrada não existe (exportação ausente, execução não registrada, amostra não
  classificada). O critério não entra no numerador nem no denominador.
- `não aplicável`: a etapa ainda não foi alcançada. Também não entra.
- O relatório lista os dois e mostra a cobertura. A etapa corrente é inferida pelo artefato
  mais avançado presente (execução registrada, seleção, extração) e **impressa** no cabeçalho;
  a mesma função serve ao dossiê e ao panorama, para que os dois não discordem. Se a
  inferência estiver errada, o pesquisador corrige o artefato ou a rubrica.
- **Por quê.** Sem isso, um protocolo sem execução tira 10 em aderência por não ter medido
  nada — o modo de falha mais perigoso para um índice.

### 5. Dossiê só impresso

`projeto avaliar` e `projeto panorama` não têm `--gravar` na primeira versão.

- **Por quê.** A evidência é regenerável; o parecer e o backlog são juízo. Misturar os dois num
  arquivo gerado cria uma fonte que ninguém mantém. A skill salva o parecer final depois de
  responder os critérios manuais.
- **Alternativa.** `--gravar` em `tmp/` (possível depois, sem mudar o contrato da saída) ou em
  `analise/` (depende da change de saídas e mistura geração com juízo).

### 6. Achados locais, pendências à parte

O dossiê numera os achados como `A01…`, com componente, evidência, classe e dependentes. A
prioridade é **proposta**. A promoção a `PDnn` continua manual, em `data/pendencias.json`.
O panorama lista as duas coisas separadas: as pendências dos artefatos (derivadas por
`projeto pendencias`) e as registradas em `data/pendencias.json`; nenhuma das duas é escrita.

- **Por quê.** `data/pendencias.json` é o único registro de ações; um relatório que se
  atualiza sozinho não pode ser registro.

### 7. Arestas tipadas e a aresta de construção se prova

- `construcao`: a saída é gerada da fonte; a verificação nomeada tem de reprovar a saída
  defasada. O autoteste injeta a defasagem e exige REPROVADO.
- `conferencia`: mede-se contra limiar; a aresta nomeia a métrica e a origem do limiar.
- `manual`: correspondência semântica; nunca é relatada como verificada.
- **Por quê.** Um grafo que promete garantia inexistente é pior que nenhum. A prova da aresta
  é o que separa modelo de documentação aspiracional.

O grafo distingue componente de protocolo (`FCT`, `CT`, `STR`, `EB`), de **código**
(o engine de derivação e o adaptador por base) e de **artefato** (procedimento, execução,
métrica). A aresta que passa pelo engine/adaptador (`STR -> ENG -> PROC`) é `construcao`: o
engine e o adaptador são provados pelo autoteste, e o procedimento defasado é reprovado por
`documentos conferir`. Sem essa camada, o grafo para na STR e não vê o que o pipeline vigente
arrasta.

A aresta específica `STRn -> EBn` é provada contra a composição lida do protocolo: a STR tem
de participar de algum grupo da EB, porque `coerencia_expressoes` valida âncoras e a
executada, não a pertinência de cada STR a cada EB. A aresta genérica `STR -> EB` continua
aceita como resumo da composição; sem a composição lida, a aresta reprova.

### 8. Gramática como documento, não configuração

`docs/avaliacao.toml` é fonte documental: o esquema entra em `gramatica.py` e aparece em
`documentos gramatica`. Ausente → DADOS; fora da gramática → PROTOCOLO_ILEGIVEL; semanticamente
inválido (componente/check inexistente, ciclo, aresta não imposta) → REPROVADO.

- **Por quê.** É o padrão do projeto para o protocolo, a fonte do procedimento e as sementes.
- **Alternativa.** `config.toml`: rejeitada pela regra de que parâmetro estrutural não entra lá.

### 9. Cascata reusa as conferências

`projeto cascata` mapeia o resultado das verificações existentes sobre as arestas. Não abre
fonte externa e não mede de novo o que já foi medido: lê o registro e as exportações. O que não
puder ser medido sai `sem dado`, com o motivo.

`projeto impacto` usa fecho transitivo e ordem topológica (Kahn). Ciclo reprova. A saída
lista todas as arestas cujos dois lados estão no fecho, e não só a primeira aresta que
alcança cada dependente, para que a ação de um caminho alternativo não desapareça.
Componente desconhecido termina com USO e lista os conhecidos.

O panorama usa a mesma leitura, em modo resumo: `--mapa` deriva do grafo e não mantém uma
segunda descrição. Sem o arquivo de avaliação, o mapa mínimo lista só os artefatos conhecidos
e não inventa arestas.

### 10. Panorama em comando único, não cadeia

`projeto panorama` reusa as funções de verificação no mesmo processo; não chama `documentos
conferir`/`dados conferir` por subprocesso nem grava um script de cola.

- **Por quê.** A cadeia é frágil, lenta e exige que o pesquisador saiba a ordem; o comando
  único dá um contrato estável, um código de saída e um caso de autoteste.
- **Alternativas descartadas.** Um `panorama.sh` (não é subcomando canônico, não entra no
  catálogo e não tem código de saída); um `--panorama` em `avaliar` (a rubrica pode não
  existir, e a visão geral precisa funcionar antes dela).

### 11. Degradação graciosa e códigos

Artefato ausente ou ilegível sai como `ausente`/`ilegível`, com a consequência, e não
interrompe a visão. Só `config.toml` inválido e protocolo ilegível são fatais. O comando
imprime a visão inteira e termina com o código mais grave das verificações que executou:
incoerência de documento ou dado é REPROVADO; ausência de artefato não é falha.

- **Por quê.** A visão geral é mais necessária quando algo falta; um erro fatal esconde o
  resto e transforma ausência em diagnóstico.
- **Alternativa.** Reusar o código da conferência sem classificar (um registro ausente sairia
  DADOS e o comando pareceria quebrado) — rejeitada.

### 12. Visualizações como views de um contrato único

O painel padrão e as views `--mapa`, `--etapas`, `--fluxo` e `--json` partem do mesmo estado
coletado; nenhuma view recalcula de forma diferente. `--mapa` usa o grafo; `--etapas` usa a
inferência de etapa; `--fluxo` usa as contagens das execuções e das exportações; `--json`
emite a estrutura completa.

- **Por quê.** Uma fonte só evita que o mapa diga uma coisa e o painel outra. As views são
  recortes de leitura, não comandos independentes.
- **Alternativa descartada.** Um comando por view: mais superfície, mais divergência e mais
  citação no catálogo.

### 13. Métrica de execução defasada

Métrica que lê execução registrada confere o texto submetido com o texto vigente da expressão
na fonte da base. Texto diferente, ou texto ausente, faz a métrica sair como `defasado`; o
critério que a usa reprova, e o próximo passo é reexecutar a busca, nunca remedir sobre a
execução antiga. A regra vale para aderência, fidelidade e contagens, que leem o mesmo
registro. O estado `defasado` não é `sem dado`: a execução existe, mas não serve à medição.

### 14. Cobertura estrutural do panorama

A lista de artefatos é derivada das chaves de `[documentos]`, `[dados]`, `[analise]` e
`[saidas]`, com os templates (`{sigla}`, `{base}`, `{expressao}`) expandidos; chave nova
aparece no panorama ou é declarada como não exibida, com a razão. O autoteste acrescenta uma
chave e exige que o panorama a relacione ou reprove.

- **Por quê.** Sem isso, um artefato novo fica invisível e a visão geral envelhece em silêncio.
- **Alternativa descartada.** Lista fixa de artefatos no código: o primeiro artefato novo a
  torna incompleta sem que ninguém veja.

## Risks / Trade-offs

- **Panorama lido como parecer.** O cabeçalho declara o que ele mede e o que não mede; a nota
  e o índice ficam em `projeto avaliar`; o panorama remete a ele. *Mitigação adicional:* o
  `--json` traz o campo `nao_mede`.
- **Panorama lento.** O padrão não executa `projeto autoteste`; o painel declara "autoteste
  não executado nesta chamada" e remete a `projeto autoteste` para a prova completa.
- **Panorama divergir das conferências.** Ele importa as mesmas funções e o autoteste compara
  o resultado resumido com o da conferência; a view não tem cálculo próprio.
- **Falsa completude.** Artefato ausente vira `ausente`; etapa ambígua vira `indeterminada`;
  a cobertura acompanha todo número.
- **Novo artefato invisível.** A lista sai das chaves da configuração; o autoteste acrescenta
  uma chave e exige que o panorama a relacione ou reprove.
- **Cadeia escondida.** O autoteste bloqueia `subprocess` e `urllib`; o comando não chama
  outro subcomando.
- **Índice lido como avaliação científica.** O cabeçalho do dossiê declara o que ele mede e o
  que não mede; a cobertura acompanha o número; a versão da rubrica é estampada.
  *Mitigação adicional:* o parecer qualitativo fica em seção separada, assinado como juízo.
- **Rubrica divergir do código.** Id de verificação inexistente reprova; autoteste cobre cada
  verificação nova; a rubrica é validada contra o protocolo a cada execução.
- **Grafo envelhecer.** Aresta `construcao` é provada pelo autoteste; aresta `manual` é
  declarada como tal; `projeto cascata` mostra o que está defasado.
- **Peso da rubrica virar arbitragem.** Os pesos são declarados e visíveis; o dossiê imprime a
  contribuição de cada seção; o pesquisador pode rever a rubrica e a versão muda.
- **Etapa inferida errada.** A etapa assumida é impressa com a evidência; a correção é do
  pesquisador. Se a inferência se mostrar frágil, a evolução é um `--etapa` explícito.
- **Custo de execução.** O dossiê roda várias conferências; cada uma roda uma vez por chamada,
  e `--secao` filtra a exibição, não a coleta. O custo é local e sem rede.
- **Duas descrições da precedência.** O `README.md` continua normativo em prosa; o grafo é o
  modelo legível por máquina. A conferência cobre as arestas de construção, não a prosa. O
  risco de divergência textual permanece e fica declarado.

## Migration Plan

1. Criar `docs/avaliacao.toml` com o grafo e a rubrica iniciais, incluindo engine e adaptador;
   validar contra o protocolo.
2. Acrescentar o esquema à gramática e o grupo a `documentos gramatica`.
3. Implementar o registro de verificações, `projeto avaliar`, `projeto impacto`,
   `projeto cascata` e `projeto panorama`, com os autotestes.
4. Atualizar `README.md` e `docs/procedimentos.md`; regenerar o bloco do catálogo no guia.
5. Ajustar as skills `revisar-projeto` e `registrar-decisao`.
6. Rodar `projeto autoteste`, `documentos conferir`, `dados conferir`, `catalogo gerar`,
   `projeto panorama` e `projeto avaliar`.

**Rollback:** remover os subcomandos, o grupo da gramática e o arquivo. Nenhum dado é migrado
e nenhuma saída é gravada, então não há estado a desfazer.

## Open Questions

- O panorama deve ter `--autoteste` ou `--completo` para incluir a prova do autoteste? Hoje
  a proposta é não executar o autoteste no panorama e remeter a `projeto autoteste`.
- A view `--fluxo` deve ler as contagens de `[saidas] contagens` ou recalculá-las do registro e
  das exportações? A primeira é mais barata; a segunda é mais atual. Decidir na implementação.
- O painel deve ter uma saída HTML em `tmp/`? Fica fora desta change; o contrato de texto e
  JSON não muda.
- `docs/protocolo_analise.md`: resolvido como documento do projeto em
  `[documentos] protocolo_analise`; o panorama o lista entre os artefatos e `documentos
  conferir` reprova a chave se o arquivo faltar. A análise em si continua manual.
- Quais pesos iniciais para as seções? Decisão do pesquisador; a primeira rubrica é proposta,
  não imposição.

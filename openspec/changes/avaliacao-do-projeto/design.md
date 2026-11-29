# Design

## Context

Ver `proposal.md` — Why. O projeto já tem as medidas: `documentos conferir`, `dados conferir`,
`projeto autoteste`, `projeto pendencias`, `aderencia medir`, `conferencia fidelidade`,
`conferencia sensibilidade`, `busca derivar`, `catalogo gerar`. O que falta é agregá-las num
dossiê e declarar, num lugar só, o que cada componente arrasta.

Restrições que moldam a solução:

- **Uma fonte por dado.** Limiar, métrica, componente e caminho não se transcrevem; leem-se de
  onde já estão (protocolo, `config.toml`, registro de execução).
- **Nada de parâmetro no código.** A rubrica e o grafo são dados do projeto, não do script.
- **Garantia por construção.** Aresta que promete verificação tem de ser imposta por uma
  conferência que reprove o defeito; senão o grafo mente.
- **Sem dado não é aprovado.** Ausência de execução não pode elevar índice.

## Goals / Non-Goals

**Goals:**

- Um comando de leitura que produza o dossiê simples, detalhado e JSON.
- Um índice de consistência reproduzível, com fórmula e cobertura visíveis.
- Um grafo de dependências consultável antes da emenda e verificável depois.
- Reuso das verificações existentes, sem reimplementar nenhuma.

**Non-Goals:**

- Medir qualidade científica, originalidade ou adequação da questão.
- Gravar o parecer ou o backlog em `data/pendencias.json`.
- Detectar automaticamente aresta `manual` (mudança de questão, de objetivo, de escopo).
- Substituir `revisar-projeto`; o comando entrega evidência, a skill entrega juízo.

## Decisions

### 1. Índice de consistência, não nota metodológica

O índice mede o que o projeto sabe verificar: verificações automáticas que passaram e métricas
medidas que atingiram o limiar. A nota qualitativa do exemplo (7,8/10) continua sendo juízo do
revisor, registrado no parecer.

- **Fórmula.** Por seção: `soma(peso do critério atendido) / soma(peso do critério com estado
  determinado)`. Global: média dos índices das seções avaliadas, ponderada pelo peso da seção.
- **Cobertura.** Fração do peso total com estado determinado, sempre exibida ao lado do índice.
- **Faixas.** Declaradas na rubrica (`[faixas]`), não no código.
- **Alternativas descartadas.** Nota única de especialista (precisão falsa, não reproduzível);
  ausência de nota (não atende à comparação entre rodadas).

### 2. Rubrica e grafo no mesmo arquivo

`docs/avaliacao.toml` (chave `[documentos] avaliacao`) reúne `versao`, `[faixas]`, `[[componentes]]`, `[[arestas]]`,
`[[secoes]]` e `[[secoes.criterios]]`.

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
  se a inferência estiver errada, o pesquisador corrige o artefato ou a rubrica.
- **Por quê.** Sem isso, um protocolo sem execução tira 10 em aderência por não ter medido
  nada — o modo de falha mais perigoso para um índice.

### 5. Dossiê só impresso

`projeto avaliar` não tem `--gravar` na primeira versão.

- **Por quê.** A evidência é regenerável; o parecer e o backlog são juízo. Misturar os dois num
  arquivo gerado cria uma fonte que ninguém mantém. A skill salva o parecer final depois de
  responder os critérios manuais.
- **Alternativa.** `--gravar` em `tmp/` (possível depois, sem mudar o contrato da saída) ou em
  `analise/` (depende da change de saídas e mistura geração com juízo).

### 6. Achados locais, pendências à parte

O dossiê numera os achados como `A01…`, com componente, evidência, classe e dependentes. A
prioridade é **proposta**. A promoção a `PDnn` continua manual, em `data/pendencias.json`.

- **Por quê.** `data/pendencias.json` é o único registro de ações; um relatório que se
  atualiza sozinho não pode ser registro.

### 7. Arestas tipadas e a aresta de construção se prova

- `construcao`: a saída é gerada da fonte; a verificação nomeada tem de reprovar a saída
  defasada. O autoteste injeta a defasagem e exige REPROVADO.
- `conferencia`: mede-se contra limiar; a aresta nomeia a métrica e a origem do limiar.
- `manual`: correspondência semântica; nunca é relatada como verificada.
- **Por quê.** Um grafo que promete garantia inexistente é pior que nenhum. A prova da aresta
  é o que separa modelo de documentação aspiracional.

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

`projeto impacto` usa fecho transitivo e ordem topológica (Kahn). Ciclo reprova. Componente
desconhecido termina com USO e lista os conhecidos.

## Risks / Trade-offs

- **Índice lido como avaliação científica.** O cabeçalho do dossiê declara o que ele mede e o
  que não mede; a cobertura acompanha o número; a versão da rubrica é estampada.
  *Mitigação adicional:* o parecer qualitativo fica em seção separada, assinado como juízo.
- **Rubrica divergir do código.** Id de verificação inexistente reprova; autoteste cobre cada
  verificação nova; a rubrica é validada contra o protocolo a cada execução.
- **Grafo envelhecer.** Aresta `construcao` é provada pelo autoteste; aresta `manual` é
  declarada como tal; `projeto cascata` mostra o que está defasado.
- **Peso da rubrica virar arbitragem.** Os pesos são declarados e visíveis; o dossiê imprime a
  contribuição de cada seção; o pesquisador pode rever a rubrica e a versão muda.
- **Etapa inferida errada.** A etapa assumida é impressa; a correção é do pesquisador. Se a
  inferência se mostrar frágil, a evolução é um `--etapa` explícito.
- **Custo de execução.** O dossiê roda várias conferências; cada uma roda uma vez por chamada,
  e `--secao` filtra a exibição, não a coleta. O custo é local e sem rede.
- **Duas descrições da precedência.** O `README.md` continua normativo em prosa; o grafo é o
  modelo legível por máquina. A conferência cobre as arestas de construção, não a prosa. O
  risco de divergência textual permanece e fica declarado.

## Migration Plan

1. Criar `docs/avaliacao.toml` com o grafo e a rubrica iniciais; validar contra o protocolo.
2. Acrescentar o esquema à gramática e o grupo a `documentos gramatica`.
3. Implementar `projeto avaliar`, `projeto impacto` e `projeto cascata` com o registro de
   verificações; incluir os autotestes.
4. Atualizar `README.md` e `docs/procedimentos.md`; regenerar o bloco do catálogo no guia.
5. Ajustar as skills `revisar-projeto` e `registrar-decisao`.
6. Rodar `projeto autoteste`, `documentos conferir`, `catalogo gerar` e `projeto avaliar`.

**Rollback:** remover os subcomandos, o grupo da gramática e o arquivo. Nenhum dado é migrado
e nenhuma saída é gravada, então não há estado a desfazer.

## Open Questions

- O dossiê deve, no futuro, gravar o snapshot em `tmp/` ou em `analise/relatorios/`? Depende da
  change de saídas; o contrato de impressão não muda.
- A etapa deve ganhar um `--etapa` explícito? Só se a inferência se mostrar frágil na prática.
- O grafo deve conferir também a prosa do `README.md`? Hoje a prova cobre as arestas de
  construção; comparar prosa é outra ordem de problema.
- Quais pesos iniciais para as seções? Decisão do pesquisador; a primeira rubrica é proposta,
  não imposição.

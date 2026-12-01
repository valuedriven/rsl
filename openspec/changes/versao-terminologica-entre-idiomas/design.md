# Design

## Context

O motivo e o escopo estão em `proposal.md`. Para o desenho, valem três restrições:

- **Ponte por conceito.** Os instrumentos declarados no protocolo não ligam a língua nativa
  (`pt`) a `en` ou `es` pelo conceito. TBCI e Brased são monolíngues, e a UNESCO e o ERIC não
  têm instância `pt` declarada. Nenhum mecanismo só de consulta consegue produzir versão a
  partir do `pt`.
- **Biblioteca padrão.** O código usa só a biblioteca padrão (`leitura-do-protocolo`,
  "Somente biblioteca padrão") e não chama modelo de linguagem.
- **Leitura do quadro.** `leitura.tabelas` monta, por faceta, idioma e linha, a lista de
  termos de que derivam a STR (`geracao`), o registro (`registro.termos_do_quadro`) e a
  padronização. O primeiro quadro fixa a ordem dos idiomas do projeto (`d["idiomas"]`).

## Goals / Non-Goals

**Goals:**
- separar a proposta (sentido, pelo agente) da conferência (forma, pelo script);
- garantir **por construção** que o marcador nunca vira termo a jusante;
- impedir a etapa 2 com o quadro incompleto, sem trava que o ReT não consiga liberar.

**Non-Goals:**
- parear termo nativo e versão;
- detectar versão faltante dentro de célula já preenchida;
- alterar a fase de outros idiomas, a precedência, o congelamento ou a linha esperada.

## Decisions

### 1. A versão é proposta pelo agente e conferida pelo script

A skill conduz a proposta. O agente parte da definição do conceito no protocolo (questão,
facetas e observações do CT) e não da palavra, declara o grau de equivalência (exata, parcial
ou sem equivalente) e propõe os candidatos na conversa. O `--versao` só confere a autoridade
na língua-alvo.

*Alternativas consideradas.*
- **Ponte pelos tesauros**, como na fase 3: não alcança o `pt`.
- **Modelo de linguagem dentro do script**: viola a restrição da biblioteca padrão, e o
  resultado não é reprodutível.

### 2. `--versao` é opção de `termos validar`, não subcomando

Assim se mantém o comando único do passo. A lista de subcomandos canônicos de
`interface-de-comando` não muda, e por isso essa spec não tem delta. O requisito da ajuda
fica em `validacao-terminologica`.

A conferência reusa o caminho da busca: o planejamento por faceta e idioma
(`planejamento.automaticos`), a precedência e a forma (`consulta.consulta_termo`) e a
pré-checagem e a pausa (`Rede`). Ela não chama `grava` nem `edita_protocolo`. A linha sugerida
segue a mesma regra da linha esperada aplicada à recomendação: `descritor` dá "Descritores
correspondentes", e `sinônimo` dá "Termos sinônimos ou relacionados". Sem recomendação, não há
linha, e as sugestões por prefixo são só impressas.

*Alternativa considerada:* um subcomando `termos versao`. Seria um segundo comando no passo,
contra a decisão do comando único.

### 3. A trava fica antes de qualquer rede

`cmd_validar` calcula as pendências da etapa 1 (reprovação da consistência do quadro e
células pendentes de idioma) **antes** de criar a `Rede`. Com pendência, a execução vai direto à
listagem, com código REPROVADO. Não há pré-checagem, não se grava o registro sincronizado e
não se edita o protocolo. Sem `--gravar`, a mesma função alimenta a seção da listagem.

Só trava a consistência que depende do quadro: repetição na célula, termo em mais de uma
linha do CT e atribuição única. A que depende do registro (dessincronia e divergência estrita
de "Descritores correspondentes") não trava, porque é a etapa 2 que a corrige: sincroniza o
registro e aplica as ações sobre o quadro. Travá-la criaria um impasse, já que a versão
recém-incluída dessincroniza o registro, e a trava impediria o `--gravar` que a consulta.

O código é REPROVADO porque a condição de aceite da gravação não foi satisfeita. É o mesmo
sentido do REPROVADO de `busca registrar` recusado. Não se criou código novo.

### 4. A língua nativa é o primeiro idioma de `d["idiomas"]`

Ou seja, o primeiro idioma do cabeçalho do primeiro quadro, que já fixa a ordem do projeto. A
leitura admite colunas em outra ordem nos demais CTs, e a língua nativa vale pelo nome, não
pela posição.

### 5. O marcador é lido à parte, nunca como termo

A gramática declara o literal (proposto: `—`, travessão, sozinho na célula). O leitor
reconhece a célula com o marcador e registra a célula sem equivalente numa estrutura própria
do quadro, separada das listas de termos. Como STR, registro e padronização leem só as listas,
o marcador fica fora delas por construção, sem filtro a jusante.

Célula só com outro traço (`-`, `–`), marcador ao lado de termo e marcador na coluna nativa
reprovam a leitura. Assim um traço digitado à mão não vira termo nem libera a trava sem querer.

*Alternativa considerada:* o texto "sem equivalente" na célula. Seria mais legível, mas, se o
leitor falhasse, a forma seria indistinguível de um termo. O traço não colide com termo
nenhum.

### 6. O quadro prioriza a forma sem flexão

A padronização recomenda a forma base de todo termo flexionado, pelas regras e exceções de
flexão do projeto, sem exigir maioria no singular na célula. É proposta e não trava. A forma
plural não se escreve no quadro: a composição de cada base a deriva, e o adaptador e o
procedimento decidem o que a base usa. Assim, a flexão indecidível e o procedimento defasado
são problemas de `documentos conferir`, por base, e não da listagem de `termos validar`.

No descritor no plural, a forma é a do instrumento. A recomendação vale também para ele, com
uma nota: a forma base, se adotada, é consultada como qualquer termo.

### 7. A fase 3 continua como está

Ela roda na etapa 2, sobre os termos consultados com recomendação, e o requisito "Termos em
outros idiomas propostos" não muda. Na prática, só alcança `en`↔`es`.

## Risks / Trade-offs

- **[Completude por célula aprova célula com versões faltando.]** A listagem declara o limite,
  e a skill orienta o agente a percorrer termo a termo na proposta.
- **[Trava paralisa a busca com o quadro atual, que tem seis células pendentes.]** É o
  comportamento decidido. A saída nomeia cada célula e as duas saídas (versão ou marcador).
- **[Marcador posto para "liberar" sem decisão real.]** Pôr o marcador é ato do ReT, e cada
  alteração do quadro é emenda registrada pela skill `registrar-decisao`. O agente não põe o
  marcador sem autorização expressa.
- **[Versão proposta pelo agente sem lastro.]** A versão é inferência e é apresentada assim.
  Nada entra no quadro sem o pesquisador. Depois de entrar, o termo é consultado no `--gravar`
  como qualquer outro, e a autoridade na língua-alvo continua exigida para "Descritores
  correspondentes".
- **[`--versao` faz requisições a serviço de terceiro.]** São as mesmas regras da busca: uma
  requisição por vez, com pausa, pré-checagem e parada sem nova tentativa.

## Migration Plan

Não há migração de dados. Depois da implementação, o primeiro `termos validar` lista as seis
células pendentes. O ReT inclui as versões, conferidas com `--versao`, ou põe o marcador, e só
então o `--gravar` volta a consultar. Para reverter, basta retirar a trava e o `--versao`. O
marcador só existiria no quadro se o ReT o tivesse posto, e nesse caso teria de ser apagado à
mão.

## Open Questions

- **Literal do marcador.** `—` é o proposto. Trocá-lo antes da implementação não muda as
  specs, que se referem ao "marcador declarado na gramática".

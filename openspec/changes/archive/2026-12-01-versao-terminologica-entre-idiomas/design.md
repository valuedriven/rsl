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

### 2. `--versao` é opção de `termos buscar` (revisto em 2026-12-01)

Na primeira versão, o `--versao` era opção de `termos validar`, para manter o comando
único. A decisão 8 separou a busca, e o `--versao`, que faz requisição, passou a
`termos buscar`, para que `termos validar` nunca faça requisição.

A conferência reusa o caminho da busca: o planejamento por faceta e idioma
(`planejamento.automaticos`), a precedência e a forma (`consulta.consulta_termo`) e a
pré-checagem e a pausa (`Rede`). Ela não chama `grava` nem `edita_protocolo`. A linha sugerida
segue a mesma regra da linha esperada aplicada à recomendação: `descritor` dá "Descritores
correspondentes", e `sinônimo` dá "Termos sinônimos ou relacionados". Sem recomendação, não há
linha, e as sugestões por prefixo são só impressas.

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


Por decisão do pesquisador (2026-12-01), o hífen `-` sozinho é grafia alternativa do
marcador (`gramatica.SEM_EQUIVALENTE_ALTERNATIVOS`). Só a célula inteira com `-` é marcador;
o hífen dentro de termo continua termo.

### 6. O quadro prioriza a forma sem flexão

A padronização recomenda a forma base de todo termo flexionado, pelas regras e exceções de
flexão do projeto, sem exigir maioria no singular na célula. É proposta e não trava. A forma
plural não se escreve no quadro: a composição de cada base a deriva, e o adaptador e o
procedimento decidem o que a base usa. Assim, a flexão indecidível e o procedimento defasado
são problemas de `documentos conferir`, por base, e não da listagem de `termos validar`.

No descritor no plural, a forma é a do instrumento. A recomendação vale também para ele, com
uma nota: a forma base, se adotada, é consultada como qualquer termo.

### 7. A fase 3 inclui o termo livre nativo (revisto em 2026-12-01)

A fase de outros idiomas roda em `termos buscar --gravar`, sobre os termos consultados com
recomendação e, por decisão do pesquisador, também sobre o termo livre da língua nativa
consultado na execução, de que se admitem sinônimos nas demais línguas. O grupo sugerido
segue a relação e nunca é "Termo livre". A mesma coleta (`idiomas.coleta`), restrita ao
idioma de uma célula pendente e partindo dos termos nativos da linha, é o `--sugerir`.

### 8. Dois comandos: `termos validar` sem rede e `termos buscar` (2026-12-01)

Por decisão do pesquisador, o passo deixa o comando único da change
`controle-terminologico-em-comando-unico`:

- `termos validar` é a etapa 1 e a listagem. Nunca faz requisição. O `--gravar` sincroniza
  o registro (inclui o termo novo aguardando consulta e retira a tabela órfã), adota o termo
  recomendado e aplica as ações sobre o quadro, sem busca. A trava não se aplica, porque
  nada vai à rede. Com a consistência do quadro reprovada, o protocolo não é editado.
- `termos buscar` é a etapa 2. O `--gravar` consulta sob a trava e grava só o registro, sem
  editar o protocolo nem imprimir a listagem de `termos validar` (revisto em 2026-12-01, a
  pedido do pesquisador); termina com o resumo e a indicação de `termos validar`. O
  `--sugerir` e o `--versao` consultam sem gravar.

*Por quê:* a dessincronia do registro passa a ter correção sem rede, e a busca efetiva é um
passo explícito.

*Alternativa rejeitada:* manter o comando único e sincronizar no `--gravar` travado. Isso
misturaria, num mesmo `--gravar`, o efeito com rede e o sem rede.

### 9. Listagem por bloco de verificação, CT e termo

A listagem é uma árvore (`validacao.Arvore`): o bloco de verificação (1, consistência do
quadro; 2, sincronia do registro; 3, validação nos instrumentos), depois o CT, depois o termo
com o idioma (`'tesauro' (pt)`), e as ocorrências, cada uma com a sugestão. O bloco sem
ocorrência não aparece. A célula pendente fica sob o nó da linha e do idioma, com os termos
nativos da linha. Uma primeira versão agrupava por CT, termo e língua, sem os blocos; o
pesquisador pediu o agrupamento pelos blocos de verificação. O
problema da consistência vem como texto de `coerencia`; o CT, o idioma e o termo são lidos
do texto (`_localiza`), e o que não se localiza fica no nível geral. A dessincronia é
calculada à parte, pela `registro.diferenca`, para ficar sob o termo.

### 10. Sugestões só de fonte verificável

A sugestão para a célula pendente vem do registro (tabela órfã da mesma faceta e idioma,
sem rede) ou dos instrumentos (`--sugerir`). Nenhum termo se inventa: sem fonte, não há
sugestão. A tabela órfã sai do registro no próximo `--gravar`, e a sugestão avisa disso.

### 11. Caixa baixa

O quadro prioriza o registro em caixa baixa. A padronização recomenda a caixa baixa de todo
termo com palavra de inicial maiúscula, sem condição de maioria. A adoção e a substituição
escrevem em caixa baixa (`padronizacao.caixa_baixa`), preservando sigla e palavra com
maiúscula interna. A substituição cujo termo adotado é só o plural do termo do quadro é
dispensada (decisão 6).

### 12. Falso singular em inglês

O detector de forma base deixa de tirar o "s" final de palavra inglesa terminada em `us`,
`ss` ou `is` (thesaurus, process, analysis). Sem isso, recomendava `thesauru`, porque a regra
de flexão pluraliza `thesauru` em `thesaurus`. É heurística do detector, e não regra de
flexão: a flexão por base continua de `flexao.py` e das exceções.

### 13. Casamento pela forma base

O instrumento pode registrar o descritor no plural (TBCI: `tesauros`, `ontologias`), e o
quadro fica na forma base. Sem tolerância, a consulta não achava descritor, e a regra de
"Descritores correspondentes" reprovava o termo mesmo com o parecer `ok`. A consulta passa a
aceitar, só depois do casamento pela grafia, o rótulo que é variante de número do termo
(`consulta.variante_de_numero`, pelas regras e exceções de `flexao.py`). A tabela consultada
antes da regra fica congelada; a listagem aponta a reconsulta, que é ato do pesquisador.

### 14. Termo adotado que já consta do mesmo CT

O sinônimo (entrada não preferida) recomenda o preferido. Quando o preferido já está no mesmo
CT e idioma (como descritor), trocar o sinônimo por ele duplicaria o termo; o sinônimo convive
com o descritor, e a linha dele é a de "Termos sinônimos ou relacionados". Por isso a
substituição e a adoção não são propostas (`quadro.ja_no_mesmo_ct`,
`validacao.no_mesmo_ct`). Em outro CT, a troca violaria a atribuição única e fica a decidir à
mão.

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

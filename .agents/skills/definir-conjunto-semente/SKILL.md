---
name: definir-conjunto-semente
description: "Compõe, confere e mantém o conjunto-semente que afere o recall da busca. Use ao montar ou alterar sementes, conferir as suas referências ou fazer o ensaio contra as facetas."
---

# Conjunto-semente

Instrumento de **aferição de recall**: um conjunto de estudos que a busca tem
obrigação de recuperar. Se não os recupera, a busca está mal desenhada — e é isso, e
só isso, que o conjunto-semente mede.

## 1. Composto antes da busca, por caminho independente dela

A exigência que dá sentido ao instrumento. Semente colhida da própria busca mede a
busca contra si mesma e confirma o que já se esperava encontrar.

As sementes são indicadas pelos pesquisadores, e é esse o caminho independente: a origem
não se registra semente a semente.

## 2. O que NÃO é o conjunto-semente

**Não é a leitura exploratória.** O passo "Verificar estudos iniciais sobre o
tema" (M2/E1) do RS Banyan pede os estudos
inicialmente consultados acerca do tema — a leitura que precede a delimitação. São
outro conjunto, de outra função, em `[protocolo] geral`, seção Estudos inicialmente consultados acerca do tema da revisão:

| | Conjunto-semente | Leitura exploratória |
| --- | --- | --- |
| Função | aferir recall | situar o tema, fixar fronteiras |
| Regras (ajuste, fórmula de recuperação) | protocolo, seção Conjunto-semente | — |
| Vive no | arquivo de `[protocolo] sementes` do `config.toml` | `[protocolo] geral`, Estudos inicialmente consultados acerca do tema da revisão |
| Recorte temporal | obrigatório | **dispensado** — leitura de fundamentação pode ser anterior |

Confundi-los já aconteceu: o conjunto-semente ocupou esse passo e a leitura
exploratória desapareceu do instrumento.

Também **não é amostra** nem portfólio, e não se usa para estimar nada.

## 3. Composição, em duas etapas

A primeira indica candidatos; a segunda confere cada um em fonte e decide. O estado
de conferência de cada referência fica registrado no campo `verificacao` do arquivo de
sementes (§4), declarado pelo pesquisador, sem registro de onde e como se conferiu — ver
`conferir-referencia`.

Três exigências de qualificação:

- **todos primários** — revisão sistemática não serve de semente;
- **todos dentro do recorte temporal**, para que a recuperação das sementes meça o desenho
  da busca e não os critérios de elegibilidade;
- **todos com conferência declarada pelo pesquisador** (`verificacao = true`) dos dados
  bibliográficos do item no Zotero.

## 4. Registrar a semente: dados no Zotero, controle no arquivo de sementes

Os **dados** de cada semente — autoria, ano, título, veículo, volume, número, páginas,
resumo e palavras-chave — ficam no item da coleção `sementes` da biblioteca de grupo do
Zotero (`[zotero]` do `config.toml`). O **controle e o juízo** ficam numa tabela
`[[sementes]]` do arquivo de `[protocolo] sementes`. O **DOI** liga os dois, e o **arquivo
de sementes comanda a coleção**: quem decide o conjunto é ele, e o Zotero guarda os dados. Os
comandos de análise leem a coleção viva do Zotero; com `--copia`, leem o instantâneo de
`[temporarios] zotero`, gravado por `python3 -m rsl sementes sincronizar --gravar`.

Semente nova, em ordem:

1. **no arquivo de sementes**, a tabela da semente, no esquema dos campos abaixo, com
   `verificacao = false` até o passo 4;
2. rodar `python3 -m rsl sementes sincronizar` e revisar o plano. A semente sem item na
   coleção tem o DOI procurado na biblioteca: com um item, ele é **acrescentado** à coleção
   (e continua nas outras coleções onde está); sem item, o item é **criado** pelo registro do
   DOI no Crossref ou, na falta, na OpenAlex; mais de um item com o DOI, ou registro sem
   título, autor ou ano, é **pendência**, que o pesquisador resolve no Zotero. Item da coleção
   fora do arquivo, com ou sem DOI, é **retirado** da coleção. Na via `web`, sincronizar antes
   o cliente do Zotero com o servidor;
3. revisado o plano, `sementes sincronizar --gravar`: alinha a coleção e, na mesma execução,
   regrava a cópia, consulta os metadados (OpenAlex e, para o resumo que falta, Crossref) e
   completa o resumo e as palavras-chave no Zotero, parando na primeira falha. Sem resumo em
   fonte nenhuma, o
   pesquisador o preenche no Zotero, se o estudo o tiver;
4. **no Zotero**, conferir os dados do item criado ou acrescentado contra a fonte — ver
   `conferir-referencia`. O item criado pelo registro do DOI não passou pela varinha do
   Zotero: o ano pode ser o da publicação em linha, e o item criado pela OpenAlex traz o
   autor em nome único, sem sobrenome separado. O que divergir se acerta no Zotero, seguido
   de `sementes sincronizar --gravar`; só então `verificacao = true` no arquivo de sementes.

A tabela da semente segue o esquema fechado de `python3 -m rsl projeto mostrar --gramatica` (campo
desconhecido reprova):

- **`doi`**, obrigatório, só `10.x/…`, sem `DOI:` nem URL, sem repetição;
- **`referencia_curta`**, obrigatória: `<sobrenome do primeiro autor> <ano>: <início do
  título>`. Serve para ler o arquivo e é conferida contra o item: `protocolo validar --sementes`
  reprova a que não confere e mostra a forma sugerida;
- **`bases` é indexação, não recuperação**: as siglas das bases que indexam a semente, da
  tabela de bases do protocolo. Semente que a base não indexa sai do denominador daquela
  base. O que a busca recuperou é resultado, calculado das exportações por
  `indicadores medir --recuperacao` (§7), e não se transcreve;
- **`alinhamento_facetas` é juízo do pesquisador**: para cada `FCTn` que o estudo trata, uma
  frase curta com o motivo, julgada a partir do **resumo ou do texto completo** e **nunca do
  ensaio seco** (§6). A frase descreve o conceito e **não repete o termo** que o ensaio
  procura: o valor do campo está em contrastar as duas coisas — semente alinhada à faceta
  de práticas sem termo dessa faceta no título, nas palavras-chave ou no resumo indica
  lacuna de vocabulário —,
  e repetir o termo tornaria o contraste circular. O código não confere isso: é juízo.
  Ausente, vira pendência; semente sem nenhuma faceta âncora também é relatada, enquanto o
  pesquisador não decide a regra;
- **`verificacao`**, booleano: `true` quando o pesquisador declara conferidos os dados do
  item no Zotero, e a declaração basta; `false` ou ausente é conferência pendente, e texto
  reprova a leitura;
- **`nota`**, opcional: só informação relativa à revisão sistemática — limitação da semente
  para o teste (sem resumo publicado, indexação de fonte secundária, natureza do estudo) ou
  pendência específica dela. Não guarda dado bibliográfico, que fica no Zotero (o que o tipo
  do item não comporta vai ao campo *Extra*, como `publisher: …`), nem o conteúdo do estudo,
  que vai ao alinhamento, nem registro de conferência ou de decisão, que vão a `verificacao`
  e à mensagem do commit.

A autoria com quatro ou mais autores se exibe como "primeiro autor et al.".

O `id` é `SEn`, em **sequência contínua a partir de 1, sem lacuna**: lacuna ou `id` fora de
sequência reprova a leitura.

### Retirar uma semente: sai de tudo, renumera as seguintes e regenera

Semente retirada não fica guardada em lugar nenhum. A retirada tem cinco passos, no mesmo
trabalho:

1. **tirar a tabela `[[sementes]]` e renumerar as seguintes** — retirar a terceira semente
   faz a quarta e as seguintes subirem um id, cada uma para a posição anterior (a quarta
   passa a terceira, a quinta a quarta, e assim por diante). Substituir uma semente no
   mesmo `id` não renumera;
2. **nenhuma evidência a remover nem a renomear**: a semente não tem arquivo versionado
   além da sua tabela. As respostas da OpenAlex e do Crossref são cache
   (`[temporarios] metadados`, na pasta de temporários), nomeadas pelo DOI e lidas só para os DOIs
   do arquivo de sementes: a da retirada não entra em cálculo nenhum, a das renumeradas não
   muda, e o cache não se confere — pode ficar ou ser apagado com a pasta de temporários;
3. **mensagem do commit**: registrar a retirada — `id`, referência, motivo — e a
   **correspondência entre `id` antigo e novo**. As mensagens anteriores não se reescrevem:
   citam o `id` vigente na data, e a correspondência permite lê-las. Sem esse registro, o
   recall de antes e o de depois não se comparam, porque o denominador mudou. Nenhuma
   verificação automática o exige: a semente retirada não deixa marca para conferir;
5. **a fonte cita a semente pelo DOI, não pelo `id`**: a renumeração não toca a fonte. Fonte
   que ainda cita o DOI retirado — na tabela `[[sementes]]` ou no marcador
   `{semente:DOI}` da prosa — reprova a leitura, nomeando o DOI; retirar a citação. Por fim,
   `python3 -m rsl buscas gerar --gravar`, sem base, regenera os procedimentos com os `id`
   novos; conferir que nenhuma observação ou marcador foi para a linha de outro estudo.

Tirar o item da coleção do Zotero vem depois da retirada do arquivo:
`python3 -m rsl sementes sincronizar` lista o item para retirar, e, autorizado, o
`--gravar` o tira. O item sai só da
coleção e continua na biblioteca.

## 5. Incidências por base contra estudos distintos

O erro de leitura mais fácil deste instrumento, e o parecer externo tropeçou nele.

A soma das quantidades por base é de **incidências**: um mesmo estudo indexado em
duas bases conta duas vezes. As incidências e os estudos distintos calculam-se do campo
`bases` do arquivo de sementes, e não se transcrevem.

**Declarar que são incidências, e publicar o mapa por estudo.** Sem o mapa, a
distribuição não se confere.

## 6. Ensaio seco contra as facetas

Antes de executar, aplicar as facetas a cada semente e ver quais seriam acionadas.
É diagnóstico de vocabulário, não de busca.

**Ensaio silencioso não é ensaio reprovado.** Um acréscimo conceitual pode não ser
acionado por nenhuma das sementes — o ensaio nada diz sobre ele, e tratar o silêncio
como aprovação é erro.

```
python3 -m rsl termos ensaiar
```

O comando lê as sementes do arquivo de sementes e o título, as palavras-chave e o resumo de
cada uma da cópia da coleção do Zotero, e **imprime no terminal**, por semente e faceta, os
termos encontrados e o campo onde apareceram, quantas sementes satisfazem as composições da
geral e da restrição às complementares (a união delas) só pelo título e pelos três campos, com as que não a satisfazem, o
campo ausente na cópia e a faceta alinhada
sem termo. Não grava arquivo. As palavras-chave vêm da OpenAlex, e não da base: é ensaio,
não medição.

Imprime também a **cobertura lexical das sementes pelas facetas âncora**, sempre sob a marca
"cobertura lexical (dry run)": para cada faceta
âncora sozinha e para a conjunção de todas, o número e a proporção de sementes com ao menos
um termo da STR de cada faceta exigida nos três campos e só no título, sobre todas as
sementes, com a lista das que falham e a marca de alinhamento em `alinhamento_facetas`. É
indício de vocabulário, **não a recuperação das sementes** de `indicadores medir --recuperacao`, e não se
compara ao limiar de recuperação das sementes.

## 7. O procedimento: indexação e recuperação

Duas etapas, e a ordem importa:

- **Etapa 1 — indexação.** Buscar o título entre aspas, sem recorte temporal e sem as
  expressões da revisão. Semente que a base não indexa **sai do denominador daquela
  base** e se registra no campo `bases` do arquivo de sementes, como cobertura, não como
  falha da busca.
- **Etapa 2 — recuperação.** `python3 -m rsl indicadores medir --recuperacao` procura a semente na
  exportação da geral, pelo DOI e pelo título, **sem reexecutar a busca**, e diz por
  qual dos dois a encontrou. Prefixo de título sem o DOI é indício e se confere à mão.

Semente com conferência pendente — `verificacao = false` ou ausente — aparece em
`projeto mostrar --pendencias`. O teste pode ser executado; o que falta é registro, não dado de busca,
e a pendência se reporta em vez de se esconder.

**Conjunto único.** Todo o conjunto-semente é de validação: não há sementes de
desenvolvimento relatadas à parte, e a recuperação das sementes que decide a passagem é a do
conjunto.

## 8. Limiar e consequência

A recuperação das sementes exige **80%** sobre a união das bases, contando **todas as sementes**
do conjunto. Abaixo disso, revisão obrigatória do controlo terminológico antes de
prosseguir, com emenda ao protocolo. O relato não exibe intervalo (decisão do pesquisador,
2026-12-02); a proporção sai com numerador e denominador declarados, e a leitura do limiar é
feita sobre eles. Ver `avaliar-busca`, que é onde a medição acontece.

Acrescentar ou retirar semente altera o denominador do teste: é emenda, e exige
reaferição. Registrar — `registrar-decisao`.

## 9. Sementes no procedimento de busca

O gerador lista, no procedimento de busca de cada base, as sementes que o arquivo de sementes
atribui àquela base, com o DOI de lá; a fonte do procedimento cita a semente **pelo DOI** —
na tabela `[[sementes]]` e, na prosa, pelo marcador `{semente:DOI}` —, nunca pelo `id`. A
geração troca o marcador pelo `id` vigente, de modo que renumerar não exige editar a fonte.
DOI fora do arquivo de sementes, DOI de semente sem a base em `bases`, DOI repetido na fonte
e `id` de semente escrito por extenso na prosa reprovam a leitura. O **estado** da recuperação
das sementes não entra: está no registro de execução.

Alterar o arquivo de sementes depois de gerado o procedimento defasa a lista de sementes de
cada base: rodar `python3 -m rsl buscas gerar --gravar` antes de
`python3 -m rsl protocolo validar`.

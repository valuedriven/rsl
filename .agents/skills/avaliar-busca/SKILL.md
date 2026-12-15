---
name: avaliar-busca
description: "Avalia os resultados da busca (passo 8): relatório de indicadores (recuperação das sementes, calibração, sensibilidade, fidelidade) e anatomia da perda das sementes. Use após importar execução ou ao decidir se a busca está aprovada."
---

# Avaliar os resultados da busca

Esta skill cobre o passo 8 do fluxo de busca: os indicadores calculados sobre as execuções
importadas (`executar-busca`). São dois blocos, cada um com número, limiar e consequência
declarada: a **recuperação das sementes**, portão do Módulo 3, e as **conferências da busca**
(calibração, coerência, fidelidade, sensibilidade e fração cega). O comando
`indicadores gerar` calcula e grava o relatório único; `recuperacao` e `conferencia` são os
instrumentos de detalhe dos mesmos cálculos.

> **Conferir é necessário e não é suficiente.** A conferência de coerência reprovou
> uma base ruidosamente e **aprovou outra em silêncio sob o mesmo defeito**, porque
> conferência só encontra o que já aconteceu. A garantia vem da construção.

## Parte A — Recuperação das sementes

Mede uma coisa só: **a busca recupera os estudos que tinha obrigação de recuperar?**
É o portão do Módulo 3 — reprovado, não se prossegue.

### 1. Executar

```
python3 -m rsl indicadores gerar [BASE]
```

Calcula todos os indicadores, por base e na união, imprime o relatório e o grava em
`[saidas] indicadores`, de forma atômica. Cada linha traz o
conjunto medido, as execuções lidas com a data, o numerador, o denominador, o valor, o limiar
com a origem e a leitura da regra. Confere a cópia das execuções e a das sementes contra a
coleção viva do Zotero antes de calcular (e `--rebaixar` baixa de novo), sem consultar a OpenAlex
nem o Crossref. Sem `BASE`, cobre todas as
bases e a união. O detalhe de cada indicador continua nos comandos abaixo.

```
python3 -m rsl indicadores medir --recuperacao
```

Lê o conjunto-semente e, dos `execucoes.toml` das pastas das bases, as execuções da expressão
executada e, à parte, as da expressão de controle — em cada base, só a **execução mais recente** de cada uma
(as partes com a maior data e hora; a anterior ainda ativa fica de fora, listada com o motivo,
e cada execução lida ou deixada de fora aparece com a data e hora; as execuções diretas de
conferência ficam de fora). Casa por título normalizado e pelo DOI, relatando por qual dos
dois casou, e, na falta de ambos, procura candidato por prefixo de título. Imprime a
recuperação da executada sobre o conjunto-semente, todo de validação: a proporção recuperada
e a comparação com o limiar, que **decide a passagem**. Ao lado de cada semente, a situação
na expressão de controle, e no resumo a **recuperação informativa da expressão de controle**, com o mesmo casamento: não se
compara ao limiar, não decide a passagem nem muda o código de saída; sem execução da expressão de controle
registrada, sai "não medida". Uma semente recuperada só na expressão de controle mostra que a perda está no
que a executada acrescenta à expressão de controle — insumo da anatomia (§3), não acerto da busca. Data e
hora ilegível numa execução ativa da executada ou da expressão de controle é DADOS, nomeando a execução.
Não se exibe intervalo (decisão do pesquisador, 2026-12-02).
**Prefixo é indício, nunca acerto**: o candidato por
prefixo sem o DOI da semente é impresso como `[? ]` e **não entra no numerador** — exige
conferência humana; o prefixo confirmado pelo DOI conta, pelo DOI. A razão impressa é sobre as
sementes informadas; a indexação declarada de cada semente é o campo `bases` do arquivo de
sementes.

O conjunto-semente é lido do arquivo de sementes (`[protocolo] sementes` do
`config.toml`), e os dados de cada semente (título, resumo, palavras-chave), da cópia da
coleção do Zotero (`[temporarios] zotero`), ligada pelo DOI; a regra de ajuste e o limiar, do
protocolo. No arquivo, o campo `bases` declara **indexação**, não recuperação: a
recuperação é o resultado deste teste, calculado das exportações, e não se transcreve. O
alinhamento das facetas, juízo do pesquisador, é o contraponto da anatomia da perda: semente
alinhada a uma faceta sem termo dela no título, nas palavras-chave ou no resumo aponta lacuna
de vocabulário. Semente retirada
muda o denominador; recall de antes e de depois só se comparam com o registro da retirada
na mensagem do commit (ver `definir-conjunto-semente`, §4). A entrada externa é a coleção do
Zotero, cuja cópia é conferida antes do cálculo: a importação leva cada exportação à coleção
da execução no Zotero, o cache fica em `[temporarios] execucoes` e a execução se registra com
`buscas importar` antes do teste; sinopse em `[guia] fluxo`, M3/E2, e caminhos no
`README.md`, seção Mapa.

Antes de executar a busca, o **ensaio seco** antecipa o que cada semente entrega às facetas:

```
python3 -m rsl termos ensaiar
```

Imprime, por semente e faceta, os termos encontrados e o campo onde apareceram (T título,
P palavras-chave, R resumo), quantas sementes satisfazem as composições da executada e da
expressão de controle só pelo título e pelos três campos, com as que não a satisfazem, o campo ausente na
cópia e a faceta alinhada sem termo. Não grava nada. É ensaio, não medição: as palavras-chave
vêm da OpenAlex, e não da base, e a base pode indexar outros campos. Campo ausente não é
termo ausente. Quem mede é
`indicadores medir --recuperacao`; quem explica cada perda é a anatomia (§3).

Imprime também a **cobertura lexical das sementes pelas facetas âncora**, sempre sob a marca
"cobertura lexical (dry run)": para cada faceta
âncora sozinha e para a conjunção de todas, o número e a proporção de sementes com ao menos
um termo da STR de cada faceta exigida nos três campos e só no título, sobre todas as
sementes, com a lista das que falham e a marca de alinhamento em `alinhamento_facetas`. Não
confundir com a recuperação das sementes: a cobertura lexical é indício de vocabulário no
título, nas palavras-chave e no resumo, calculado sobre as sementes lidas do Zotero, **não é o recall**
de `indicadores medir --recuperacao`, calculado nas exportações das bases, e **não se compara ao limiar**
de recuperação das sementes.

### 2. Limiar e consequência

| | |
| --- | --- |
| **Limiar** | 80% sobre a UNIÃO das bases, aplicado ao conjunto-semente inteiro |
| **Decide** | a recuperação das sementes do conjunto: um numerador, um denominador |
| **Incerteza** | não se exibe intervalo; a proporção é sobre um numerador e um denominador declarados |
| **Abaixo** | revisão obrigatória do controlo terminológico antes de prosseguir, com emenda ao protocolo |

Sobre a **união**, não por base: nenhuma base isolada tem obrigação de trazer tudo, e
exigir 80% de cada uma reprovaria buscas corretas.

Limiar sem consequência é ornamento. A consequência está declarada e cumpre-se.

### 3. Anatomia da perda

Para cada semente não recuperada, **quatro consultas restritas ao DOI do estudo**
isolam a causa. Só a execução separa as quatro — atribuir a perda a uma causa sem
correr todas é adivinhação, e já se adivinhou errado neste projeto.

| # | Consulta | Responde |
| --- | --- | --- |
| 1 | o DOI sozinho, sem filtro | a base **indexa** o estudo? |
| 2 | o DOI com os filtros de ano, idioma e tipo de documento | foi o **filtro**? |
| 3 | o DOI com as duas facetas-âncora | foi o **vocabulário**? |
| 4 | o DOI com o operador de proximidade aplicado | foi a **proximidade**? |

A ordem importa: cada consulta acrescenta uma restrição à anterior, e a primeira que
devolver zero nomeia a causa.

`indicadores diagnosticar --recuperacao --base <base>` monta as consultas; com os retornos informados, grava
`[saidas] anatomia` e `[saidas] anatomia_consultas`, saídas regeneráveis em `tmp/` (dentro
de `[temporarios] pasta`), fora do controle de versão. Nenhuma saída de análise se grava em
`[execucao] pasta`.

**O limiar informa quando revisar, não o que revisar.** O diagnóstico de cada semente perdida
se faz mesmo que o limiar global seja atingido: qual faceta falhou, qual termo a teria
recuperado, se é caso isolado ou classe de termos.

### 4. O que a medição deste projeto ensinou

- **Retenção de proximidade medida em par mínimo é LIMITE INFERIOR**, não estimativa.
  Expressão de controle deu 11,0%; nas facetas completas foram 15,4% e 18,1%. Prever a partir da expressão de controle
  errou por larga margem, e foi preciso retratar.
- **Ausência de vocabulário não é ausência do conceito.** Fração medida por presença
  de termo é teto do que se pode descartar por essa via, não estimativa de
  irrelevância.
- **A exportação pode cegar a medida.** Registro sem resumo **e** sem palavras-chave não
  pode ser aferido por vocabulário. Conferir a fração cega antes de concluir — ver a Parte B,
  §3 (fração cega).

### 5. Reprovação

Reprovação não se contorna baixando o limiar. Ou o vocabulário melhora, ou a
reprovação é declarada como limitação com emenda registrada.

### 6. Registrar

Contagens, data, base, arquivo de exportação, sementes recuperadas e não
recuperadas, e para cada perda o resultado das quatro consultas. Número que entre em
documento é **calculado a partir dos dados**, nunca transcrito — `AGENTS.md` §7.

## Parte B — Conferências da busca

Três conferências pós-execução, um princípio: **cada uma produz número, limiar e
consequência declarada.** Sem a consequência, a conferência é decorativa. A advertência do
início vale para as três: este projeto a aprendeu da pior maneira.

### 1. Coerência entre as expressões

A arquitetura de contenção é consequência da composição das facetas:

```
EB1 ⊆ EB2 ⊆ EB4     EB1 ⊆ EB3 ⊆ EB4     EB4 = EB2 ∪ EB3     EB4 ⊂ EB5
|EB1| ≤ min(|EB2|, |EB3|) ≤ |EB4| ≤ |EB5|
```

**Limiar:** as desigualdades verificam-se. **Consequência:** reexecução na base e
registro do defeito.

Quatro regras de diagnóstico:

- **Incoerência não se explica por hipótese.** Perguntar ao pesquisador o que foi
  efectivamente submetido, com o texto da consulta. Hipóteses operacionais inventadas
  custaram uma rodada inteira; quatro respostas dele eliminaram todas.
- **O defeito costuma estar no procedimento de busca, não no motor.** `EB2 > EB4` veio de operador de
  proximidade e filtro de tipo de documento aplicados a EB4 e não a EB2 — assimetria
  gerada por quem escreveu o procedimento de busca.
- **Nunca afirmar o que uma execução não pode ter feito.** Um argumento de teoria dos
  conjuntos vale sob a premissa, **não medida**, de que o motor aplica o operador como
  documentado. Foi preciso retratar exactamente isso.
- **Aprovação silenciosa não é aprovação.** Contagens coerentes atestam que não há
  essa incoerência, e nada mais.

### 2. Fidelidade da derivação

EB1 tem a pertinência **calculada localmente** sobre os registros exportados; EB2 e EB3
se executam apenas no teste de fidelidade, e EB5 é a expressão de controle de sensibilidade.
O teste afere se o cálculo reproduz a base.

Procedimento: executar EB2 e EB3 **directamente** na base (estado 2 de execução, o
experimental), e comparar, **base a base**, com o conjunto derivado localmente das
exportações da executada da mesma base. A comparação é de conjuntos (registros), não só
de contagens. A expressão de controle de EB5 se mede à parte, por `indicadores medir --sensibilidade`, e não se
confunde com fidelidade.

A amostra da expressão de controle se classifica no próprio arquivo de sensibilidade,
`[execucao] sensibilidade`, versionado porque guarda o
juízo do pesquisador: em cada `[[amostra]]`, `facetas` já chega com a lista dos termos que o
casamento local reconhece no título, nas palavras-chave e no resumo, por faceta; confira os
termos, troque a lista por `true` ou `false` em cada faceta (uma por linha:
`facetas.FCT1 = true`), completando as ausentes, e escreva `elegivel` (vazio, `yes` ou `no`);
`nota` é opcional. A sugestão não fecha a classificação: faceta com lista de termos ainda
conta como não classificada. `indicadores diagnosticar --sensibilidade` e `indicadores simular --sensibilidade` leem o arquivo dele. O `resumo` de cada
entrada é o link
para a visão de leitura (`[saidas] leitura_sensibilidade`), não o texto, e permanece
depois da classificação; a visão é que traz o resumo, regenerável e fora do versionamento. A
chave se calcula do DOI ou do título; `doi` e `titulo` são calculados e não se editam, porque
a chave muda com eles. A classificação por
faceta dá a lacuna de representação (todas as âncoras `true` e nenhuma não âncora `false`) e
a contagem de `true` por faceta, exibidas por `indicadores medir --sensibilidade` e por `indicadores
gerar` com numerador e denominador, sem limiar. A ordem das entradas é só **ordem de
leitura** (semelhança com as sementes), não uma proposta de classificação, e não muda quais
registros estão na amostra. A visão de leitura, com título, ano, DOI, palavras-chave, resumo e
semelhança, fica em `[saidas] leitura_sensibilidade`, e a perda completa em
`[saidas] perda`; nenhum dos dois se versiona. Regravar o arquivo preserva a
classificação das chaves que continuam na perda, guarda em `[[fora_da_amostra]]` a de chave
que deixou a amostra sem deixar a perda e relata, com o valor, a de chave que saiu dela; o
`resumo` se mantém como link em toda entrada da amostra e não se grava em
`[[fora_da_amostra]]`. As
demais saídas das conferências (fidelidade, candidatos, registros, contagens, ordem de
filtragem, anatomia) são regeneráveis: ficam em `[saidas] pasta`, dentro de
`[temporarios] pasta` (`tmp/`), e não se versionam nem se editam.

`indicadores medir --sensibilidade`, `indicadores medir --fidelidade`, `indicadores diagnosticar` e
`indicadores simular` **não interrompem** pela defasagem da cadeia: prosseguem com as últimas
informações disponíveis e registram no relato cada elo defasado, com a base e o comando que o
corrige — a STR fora do quadro (`termos validar --gravar`), o procedimento fora da geração
(`buscas gerar --base B --gravar`) e a execução com texto diferente do vigente ou sem texto
(reexecutar e importar com `buscas importar`), além da exportação que a leitura precisava e
não obteve — o Zotero não respondeu, ou o comando roda com `--copia` — (`buscas obter`, com a
base, a expressão e a execução). A leitura é do cache local e vem antes de gravar; o comando
sai OK.

**Limiar: a divergência simétrica máxima `divergencia_fidelidade`** — o valor que o
protocolo declara, ou, na falta dele, o padrão do `config.toml`; o valor em uso e a sua
origem se leem em `projeto mostrar --configuracao`, e nunca se fixam aqui. A derivação é
determinística: toda divergência, mesmo abaixo do limiar, denuncia diferença entre o que
a base entende e o que o derivador aplica, e se examina registro a registro na saída
`[saidas] fidelidade` antes de aceitar as contagens derivadas.

**Consequência:** acima do limiar, a derivação local é abandonada e as expressões passam
a ser executadas uma a uma, com o custo de execução que isso traz.

O retorno da execução experimental **não compõe o corpus** e descarta-se após a
comparação.

### 3. Fração cega nas exportações

A aferição por vocabulário só alcança o que a exportação traz. Registro sem resumo **e**
sem palavras-chave é **cego** para a recuperação das sementes e para a derivação local.

Medir, por base: quantos registros da exportação não têm os dois campos, e a fração que isso
representa. As contagens de registros sem resumo e sem palavras-chave saem à parte, e não
entram no numerador uma sem a outra.

**Limiar:** `fracao_cega`, da tabela "Parâmetros de qualidade da busca" do protocolo, ou o
padrão do `config.toml`. **Leitura:** o relatório repete o uso declarado na tabela.
**Consequência:** entra no relato como limitação daquela base, e nunca se silencia. O nome
não é "cobertura de campo", que é a cobertura dos termos nos blocos de cada base.

**O filtro confere-se no retorno, não na consulta.** Registros fora da janela temporal na
exportação revelam filtro de ano sem limite superior e se investigam antes de prosseguir.

### 4. Calibração

A calibração é descritiva: registros da executada que o casamento local reconhece na EB1
(a interseção das quatro facetas), sobre os registros únicos da executada, por base. Não tem
limiar nem decide: a EB1 é caracterização da interseção, nunca exclusão, e o casamento local
só aproxima a base.

### 5. Ao concluir

As conferências, como a recuperação das sementes, produzem número que entra em documento — e número em documento é **calculado
na geração**, nunca transcrito da conversa. Reprovação em qualquer delas é emenda ao
protocolo: `registrar-decisao`.

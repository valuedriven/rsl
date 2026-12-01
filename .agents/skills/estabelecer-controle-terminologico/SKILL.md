---
name: estabelecer-controle-terminologico
description: "Estabelece o controle terminológico (M3/E1) com `termos validar`: confere a consistência do quadro, propõe a padronização da forma, consulta os instrumentos de controle declarados na ordem da tabela, registra por termo a recomendação (descritor ou sinônimo) e o que foi encontrado, e lista os pareceres e as ações pendentes. Use ao validar vocabulário, consultar tesauro, decidir se um termo pode ser apresentado como descritor, buscar termo em outro idioma, ou tratar de TBCI, UNESCO Thesaurus, ERIC Thesaurus e Brased."
---

# Controle terminológico

Esta skill existe porque é aqui que se inventa dado sem perceber. Um modelo de
linguagem produz com facilidade um descritor plausível e inexistente, e numa revisão
sistemática isso contamina o registro e destrói a reprodutibilidade.

## 1. Visão geral: um comando, seis fases

O passo inteiro é conduzido por `python3 -m rsl termos validar`. Uma execução percorre:

| Fase | O que faz | Grava? |
| --- | --- | --- |
| 1. Consistência | as regras de `documentos conferir` sobre o quadro e o registro: repetição, linha esperada, domínios, sincronia, atribuição única | não |
| 2. Padronização | propõe a forma dos termos que destoam no CT e idioma (número, hífen, caixa) e lista a forma igual entre idiomas em linhas diferentes | não; só proposta |
| 3. Outros idiomas | para cada termo consultado na execução, candidatos nos demais idiomas do quadro, com identificador, tipo de relação e grupo sugerido | não; só impressos, e só com `--gravar` |
| 4. Busca | consulta os termos aguardando consulta nos instrumentos `Automático` | só com `--gravar` |
| 5. Gravação | grava o registro, sincronizado com o quadro, a cada poucos termos e ao fim; depois aplica ao quadro a substituição pelo termo adotado e a mudança para a linha esperada, e regenera as STRs | só com `--gravar` |
| 6. Listagem | só as pendências: o que reprova, pareceres a dar, aguardando consulta, termos a adotar, ações sobre o quadro (as que o `--gravar` aplica e as a decidir à mão) e propostas; de cada termo, só o primeiro dos recomendados | não |

- `termos validar` (ou `--listar`): **sem rede e sem gravar**. É o que se roda para ler o
  estado e decidir.
- `termos validar --gravar`: consulta o que falta, grava o registro, aplica as ações ao quadro
  do protocolo (com as STRs regeneradas) e lista ao fim. A lista inteira de termos
  recomendados de cada termo está no registro; a listagem mostra só o primeiro.

O código de saída é o da fase 1, como em `documentos conferir`; padronização e outros
idiomas nunca o mudam.

## 2. A ordem de trabalho

1. **Listar** (`termos validar`) e ler a fase 1 e os pareceres pendentes.
2. **Decidir**, o pesquisador (ReT), com a Validação Temática:
   - `parecer_ReT` = `ok` ou `não` na tabela de cada termo consultado;
   - `termo_adotado`, quando a forma aceita difere da do quadro;
   - a edição que o comando não faz: incluir candidato de outro idioma, retirar termo, e as
     ações listadas como "a decidir à mão" (termo adotado que já consta do quadro, linha
     do termo com parecer `não`). O agente edita o quadro só com autorização expressa do
     pesquisador.
3. **Gravar** (`termos validar --gravar`): consulta os termos novos, grava o registro e
   aplica ao quadro a substituição pelo termo adotado (com a tabela transferida ao termo
   adotado) e a mudança para a linha esperada, regenerando as STRs. O protocolo é relido
   antes de gravar: editado durante a execução, não é gravado. **Cada aplicação é emenda de
   busca** (quadro → STR → expressões → procedimentos → execução → aderência): conferir com
   `projeto impacto` e registrar pela skill `registrar-decisao`.
4. **Listar** de novo e conferir que a fase 1 não reprova.

## 3. O registro por termo

`data/validacao_terminologica.toml` (`[dados] validacao`) tem **uma tabela `[[termos]]`
por termo do quadro**, identificada por `faceta`, `idioma` e `termo` (na grafia do quadro).
A mesma forma em dois idiomas são duas tabelas.

| Campo | Quem escreve | O que é |
| --- | --- | --- |
| `consultado_em` | script | data da consulta; marca o termo como congelado |
| `recomendacao` | script | `descritor`, `sinônimo` ou vazio; nunca "termo livre" |
| `termos_recomendados` | script | lista de termos com o instrumento entre parênteses, `["Teaching methods (unesco)"]`; com recomendação, o recomendado primeiro; sem nada devolvido, `["sem sugestões"]` |
| `parecer_ReT` | pesquisador; o script só preenche `ok` no termo sem sugestões | `ok`, `não` ou vazio |
| `termo_adotado` | pesquisador | a forma aceita, se diferente |

- **Sincronizado com o quadro por construção.** O `--gravar` regrava o registro a partir
  do quadro: termo novo ganha tabela aguardando consulta; tabela de termo retirado sai, com
  o parecer que tivesse, sem histórico. Registro em disco dessincronizado reprova em
  `documentos conferir` e na fase 1, nomeando os termos ausentes e excedentes.
- **Tabela só com a identificação é termo aguardando consulta.** Na tabela de termo consultado, `parecer_ReT` e `termo_adotado`
  aparecem sempre, vazios até o pesquisador preenchê-los.
- **Congelamento.** Termo com `consultado_em` não é consultado de novo, com ou sem parecer.
  Para reconsultar, o pesquisador apaga `consultado_em`, `recomendacao` e
  `termos_recomendados` da tabela. A mudança da tabela de
  instrumentos não reabre termo: o congelado com resultado (recomendado ou sugerido) de
  instrumento que deixou de ser planejado é apontado na listagem. A mudança de `Caminho` de
  um instrumento que continua planejado e o acréscimo de instrumento a uma faceta não são
  detectáveis, porque o registro não guarda a URL nem os instrumentos planejados na consulta;
  a listagem declara o limite. Para consultar um termo no instrumento novo, apagar os campos
  do script da tabela.
- **A evidência vale até o parecer.** A resposta bruta da consulta não é versionada; o
  registro guarda instrumento, termo encontrado e data. Reconferir a evidência é
  reconsultar o termo.
- Campo desconhecido, chave repetida, valor fora do domínio e o formato anterior
  (`[[decisoes]]`) reprovam a leitura com DADOS. A regravação normaliza o arquivo e
  descarta comentários escritos à mão.

## 4. Os instrumentos e a busca

- **Os instrumentos de cada faceta são os que o protocolo declara** na tabela da seção
  "Instrumentos para controle terminológico" (coluna `FCTs`), com sigla, modo, caminho e
  idiomas na mesma linha (forma em `python3 -m rsl documentos gramatica`). Cada termo é
  planejado para cada instrumento da sua faceta que cubra o seu idioma. O que não está na
  tabela não é instrumento.
- **`Caminho` é o endereço do serviço consultado.** Admite o marcador `{idioma}`, trocado
  por cada idioma da coluna `Idiomas`; outro marcador reprova a leitura.
- **Instrumento `Automático`** é consultado por um único cliente do serviço TemaTres
  (`services.php`), no endereço resolvido, qualquer que seja a sigla.
- **Instrumento `Manual`** gera pendência de validação manual, mostrada na listagem (para o
  termo ainda sem parecer) e em
  `projeto pendencias`; não é consultado. O pesquisador pode preencher à mão os campos do
  script com o resultado da consulta manual. Pendente não é "não encontrado".
- **Precedência.** Os instrumentos `Automático` do termo são consultados **na ordem da
  tabela**, e a busca **para no primeiro que devolve o termo como descritor** (casamento
  exato com o rótulo preferido, sem distinção de caixa e de espaços). Casamento exato com
  entrada **não preferida** é sinônimo (USE/UP): guarda-se o primeiro e a busca continua,
  porque um instrumento seguinte pode ter o descritor. Sem descritor em nenhum, todos são
  consultados e `termos_recomendados` lista o que todos devolveram; da entrada não preferida,
  sugere-se o preferido a que ela remete.
- **Sem casamento exato**, o termo inteiro vai à consulta por prefixo (`suggestDetails`),
  que devolve os termos do instrumento em que **alguma palavra começa** pelo termo. Um item
  ou vários, todos vão para `termos_recomendados`, do mais ao menos semelhante ao termo
  buscado (semelhança de grafia, não de sentido); **a similaridade nunca gera recomendação** e o cliente não escolhe
  entre os itens: a escolha é do ReT, que pode registrá-la em `termo_adotado`.
- **A forma não se infere.** Casamento exato sem a forma informada pelo serviço (preferido
  ou não preferido) não gera recomendação: o rótulo vai para `termos_recomendados`.
- **Adoção do termo recomendado.** Com `parecer_ReT = "ok"`, recomendação (`descritor` ou
  `sinônimo`) e `termo_adotado` vazio, o `--gravar` adota o termo recomendado (o primeiro da
  lista, sem o instrumento) quando a forma dele difere da do termo pela normalização; a
  listagem anuncia antes o que será adotado. Sem recomendação, a lista é só de sugestões por
  similaridade, e o `ok` não escolhe nenhuma: para adotar uma sugestão, ou outro termo,
  preencher `termo_adotado`. O termo adotado diferente do termo do quadro é aplicado ao quadro
  pelo `--gravar`, salvo se já constar dele.
- **Sem sugestões.** Termo consultado em que nenhum instrumento devolveu nada fica com
  `termos_recomendados = ["sem sugestões"]` e recebe `parecer_ReT = "ok"` do script (decisão do
  pesquisador), sem sobrescrever parecer já dado. `ok` sem recomendação não impõe linha.
- **Pré-checagem.** Antes da primeira consulta a cada endereço, o `--gravar` pede os
  metadados do vocabulário; falha ali interrompe antes de qualquer termo daquele endereço.
- **Uma requisição por vez, com pausa.** Erro de rede, HTTP 403, 429 ou 5xx, verificação
  anti-robô ou resposta fora do formato interrompem na hora, com FONTE_EXTERNA, sem nova
  tentativa, sem outro endereço. O que já foi consultado fica gravado; o termo interrompido
  fica aguardando consulta, sem resultado parcial. Retomar é decisão do pesquisador e é
  natural: só os pendentes são consultados.

## 5. A distinção que a regra preserva

> Um termo **pode** ser usado na estratégia de busca sem validação terminológica — a
> busca não depende de autoridade. E **não pode** ser apresentado como descritor
> autorizado sem o registro da consulta que o confirmou e o parecer do ReT.

### 5.1 A linha do termo é híbrida

A linha esperada resulta da recomendação **e** do parecer:

- `ok` + `descritor` → "Descritores correspondentes";
- `ok` + `sinônimo` → "Termos sinônimos ou relacionados";
- `não`, parecer vazio ou recomendação vazia → nenhuma linha imposta: a linha fica a
  decidir pelo ReT.

Só "Descritores correspondentes" afirma autoridade e, por isso, só ela é estrita: termo
nela sem `ok` + `descritor` reprova, e termo com `ok` + `descritor` fora dela também — mas
**só com a validação completa**, quando todo termo do quadro tem parecer. Enquanto a tabela
está em validação (pareceres, termos adotados, inclusão dos termos das outras línguas a
partir da coluna pt), a divergência é relatada, e `termos validar` mostra no topo quantos
termos faltam.
"Termo livre" e "Termos sinônimos ou relacionados" são declarações editoriais de
proveniência, e a divergência é **relatada**, não reprovada.

- **USE/UP é o mesmo conceito com outro rótulo**; recomenda "Termos sinônimos ou
  relacionados".
- **TR é conceito relacionado, não sinônimo**; na fase de outros idiomas, sugere a mesma
  linha, e a decisão de incluí-lo é do ReT.
- **TG e TE são conceitos hierarquicamente vizinhos**, não equivalentes: aparecem como
  candidatos, sem grupo sugerido.
- **"Termo livre" é reservado ao ReT.** A ferramenta não o recomenda, e o termo sem
  parecer não tem linha imposta: ausência de decisão não é decisão de termo livre.
- **A autoridade não atravessa a língua.** O descritor confirmado em `pt` não autoriza a
  forma em `en` ou `es`; cada idioma se valida no instrumento que o cobre. A fase de outros
  idiomas propõe candidatos na língua-alvo, mas não transfere a decisão, e nada dela é
  gravado: o candidato aceito entra no quadro pelo pesquisador e é consultado no `--gravar`
  seguinte.
- **A conferência entre idiomas é lexical.** Compara a forma normalizada e não pareia
  formas diferentes do mesmo conceito; silêncio do relatório não é ausência de problema
  semântico.

Duas consequências operacionais:

- **Retorno não vazio numa base é evidência de USO do termo na indexação. Só o registro
  da consulta ao tesauro é evidência de AUTORIDADE.** As duas não se substituem.
- **Retorno vazio numa sondagem por descritor não prova que o conceito não tenha
  descritor**: prova que aquela grafia não é ele.

**Expansão terminológica assistida por IA exige validação humana** contra os instrumentos de
controle declarados, antes de entrar no protocolo.

## 6. Nunca registrar ausência por falha de consulta

**Termo sem consulta é pendência, não resultado.** Instrumento fora do ar, consulta que
não resolveu, página que não abriu: o termo fica aguardando consulta. O contrário — anotar
"não encontrado" — produz uma afirmação que ninguém fez.

- **Termo não localizado não é conceito ausente.** A consulta por prefixo não acha
  diferença fora do início das palavras, e termo de uma palavra devolve dezenas de itens
  sem ordem de proximidade.
- **A consulta não traduz.** Levado ao serviço de outra língua, o termo não casa; por isso
  a fase de outros idiomas parte das relações do termo de origem, e mesmo assim pode não
  achar candidato. **Ausência de candidato não é ausência de equivalente**: a consulta é
  pela forma, e a correspondência semântica entre idiomas não é verificada pela máquina.
- **A padronização é proposta.** A regra de número é a das exceções e regras de flexão do
  projeto; onde ela não decide, o termo não é relatado. A heurística de caixa não reconhece
  nome próprio.

Estado corrente: ler em `termos validar` e em `python3 -m rsl projeto pendencias`; não
presumir que a validação foi executada.

## 7. Ao concluir

Termo que passe a descritor muda o que se pode **afirmar**, não necessariamente o que a
busca recupera. Se a forma autorizada diferir da usada e for incorporada ao quadro, a
alteração é **de busca**: regenerar as strings (`gerar-strings-de-busca`), reexecutar e
refazer o teste de aderência. Registrar o alcance no histórico (`data/historico.md`) —
`registrar-decisao`.

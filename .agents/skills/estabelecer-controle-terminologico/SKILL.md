---
name: estabelecer-controle-terminologico
description: "Controle terminológico (M3/E1) com `termos validar`, `termos padronizar` e `termos buscar`: consistência do quadro, padronização, duplicata no QT, versão entre idiomas, consulta a tesauros, aceite e adoção do termo recomendado. Use ao validar vocabulário ou consultar tesauro."
---

# Controle terminológico

Esta skill existe porque é aqui que se inventa dado sem perceber. Um modelo de
linguagem produz com facilidade um descritor plausível e inexistente, e numa revisão
sistemática isso contamina o registro e destrói a reprodutibilidade.

## 1. Visão geral: dois comandos, duas etapas

O passo é conduzido por dois comandos: `python3 -m rsl termos validar`, a etapa 1, a
listagem e a sugestão de versão nas células pendentes, e `python3 -m rsl termos buscar`, a
etapa 2. `python3 -m rsl termos padronizar` aplica ao quadro o que o Bloco 1 tem de resposta
única. A **etapa 1** é a do quadro completo: o quadro tem de estar consistente e com a
versão de cada termo nativo nos demais idiomas. A **etapa 2** é a dos vocabulários
controlados. A seção `[excluidos]` do controle terminológico declara os termos que a busca
deve excluir, fora das facetas; esses termos recebem tabela própria no arquivo de termos, só
com a identificação, a contagem e a nota, e ficam fora da consulta e da padronização
(seção 3.1).

| Etapa | Fase | O que faz | Grava? |
| --- | --- | --- | --- |
| 1 | Consistência | as regras de `protocolo validar --termos` sobre o quadro e o registro: repetição, duplicata no QT, linha esperada, domínios, sincronia, atribuição única | não |
| 1 | Padronização | recomenda a forma base de todo termo flexionado e a caixa baixa de todo termo com inicial maiúscula (fora de sigla), propõe uma forma para as que só diferem por hífen, lista a forma igual entre idiomas em linhas diferentes e aponta o plural de forma base indecidível, com os candidatos; a proposta de termo com `recusa_padronizacao` sai da listagem e entra na contagem do resumo | não; só proposta |
| 1 | Aplicação da padronização (`termos padronizar --gravar`) | sem rede, retira a repetição e a duplicata pela precedência publicada e troca o termo pela forma base e pela caixa baixa; não troca termo com recusa nem para forma já no mesmo QT e idioma (fica a decidir à mão); não aplica hífen, forma entre idiomas, célula pendente nem atribuição única; edita o quadro, regenera as STRs e sincroniza o registro (a troca só de caixa conserva a tabela; a de número põe a forma base aguardando consulta), sem adotar nem gravar aceite | só com `--gravar` |
| 1 | Completude de idiomas | célula vazia de idioma que não é o nativo, numa linha cuja célula nativa tem termo, é pendência; vale para as três linhas, inclusive "Termo livre" | não |
| 1 | STRs (relato) | depois dos blocos, a diferença por faceta entre a STR do protocolo e a gerada do quadro: termos a acrescentar, a retirar, subsumidos e duplicidades; é só relato, recomenda `expressoes gerar` para o detalhe e não muda o código de saída | não; só relato |
| 1 | Sincronização (`termos validar --gravar`) | consulta só as células pendentes de idioma e inclui o candidato mais próximo que não recrie duplicata; grava o registro sincronizado com o quadro (o termo novo entra aguardando consulta; a tabela órfã sai), recalcula `termo_recomendado`, adota com `aceite_ReT = true`, retira as duplicatas pela precedência publicada, aplica ao quadro a substituição pelo termo adotado (em caixa baixa) e a mudança para a linha esperada, e regenera as STRs divergentes mesmo sem ação sobre o quadro | só com `--gravar` |
| 2 | Busca (`termos buscar --gravar`) | consulta os termos aguardando consulta nos instrumentos `Automático`, sob a trava por subbloco (pulando os termos das ocorrências dos Blocos 1.2 a 1.4), e grava só o registro; não edita o protocolo nem imprime a listagem (para ela e para aplicar as ações: `termos validar` e `termos validar --gravar`) | só com `--gravar` |
| 2 | Outros idiomas | para cada termo consultado na execução com recomendação, e para o termo livre nativo (sinônimos nas demais línguas), candidatos nos demais idiomas, com identificador, tipo de relação, grupo sugerido e a forma em caixa baixa | não; só impressos |
| 2 | Sugestão (`termos sugerir`) | para cada célula pendente, candidatos no idioma dela a partir dos termos nativos da linha | não; só impressos |
| — | Listagem | só as pendências, por bloco de verificação (1.1, consistência estrutural: duplicados, repetição, linha, atribuição única; 1.2, completude de idiomas; 1.3, singular e plural; 1.4, caixa, hífen e forma entre idiomas; 2, sincronia do registro; 3, validação nos instrumentos), QT e termo; os blocos e subblocos aparecem sempre, o vazio com "— sem ocorrências", e o título diz se trava toda a busca ou pula o termo; cada ocorrência com a sugestão, e a do Bloco 1 com o que a corrige: o que reprova (inclusive a duplicata, o que será retirado e o que sobrevive), dessincronia, células pendentes de idioma (com a sugestão do registro e os candidatos dos instrumentos), aceites a dar, aguardando consulta, termos a adotar, ações sobre o quadro e propostas; de cada termo, só o primeiro dos termos localizados | não |

- **A trava, por subbloco.** A trava do `termos buscar --gravar` é calculada das mesmas
  ocorrências que a listagem mostra. **Travam toda a busca** o Bloco 1.1 (consistência **do
  quadro**: termo repetido na célula, duplicata no QT, termo em mais de uma linha do QT,
  atribuição única), o Bloco 2 (dessincronia do registro, inclusive a versão recém-incluída,
  que ainda não tem tabela) e a ocorrência do nível geral: nenhuma requisição é feita, o
  registro e o protocolo ficam idênticos, a saída nomeia cada ocorrência com o comando que a
  corrige e o código é REPROVADO. **Pulam só o termo** os Blocos 1.2 (célula pendente: os
  termos nativos da linha), 1.3 (singular e plural) e 1.4 (caixa, hífen; a forma entre
  idiomas, no nível do QT, não pula termo): a busca consulta e grava os demais, e o termo
  pulado fica aguardando consulta, nomeado na saída. Não travam a divergência só relatada
  (validação incompleta) nem o Bloco 3. O `termos validar --gravar`
  não é travado: consulta só as células pendentes e retira a duplicata mesmo com a etapa 1
  reprovada por duplicata; as demais reprovações continuam bloqueando a edição do protocolo.
- **O que corrige cada ocorrência do Bloco 1.** Repetição, duplicata, forma base e caixa:
  `termos padronizar --gravar`, ou a recusa no registro. Hífen e forma igual entre idiomas: a
  edição do quadro pelo ReT, ou a recusa. Célula pendente: a versão ou o marcador, com
  `termos sugerir` e `termos validar --versao`. Plural de forma base indecidível: a edição do quadro
  pelo ReT, ou a recusa. Atribuição única: a edição do quadro.
- **O quadro prioriza a caixa baixa.** A padronização recomenda a caixa baixa de todo termo
  com inicial maiúscula (conferir nome próprio), e a adoção e a substituição escrevem em
  caixa baixa, preservando sigla e palavra com maiúscula interna. O rótulo do instrumento é
  mostrado como veio, ao lado da forma em caixa baixa.
- **O quadro prioriza a forma sem flexão.** Termo flexionado (o plural) recebe a forma base
  recomendada, e o agente propõe a versão já na forma base. O plural não se escreve no
  quadro: é derivado por base, na composição de cada base (adaptador e procedimento). **O
  controle terminológico não usa a contagem de número** do arquivo de termos (`[protocolo]
  termos`): ela serve só à geração das expressões por base. Por isso, todo termo no plural
  pelas regras é apontado, mesmo com contagem declarada, e cabe ao ReT ignorar a proposta ou recusá-la no
  registro; a forma base que a regra não decide (dois candidatos) é apontada com os
  candidatos e não é trocada por `termos padronizar`. A falsa forma base que a regra produz
  (como `thesauru`, de `thesaurus` em pt) é recusada pelo ReT antes do `termos padronizar
  --gravar`. A flexão indecidível na composição e o procedimento defasado são de `documentos
  validar`, por base, e não de `termos validar`. No descritor no plural, a forma é a do instrumento: adotar a forma base
  é decisão do ReT, e ela é consultada como qualquer termo. A substituição pelo termo adotado
  que é só o plural do termo do quadro é dispensada, e a listagem o diz. A substituição pelo
  termo que já consta do mesmo QT e idioma não é proposta: o sinônimo convive com o descritor
  dele, sem duplicar o termo. Na consulta, o termo
  na forma base casa com o descritor do instrumento no plural (`tesauro` ↔ `tesauros`), só
  sem casamento pela grafia; o termo consultado antes dessa regra é apontado para reconsulta.
- **A língua nativa é o primeiro idioma do cabeçalho do quadro.** A célula pendente sai da
  trava de duas formas: com a versão incluída, ou com o marcador `—` ou `-` ("sem equivalente"),
  sozinho na célula, posto por decisão do ReT.
- **A completude é por célula.** A trava não pareia termos. Uma célula preenchida não
  garante que cada termo nativo tenha versão nela, e a listagem declara esse limite. O
  percurso termo a termo é da proposta de versão (seção 2.1).
- `termos validar` (ou `--listar`): **sem gravar**. Consulta só as células pendentes de
  idioma e imprime os candidatos; termo já no quadro, termo congelado e célula preenchida não
  são consultados. É o que se roda para ler o estado e decidir.
- `termos validar --gravar`: consulta só as células pendentes e inclui o candidato mais
  próximo que não recrie duplicata; sincroniza o registro, recalcula `termo_recomendado`,
  adota com `aceite_ReT = true`, retira as duplicatas, aplica as ações ao quadro e regenera
  as STRs divergentes, mesmo sem ação no quadro; e lista ao fim. É o que corrige a
  dessincronia e o que grava a STR do quadro.
  Quadro alterado (por `--gravar` ou à mão) sem regenerar as bases reprova em `protocolo
  validar`: o passo seguinte é `buscas gerar --gravar` e `buscas validar`, nessa ordem.
- `termos padronizar`: **sem gravar**, imprime as trocas e retiradas que faria e as que
  ficam a decidir à mão, e a listagem; nenhuma requisição. Com `--gravar`, aplica-as ao
  quadro, regenera as STRs e sincroniza o registro, sem rede.
- `termos buscar` (sem opção): **o plano do `--gravar`**, sem rede e sem gravar — o que
  trava toda a busca, os termos que seriam consultados, com os instrumentos, e os que seriam
  pulados. Não repete a listagem de `termos validar`; sai com REPROVADO quando o `--gravar`
  seria travado.
- `termos buscar --gravar`: sem ocorrência que trave toda a busca, consulta o que falta,
  menos os termos pulados, e grava o
  registro; as ações sobre o quadro ficam para `termos validar --gravar`. A lista inteira de
  termos localizados de cada termo está no registro; a listagem mostra só o primeiro.
- `termos sugerir`: candidatos dos instrumentos para as células pendentes. **Não
  grava nada** e não depende da etapa 1.
- `termos validar --versao --faceta F --idioma I --termo T...`: conferência efêmera dos candidatos a
  versão (seção 2.1). **Não grava nada**, não depende da etapa 1 e não aceita `--gravar`
  nem `--listar`.
- **Sugestões só de fonte verificável.** A célula pendente recebe a sugestão do registro (a
  tabela órfã da mesma faceta e idioma, que sai no próximo `--gravar`) e a do `termos sugerir`.
  Nenhuma sugestão do script é inventada; a do agente (seção 2.1) é inferência e se declara
  assim.

O código de saída da listagem é o da consistência, como em `protocolo validar`. A
padronização e os outros idiomas nunca o mudam; a proposta de padronização sem recusa faz o
`termos buscar --gravar` pular o termo, e só a consistência estrutural e a dessincronia o
travam por inteiro, com REPROVADO.

## 2. A ordem de trabalho

1. **Listar** (`termos validar`) e ler o que reprova (inclusive a duplicata), as células
   pendentes de idioma e os candidatos dos instrumentos, os aceites pendentes e, na seção das
   STRs, a diferença entre a STR do protocolo e a gerada do quadro.
2. **Padronizar** (`termos padronizar`, depois `termos padronizar --gravar`), se o Bloco 1
   aponta repetição, duplicata, forma base ou caixa. Antes, o ReT recusa no registro
   (`recusa_padronizacao`, com o motivo) o que não deve mudar, como o nome próprio; a troca
   que resultaria em forma já no QT fica a decidir à mão. Hífen, forma igual entre idiomas e
   forma base indecidível são decisão do ReT sobre o quadro. A falsa forma base da regra
   (`thesauru`) se recusa antes do `--gravar`, porque ele a aplicaria.
3. **Sincronizar** (`termos validar --gravar`), se a listagem aponta dessincronia, duplicata,
   célula pendente com candidato seguro ou STR divergente. Antes, incluir no quadro, com
   autorização, a tabela órfã sugerida que for adotada, para não perder a consulta. A
   duplicata que resta é retirada pela precedência publicada (linha antes de idioma), mesmo
   com a etapa 1 reprovada só por ela.
4. **Completar o quadro (etapa 1).** Para cada célula pendente, ler as sugestões da
   listagem e do `termos sugerir`; o agente propõe a versão (seção 2.1) e confere os
   candidatos com `termos validar --versao`. O ReT decide: inclui a versão, ou põe
   o marcador `—` (ou `-`) quando não há equivalente. O agente edita o quadro só com autorização
   expressa do pesquisador, e cada alteração do quadro é emenda registrada pela skill
   `registrar-decisao`.
5. **Decidir**, o pesquisador (ReT), com a Validação Temática:
   - `aceite_ReT = true` ou `false` na tabela de cada termo consultado com recomendação; no
     termo **só com sugestões** (consultado, sem recomendação, com itens em
     `termos_localizados`) o aceite é opcional: `true` adota a sugestão mais próxima; `false`
     ou ausente mantêm o termo, sem pendência;
   - `termo_adotado`, quando a forma aceita difere da do quadro;
   - a edição que o comando não faz: incluir candidato de outro idioma, retirar termo, e as
     ações listadas como "a decidir à mão" (termo adotado que já consta do quadro, linha
     do termo com aceite `false`). O agente edita o quadro só com autorização expressa do
     pesquisador.
6. **Buscar e aplicar** (`termos buscar --gravar`, depois `termos validar --gravar`): sem
   ocorrência nos Blocos 1.1 e 2, o primeiro consulta os termos novos, inclusive as versões
   recém-incluídas, e grava o registro; depois dos aceites, o segundo aplica ao quadro a
   substituição pelo termo adotado (com a tabela transferida ao termo adotado) e a mudança
   para a linha esperada, e regenera as STRs divergentes, mesmo sem ação no quadro. O
   protocolo é relido antes de gravar: editado durante a execução, não é gravado. **Cada
   aplicação é emenda de busca** (quadro → STR → expressões → procedimentos → execução →
   recuperação das sementes): conferir com `projeto mostrar --dependencias` e registrar pela skill `registrar-decisao`.
7. **Listar** de novo e conferir que nada reprova.

### 2.1 A versão nos demais idiomas

A versão é o termo que designa **o mesmo conceito** na outra língua, e não a tradução
palavra a palavra. Nenhum instrumento declarado liga a língua nativa aos demais idiomas pelo
conceito, e por isso a proposta é do agente. A conferência pela forma é do script.

- **Partir do conceito definido no protocolo, e não da palavra.** Ler a questão, a faceta e
  as observações do QT, e perguntar que termo a literatura da outra língua usa para esse
  conceito. Percorrer termo a termo: a célula preenchida não garante a versão de cada termo.
- **Propor na forma base**, sem flexão; `termos validar --versao` recomenda a forma base do candidato
  flexionado.
- **Declarar o grau de equivalência** de cada proposta: exata, parcial (mais ampla, mais
  estreita ou com outro recorte, dizendo qual) ou sem equivalente.
- **Conferir com `termos validar --versao`.** Ele consulta os candidatos nos instrumentos `Automático` da
  faceta no idioma-alvo, com as regras da busca (ordem da tabela, parada no primeiro
  descritor, pré-checagem, interrupção por fonte externa), e imprime o instrumento, o termo
  encontrado e a linha sugerida: descritor sugere "Descritores correspondentes", e entrada
  não preferida sugere "Termos sinônimos ou relacionados". Sem casamento exato, não sugere
  linha: as sugestões por prefixo são só informação, e a ausência é da consulta, não do
  conceito. Sem instrumento `Automático` no idioma, a validação é manual.
- **Nunca propor termo para "Termo livre".** É linha de inteira responsabilidade do ReT, em
  qualquer idioma, e nem a skill nem `termos validar --versao` a sugerem.
- **O marcador `—` (ou `-`) só com autorização do ReT.** Ele declara que não há equivalente; não é
  termo, não entra na STR, no registro nem na padronização. O agente não o põe para "liberar"
  a trava.
- **A autoridade não atravessa a língua.** O descritor confirmado na língua nativa não
  autoriza a versão; ela se valida no instrumento que cobre o idioma-alvo e, depois de
  incluída, é consultada no `--gravar` como qualquer termo.
- **A proposta é inferência**, apresentada assim na conversa, e não é gravada. Nada entra no
  quadro sem o pesquisador.

## 3. O registro por termo

O resultado da consulta e a decisão do pesquisador ficam no mesmo arquivo (`[protocolo]
termos`), com **uma tabela `[[termos]]` por termo do quadro**, identificada por `faceta`, `idioma` e
`termo` (na grafia do quadro). A mesma forma em dois idiomas são duas tabelas.

- **Campos da consulta**: escritos pelo script; só no termo interrompido por fonte externa o
  pesquisador os preenche, com `origem_da_consulta = "manual"`. A reconsulta os apaga e
  preserva a decisão.
- **Campos da decisão e da contagem de número**: do pesquisador. `termos validar --gravar` só acrescenta a tabela do termo novo, retira a do
  termo que saiu do quadro, regrava as linhas da consulta e insere `termo_adotado = ""` em
  todo termo consultado; o resto do arquivo, comentários inclusive, não se reescreve.

| Campo | Natureza | Quem escreve | O que é |
| --- | --- | --- | --- |
| `consultado_em` | consulta | script | data da consulta; marca o termo como congelado |
| `origem_da_consulta` | consulta | script (`"automática"`); pesquisador (`"manual"`, só no termo interrompido) | de onde veio a consulta: `"automática"`, `"manual"` ou ausente; presente sem `consultado_em` reprova |
| `termos_localizados` | consulta | script | lista de termos com o instrumento entre parênteses, na forma do instrumento, `["Teaching methods (unesco)"]`; com recomendação, o recomendado primeiro; sem nada devolvido, `["sem sugestões"]` |
| `termo_recomendado` | consulta | script | o rótulo do primeiro de `termos_localizados` quando há recomendação; sem recomendação, o mais próximo de `termo` pela grafia; gravado na forma base (quando as regras de flexão a decidem, sem a contagem do arquivo de termos) e em caixa baixa, preservando sigla e maiúscula interna (`Teaching methods` → `teaching method`); em `["sem sugestões"]`, o próprio `termo` |
| `classificacao_recomendada` | consulta | script | sempre gravado no termo consultado: `descritor`, `sinônimo`, `sugestão` (só itens por prefixo em `termos_localizados`) ou `sem sugestões` (nada devolvido); nunca "termo livre". `sugestão` e `sem sugestões` não impõem linha. Valor incoerente com `termos_localizados` reprova na leitura; campo ausente é derivado e gravado pelo `--gravar` |
| `recusa_padronizacao` | decisão | pesquisador | o motivo da recusa da padronização do termo (texto); as propostas em que o termo figura saem da listagem e não são aplicadas |
| `termo_adotado` | decisão | pesquisador | a forma aceita, se diferente |
| `aceite_ReT` | decisão | pesquisador | `true`, `false`, vazio ou ausente (sem decisão); o `--gravar` põe o vazio no termo consultado que aguarda aceite; no termo consultado sem sugestões vale `true` sem se gravar |
| `equivale` | decisão | pesquisador | lista dos termos equivalentes noutro idioma, `["teaching method (en)"]`: cada um é termo do quadro, da mesma faceta e de outro idioma, ou reprova; não precisa ser recíproca |
| `nota_escopo` | decisão | pesquisador | nota de escopo do termo (texto) |
| `contagem`, `formas`, `origem` | decisão | pesquisador | contagem de número do termo: `irregular` (com as `formas` do plural), `nao_contavel` (sem `formas`) ou `vetada` (com a forma que não se usa); `origem` diz de onde vem a decisão |

**Onde declarar a contagem.** A geração das expressões decide o plural na precedência termo →
palavra principal → regra do idioma. A contagem do termo vai na tabela `[[termos]]` dele; a da
palavra principal de uma locução (em `en`, a última palavra; em `pt` e `es`, a primeira), numa
tabela `[[palavras]]` (`idioma`, `palavra`, `contagem`, `formas`, `origem`), que vale para toda
locução com aquela palavra. `protocolo validar --termos` relata, sem reprovar, a contagem por termo
igual à da palavra (redundante) e a palavra candidata (várias locuções com a mesma palavra e a
mesma contagem por termo). A flexão que nenhuma das três decide reprova a base. A escolha por
base (`reducao`, `subconjuntos`) também se declara na tabela do termo, mas não é contagem: skill
`adaptar-base`. Não há forma da base fora do quadro.

- **Sincronizados com o quadro por construção.** O `--gravar` grava os dois arquivos a partir
  do quadro, tudo ou nada: termo novo ganha tabela aguardando consulta; tabela de termo
  retirado sai, com a decisão que tivesse, sem histórico. Arquivo em disco dessincronizado
  reprova em `protocolo validar --termos` e na fase 1, nomeando os termos ausentes e excedentes e o
  arquivo.
- **Tabela só com a identificação é termo aguardando consulta.**
- **Congelamento.** Termo com `consultado_em` não é consultado de novo, com ou sem parecer.
  Para reconsultar, o pesquisador apaga `consultado_em`, `origem_da_consulta`, `classificacao_recomendada`,
  `termos_localizados` e `termo_recomendado` da tabela. A mudança da tabela de
  instrumentos não reabre termo: o congelado com resultado (recomendado ou sugerido) de
  instrumento que deixou de ser planejado é apontado na listagem. A mudança de `Caminho` de
  um instrumento que continua planejado e o acréscimo de instrumento a uma faceta não são
  detectáveis, porque o registro não guarda a URL nem os instrumentos planejados na consulta;
  a listagem declara o limite. Para consultar um termo no instrumento novo, apagar os campos
  do script da tabela.
- **A evidência vale até o parecer.** A resposta bruta da consulta não é versionada; o
  registro guarda instrumento, termo encontrado e data. Reconferir a evidência é
  reconsultar o termo.
- Campo desconhecido, chave repetida e valor fora do domínio reprovam a leitura com DADOS. A regravação normaliza o arquivo e
  descarta comentários escritos à mão.

### 3.1 Termos excluídos

O termo que a busca deve excluir se declara em `[excluidos]` do arquivo de controle
terminológico (`[protocolo] controle_terminologico`), fora de `[[quadros]]`, com uma lista
opcional por idioma do quadro (`pt`, `en`, `es`). O termo segue a forma dos demais — forma
base, caixa baixa, uma única vez por idioma — e não pode constar de faceta no mesmo idioma;
idioma fora do quadro, chave desconhecida, repetição ou sobreposição com faceta reprovam a
leitura com PROTOCOLO_ILEGIVEL.

- **Registro.** Em `[protocolo] termos` o termo excluído tem uma tabela `[[termos]]` própria,
  com `faceta = "excluidos"`, `idioma`, `termo`, só os campos de contagem (`contagem`,
  `formas`, `origem`) e `nota_escopo`. Campo fora dessa lista (consulta, decisão, `equivale`,
  `reducao`, `subconjuntos`) reprova a leitura. A sincronização por
  `termos validar --gravar` cria e retira a tabela como as dos demais termos, sem consulta.
- **Flexão de número.** A contagem do termo excluído segue a precedência termo → palavra
  principal → regra do idioma, como as demais, e produz o plural da `STRX`.
- **Sem consulta nem padronização.** `termos validar`, `termos padronizar` e `termos buscar`
  não consultam instrumento, não propõem padronização, não sugerem versão noutro idioma, não
  apontam duplicata e não pedem aceite para o termo excluído; a listagem os mostra à parte,
  por idioma, sem estado de consulta. O único efeito desses comandos sobre ele é a
  sincronização da tabela.
- **Destino na busca.** O termo excluído compõe a STR de exclusão (`id = "STRX"`,
  `faceta = "excluidos"`), gerada e conferida como as demais STRs por `expressoes gerar` e
  `protocolo validar --expressoes`, e entra implicitamente em toda expressão como
  `AND NOT (STRX)` (`elaborar-expressoes-de-busca`).

## 4. Os instrumentos e a busca

- **Os instrumentos de cada faceta são os que o protocolo declara** na tabela da seção
  "Instrumentos para controle terminológico" (coluna `FCTs`), com sigla, modo, caminho e
  idiomas na mesma linha (forma em `python3 -m rsl projeto mostrar --gramatica`). Cada termo é
  planejado para cada instrumento da sua faceta que cubra o seu idioma. O que não está na
  tabela não é instrumento.
- **`Caminho` é o endereço do serviço consultado.** Admite o marcador `{idioma}`, trocado
  por cada idioma da coluna `Idiomas`; outro marcador reprova a leitura.
- **Instrumento `Automático`** é consultado por um único cliente do serviço TemaTres
  (`services.php`), no endereço resolvido, qualquer que seja a sigla.
- **Instrumento `Manual`** gera pendência de validação manual, mostrada na listagem (para o
  termo ainda sem aceite) e em
  `projeto mostrar --pendencias`; não é consultado. O pesquisador pode preencher à mão os campos do
  script com o resultado da consulta manual. Pendente não é "não encontrado".
- **Precedência.** Os instrumentos `Automático` do termo são consultados **na ordem da
  tabela**, e a busca **para no primeiro que devolve o termo como descritor** (casamento
  exato com o rótulo preferido, sem distinção de caixa e de espaços). Casamento exato com
  entrada **não preferida** é sinônimo (USE/UP): guarda-se o primeiro e a busca continua,
  porque um instrumento seguinte pode ter o descritor. Sem descritor em nenhum, todos são
  consultados e `termos_localizados` lista o que todos devolveram; da entrada não preferida,
  sugere-se o preferido a que ela remete.
- **Sem casamento exato**, o termo inteiro vai à consulta por prefixo (`suggestDetails`),
  que devolve os termos do instrumento em que **alguma palavra começa** pelo termo. Um item
  ou vários, todos vão para `termos_localizados`, do mais ao menos semelhante ao termo
  buscado (semelhança de grafia, não de sentido), e o campo `classificacao_recomendada` fica `sugestão`; **a similaridade nunca gera recomendação de linha** e o cliente não escolhe
  entre os itens: a escolha é do ReT, que pode registrá-la em `termo_adotado`.
- **A forma não se infere.** Casamento exato sem a forma informada pelo serviço (preferido
  ou não preferido) não gera recomendação: o rótulo vai para `termos_localizados`.
- **Adoção do termo recomendado.** Com `aceite_ReT = true` e `termo_adotado` vazio, o
  `--gravar` adota o `termo_recomendado` (sem o instrumento, na forma base e em caixa baixa), haja ou não recomendação, quando
  a forma dele difere da do termo pela normalização; a listagem anuncia antes o que será
  adotado, e `termo_adotado` já preenchido não é sobrescrito. O termo adotado diferente do
  termo do quadro é aplicado ao quadro pelo `--gravar`, salvo se já constar dele.
- **Sem sugestões.** Termo consultado em que nenhum instrumento devolveu nada fica com
  `termos_localizados = ["sem sugestões"]`, `classificacao_recomendada = "sem sugestões"` e recebe `aceite_ReT = true` do script, sem
  sobrescrever aceite já dado. `true` sem recomendação não impõe linha.
- **Só com sugestões.** Termo consultado com itens em `termos_localizados` e `classificacao_recomendada = "sugestão"` (sem recomendação)
  não tem o que aceitar: não conta como sem aceite (não impede a validação completa nem
  figura entre os aceites a dar) e não é relatado pela linha, qualquer que seja o aceite.
  Nada se adota sem o `true` do ReT.
- **Pré-checagem.** Antes da primeira consulta a cada endereço, o `--gravar` pede os
  metadados do vocabulário; falha ali interrompe antes de qualquer termo daquele endereço.
- **Uma requisição por vez, com pausa.** A pausa entre requisições ao TemaTres vem de
  `[termos] pausa` do `config.toml`, em segundos (padrão 1,0 s; `0` desliga); aumentá-la
  reduz a taxa, sem mudar a regra de uma por vez. Erro de rede, HTTP 403, 429 ou 5xx,
  verificação anti-robô ou resposta fora do formato interrompem na hora, com FONTE_EXTERNA,
  sem nova tentativa, sem outro endereço. Única exceção: o erro de rede transitório
  (conexão reiniciada, leitura incompleta, EOF do TLS, tempo esgotado) tem até
  `[termos] novas_tentativas` novas tentativas da mesma requisição (teto 2), com espera
  crescente a partir de `[termos] espera_nova_tentativa`, avisadas na saída; esgotadas, a
  interrupção é a mesma. O que já foi consultado fica gravado; o termo
  interrompido fica aguardando consulta, sem resultado parcial. Retomar é decisão do
  pesquisador e é natural: só os pendentes são consultados.

## 5. A distinção que a regra preserva

> Um termo **pode** ser usado na estratégia de busca sem validação terminológica — a
> busca não depende de autoridade. E **não pode** ser apresentado como descritor
> autorizado sem o registro da consulta que o confirmou e o aceite do ReT.

### 5.1 A linha do termo é híbrida

A linha esperada resulta da recomendação **e** do aceite:

- `true` + `descritor` → "Descritores correspondentes";
- `true` + `sinônimo` → "Termos sinônimos ou relacionados";
- `false`, aceite ausente ou `classificacao_recomendada` `sugestão` ou `sem sugestões` → nenhuma linha imposta: a linha fica a
  decidir pelo ReT.

Só "Descritores correspondentes" afirma autoridade e, por isso, só ela é estrita: termo
nela sem `true` + `descritor` reprova, e termo com `true` + `descritor` fora dela também — mas
**só com a validação completa**, quando todo termo do quadro tem aceite. Enquanto a tabela
está em validação (aceites, termos adotados, inclusão dos termos das outras línguas a
partir da coluna pt), a divergência é relatada, e `termos validar` mostra no topo quantos
termos faltam.
"Termo livre" e "Termos sinônimos ou relacionados" são declarações editoriais de
proveniência, e a divergência é **relatada**, não reprovada.
O termo com `aceite_ReT = true` e **sem recomendação** não é relatado: o aceite do ReT decide
a posição, e não há o que resolver. `termos validar` traz, depois dos blocos, a seção
"RELATO DA CLASSIFICAÇÃO (não reprova)", sempre presente ("— sem ocorrências" quando vazia),
com as mesmas divergências de `protocolo validar`, e termina com a orientação: editar a
linha do termo no quadro ou registrar a decisão do ReT, e rodar `termos validar --gravar`.
Cada bloco de relatos e de problemas de `protocolo validar` também termina com orientação
(arquivo e comando), uma por tipo de achado; a medida não ganha orientação.

- **USE/UP é o mesmo conceito com outro rótulo**; recomenda "Termos sinônimos ou
  relacionados".
- **TR é conceito relacionado, não sinônimo**; na fase de outros idiomas, sugere a mesma
  linha, e a decisão de incluí-lo é do ReT.
- **TG e TE são conceitos hierarquicamente vizinhos**, não equivalentes: aparecem como
  candidatos, sem grupo sugerido.
- **"Termo livre" é reservado ao ReT.** A ferramenta não o recomenda, e o termo sem
  aceite não tem linha imposta: ausência de decisão não é decisão de termo livre.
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
- **Interrupção por fonte externa.** Quando `termos buscar --gravar` é interrompido, ele grava
  em `tmp/consulta_manual_termos_<AAAAMMDD-HHMMSS>.md` um manifesto passivo: a requisição
  interrompida primeiro e as restantes na ordem do quadro e da tabela de instrumentos, com
  termo, faceta, idioma, instrumento, tarefa e URL. O arquivo não faz requisição, não tenta de
  novo e não abre navegador; com causa HTTP 403, HTTP 429 ou captcha, a execução manual só
  ocorre depois de cessada a restrição. O termo interrompido fica aguardando consulta: o
  pesquisador pode preencher à mão os campos do script com o resultado da consulta no
  navegador, respeitando os mesmos domínios e regras de cálculo da consulta automática, e
  gravar `origem_da_consulta = "manual"`. A tabela com `consultado_em` fica congelada e o
  `termos buscar --gravar` seguinte não a reconsulta; para reconsultar, apagar também
  `origem_da_consulta`.
- **A padronização é proposta até o `termos padronizar --gravar`.** A forma base vem só das
  regras de flexão; a contagem do arquivo de termos não entra. Onde a regra dá mais de um candidato, o
  termo é apontado com eles; onde ela não se aplica (termo com conjunção), não é relatado por
  número. A regra não reconhece palavra estrangeira nem nome próprio, e a heurística de caixa
  não reconhece nome próprio: o ReT os protege com `recusa_padronizacao`.

Estado corrente: ler em `termos validar` e em `python3 -m rsl projeto mostrar --pendencias`; não
presumir que a validação foi executada.

## 7. Ao concluir

Termo que passe a descritor muda o que se pode **afirmar**, não necessariamente o que a
busca recupera. Se a forma autorizada diferir da usada e for incorporada ao quadro, a
alteração é **de busca**: regenerar as STRs (`termos validar --gravar`) e julgar a STR pelos
onze critérios (`gerar-strings-de-busca`, subordinada a esta skill), depois reexecutar e
refazer a medição da recuperação das sementes. Declarar o alcance na mensagem do commit —
`registrar-decisao`.

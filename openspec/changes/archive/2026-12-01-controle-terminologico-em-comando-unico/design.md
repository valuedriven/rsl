# Design

## Context

Ver proposal.md (Why). Estado de partida, no código:

- `src/rsl/termos/validacao.py` reúne cinco comandos (`cmd_sonda`, `cmd_exportar`,
  `cmd_validar`, `cmd_importar`, `cmd_recomendar`). A reconstrução dos registros
  (`carrega`) trabalha por chave termo × instrumento e reabre linhas por endereço e por
  similaridade ausente.
- `src/rsl/termos/registro.py` lê e grava dois arquivos: decisões em TOML e resultado técnico
  em JSON, com `evidencia` embutida.
- `src/rsl/coerencia.py` calcula a linha esperada pela `decisao_ReT`
  (`problemas_classificacao`, `relatos_classificacao`) e faz a conferência lexical entre
  idiomas (`relatos_estruturais`).
- `src/rsl/termos/tematres.py` é o cliente TemaTres. A consulta (busca exata,
  `suggestDetails`, relações, uma requisição por vez, interrupção por fonte externa) **não
  muda** nesta change.
- `src/rsl/flexao.py` tem as regras e exceções de número usadas na geração das STRs.

Restrições: AGENTS.md §9 (uma requisição por vez, sem nova tentativa, parada imediata) e o
registro de decisões só arquitetural.

## Goals / Non-Goals

**Goals:**

- um comando que conduz o passo inteiro e cuja listagem não acessa a rede;
- registro legível pelo pesquisador, uma tabela por termo, sincronizado com o quadro por
  construção;
- consultar cada termo uma vez, e só o que falta.

**Non-Goals:**

- mudar o cliente TemaTres ou as regras de consulta;
- gravar candidatos de outros idiomas;
- incluir ou retirar termo do quadro a partir do comando (a substituição pelo termo adotado e
  a mudança de linha passaram a ser feitas pelo `--gravar`: D12);
- reprovar a padronização (ela é só proposta).

## Decisions

### D1. Uma função por fase, com uma orquestração fina

`termos validar` chama, em ordem, as funções de cada fase:

```
 quadro + registro (lido)
        |
        v
 sincroniza(quadro, registro) --> registro em memória (tabelas do quadro, campos preservados)
        |
        +--> fase 1  consistencia(d, registro)     reusa coerencia.py
        +--> fase 2  padronizacao(d, flexao)       sem rede
        |
        +--> [--gravar] precheca endereços --> fase 4 consulta(pendentes) --> fase 3 outros idiomas
        |                                                  |
        |                                                  v
        |                                       grava registro (atômico, a cada N termos)
        v
 fase 6  listagem(d, registro, achados)
```

As fases 1 e 2 devolvem achados e não imprimem. A listagem é a única que imprime. Assim a
listagem sem rede e a com `--gravar` têm a mesma forma.

Revisão de 2026-12-01, por decisão do pesquisador: a listagem mostra só as pendências (o que
reprova, pareceres a dar, aguardando consulta, validação manual, congelados em instrumento
retirado, termos a adotar, ações sobre o quadro, padronização e, no `--gravar`, outros
idiomas), com uma linha de resumo e, de cada termo, só o primeiro dos termos recomendados e a
contagem dos demais. A listagem por CT de todos os termos saiu; o limite da mudança de
`Caminho` passou para a ajuda do comando.

A conferência da fase 1 chama as mesmas funções que `documentos conferir`: há uma só fonte
das regras. A alternativa de reimplementar a conferência no comando foi descartada, porque
geraria duas regras que divergem com o tempo.

### D2. Registro: um TOML, `[[termos]]`, chave (faceta, idioma, termo normalizado)

Campos e quem os escreve:

| Campo | Quem escreve | Observação |
| --- | --- | --- |
| `faceta`, `idioma`, `termo` | script, do quadro | chave; `termo` na grafia do quadro |
| `consultado_em` | script | marcador de congelamento |
| `recomendacao` | script | `descritor`, `sinônimo` ou vazio |
| `termos_recomendados` | script | lista de termos, cada um com o instrumento entre parênteses; com recomendação, o recomendado primeiro; sem nada devolvido, `["sem sugestões"]` |
| `parecer_ReT` | pesquisador (e script, só `ok` no termo sem sugestões) | `ok`, `não` ou vazio |
| `termo_adotado` | pesquisador | forma aceita, se diferente |

`termos_recomendados` é um vetor de strings TOML numa linha, como
`termos_recomendados = ["Teaching method innovations (unesco)", "Teaching methods (unesco)"]`.
Da entrada não preferida, sugere-se o preferido a que ela remete. O instrumento do termo
recomendado é o do primeiro item.

Revisão de 2026-11-30, por decisão do pesquisador: os campos `instrumento`,
`termo_encontrado` e `encontrados` deram lugar a `termos_recomendados`. O instrumento continua
registrado, dentro de cada termo (opção escolhida para manter a origem da sugestão). Saem do
registro o identificador do conceito, a entrada não preferida que casou e a contagem
declarada pelo serviço. O termo consultado sem sugestões recebe `parecer_ReT = "ok"` do
script, sem sobrescrever parecer já dado; como `ok` sem recomendação não impõe linha, isso
não muda a classificação do quadro.

A regravação normaliza o arquivo, como hoje. Na tabela de termo consultado, `parecer_ReT` e `termo_adotado` são sempre escritos, vazios quando não preenchidos, para que o pesquisador os encontre no arquivo; a tabela do termo aguardando consulta fica só com a identificação. O cabeçalho diz quais campos o pesquisador
edita e que comentários escritos à mão são descartados.

Foi preferida a lista de strings às subtabelas por instrumento: subtabelas são mais
estruturadas, mas ficam piores de ler e editar à mão, e os itens servem à decisão do ReT.

Revisão de 2026-11-30, por decisão do pesquisador: `termos_sugeridos` passou a
`termos_recomendados`, gravado antes de `recomendacao`. Fora o termo recomendado, que fica em
primeiro, a lista vai do mais ao menos semelhante ao termo buscado, pela grafia
(`difflib.SequenceMatcher` sobre as formas sem caixa e sem acento; medida lexical, não
semântica). Com parecer `ok`, lista de termos e `termo_adotado` vazio, o `--gravar` adota o
primeiro termo da lista; a listagem sem `--gravar` anuncia o que será adotado. O termo
adotado diferente do termo do quadro vira ação pendente de substituição no quadro.

Revisão de 2026-11-30 (verificação), por decisão do pesquisador: a adoção exige recomendação
(`descritor` ou `sinônimo`) e forma recomendada diferente da do termo pela normalização. Sem
recomendação, a lista é só de sugestões por similaridade, e o `ok` não escolhe nenhuma (a
adoção de `taxonomias` para `taxonomia`, ou de `ontologias` para `ontologia`, que já está no
quadro, seria uma escolha que o pesquisador não fez); a forma igual (`ontology` → `Ontology`)
não gera ação e só poluiria o campo. A regra do requisito "Termo adotado é ato do
pesquisador" passa a ressalvar essa adoção.

### D3. Sincronização por construção

O registro em memória é **sempre** gerado das chaves do quadro: para cada termo do quadro,
a tabela lida com a mesma chave, ou uma tabela nova. Tabela sem termo no quadro não é
copiada. O `--gravar` grava só esse conjunto, portanto o arquivo gravado nunca tem termo a
mais nem a menos.

A conferência (`documentos conferir`) reprova o arquivo **em disco** dessincronizado. Isso
pega a edição do quadro sem `--gravar`, sem mudar o que a gravação garante.

### D4. Precedência e parada

Para cada termo pendente, os instrumentos `Automático` planejados vêm em ordem da tabela de
instrumentos do protocolo, e para cada um roda a consulta atual do cliente:

1. casamento exato com preferido: `recomendacao = descritor`; **para**;
2. casamento exato com não preferido: guarda o sinônimo (o primeiro, na ordem) e continua,
   porque um instrumento seguinte pode ter descritor;
3. sem casamento exato: `suggestDetails`; os itens vão para `termos_recomendados`; continua.

Se a busca terminar sem descritor, `termos_recomendados` lista o que **todos** os instrumentos
devolveram, inclusive o preferido do casamento por não preferido. Havendo sinônimo guardado,
a tabela recebe `recomendacao = sinônimo`, e o preferido dele vem primeiro. Sem sinônimo, a
recomendação fica vazia.

O sinônimo não para a busca porque a regra do pesquisador fala em descritor ("para no
primeiro que encontrar como descritor").

### D5. Congelamento

Termo com `consultado_em` não entra na lista de pendentes. O termo interrompido por
FONTE_EXTERNA não recebe `consultado_em`; os resultados parciais dele, de instrumentos já
consultados, são descartados, e o termo volta inteiro na execução seguinte. Isso mantém
cada termo coerente com a regra de precedência.

A listagem relata o termo congelado cujo instrumento recomendado (o do primeiro termo
sugerido) deixou de ser planejado para a faceta
e o idioma dele, ou cujos instrumentos planejados mudaram desde a consulta. Ela não o
reabre.

Como o registro não guarda a URL, a mudança de `Caminho` de um instrumento que continua
planejado não é detectável. A listagem declara esse limite numa linha.

Revisão de 2026-11-30 (verificação): o relato cobre qualquer instrumento presente em
`termos_recomendados` (recomendado ou sugerido) que deixou de ser planejado, e não só o do
termo recomendado. O acréscimo de instrumento a uma faceta não é detectável, porque o registro
não guarda os instrumentos planejados na consulta; o limite declarado na listagem passa a
nomeá-lo, com a reconsulta (apagar os campos do script) como via para consultar o
instrumento novo.

### D6. Linha esperada e conferência

`linhas_esperadas` passa a ler `recomendacao` e `parecer_ReT` da tabela do termo (spec,
requisito "Linha do termo resulta da decisão do ReT"). A parte estrita (Descritores
correspondentes, nos dois sentidos) e a editorial (relatada) ficam como estão, mudando só a
origem.

Revisão de 2026-11-30, por decisão do pesquisador: a cobrança estrita só reprova com a
**validação completa**, isto é, com registro e com parecer em todo termo do quadro. Antes
disso, a divergência é relatada em `documentos conferir` e listada como relatada na fase 1 de
`termos validar`, que mostra no topo quantos termos faltam. As ações pendentes (mover de
linha, termo adotado) não entram na condição: se entrassem, a divergência estrita seria ela
mesma uma ação pendente, e a cobrança nunca reprovaria. A base sintética do autoteste (D11)
é, por isso, uma validação completa.

### D7. Padronização (fase 2)

Por CT e idioma, sobre todas as linhas do quadro:

- **caixa**: termo com maiúscula fora de sigla ou nome próprio, quando os demais estão em
  minúsculas;
- **hífen**: duas formas que só diferem por hífen ou espaço, normalizadas;
- **número**: termo cujo singular, pelas regras e exceções de `flexao.py` (inversão de
  `plural_por_regra` com as exceções), difere do termo, num CT e idioma em que a maioria
  está no singular. Quando a inversão é ambígua (mais de um singular possível, ou palavra
  não contável), o termo não é relatado.

A forma proposta é a mais frequente no CT e idioma. A fase também lista a forma igual entre
idiomas em linhas diferentes, que hoje sai em `relatos_estruturais`, para que o pesquisador
veja numa saída só.

### D8. Outros idiomas (fase 3)

A fase reaproveita a lógica de `recomendar` (relações do termo de origem e busca no
instrumento do idioma-alvo), aplicada a cada termo **consultado nesta execução** com
recomendação, para cada outro idioma do quadro. A saída é impressa e não gravada.

O custo são requisições adicionais, uma por vez e com pausa, só para os termos novos. Um
termo congelado não gera proposta de novo. Para revê-la, o pesquisador pede a reconsulta do
termo (D5).

### D9. Interface

- `termos validar [--gravar] [--listar]`. Sem opção, equivale a `--listar`. `--gravar`
  implica a aplicação das ações sobre o quadro (D12) e a listagem ao fim.
- Saem `--faceta` e `SIGLA`. A retomada depois de FONTE_EXTERNA é natural: só os
  pendentes são consultados.
- `termos sondar`, `exportar`, `importar` e `recomendar` saem do parser. O argparse já
  termina com USO para subcomando inexistente. O autoteste `nomes_antigos` ganha os quatro.
- O código de saída da listagem segue `documentos conferir`: REPROVADO quando a fase 1
  reprova, OK caso contrário. Padronização e outros idiomas nunca mudam o código.

### D10. Configuração

`[dados] consulta_terminologica` entra no rol de chaves retiradas (CONFIGURACAO, com
mensagem). `[dados] validacao` continua com o mesmo caminho. `dados conferir` (pasta
fechada) passa a reprovar o JSON que sobrar, o que obriga a retirada depois da migração.

### D11. Base sintética do autoteste

`projeto autoteste` só roda sobre um documento que `documentos conferir` aprova. Com os
pareceres descartados, o projeto real reprova até o ReT dar os pareceres, e o autoteste não
rodaria. Decisão do pesquisador (2026-11-30): o autoteste passa a rodar sobre o documento
corrente com um **registro da validação sintético**, gerado do quadro e coerente com a
classificação dele (`ok` + `descritor` para os termos em "Descritores correspondentes",
`ok` + `sinônimo` para os de "Termos sinônimos ou relacionados", os demais aguardando
consulta). Só a base do autoteste muda: nenhuma regra de conferência é afrouxada, e
`documentos conferir` continua conferindo o registro real.

### D12. O `--gravar` aplica as ações sobre o quadro

Revisão de 2026-12-01, por decisão do pesquisador. Depois da consulta e da gravação do
registro, o `--gravar` aplica ao quadro do protocolo (`termos/quadro.py`):

1. a substituição pelo `termo_adotado`, na mesma posição da célula; a tabela do registro é
   transferida ao termo adotado (consulta, recomendação e parecer mantidos, `termo_adotado`
   esvaziado), e o termo não volta a ser consultado;
2. a mudança para a linha esperada, calculada já sobre o quadro substituído; o termo vai para
   o fim da célula da linha esperada.

Não se aplica, e é listado como a decidir à mão: a substituição cujo termo adotado já consta
do quadro no mesmo idioma (repetiria o termo ou violaria a atribuição única) e a linha do
termo em "Descritores correspondentes" com parecer `não` (não há linha esperada).

Garantia: o texto editado é relido pelo leitor do protocolo e comparado com o quadro
planejado; a atribuição única é conferida; as STRs são regeneradas (`geracao.regrava`); e o
arquivo é relido do disco antes de gravar. Qualquer divergência impede a gravação do
protocolo, sem transferir tabela, e a listagem diz o motivo. Só as linhas de tabela com célula
alterada são reescritas; o resto do arquivo fica igual.

Alternativa descartada: só listar as ações (versão anterior desta change). O pesquisador
preferiu que a decisão registrada no parecer e no termo adotado se aplique sem edição manual.
Ordem de gravação: registro com a adoção, protocolo, registro com a transferência. Falha entre
as duas últimas deixa o registro dessincronizado, o que `documentos conferir` reprova.

## Risks / Trade-offs

- [O serviço TemaTres recusa o cliente Python (PD41) e a regeneração esbarra no bloqueio] →
  a migração converte sem rede os resultados existentes e só consulta o que falta; a
  interrupção deixa os congelados intactos.
- [Os pareceres são descartados, e os termos em "Descritores correspondentes" passam a
  reprovar até o ReT preencher `ok`] → consequência aceita pelo pesquisador. A listagem
  mostra a lista de pareceres pendentes no topo, e a PD41 é revista para registrar o estado.
- [Sem resposta bruta, a decisão do ReT não pode ser reconferida contra a evidência
  original] → decisão do pesquisador: a evidência vale até o parecer. A reconsulta (apagar
  os campos) regera a informação.
- [A mudança de `Caminho` não reabre termo] → é relatada quando o instrumento sai do
  planejamento. A mudança de endereço do mesmo instrumento não é detectável, e a listagem
  declara o limite.
- [A heurística de número propõe forma errada] → é só proposta, não reprova, e a forma
  indecidível não é relatada.
- [A fase 3 aumenta o número de requisições no `--gravar`] → só para os termos consultados
  na execução, com a mesma pausa e a mesma parada.

## Migration Plan

1. Implementar o registro novo e o comando, com o autoteste.
2. **Conversão sem rede**, executada uma vez durante a implementação, por código descartável
   fora de `src/` e sem permanecer no repositório. Para cada termo do quadro, a regra D4 é
   aplicada sobre as linhas do JSON atual, nos instrumentos planejados, em ordem:
   - converte-se o termo quando as linhas consultadas reproduzem o que a consulta nova
     faria: todos os instrumentos anteriores ao primeiro descritor foram consultados, ou,
     sem descritor, todos foram consultados;
   - `consultado_em` recebe a data da última linha usada;
   - `status_proposto` vira recomendação assim: descritor autorizado vira `descritor`;
     equivalente USE/UP vira `sinônimo`; candidato por similaridade e não localizado vão
     para a lista de sugestões, com `sugestao_similar`;
   - o termo que não se reproduz fica sem `consultado_em`;
   - `parecer_ReT` e `termo_adotado` ficam vazios: os pareceres antigos são descartados.
3. Conferir: `documentos conferir` sem reprovação de forma ou de sincronia (as reprovações
   de linha esperada por parecer ausente são esperadas) e `projeto autoteste` OK.
4. Só então apagar `data/consultas_terminologicas.json` e retirar a chave do
   `config.toml`.
5. Rodar `termos validar --gravar` para os termos pendentes, se o serviço atender. Se
   recusar, a PD41 continua aberta, com o novo estado.

Rollback: o JSON e o TOML antigos estão no controle de versão até o commit da change.
Reverter é restaurar os dois arquivos e o código.

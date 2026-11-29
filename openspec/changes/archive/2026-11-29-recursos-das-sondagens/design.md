# Design

## Context

Motivação em `proposal.md`. Estado de partida:

- `sondagens registrar` grava em `bases.BDn.sondagens` de `[dados] registro`
  (`data/registro_execucao.json`), ao lado das `execucoes` que a change 3 vai assumir;
- o arquivo tem 41 resultados: BD1 com 8, BD2 com 11, BD3 com 22 e BD4 com 0. Três sondagens
  foram refeitas — BD2/SD1, BD2/SD3 e BD3/SD8 — e convivem com a anterior, com sufixo `-2`;
- a fonte repete o resultado: `[[sondagens.leituras]]` tem `resultado`, `conclusao` e
  `estado`; o registro copia `resultado` e `estado` da leitura escolhida; `[[sintaxe]]` tem
  `situacao` e `citacao` editadas;
- `data/evidencia/sondagens/` soma 16M: 14M são um único `.ris` (BD2/SD7), 1,7M outro
  (BD1/SD8), e os 21 arquivos restantes somam menos de 25K, em transcrições `.md`;
- a evidência das três sondagens refeitas é compartilhada com resultados vigentes: o `.md` de
  BD3/SD8 (13:22) é citado por SD4 a SD7, e os de BD2/SD1 e BD2/SD3 também são citados pela
  entrada que ficou; nenhum arquivo fica órfão ao remover as refeitas;
- `dados conferir` relata (AVISO) o resultado não incorporado, sem reprovar;
- o roteiro gerado lê o registro de execução para a linha "Resultados registrados" e mostra
  todas as entradas da sondagem.

## Goals / Non-Goals

**Goals:**

- um arquivo de sondagens, com uma entrada por base e sondagem, sem o resultado e o estado
  da leitura copiados;
- a fonte continua a única dona da situação do elemento, e a divergência com o resultado
  registrado reprova `dados conferir`;
- a evidência continua no repositório, e a órfã fica visível para expurgo;
- a migração preserva as citações vigentes das fontes;
- o arquivo de sondagens e o registro das execuções são isolados: nenhum caminho de escrita,
  leitura ou conferência das sondagens lê o registro das execuções (D10).

**Non-Goals:**

- calcular a situação de `[[sintaxe]]` do resultado registrado (D1);
- afrouxar a exigência de evidência (D2);
- mover a evidência para `tmp/` ou para o Zotero (D3);
- mudar o esquema de `[[sondagens]]` da fonte ou a interface de `sondagens registrar`;
- mudar `execucoes`, que pertence à change 3;
- expurgar a evidência por `id` de sondagem: o arquivo pode ser citado por outra entrada.

## Decisions

### D1. Situação do elemento continua editada; divergência reprova (pesquisador)

`situacao` e `citacao` de `[[sintaxe]]` e de `[[regras_de_montagem]]` continuam editadas. O
resultado registrado não as sobrescreve; `dados conferir` passa a **reprovar** o resultado
não incorporado, em vez de relatar. `problemas_sondagens_registradas` deixa de devolver
relatos e passa a devolver problemas, com o elemento e a mudança a aplicar.

Alternativas apresentadas: calcular o estado do resultado (eliminaria a terceira cópia, mas a
leitura passaria a valer sem o juízo do pesquisador e exigiria exceção para a leitura que
contradiz a estratégia); manter como hoje (a divergência continua fora do código de saída).

Consequência aceita: logo depois de `sondagens registrar`, `dados conferir` reprova até a
mudança impressa pelo comando ser aplicada na fonte. É o comportamento desejado: o registro
sem aplicação é estado intermediário, não estado válido.

### D2. Evidência continua obrigatória (pesquisador)

`sondagens registrar` continua recusando com USO o registro sem `--evidencia`, e com DADOS o
arquivo de evidência inexistente. A skill mantém "sondagem sem evidência não é sondagem".
Alternativas apresentadas: dispensar a evidência na leitura inconclusiva; torná-la opcional
com marca no registro.

### D3. Evidência fica no repositório, com expurgo (pesquisador)

A evidência continua em `data/evidencia/sondagens/<base>/`, versionada. Alternativas: `tmp/`
(sai do git, mas a evidência não é regenerável a partir do Zotero) e anexo no Zotero (fica
fora do repositório e depende da change `zotero-como-fonte-unica`).

A evidência só se expurga quando nenhum resultado vigente a cita. `dados conferir` relata,
sem reprovar, o arquivo sob `data/evidencia/sondagens/` que nenhum resultado cita; a remoção
é ato do pesquisador. **Fato medido na partida:** o expurgo das três refeitas não remove
arquivo algum, porque as evidências são compartilhadas com entradas vigentes. A redução de
16M não vem desta change: o `.ris` de 14M é citado por BD2/SD7, que fica. Reduzi-lo exigiria
refazer a sondagem de exportação com uma amostra, o que está fora do escopo.

### D4. Arquivo de sondagens e forma do resultado

Chave nova `[dados] sondagens`, por padrão `data/sondagens.json`, exigida no `ESQUEMA` de
`src/rsl/config.py` como as demais. Envelope igual ao do registro, para reaproveitar a
leitura: `bases.BDn.base` e `bases.BDn.sondagens` (lista).

```json
{
  "bases": {
    "BD2": {
      "base": "Scopus",
      "sondagens": [
        {
          "id": "sd1-2026-11-27",
          "sondagem": "SD1",
          "data_hora": "2026-11-27T10:20",
          "consultas": [{"texto": "TITLE-ABS-KEY(…)", "retorno": 123}],
          "leitura": 2,
          "evidencia": ["data/evidencia/sondagens/scopus/SD1_2026-11-27T1020.md"],
          "observacao": ""
        }
      ]
    }
  }
}
```

`leitura` é o número; `resultado` e `estado` saem do arquivo e são lidos de
`[[sondagens.leituras]]` no momento da conferência e da geração. Isso remove a cópia que
divergia quando a leitura da fonte mudava.

O arquivo criado por `sondagens registrar` traz só a base registrada; base ausente é base sem
resultado, e `dados conferir` não reprova por isso. O `id` é `sd<n>-<data>`: como há uma
entrada por sondagem, não há sufixo. Refazer no mesmo dia mantém o `id`; refazer em outro dia
o troca.

### D5. Substituição e citações da fonte

Registrar de novo a mesma sondagem remove a entrada anterior da base e grava a nova. A
citação antiga deixa de existir; se a data mudou, o `id` muda e toda `citacao` na fonte que
apontava para o `id` antigo reprova em `dados conferir` (citação sem lastro) e em
`problemas_sondagens_registradas` (resultado não incorporado). O comando já imprime a
citação e a mudança a aplicar. Nenhum alias é mantido: seria a segunda fonte que a change
elimina.

### D6. Leitura em dois arquivos

- `src/rsl/sondagens.py` grava em `dados.sondagens`, com substituição; a saída continua
  mostrando a citação e, por elemento, `situacao` e `citacao` calculadas da leitura.
- `src/rsl/procedimentos.py`: `registro_de_execucao` vira `sondagens_registradas`, que lê
  `dados.sondagens`; `_resultados` vira `_resultado`, que devolve a entrada única; a linha do
  roteiro mostra citação, data e número da leitura.
- `src/rsl/dados.py`: `problemas_sondagens_registradas` lê o arquivo novo, exige campo,
  `id` único e na forma de sondagem, sondagem única, leitura inteira no intervalo e resultado
  incorporado; `problemas_registro` perde a tolerância `[] if "sondagens" in base else None`;
  a citação de sondagem confere-se só contra o arquivo novo (D10); arquivo de sondagens
  ilegível sai com DADOS.
- `docs/procedimentos.md`: a sinopse do comando continua a mesma; muda o arquivo que ele
  grava.

### D7. Gramática e contrato

Em `src/rsl/gramatica.py`, o grupo `SONDAGEM` passa a "resultado de sondagem no arquivo de
sondagens"; `T_RES_SONDAGEM` declara `leitura` do tipo inteiro e a descrição "uma por base e
sondagem"; `resultado` e `estado` saem do esquema. `documentos gramatica` exibe o grupo novo.
O autoteste da gramática gera os casos de campo ausente e de valor fora do domínio a partir
dessa declaração, sobre um resultado montado com `leitura` inteira.

### D8. Migração dos dados

Ação única, sem comando novo, executada na implementação:

1. ler `bases.BDn.sondagens` do registro de execução;
2. para cada par (base, sondagem), guardar só a entrada de maior `data_hora` (as três
   refeitas: BD2/SD1 fica `sd1-2026-11-25-2`, BD2/SD3 fica `sd3-2026-11-25-2`, BD3/SD8 fica
   `sd8-2026-11-26-2`);
3. converter `leitura` de `{numero, resultado, estado}` para o número;
4. gravar `data/sondagens.json` e remover a chave `sondagens` de cada base do registro;
5. regenerar os procedimentos, que hoje mostram duas linhas de resultado nas três sondagens
   refeitas;
6. conferir que toda citação da fonte resolve no arquivo novo.

Verificado na partida: as únicas citações às três refeitas são aos `id` com sufixo `-2`, que
são os que ficam; nenhuma fonte cita o `id` antigo. A evidência de cada entrada que fica é a
mesma que a anterior já citava, com exceção de BD2/SD1 e BD2/SD3, que compartilham o arquivo
com a entrada que fica. Nenhum arquivo de evidência é removido.

### D9. Skill e notas de sintaxe

A revisão remove o que já é dito pela gramática, pelo gerador e pelo comando: o esquema dos
campos, a forma do roteiro, a sintaxe de `sondagens registrar` e a tabela de evidência por
situação (o que a fonte exige está em `documentos gramatica`). Fica o que é método: o que
apurar em cada categoria, como desenhar controle e teste, como escrever leituras
distinguíveis, o que uma sondagem não autoriza e como revisar um roteiro. As
`notas_sintaxe.md` de cada base ficam só com a ressalva própria da base que a tabela e o
roteiro não trazem; medição já registrada não se repete em prosa.

### D10. Isolamento entre o arquivo de sondagens e o registro das execuções

Separar os arquivos não bastou: a conferência das citações juntava os `id` dos dois num
conjunto só, o grupo do autoteste que provava a citação de sondagem só rodava com o
registro das execuções presente, e a conferência desse registro procurava a chave
`sondagens`. Cada arquivo passa a ter um único dono:

- **Citação roteada pela forma do `id`.** A gramática declara a forma do `id` de resultado
  de sondagem (`sd<n>-<data>`, com o sufixo `-<k>` admitido só nos migrados). Citação
  `BDn/<id>` nessa forma resolve só em `bases.BDn.sondagens` do arquivo de sondagens;
  qualquer outra resolve só no registro das execuções. Uma sondagem não pode ser "resolvida"
  por uma execução, nem o contrário. A garantia é por construção: `sondagens registrar` só
  gera `id` nessa forma, a conferência das sondagens reprova `id` fora dela, e a do registro
  das execuções (change `fluxo-da-execucao-de-busca`) reprova `id` de execução nessa forma.
- **Conferência das sondagens sem o registro das execuções.** `dados conferir` confere o
  arquivo de sondagens, as citações de sondagem e a evidência órfã sem ler o registro das
  execuções. A falta ou o defeito desse registro aparece como problema dele, e não altera
  nem impede a conferência das sondagens. O código de saída do comando continua sendo o mais
  grave dos dois.
- **Esquema do registro das execuções com o seu dono.** A reprovação específica da chave
  `sondagens` sai desta change. A change `fluxo-da-execucao-de-busca` fecha o esquema da base
  do registro: chave diferente de `base` e `execucoes` reprova, qualquer que seja. Isso cobre
  a chave `sondagens` sem que o fluxo de execução conheça as sondagens.
- **Autoteste por dono.** Os casos de citação de sondagem ficam no grupo "sondagens por
  base", sobre dados sintéticos, e rodam sem o registro das execuções.
- **Requisito de `cobertura-por-base` dividido.** As duas changes modificavam o mesmo
  requisito ("Verificação por medição remete a execução registrada"), e ao arquivar a segunda
  sobrescreveria a primeira. Esta change não o modifica mais: acrescenta o requisito "Citação
  de sondagem resolve no arquivo de sondagens". A change `fluxo-da-execucao-de-busca`
  modifica o existente para as execuções.

Alternativa rejeitada: dar à ausência do registro das execuções o mesmo tratamento da
ausência do arquivo de sondagens (não reprovar). Isso mudaria a semântica de outro fluxo
para que esta change passasse; a decisão é da change dona do registro.

## Risks / Trade-offs

- **Ordem de arquivamento** → se esta change for arquivada antes da
  `fluxo-da-execucao-de-busca`, o requisito existente de `cobertura-por-base` continua com a
  cláusula antiga ("`execucoes` nem `sondagens` do registro") até a outra ser arquivada. Os
  dois requisitos não se contradizem no que reprovam: o novo só estreita onde a citação de
  sondagem resolve.

- **Perda do histórico da sondagem refeita** → o arquivo guarda só a última, como o
  `proposal` decidiu; o resultado anterior continua no histórico do git e na evidência, e
  dele fica a citação vigente. A base que refizer uma sondagem perde o retorno anterior no
  arquivo corrente; o registro de execução não o guarda mais.
- **`dados conferir` reprovado logo após registrar** → é o estado intermediário esperado; a
  saída do comando imprime a mudança a aplicar, e a tarefa de implementação confere que a
  fonte fica em dia.
- **Redução de 16M não ocorre** → o expurgo não alcança as evidências compartilhadas, e o
  `.ris` de 14M é citado por resultado vigente. O objetivo "reduzir" vira "não acumular
  órfã", com o relato de `dados conferir`; reduzir o `.ris` exigiria refazer BD2/SD7.
- **Evidência apagada por engano** → o expurgo é ato do pesquisador, guiado pelo relato e
  nunca por `id` de sondagem; arquivo citado por qualquer entrada vigente não entra no
  relato.
- **Citação sem lastro durante a migração** → a ordem do D8 confere as citações depois de
  gravar; o autoteste lê o arquivo real, então a migração tem de preceder
  `projeto autoteste`.

## Migration Plan

1. Configuração e gramática: `[dados] sondagens`, `ESQUEMA`, `T_RES_SONDAGEM`, grupo do
   contrato.
2. Código de escrita e leitura: `sondagens.py`, `procedimentos.py`, `dados.py`, autotestes.
3. Dados: migrar o registro para `data/sondagens.json`, remover `sondagens` do registro.
4. Fontes e saídas: regenerar os quatro procedimentos; conferir as citações; revisar a skill
   e as notas.
5. Documentação: README (mapa, três registros, precedência), `config.toml`, sinopse em
   `docs/procedimentos.md`.
6. Isolamento (D10): forma do `id` na gramática, citação roteada, conferência das sondagens
   sem o registro das execuções, autoteste no grupo das sondagens.
7. Conferências: `projeto autoteste`, `documentos conferir`, `dados conferir`,
   `openspec validate --strict`.

Reversão: restaurar os dois JSON e o `config.toml` do git, e regenerar os procedimentos com o
código anterior. Nenhuma exclusão de evidência faz parte da migração.

---
name: filtrar-estudos
description: "Triagem dos estudos (M3/E3) por título, resumo e texto completo, com dois revisores cegos e kappa. Use ao planejar ou executar filtragem ou calcular concordância."
---

# As três filtragens

| | Unidade | Critério | IA |
| --- | --- | --- | --- |
| **1ª** | título | pertinência temática preliminar | classificação assistida em paralelo |
| **2ª** | título e resumo | critérios de elegibilidade, inclusive a disponibilidade do texto completo (CE6) | — |
| **3ª** | texto completo | critérios de elegibilidade | **excluída da decisão** |

## 1. O critério da 1ª filtragem

Lê-se da fonte única, não se escreve: presença plausível de **artefato de
representação**, de **domínio educacional** E de **pelo menos uma das duas dimensões
do objeto** — práticas ou fatores situacionais. **Na dúvida, mantém-se.**

A exigência da terceira condição é recente e tem medição por trás: a expressão
executada combina apenas as duas facetas-âncora, e **56,0% dos registros únicos da
Web of Science e 57,5% da Scopus** não trazem termo algum das facetas de práticas e
de fatores situacionais. Sem a terceira condição, mais da metade do corpus chega à 2ª
filtragem sem vocabulário das duas dimensões centrais.

**Ressalva que não se dispensa:** a medição procura vocabulário, e ausência de
vocabulário não é ausência do conceito. A fração é teto do que a triagem pode
descartar por essa via, não estimativa de irrelevância. Por isso "na dúvida,
mantém-se" tem de sobreviver ao aperto do critério.

## 2. Dois revisores humanos, em modo cego

Nas **três** filtragens, no Rayyan. A decisão de inclusão por julgamento único não é
auditável.

**Kappa calculado nas TRÊS filtragens**, entre os dois revisores humanos, **nunca com
a IA**, e sempre **antes do desbloqueio** do modo cego de cada rodada — calculado
depois, mede concordância contaminada pela discussão.

A concordância entre IA e humano, se reportada, é **métrica auxiliar** e aparece em
separado. O termo "avaliadores independentes" fica reservado aos revisores humanos.

Divergência vai a discussão; remanescendo, ao Validador Temático, com a decisão
registrada.

## 3. Independência, e como se opera

O revisor registra a sua decisão **sem acesso** à classificação da IA e **sem acesso**
à decisão do outro revisor. A saída da IA só se abre depois do desbloqueio da rodada.

Sem isso, o kappa infla e a dupla avaliação é apenas aparente — os dois revisores
ancoram na mesma sugestão e concordam por contaminação, não por juízo.

## 4. O que a IA pode e não pode

- **Pode** — classificar em paralelo na 1ª filtragem, marcando itens como
  provavelmente irrelevantes.
- **Não pode** — excluir. Nenhum estudo sai do portfólio sem decisão humana
  registrada. Toda divergência entre IA e humano vai a leitura humana.
- **Na 3ª filtragem, não participa da decisão.**

## 5. O gargalo real

Sem os dois revisores independentes confirmados, as três filtragens travam, e com elas o
portfólio inteiro.

A confirmação tem data-limite no cronograma, **anterior à execução das buscas definitivas**
— e não quando a 3ª filtragem estiver próxima. Replanejar depois das buscas custa a
execução inteira.

**Declarar teto de triagem com a aritmética que o sustenta**: registros por revisor, segundos
por registro, horas resultantes. Teto sem conta é arbítrio; conta sem teto é omissão. Aferir o
tempo por registro na rodada-piloto e substituir o estimado pelo observado.

## 6. Registrar

Contagens de entrada e saída de cada filtragem, que alimentam o fluxograma PRISMA —
ver `redigir-relatorio`. O mapeamento das etapas nas coleções e etiquetas do Zotero fica em
`[execucao] mapeamento_zotero`, e `corpus contar` calcula as contagens a partir dele e do
registro das execuções; sem etapa mapeada, relata só a identificação. Exclusões justificadas
e quantificadas em cada passagem. Kappa
de cada rodada. Decisões de divergência, com quem decidiu.

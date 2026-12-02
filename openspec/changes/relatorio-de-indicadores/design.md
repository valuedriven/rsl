# Design

## Context

Ver `proposal.md` (Why). Estado atual que condiciona a abordagem:

- Os cálculos existem em `src/rsl/busca/`: `aderencia.py` (`avalia_aderencia`, com Wilson),
  `derivacao.py` (contagens das expressões derivadas, de onde sai a EB1), `fidelidade.py` e
  `sensibilidade.py`. O dossiê de `projeto avaliar` recompõe métricas em
  `avaliacao/registro.py` (`_medida_aderencia` e as demais), a partir das mesmas fontes.
- A marca de execução defasada (texto registrado diferente do vigente) já existe na avaliação
  ("Métrica de execução defasada").
- O limiar de aderência é extraído da prosa da regra de ajuste (`leitura.limiar`, padrão
  `F_LIMIAR`); a faixa de sensibilidade e a divergência vêm só de `[padroes]`.
- Esta change depende de `superficie-da-busca` (grupo `busca`) e de `buscas-por-base`
  (caminhos da pasta por base).

## Goals / Non-Goals

**Goals:**
- Um cálculo por indicador, consumido pelo relatório e pelo dossiê.
- Cada número diz sobre que conjunto foi medido e de onde vem o limiar (AGENTS §11).
- Uma só fonte para cada limiar: a tabela do protocolo, ou o padrão.

**Non-Goals:**
- Mudar fórmulas, amostragem ou regra de recuperação das sementes.
- Versionar o relatório ou criar retrato datado para o PRISMA.
- Decidir: o relatório só repete a regra.

## Decisions

### D1. Módulo único dos indicadores
`src/rsl/busca/indicadores.py` devolve uma lista de registros de indicador (base, nome,
conjunto, execuções, numerador, denominador, valor, intervalo, limiar, origem, estado,
leitura). Ele chama as funções de cálculo existentes, sem reimplementá-las. A avaliação
(`avaliacao/registro.py`) passa a consumir esses registros no lugar das suas medidas
próprias.
*Alternativa*: o relatório ler as saídas CSV dos comandos de detalhe. Rejeitada: dependeria
da ordem de execução dos comandos e leria saída possivelmente defasada.

### D2. Calibração pela derivação local
A calibração usa o conjunto derivado da EB1 sobre a exportação da executada, o mesmo de
`busca derivar`, por base. O denominador são os registros únicos da executada na base.

### D3. Tabela no protocolo
Subseção `### Parâmetros de qualidade da busca`, depois das "Notas operacionais", com as
colunas `Parâmetro | Valor | Uso`. Quatro linhas: `limiar_aderencia`, `sensibilidade`,
`divergencia_fidelidade` e `fracao_cega`. Valores em percentual (`80%`; faixa `5% a 15%`;
`10%`).
A chave da linha é a do `[padroes]`, para que `configuracao mostrar` ligue o valor do
protocolo ao padrão sem tabela de correspondência. A subseção é opcional: sem ela, valem os
padrões.

### D4. Limiares saem da prosa, por construção
`leitura.limiar` passa a ler a tabela. Percentual reprova em quatro trechos, porque seria uma
segunda fonte do mesmo parâmetro:
- a regra de ajuste do conjunto-semente;
- a coluna "Uso dos resultados" da EB4;
- a coluna "Uso dos resultados" da EB5;
- a nota operacional da EB4.

A proteção vale para a faixa de sensibilidade, e não só para a aderência. Sem ela, o "5% a
15%" voltaria em silêncio a uma célula. A emenda do protocolo (tabela mais os trechos que
remetem) entra no mesmo passo da implementação. Sem ela, `documentos conferir` reprovaria o
protocolo vigente.
A validação do padrão no `config.toml` continua (domínio 0–1 e faixa ordenada) e passa ao
requisito "Protocolo sobrescreve o padrão da configuração". Ela vale mesmo quando o protocolo
declara o parâmetro, para que um padrão inválido não fique latente.

### D5. Relatório em markdown regenerável
`[saidas] indicadores` = `indicadores_busca.md`, em `tmp/`. Seções: uma por base na ordem da
tabela de bases, a união e "Não medido". O cabeçalho traz a versão da cópia das sementes e a
data e hora do cálculo. Os resumos dos registros não entram.

### D6. Leitura da faixa pelo intervalo
A fração elegível sai com intervalo de Wilson a 95%, o mesmo método da aderência, sobre os
registros classificados da amostra, sem correção de população finita (é conservador: o
intervalo fica mais largo). A leitura da regra é:
- `manter`, quando o limite superior do intervalo fica abaixo do limite inferior da faixa;
- `reconsiderar`, quando o limite inferior do intervalo fica acima do limite superior da
  faixa;
- `inconclusivo`, nos outros casos, nomeando o limite cruzado.

Isso é uma leitura nova da regra, e o texto do protocolo precisa dizê-lo: a emenda da tarefa
1.3 inclui a frase. Sem ela, o relatório "repetiria" uma regra que o protocolo não declara.
*Alternativa*: comparar só a estimativa e exibir o intervalo ao lado. Rejeitada pelo
pesquisador (2026-12-01).

### D7. Fração cega, e não "cobertura de campo"
O indicador de registros sem resumo e sem palavras-chave chama-se fração cega (termo do
plano §6.2), chave `fracao_cega`. A verificação `cobertura_campo` da rubrica (B04) mede a
cobertura dos termos nos blocos de cada base. Reusar o nome faria a mesma palavra designar
duas medidas. Numerador: registros sem os dois campos, os que cegam o casamento além do
título. As contagens por campo saem à parte. A leitura repete a coluna `Uso` da linha da
tabela, e o relatório não inventa a consequência.

### D8. Calibração na rubrica
A verificação `calibracao` (medida, sem limiar) entra no registro de verificações e devolve
o valor do módulo único. O critério em `docs/avaliacao.toml` é do pesquisador. Por ser
medida sem limiar, ele é exibido e não move o índice (requisito "Métricas de qualidade com
limiar e origem").

## Open Questions

- **Valor da fração cega máxima**: não há valor declarado (o plano diz "fração declarada por
  base" sem número). Ele é decisão do pesquisador e bloqueia as tarefas 1.3 e 1.4, porque
  todo parâmetro não estrutural precisa de padrão.
- **Numerador da fração cega**: o plano §6.2 e o guia dizem "sem palavras-chave **ou** sem
  resumo"; esta change usa "sem os dois". Confirmar com o pesquisador antes da tarefa 2.1.
- **Peso do critério de calibração**: decisão do pesquisador na tarefa 2.3.
- **Fração cega na rubrica**: com limiar, ela poderia virar critério. Não foi pedido, e fica
  com o pesquisador.

## Risks / Trade-offs

- [Reversão de decisão recente] A regra removida foi criada dois dias antes. → A remoção cita
  a change de origem e o motivo resolvido. A emenda do protocolo vai ao histórico como
  decisão arquitetural.
- [O dossiê muda de valor sem querer] Ao passar a consumir o módulo único, um valor do dossiê
  pode mudar. → A tarefa 2.2 compara o dossiê antes e depois sobre os dados atuais. Diferença
  vai ao relato e só se aceita explicada.
- [Indicadores defasados hoje] PD31 diz que as STRs vigentes são posteriores às execuções de
  2026-11-25. → O primeiro relatório sairá com aderência e sensibilidade `defasado` em WoS e
  Scopus, e também a calibração, a fração elegível e a fidelidade que leem essas execuções.
  É o comportamento correto, não defeito a contornar.
- [Leitura pelo intervalo mais conservadora] Com amostra pequena, quase toda leitura sai
  `inconclusivo`. → É o efeito pretendido: a amostra não sustenta a decisão. O relatório
  mostra o limite cruzado, para orientar o tamanho da amostra.
- [Casamento local como aproximação] Calibração e fidelidade dependem dele. → O relatório
  declara a limitação em cada linha desses indicadores.

## Migration Plan

1. Gramática e leitura da tabela; texto da emenda proposto ao pesquisador.
2. Com o aceite, a emenda no protocolo e a entrada no histórico, no mesmo passo da leitura
   nova.
3. Módulo dos indicadores, comando, dossiê ligado ao módulo.
4. Reversão: reverter o commit e a emenda; os padrões do `config.toml` continuam válidos.

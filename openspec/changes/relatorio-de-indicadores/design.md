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
colunas `Parâmetro | Valor | Uso`. Valores em percentual (`80%`; faixa `5% a 15%`; `10%`).
A chave da linha é a do `[padroes]`, para que `configuracao mostrar` ligue o valor do
protocolo ao padrão sem tabela de correspondência. A subseção é opcional: sem ela, valem os
padrões.

### D4. Limiar de aderência sai da prosa
`leitura.limiar` passa a ler a tabela. A linha da regra de ajuste com percentual reprova
(segunda fonte do mesmo parâmetro). Isso exige que a emenda do protocolo (tabela + regra que
remete) entre no mesmo passo da implementação. Sem ela, `documentos conferir` reprovaria o
protocolo vigente.

### D5. Relatório em markdown regenerável
`[saidas] indicadores` = `indicadores_busca.md`, em `tmp/`. Seções: uma por base na ordem da
tabela de bases, a união e "Não medido". O cabeçalho traz a versão da cópia das sementes e a
data e hora do cálculo. Os resumos dos registros não entram.

## Risks / Trade-offs

- [Reversão de decisão recente] A regra removida foi criada dois dias antes. → A remoção cita
  a change de origem e o motivo resolvido. A emenda do protocolo vai ao histórico como
  decisão arquitetural.
- [O dossiê muda de valor sem querer] Ao passar a consumir o módulo único, um valor do dossiê
  pode mudar. → A tarefa 2.2 compara o dossiê antes e depois sobre os dados atuais. Diferença
  vai ao relato e só se aceita explicada.
- [Indicadores defasados hoje] PD31 diz que as STRs vigentes são posteriores às execuções de
  2026-11-25. → O primeiro relatório sairá com aderência e sensibilidade `defasado` em WoS e
  Scopus. É o comportamento correto, não defeito a contornar.
- [Casamento local como aproximação] Calibração e fidelidade dependem dele. → O relatório
  declara a limitação em cada linha desses indicadores.

## Migration Plan

1. Gramática e leitura da tabela; texto da emenda proposto ao pesquisador.
2. Com o aceite, a emenda no protocolo e a entrada no histórico, no mesmo passo da leitura
   nova.
3. Módulo dos indicadores, comando, dossiê ligado ao módulo.
4. Reversão: reverter o commit e a emenda; os padrões do `config.toml` continuam válidos.

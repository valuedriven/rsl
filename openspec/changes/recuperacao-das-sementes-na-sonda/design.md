# Design

## Context

O registro das execuções (`data/consulta_bases.json`) guarda, por base, todas as execuções;
uma exportação acima do teto da base entra como várias partes com a mesma `data_hora`
(ERIC EB5: nove partes; WoS EB5: cinco). A execução substituída só sai da leitura quando o
pesquisador a marca `estado = "vencido"` à mão. As datas aparecem com e sem fuso
(`2026-11-25T20:34` e `2026-12-04T19:30:00-03:00`).

## Goals / Non-Goals

**Goals:** recuperação informativa da sonda em `recuperacao medir`; leitura garantida da
execução mais recente por base e expressão; data e hora no relato; catálogo sem exigir a
declaração de contagem nem apoio em todo passo.

**Non-Goals:** levar a seleção pela mais recente a `expressoes derivar`, `fidelidade medir`,
`busca indicadores` ou `projeto avaliar`; conferir texto vigente na recuperação.

## Decisions

1. **Mais recente por construção, não por conferência.** A seleção agrupa as execuções ativas
   por (base, expressão) e mantém o grupo de maior instante; as anteriores vão para a lista
   das deixadas de fora com o motivo e a data. Alternativa descartada: reprovar quando houver
   execução anterior não marcada `vencido` — detecta depois e obriga edição manual do
   registro para medir. A seleção é uma função nova em `registro.py`, usada só pela
   recuperação nesta change.
2. **Partes = mesma data e hora, comparada como instante.** Data sem fuso recebe o fuso local
   (`astimezone()`), como `busca importar` grava. Data ilegível é DADOS, nomeando a execução:
   ordenar por texto ou supor a ordem esconderia uma execução trocada.
3. **Sonda medida à parte, com as mesmas funções.** `recupera_sementes` e `avalia_recuperacao`
   se aplicam aos registros únicos da sonda (coleta, recorte local e deduplicação iguais aos da
   executada). A tabela das sementes ganha a situação na sonda ao lado da executada; o resumo
   mostra as duas razões, a da sonda rotulada informativa e sem comparação que decida.
   Sem execução da sonda registrada, a linha diz "não medida".
4. **Cópias conferidas.** As execuções da sonda passam pela mesma conferência com o Zotero que
   as da executada (ponto único em `coleta`), com `--force` valendo para ambas.
5. **Contagem e apoio calculados, não exigidos.** A contagem de passos sai da estrutura lida;
   o topo do guia não precisa declarar `totalizando ...`, e a declaração, se presente, não é
   validada. Skill, script, subpasso e `Apoio:` são opcionais: um passo com só a fonte é
   aceito. `Apoio:`, quando declarado, continua conferido (tipo, razão e a proibição de
   acompanhar skill ou script). A declaração redundante e a cobertura obrigatória reprovavam
   guias corretos sem acrescentar garantia sobre a busca.

## Risks / Trade-offs

- Parte de uma mesma execução importada com data e hora diferente (por exemplo, `busca
  importar` sem `--data-hora`, que usa o instante da importação) seria tomada por execução
  anterior e ficaria de fora. Mitigação: o relato lista cada deixada de fora com a data, e a
  contagem de registros lidos por execução aparece antes do resultado.
- A sonda da Scopus tem 7174 registros: a leitura fica mais lenta, sem mudança de memória
  relevante.
- `busca indicadores` continua lendo toda execução ativa da executada; se houver execução
  anterior não vencida, os dois comandos podem divergir. Hoje o registro não tem esse caso
  (conferido em 2026-12-05 sobre `data/consulta_bases.json`).

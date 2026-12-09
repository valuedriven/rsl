# Design

## Context

Ver `proposal.md` — Why. O estado atual que condiciona a solução:

- `Contexto.protocolo()` junta a tabela `[[sementes]]` do protocolo à cópia da coleção do
  Zotero (`ctx.zotero` → `zotero.le_copia`). Por isso quase todo subcomando depende da cópia,
  mesmo os que só exibem ou validam documentos.
- `busca/copias.py:confere_sementes` já concentra a regra de conferência: baixa a cópia quando
  falta, quando não tem marcador, quando foi lida por outra via ou quando a coleção mudou; é
  chamado por `Busca(conferir=True)` e por `sementes ensaiar`, antes de `ctx.protocolo()`.
- `zotero.copia` baixa e grava a cópia com o marcador de versão e não lê o protocolo, então
  pode ser chamado de dentro da leitura da cópia sem recursão.
- `projeto mostrar` e `projeto avaliar` não usam `Busca(conferir=True)`: hoje leem a cópia
  existente sem conferir, como a spec exige.

## Goals / Non-Goals

**Goals:**

- Tirar da cópia das sementes o papel de pré-requisito: ausente, ela é obtida do Zotero pela
  via configurada, e o comando segue.
- Manter uma só regra de conferência e download, a de `confere_sementes`, sem duplicar a
  lógica de versão/marcador.
- Preservar a leitura offline quando a cópia existe e o comportamento de `projeto
  mostrar`/`avaliar` de não conferir cópia existente.
- Distinguir a falha de acesso (FONTE_EXTERNA) da cópia ausente, que deixa de ser DADOS.

**Non-Goals:**

- Alterar o cache das execuções, o formato da cópia ou o `config.toml`.
- Fazer todo comando conferir a cópia existente; a conferência continua sendo dos comandos de
  análise.
- Migrar dados: a cópia atual continua legível e é reaproveitada.

## Decisions

### A aquisição sob demanda fica em `Contexto.zotero`, só para a cópia ausente

`Contexto.zotero`, ao ler a cópia, distingue dois casos:

- cópia em memória (`_zotero` já preenchido): devolve como está, sem acesso;
- cópia ausente no disco: chama `confere_sementes(ctx)` (import tardio de `busca.copias`) e
  lê o arquivo recém-gravado; a falha de acesso sobe como FONTE_EXTERNA, sem ser convertida em
  DADOS;
- cópia presente: lê o arquivo, sem conferir versão.

Assim, um único ponto cobre todos os comandos que chegam ao protocolo, sem alterar cada
subcomando, e a conferência de cópia existente continua exclusiva de `Busca(conferir=True)` e
`sementes ensaiar`. A alternativa — chamar `confere_sementes` em todos os comandos — faria
`projeto mostrar`/`avaliar` conferirem a cópia, contra a spec; a alternativa de baixar em
`zotero.le_copia` duplicaria a regra e perderia o contexto da via.

O efeito colateral (uma propriedade de leitura gravar em disco) fica restrito ao caso
"ausente", é o mesmo que `sementes sincronizar --gravar` já faz, e a saída informa a data da
cópia obtida.

### A conferência de cópia existente não muda

`confere_sementes` continua sendo o único lugar que compara marcador, versão da biblioteca e
mapa de versões da coleção, e continua sendo chamado antes de `ctx.protocolo()` pelos
comandos de análise e por `sementes ensaiar`. `--force` continua valendo só onde já vale.
`Contexto.zotero` não confere cópia presente, o que mantém `projeto mostrar`/`avaliar` sem
rede quando a cópia existe.

### A falha de acesso não vira DADOS

`zotero.cliente`/`zotero.copia` já sobem FONTE_EXTERNA para Zotero fechado, via recusada,
limite ou pedido de espera. `Contexto.zotero` não intercepta: com a cópia ausente, o comando
sai FONTE_EXTERNA, nomeando a via e a coleção. O DADOS por cópia ausente deixa de existir; o
DADOS por cópia ilegível ou fora da forma continua em `le_copia`.

### Consequência assumida: comandos de documento podem acessar o Zotero quando não há cópia

`configuracao mostrar`, `documentos validar`, `dados validar`, `termos validar` e `strings
gerar` passam a obter a cópia quando ela falta. Com a cópia presente, continuam offline. É o
preço de eliminar a dependência dura; o relato nomeia a cópia obtida e a data.

## Risks / Trade-offs

- [Comando antes offline passa a exigir Zotero quando a cópia falta] → só no caso ausente; a
  cópia presente mantém o comportamento atual, e a mensagem diz a via e a coleção.
- [Efeito colateral de rede numa propriedade de leitura] → restrito ao caso ausente, com
  import tardio e sem conferência de cópia presente; documentado no `README.md` e na ajuda.
- [Duas cópias baixadas na mesma execução] → `_conferidas` e `_zotero` memorizam por contexto;
  cada subcomando usa um contexto.
- [Interrupção entre a cópia e o marcador] → a próxima leitura encontra cópia sem marcador e a
  rebaixa, como já ocorre hoje; nada parcial fica com o nome final.
- [Autoteste sem a cópia passa a depender do Zotero simulado] → os cenários novos usam o
  servidor simulado já existente; o cenário de cópia presente e Zotero desligado continua
  provando a leitura offline.

## Migration Plan

Não há migração de dados: o formato da cópia e o `config.toml` não mudam. Depois do apply,
apagar `[temporarios] zotero` e rodar um comando que a use para conferir a reobtenção; a
cópia existente continua válida e é reaproveitada sem download. Reversão: reverter o commit;
a cópia gravada pela versão nova é lida pela anterior sem conversão.

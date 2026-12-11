# Design

## Context

O `Contexto` (`src/rsl/contexto.py`) é o seam da leitura. Tem dois adapters: o disco, que é o
padrão, e as cópias em memória (`com_*`). A escrita não passa por ele. Hoje cada gravador de
arquivo-fonte segue uma regra própria:

| Gravador | Arquivo | Confere a leitura? |
| --- | --- | --- |
| `geracao.gera` (~468) | `[protocolo] expressoes` | sim: `mudou_desde_a_leitura` e CRLF |
| `termos/validacao._grava_arquivos` (~721) | `[protocolo]` quadro e expressões | sim, com a lógica copiada de `geracao` |
| `termos/registro.grava` (~395) | arquivo de termos e registro de consultas | não; parte do texto do disco |
| `sondagens.grava` (~389) | `sondagens.toml` da base | não; lê o disco, não o `ctx` |
| `busca/registro.grava_toml` (~705) | `execucoes.toml` da base | não; troca blocos sobre o disco |

`Contexto.fonte_bruta` relê o disco a cada chamada. Ele não guarda o texto que entregou, e por
isso hoje nada serve de base para a conferência dos arquivos das pastas das bases.

O autoteste prova a recusa em pastas temporárias: substitui `GE.mudou_desde_a_leitura`, passa
`caminho=` a `geracao.gera` e usa `temporarios_em`, `entidade_em` e `copia_da_entidade`.

## Goals / Non-Goals

**Goals:** uma interface de escrita no `Contexto` para todo arquivo-fonte, com a conferência, a
preservação de CRLF e a atomicidade dentro dela; um segundo adapter (memória) para o seam da
escrita.

**Non-Goals:** mudar os gravadores de arquivos de saída; mudar o formato de qualquer arquivo;
reescrever o autoteste inteiro para memória (só os casos de gravação de fonte).

## Decisions

**D1. O alvo é nomeado pelo papel, não pelo caminho.** A interface recebe o mesmo nome que a
leitura usa: `("protocolo", chave)`, `"termos"`, `"consultas"`, `("fonte", sigla, papel)`. O
`Contexto` resolve o caminho pela configuração. *Alternativa:* aceitar um caminho. Foi
descartada porque deixaria o chamador gravar o que o contexto nunca leu, e a conferência
ficaria sem base.

**D2. Gravar exige ter lido.** O `Contexto` guarda o texto que entregou na primeira leitura de
cada alvo (`fonte_bruta` passa a usar esse cache). Gravar um alvo que a execução não leu é erro
de programação (`RuntimeError`), não recusa ao usuário. É garantia por construção: não existe
gravação sem base de comparação.

**D3. Interface.** Duas operações:
- `ctx.grava(alvo, texto)`;
- `ctx.grava_varios({alvo: texto})`, que confere todos antes do primeiro e é tudo ou nada.

Ambas levantam `FonteMudou` quando um alvo difere do lido. É uma exceção nova em `erros.py`,
subclasse de `Reprovado` (código REPROVADO, já tratado em `__main__`), e nomeia o arquivo. A mensagem ao usuário continua com o
chamador, que captura a exceção quando precisa da frase própria. Por exemplo, `termos validar`
mantém "o protocolo mudou durante a execução; nada foi gravado nele". Depois de gravar, o cache
do contexto passa a ter o texto novo (spec: "Uma execução vê o que ela mesma gravou").

**D4. Adapters do destino.** O padrão é o disco: relê o arquivo com `newline=""`, compara sem a
diferença de CRLF, devolve o CRLF ao texto quando o original o tinha e grava por
`arquivos.grava` ou `arquivos.grava_varios`. O outro adapter é a memória:
`Contexto.com_destino_em_memoria()` devolve uma cópia cujo "disco" é um dict iniciado com os
textos lidos. O autoteste altera esse dict para simular a edição do pesquisador e afirma sobre
ele. Os dois adapters tornam o seam real.

**D5. `mudou_desde_a_leitura` e `caminho=` saem.** A função sai de `geracao.py`, e o
parâmetro `caminho` sai de `geracao.gera`, porque ambos passam a ser internos ao adapter de
disco. `catalogo.gera(caminho=)` grava saída e fica fora.

## Risks / Trade-offs

- [O cache de `fonte_bruta` muda a leitura dentro de um comando: a segunda leitura deixa de ver
  uma edição externa feita no meio.] → É o comportamento desejado, porque o comando trabalha
  sobre uma leitura coerente. O autoteste do bloco 2 confirma que nenhum comando dependia de
  reler o disco.
- [`buscas importar` grava o Zotero antes do registro, e a recusa vem depois da coleção criada.]
  → `importa_preparada` já declara que a coleção criada fica e que a repetição só acrescenta o
  que falta. A mensagem da recusa pede a repetição.
- [`termos/registro.grava` hoje funde a edição externa do arquivo de termos (parte do disco); a
  partir desta change, recusa.] → É a mudança pedida. O cenário da spec a cobre.

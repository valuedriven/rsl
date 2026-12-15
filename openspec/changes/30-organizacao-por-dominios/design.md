# Design

## Context

`src/rsl` tem três camadas técnicas parcialmente aplicadas (`dominio/`, `adaptadores/`,
`integracoes/`) e 23 módulos soltos na raiz. As conferências de arquitetura do autoteste são
listas de proibição pontuais (`autoteste/direcao.py`, `autoteste/dominio_do_protocolo.py`,
`autoteste/adaptadores.py`). Uma delas deixa passar o caminho `dominio/termos.py` →
`geracao` → `adaptadores`. Há ciclos `adaptadores` ↔ `cobertura` (com import de privados),
`adaptadores` ↔ `geracao` e `dados` ↔ `coerencia`. Além disso, `contexto.py` e `config.py`, que
são suporte, importam `adaptadores`, `termos` e `busca`.

Os comandos se ligam por nome de módulo em `tabela_de_comandos.COMANDOS` (`importlib`), e não por
import, de modo que a tabela é a raiz de composição.

## Goals / Non-Goals

**Goals:** um domínio por conceito da revisão, com a dependência por lista de permissões
conferida no autoteste; a interface do domínio é o seu pacote; mapa visível por comando; specs
na mesma divisão; comportamento dos comandos inalterado.

**Non-Goals:** mudar saída, código de saída ou nome de comando; unificar a normalização do DOI
entre `chave_dedup` e `normaliza`, porque mudaria o identificador das execuções já registradas
(fica como pendência do pesquisador); substituir o `dict` da carga do protocolo por objetos;
dividir os arquivos do autoteste por domínio; criar pasta de domínio sem código.

## Decisions

### D1. Domínios e dependências permitidas

| Domínio | Conteúdo | Pode depender de |
| --- | --- | --- |
| `questao` | questão, facetas, `[protocolo] geral` | — |
| `controle_terminologico` | quadro, termos, tesauros, padronização, flexão, núcleo da faceta | questao |
| `criterios` | elegibilidade, destino do critério por base | questao |
| `fontes` | `bases` (identidade, adaptador, sondagens, leitores de exportação), `acervos`, `sementes` | — |
| `expressoes` | strings por faceta, expressões, composição genérica, ensaio lexical nas sementes | questao, controle_terminologico, fontes |
| `busca` | estratégia, procedimento, cobertura, sincronia, execução, importação, cópias, complemento, vigência; `busca/avaliacao` (indicadores, recuperação, anatomia, sensibilidade, fidelidade, simulação, derivação, revocação) | questao, controle_terminologico, criterios, fontes, expressoes |
| `estudos` | registro → estudo: deduplicação, referências, portfólio | fontes, busca |
| `selecao` | filtragens, concordância, contagens do PRISMA (`auditoria_corpus`) | criterios, busca, estudos, gestao |
| `extracao` | formulário (IO 4), fichas — sem código | estudos, selecao |
| `analise` | bibliometria, análise de conteúdo — sem código | fontes, estudos, extracao |
| `gestao` | plano, equipe (revisor) — sem código | — |
| `protocolo` | documento IO 1: carga, procedimentos, instrumentos, `protocolo validar` | questao, controle_terminologico, criterios, fontes, expressoes |
| `relato` | protocolo legível, fluxograma, relatório | todos os anteriores |
| `projeto` | avaliação do projeto, panorama, catálogo do guia, pendências | todos |

O núcleo compartilhado (`identidade`: normalização do DOI, nome de arquivo, chave de
deduplicação) e o suporte (linha de comando, configuração, contexto, arquivos, integrações,
esquema e gramática, saída, erros, cache, markdown) não importam domínio.

A distinção entre a base como fonte e a busca segue o que o `README.md` já separa: em
`fontes/bases` fica o que a base faz (`adaptador.toml`, `sondagens.toml`); em `busca`, o que
se decide fazer nela (`estrategia.toml`, `procedimento.md`, `execucoes.toml`).

Registro e estudo são entidades distintas do domínio `estudos`, por decisão do pesquisador. Esta
change só fixa o lugar das duas; o comportamento que as distingue fica para a change que
implementar a seleção.

### D2. Mapa como dado de código, no suporte

O mapa é uma tabela em `src/rsl/dominios.py` (suporte), lida pela conferência e por
`projeto mostrar --dominios`. Ela entra também no `README.md` §Mapa, por citação do comando, sem
transcrição. Descartada: declaração em cada `__init__.py`. Com ela, o domínio sem pasta não
teria onde declarar as suas dependências.

### D3. Suporte fica na raiz de `src/rsl`

O suporte é uma lista fechada de módulos da raiz, mais `arquivos/` e `integracoes/`. Movê-lo
para `suporte/` reescreveria mais de 160 imports (só `erros`, `saida`, `arquivos`, `markdown` e `config` somam
54 + 31 + 29 + 26 + 22 módulos importadores, fora o autoteste) sem ganho de localidade. `__main__.py` fica na
raiz por exigência de `python -m rsl`.

### D4. Conferência única, por lista de permissões

`autoteste/dominios.py` substitui `direcao.py`, `adaptadores.py` e a primeira conferência de
`dominio_do_protocolo.py`; a segunda, de `ELEMENTOS` contra o contrato, continua. Ela percorre
os imports por AST, como hoje, inclusive os feitos dentro de função. A dimensão "módulo fora do
mapa" só entra no último bloco de código, quando a migração termina. Até lá, a conferência de
dependências vale para os domínios já migrados. Isso não afrouxa nada: as conferências antigas
continuam até serem substituídas.

### D5. Quebra das dependências que cruzam o mapa

- `geracao.nucleo` e `esperada` (núcleo da faceta) vão para `controle_terminologico`, de onde
  `dominio/termos.orfas` os usa; a STR esperada com plural (`esperada_str`) e a gravação da STR
  ficam em `expressoes`.
- `cobertura._mesmo_termo` e `_radical_alcanca` vão para `controle_terminologico` como
  interface pública (são regra de termo). `busca` os importa dali.
- `contexto.arquivo_da_base`, `caminhos_termos`, `texto_validacao` e a conferência da cópia do
  Zotero passam a funções dos domínios donos, que recebem `ctx`. `Contexto` guarda só leitura
  genérica por chave e cache.
- `config.py:455` deixa de importar `adaptadores`: o nome fixo dos arquivos da pasta da base é
  dado de configuração e passa para o suporte. `origem_padrao` sai de `dominio/comum` para
  `config`.
- A carga do protocolo (`dominio.carrega`) vai para `protocolo`. Os domínios a montante
  (questao, controle_terminologico, criterios, fontes, expressoes) recebem o `dict` como
  parâmetro e não importam `protocolo`. Se um comando deles precisar da carga, ele a obtém por
  `ctx.protocolo()`, que chama a carga registrada pela raiz de composição, como as declarações
  do esquema já se registram hoje. Esse ponto se decide no bloco 3: se o registro não couber,
  parar e relatar, sem abrir exceção no mapa.
- `coerencia.py` e `dados.py` se dissolvem: cada conferência vai para o domínio do artefato que
  ela confere, e os comandos `protocolo validar`, `buscas validar` e `corpus validar` ficam em
  `protocolo`, `busca` e `estudos`.

### D6. Specs por domínio

Ao fim, `openspec/specs/<capacidade>` passa a `openspec/specs/<domínio>/<capacidade>`, e os
deltas abertos acompanham a mudança. Verificado num projeto descartável: o OpenSpec 2.1.0
lista, mostra e arquiva um delta com MODIFIED e ADDED numa capacidade aninhada.

## Risks / Trade-offs

- **Conflito com changes abertas.** As changes 28 e 29 tocam `busca/`. Mitigação: aplicar esta change
  depois de arquivar as duas; cada bloco começa com `git merge main`.
- **Autoteste com nomes internos.** As demonstrações `_desligada` trocam atributos de módulo por
  nome. Mover o módulo quebra o caso em silêncio, se o nome antigo continuar importável.
  Mitigação: nenhum módulo de transição nem reexportação; o import antigo falha alto.
- **Tamanho.** O pacote tem cerca de 59 mil linhas, e quase todo módulo muda de import. O risco
  é de omissão, não de lógica. Mitigação: um domínio por bloco, com o autoteste completo no fim de cada um.

# Design

## Context

O parser é montado em `src/rsl/__main__.py` (26 componentes, 43 comandos). `catalogo.py` importa
`_parser` do ponto de entrada para listar os comandos. As listas fechadas de ações e de
placeholders estão em `interface-de-comando` e são conferidas percorrendo o parser. A
hierarquia de entidades é a de `organizacao-por-entidades` (`[protocolo]`, `[gestao]`,
`[execucao]` no `config.toml`); a 05 acrescenta `corpus contar`.

Divergências levantadas no parser do `main` (2026-12-10):

| Opção | Formas atuais |
| --- | --- |
| `--retorno` | `RETORNO` (importar); repetível por ordem de consulta (sondagem); `NIVEL RETORNO` (diagnóstico da recuperação) |
| `--exportacao` | `ARQUIVO` (sondagem); `NIVEL ARQUIVO` (diagnóstico da recuperação) |
| `--data-hora` | padrão "agora" (importar); obrigatória e sem padrão (sondagem, diagnóstico) |
| `--lote` | `MANIFESTO` (importar); `ARQUIVO` de folha (sondagem); mesma regra de recusa em bloco |
| `--force` | baixa de novo as cópias de execução; não tem relação com gravação |

## Goals / Non-Goals

**Goals:** um só nome para cada coisa, o mesmo do arquivo ou da pasta da entidade; cada opção
com uma única regra, garantida pela forma como é declarada.

**Non-Goals:** mudar o cálculo de algum comando; renomear chave do `config.toml`.

## Decisions

### D1. Forma `<componente> <verbo> [opções]`

O componente é um nó da hierarquia revisão → entidade → componente. Usa-se o nó mais
específico que contém o objeto do comando: o terceiro nível quando o objeto é um
componente, a entidade (`protocolo`, `execucao`) ou a raiz (`revisao`) quando o comando
atravessa vários. Todo o resto vai em opção, inclusive o que hoje é posicional (`--base`,
`--expressao`, `--arquivo`, `--sondagem`, `--faceta`, `--idioma`, `--termo`,
`--componente`).

O que a avaliação mede (recuperação, fidelidade, sensibilidade, cobertura, indicadores,
procedimento) é **atributo** do componente e vai em opção sem valor. Quando o verbo tem mais
de um atributo no componente, exatamente um é obrigatório. Um atributo escolhe o objeto,
nunca o verbo: `termos buscar --sugerir` continua recusado.

*Alternativas:* (a) três níveis `<entidade> <componente> <verbo>`, mais longos e sem ganho de
desambiguação, porque o componente já identifica a entidade; (b) alvo posicional
`<componente> <verbo> <alvo>`, em que o alvo seria um segundo componente disfarçado e as
opções mudariam conforme ele. O pesquisador propôs a forma D1 (2026-12-10).

*Custo aceito:* `--base wos` em vez de `wos`. As opções são nomeadas e podem vir em qualquer
ordem.

### D2. Mapeamento (proposto; revisar antes do apply)

| Atual | Novo |
| --- | --- |
| `projeto mostrar` | `revisao mostrar` (as vistas `--mapa`, `--etapas`, `--fluxo`… seguem como atributos) |
| `projeto avaliar` | `revisao avaliar` |
| `configuracao mostrar` | `revisao mostrar --configuracao` |
| `gramatica mostrar` | `revisao mostrar --gramatica` |
| `dependencias mostrar [COMPONENTE]` | `revisao mostrar --dependencias [--componente COMPONENTE]` |
| `dependencias validar` | `revisao validar --dependencias` |
| `dependencias atualizar` | `revisao atualizar` |
| `autoteste executar` | `codigo validar` |
| `pendencias mostrar` | `pendencias mostrar` |
| `documentos validar` | `protocolo validar` |
| `protocolo gerar` | `protocolo gerar` |
| `catalogo gerar` | `guia gerar` |
| `termos validar/padronizar/migrar/buscar/sugerir` | sem mudança de nome |
| `versoes validar FACETA IDIOMA TERMO` | `termos validar --versao --faceta F --idioma I --termo T` |
| `strings gerar` | `expressoes gerar` |
| `cobertura ensaiar` | `expressoes ensaiar --cobertura` |
| `expressoes derivar` | `expressoes contar` |
| `sementes sincronizar` | `sementes sincronizar` |
| `dados validar` | `execucao validar` |
| `base iniciar BASE` | `buscas iniciar --base B` |
| `base gerar [BASE]` | `buscas gerar --procedimento [--base B]` |
| `indicadores gerar [BASE]` | `buscas gerar --indicadores [--base B]` |
| `sondagem executar BASE SDn` | `buscas sondar --base B --sondagem SDn` |
| `execucoes importar/obter/expurgar` | `buscas importar/obter/expurgar` |
| `execucoes versoes` | `buscas versionar` |
| `recuperacao medir` / `diagnosticar BASE` | `buscas medir --recuperacao` / `buscas diagnosticar --recuperacao --base B` |
| `fidelidade medir BASE EXPRESSAO ARQUIVO` | `buscas medir --fidelidade --base B --expressao E --arquivo A` |
| `sensibilidade medir/diagnosticar/simular BASE` | `buscas medir/diagnosticar/simular --sensibilidade --base B` |
| `registros deduplicar/complementar/derivar` | `corpus deduplicar/complementar/derivar` |
| `filtragem derivar` | `corpus filtrar` |
| `corpus contar` (05) | sem mudança |

Componentes resultantes: `revisao`, `codigo`, `pendencias`, `protocolo`, `guia`, `termos`,
`expressoes`, `sementes`, `execucao`, `buscas`, `corpus`. Ficam fora `procedimentos` e
`busca`, já recusados como nomes antigos.

Lista de verbos: sai `executar` (passa a `validar` e `sondar`) e `versoes`, que é substantivo
(passa a `versionar`); entram `contar`, `filtrar` e `migrar`, que o parser já usa e a lista não
tinha.

Escolhas de fronteira abertas à revisão: `codigo` para o autoteste, que não é entidade da
revisão; cobertura como atributo de `expressoes` (é a expressão ensaiada contra as sementes)
e não de `sementes`; contagens das expressões em `expressoes contar`, e não em `buscas`.

### D3. Tabela declarativa de comandos e registro de opções

Um módulo próprio guarda a tabela: componente, verbo, ajuda, atributos e opções de cada
comando, e o caminho da função que o executa, em texto. O ponto de entrada monta o argparse
a partir da tabela; o catálogo lê a tabela sem importar o ponto de entrada.

As opções são declaradas **uma vez**, num registro (nome → placeholder, aridade, ajuda
base, se grava), e os comandos as citam pelo nome. Duas regras para a mesma opção ficam
impossíveis por construção. A conferência de construção passa a percorrer a tabela:
componente e verbo fora das listas, atributo sem exclusividade e comando que grava sem
`--gravar` reprovam.

*Alternativa:* manter o argparse escrito à mão e conferir as opções por varredura. Foi
descartada porque detecta o defeito em vez de impedi-lo (AGENTS.md §8).

### D4. Uma regra por opção

- Valor que se refere a uma das várias consultas submetidas vem precedido do identificador
  dela, e a opção é repetível: `--retorno CONSULTA RETORNO` na sondagem (como
  `--mensagem CONSULTA TEXTO` já é) e `--retorno NIVEL RETORNO` no diagnóstico. Com uma
  consulta só (importação), `--retorno RETORNO`. O mesmo vale para `--exportacao`.
- `--data-hora` é sempre obrigatória ao registrar e não tem padrão. O padrão "agora" da
  importação registra a hora da importação como se fosse a da consulta, o que fere a
  rastreabilidade.
- `--lote MANIFESTO`: um arquivo TOML com as entradas do registro individual, todas
  conferidas antes de gravar; uma recusa impede todas. A folha preenchida da sondagem é um
  manifesto.
- `--rebaixar` substitui `--force`.
- `--gravar` é a única via de escrita em fonte ou registro (`[protocolo]`, `[gestao]`,
  `[execucao]`, Zotero). Hoje gravam sem ele `sondagem executar --retorno|--lote`,
  `execucoes importar` e `base iniciar`. Saída regenerável (`[saidas]`) e cache
  (`[temporarios]`) não exigem a opção.
- `--json` em todo `mostrar` e `validar`.

### D5. Nomes antigos

Componente fora da lista fechada termina com USO, sem alias nem encaminhamento, como nas
renomeações anteriores. O autoteste prova a recusa com uma amostra de cada grupo retirado e
falha quando um grupo antigo é reintroduzido numa cópia da tabela.

## Risks / Trade-offs

- [A troca de nomes deixa citações órfãs em skills, guia, README e specs] → troca atômica
  num só bloco, e `guia gerar` acusa a citação de comando inexistente antes do commit.
- [Atributo obrigatório e exclusivo não é nativo no argparse] → é validado ao montar o
  parser a partir da tabela (D3), e não em cada comando.
- [Ter de digitar `--base`] → custo aceito em D1.
- [Deltas de citação em cerca de 29 specs] → geradas depois que o mapeamento D2 for aprovado,
  para não reescrevê-las a cada ajuste.

## Migration Plan

Troca de uma vez, sem alias. Para reverter, reverte-se o merge da branch.

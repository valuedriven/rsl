# Design

## Contexto

Situação verificada em 2026-12-10, no `main` em `6fd5c0d`, antes da 06, que reparte as
conferências de `coerencia.conferir` e `coerencia.relatos` entre os componentes sem mudar
nenhuma regra. Este inventário deve ser refeito na tarefa 1.1.

- **Regras do QT em `coerencia.py`:** `problemas_sincronia`, `problemas_equivale`,
  `problemas_classificacao`, `problemas_repeticao`, `mesma_forma`, `grupos_duplicata`,
  `problemas_duplicata`, `validacao_completa`, `divergencias_estritas`,
  `relatos_classificacao`, `grafia_entre_idiomas`, `grupos_forma_entre_idiomas`,
  `formas_entre_idiomas` e `relatos_estruturais`.
- **Ciclo:** `coerencia.py` importa `termos.decisao`, `termos.registro` e `termos.quadro`
  dentro de funções. Na outra direção, `termos/validacao.py`, `termos/quadro.py` e
  `termos/padronizacao.py` importam de `coerencia` também dentro de funções.
- **Tipos:** `Problema` e `Relato` estão em `achados.py`, e `Resultado` está em
  `coerencia.py`. `termos/validacao.py` importa `Resultado` de `coerencia`.
- **Inventário refeito na 1.1 (2026-12-11, no `main` depois da 07):** o do Contexto continua
  valendo. Imports tardios de `coerencia` em `termos`: `quadro` (`mesma_forma`,
  `grupos_duplicata`), `padronizacao` (`grupos_forma_entre_idiomas`) e `validacao`
  (`Problema`, `Resultado`, `problemas_classificacao`, `problemas_duplicata`,
  `divergencias_estritas`, `validacao_completa`, `relatos_classificacao`, `mesma_forma`).
  De `termos` em `coerencia`: `decisao`, `quadro` e `registro`. Consumidores de fora:
  `dados` (`Problema`, `Resultado`), `avaliacao/registro` e `avaliacao/comandos`. Trocas do
  autoteste em `autoteste/validacao.py` sobre regras do QT: `validacao_completa`,
  `mesma_forma`, `grupos_duplicata`, `grafia_entre_idiomas` e `normaliza_termo`.
- **Autoteste:** troca regras de `coerencia` pelo nome (as docstrings dizem "Nomeada para que
  o autoteste a troque") e lê privados de `termos/validacao` e de `termos/registro`.
- **As normalizações de termo não são cópias umas das outras.** Na revisão de arquitetura de
  2026-12-10, foram descritas como "cinco noções do mesmo termo", e isso foi retificado:
  - `normaliza_termo` é a identidade do termo no quadro (decisão de 2026-12-07);
  - `grafia_entre_idiomas` é a comparação entre idiomas, que mantém o acento (decisão de
    2026-12-01);
  - `cobertura._mesmo_termo` é o alcance com flexão;
  - `termos/registro._forma` serve só para ordenar a semelhança de grafia na busca em
    tesauro;
  - `caixa_baixa` é a recomendação de padronização.

## Objetivos

- O pacote `termos` é o dono das regras de consistência do QT.
- `termos/*` nunca importa `coerencia`. A direção `coerencia` para `termos` é permitida, com
  import no topo do módulo.
- Nenhum import tardio sobra para contornar o ciclo.

Fora dos objetivos: mudar qualquer regra ou mensagem; mudar quem chama a conferência dos
termos, que a 06 define.

## Decisões

1. **Destino.** As regras vão para um módulo novo do pacote `termos`, dedicado à consistência
   do quadro. Duas alternativas foram descartadas:
   - pôr as regras em `termos/validacao.py`: ele já mistura regra e impressão e tem mais de
     1200 linhas;
   - pôr as regras em `termos/quadro.py`: ele edita o quadro, não o confere.
2. **`Resultado` em `achados`**, que já define os outros tipos de achado. `coerencia`, `dados`
   e `termos` passam a importá-lo dali, sem reexportação.
3. **Sem reexportação em `coerencia`.** Os consumidores (`avaliacao/registro`, a conferência
   dos termos e a do protocolo, depois da 06) passam a chamar o novo módulo diretamente.
4. **Conferência por construção, em direção única.** Decisão do pesquisador ao executar a
   change (2026-12-11): `coerencia` importa `termos.consistencia` (e `termos.registro` e
   `termos.decisao`, se precisar) no topo do módulo, sem import tardio; `termos/*` nunca
   importa `coerencia`. O ciclo some; só a direção `termos` para `coerencia` se proíbe. O
   autoteste passa a reprovar import de `rsl.coerencia` em `rsl.termos`, o que se demonstra
   com um módulo sintético que o contenha. Por isso `problemas_sincronia` e
   `problemas_classificacao`, que usam `termos.registro` e `termos.decisao`, ficam do lado
   de `termos`, em `consistencia`.

## Riscos / Trade-offs

- [O autoteste troca regras por atributo de módulo, e uma troca em `coerencia` passaria a não
  ter efeito] → cada troca é reapontada ao novo dono. A prova de que o caso reprova com a
  regra trocada é repetida: uma troca que não tem mais efeito faria o caso passar em
  silêncio.
- [A 06 muda quem chama essas regras] → a 08 só começa com a 06 arquivada.

## Plano de migração

Sem migração de dados. Para reverter, reverte-se o merge da branch.

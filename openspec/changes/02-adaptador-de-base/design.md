# Design

## Contexto

Situação verificada em 2026-12-10, no `main` em `b3d1410`:

- **Quatro módulos fazem o caminho da expressão à consulta.** `fonte.py` (1180 linhas) lê e
  valida os três arquivos da pasta da base (esquema, capacidades, sondagens, relações,
  sementes na prosa, variantes, plural, teto). `procedimentos.py` (1303) junta a `Composicao`
  (≈170–663), o render do `procedimento.md` com roteiros e ensaios (≈664–1127), a igualdade
  entre gerado e gravado, `base gerar` e `base iniciar`. `derivado.py` (118) só memoiza a
  composição e a projeta no derivado. `busca/leitores.py` (192) lê RIS, WoS e CSV.
- **Consumidores espalhados:** `composicao_da_base` em `busca/execucao`, `busca/indicadores`,
  `busca/anatomia`; `problemas_igualdade` em `coerencia`, `busca/execucao`,
  `avaliacao/registro`; `base_derivada` em `coerencia`, `dados`, `busca/derivacao`,
  `avaliacao/registro`; `sondagens.py` instancia `Composicao` e importa de `fonte.py` a leitura
  do bloco, das relações e a ordem das sondagens. Há imports tardios para evitar ciclo
  (`derivado` ↔ `procedimentos`).
- **`valida_esquema` mora em `fonte.py`** mas é genérico: usam-no `protocolo_toml`, `flexao`,
  `avaliacao/rubrica` e o autoteste (31 linhas fora de `fonte.py`).
- **`idiomas_do_termo`** vem de `geracao.py` e é reexportado por `procedimentos.py`
  (`busca/derivacao` e o autoteste importam dali).
- **Autoteste, dois tipos de monkeypatch:** (1) troca de I/O ou de colaborador —
  `PR.cria_pasta_atomica` para capturar a gravação de `base iniciar`, `SO.Composicao` para
  injetar compositor; (2) o padrão `_desligada`, que desliga uma conferência para demonstrar
  que sem ela o defeito passaria (AGENTS §8), também usado em `busca` e `lote`. O compositor
  defeituoso de `autoteste/derivado.py` já entra por parâmetro (`base_derivada(...,
  composicao=)`).

## Objetivos

- Um pacote `src/rsl/adaptadores/` com interface única por sigla; nenhum código fora dele
  importa os seus módulos internos.
- Um interpretador e N arquivos de dados: o `adaptador.toml` é o seam; nenhum módulo por base.
- Retirar do autoteste os monkeypatches do tipo 1. As demonstrações `_desligada` (tipo 2)
  ficam, apontando para os módulos novos: são testes de mutação e, por natureza, internos
  (decisão do pesquisador em 2026-12-10).

Fora dos objetivos: mudar comportamento observável (ver proposta); mexer em `sondagens.py`
além dos imports e da obtenção do compositor; os monkeypatches de `sondagens`, `dados` e
`busca` que não tocam o adaptador.

## Decisões

1. **Divisão por papel.**

   | Módulo | Recebe |
   | --- | --- |
   | `adaptadores/__init__.py` | a interface (decisão 2) e nada mais |
   | `adaptadores/pasta.py` | leitura e validação da pasta da base: `le_fonte`, bloco, sondagens, relações, situação calculada, sementes na prosa (de `fonte.py`) |
   | `adaptadores/capacidades.py` | esquema do adaptador: `_valida_adaptador`, capacidades calculadas, lastro (`sem_lastro`, `_exige_capacidade`), variantes, plural, teto |
   | `adaptadores/composicao.py` | `Composicao` e as funções de montagem (`literal`, `grupo`, `flexiona`, `grupo_de_dois`, `vigentes`) |
   | `adaptadores/derivado.py` | derivado da base e o seu memo (`derivado.py` inteiro) |
   | `adaptadores/procedimento.py` | render do `procedimento.md`, roteiros, ensaios, igualdade e diferença, `base gerar` |
   | `adaptadores/inicio.py` | `base iniciar` |
   | `adaptadores/leitores.py` | `busca/leitores.py` |

   Os nomes e o corte fino entre `pasta` e `capacidades` se confirmam no apply; a regra é a
   separação por papel. `fonte.py`, `procedimentos.py`, `derivado.py` e `busca/leitores.py`
   deixam de existir, sem reexportação.

2. **Interface por sigla.** `adaptadores.da_base(ctx, d, sigla, flexao=True, lastro=True)`
   devolve um objeto com a fonte lida, a composição, o derivado (memoizado), a forma de
   execução, o texto do procedimento, o roteiro de uma sondagem e as sondagens que bloqueiam.
   No nível do pacote ficam as operações que não são de uma base: `gerar` (todas ou as
   siglas dadas), `iniciar`, `problemas_igualdade`, `le_exportacao` (o leitor escolhe pelo
   formato do arquivo, não pela base) e os `cmd_*`, que o `__main__` passa a apontar. Ficam
   também os ajudantes sem estado que os consumidores já usavam e que não pertencem a uma
   base — leitura de bloco e de relação, ordem e selo das sondagens, prosa, constantes dos
   leitores e da composição —, porque a decisão 6 proíbe importar submódulos de fora do
   pacote; o resto continua interno. `composicao_da_base` e `base_derivada` deixam de ser a
   via dos consumidores, absorvidos pelo objeto; a assinatura exata se fixa no apply.

   *Alternativa descartada:* expor funções soltas por papel (`le_fonte`, `composicao_da_base`,
   `base_derivada`), como hoje. Mantém o consumidor ciente da ordem fonte → composição →
   derivado, que é justamente o que a proposta quer esconder.

3. **Compositor pelo `Contexto`.** O `Contexto` passa a carregar a classe compositora (padrão
   `Composicao`) e ganha `com_composicao(Classe)`, no mesmo molde de `com_integracoes` da
   change 01. `da_base` lê dali; o parâmetro `composicao=` de `base_derivada` deixa de existir,
   e `sondagens.py` deixa de instanciar `Composicao` diretamente. Compositor diferente do
   padrão continua fora do memo (regra atual de `base_derivada`).

   *Alternativa descartada:* parâmetro `composicao=` atravessando `sondagens` até a
   interface. Espalha o seam por assinaturas de comando, o que a 01 retirou.

4. **Gravação de `base iniciar` sem captura.** O autoteste aponta a pasta da base para um
   diretório temporário pela configuração e lê o que foi gravado, em vez de trocar
   `cria_pasta_atomica`.

5. **`valida_esquema` sai para `gramatica.py`**, ao lado das declarações que ele confere
   (`gramatica.py` só importa `re`, sem risco de ciclo). Assim `protocolo_toml`, `flexao` e
   `avaliacao/rubrica` não passam a depender do pacote de adaptadores. `idiomas_do_termo`
   passa a ser importado de `geracao.py` por quem o usa.

6. **Garantia por construção.** Conferência do autoteste: módulo de `src/rsl/` fora de
   `src/rsl/adaptadores/` e de `src/rsl/autoteste/` que importe `rsl.adaptadores.<submódulo>`
   reprova; demonstrada reprovando com um módulo sintético que o faça. A exceção do autoteste
   existe por causa das demonstrações `_desligada`.

## Riscos

- **Comportamento alterado sem querer** numa movimentação de ~2,8 mil linhas. Mitigação:
  autoteste por bloco; antes e depois, `documentos validar`, `dados validar`, `base gerar --copia` sem
  `--gravar` (todas as bases) e `projeto mostrar --copia` com saída idêntica; `git diff` vazio
  em `execucao/buscas/` depois de `base gerar --copia --gravar` no worktree.
- **`_desligada` apontando para o nome antigo** passa a trocar um atributo que ninguém lê, e a
  demonstração "o caso falharia" reprova — o que é o sinal certo. Mitigação: o autoteste
  completo acusa; nunca afrouxar a demonstração, corrigir o alvo.
- **Memo quebrado pela mudança de chave** (o `Contexto` ganha campo). O digest de
  `_chave_derivacao` não lê o `Contexto` inteiro; conferir que `autoteste/derivado` continua
  aprovando o reuso do memo.

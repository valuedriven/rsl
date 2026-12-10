# Design

## Contexto

Situação verificada em 2026-12-10, no `main` em `6fd5c0d`, antes da 06. A 06 muda nomes de
comando e reparte as conferências, mas não muda nenhuma regra. As contagens abaixo
descrevem esse estado e devem ser medidas de novo na tarefa 1.1.

- **Vocabulário em dois lugares.** Os status e os estados da execução estão em `dados.py`
  (`STATUS_EXECUCAO`, `ESTADOS_EXECUCAO`) e em `busca/registro.py` (`STATUS_VALIDOS`,
  `ESTADOS`). Além disso, `"expurgada"` aparece escrito por extenso em 13 pontos de produção.
- **Execução vazia.** `busca/registro.vazia` diz ser o único predicado do caso vazio.
  - Há uma cópia igual em `busca/copias._vazia`.
  - Há duas variantes estritas, que exigem um inteiro, em `dados.problemas_registro` e em
    `dados.pendencias_artefatos`.
  - Num registro bem formado, as quatro dão o mesmo resultado. Num registro sem
    `registros_lidos`, a cópia trata a execução como vazia e a variante estrita não; a
    conferência reprova esse registro de qualquer forma.
- **Caminho do registro.** `busca/registro.caminho_do_registro` existe, mas o caminho é
  remontado com `config.arquivo_da_base(sigla, "execucoes")` em `arquivos_das_bases`,
  `le_registro_agregado`, `dados.problemas_registro`, `dados.pendencias_artefatos` e
  `avaliacao/registro`.
- **Caminho do cache.** `busca/registro.exportacao` se declara o ponto único, mas o caminho é
  refeito em `busca/execucao._cache` e em `avaliacao/estado`.
- **Leitura.**
  - `Contexto.fonte_bruta` lê o `execucoes.toml` como parte da pasta da base, e nenhum
    leitor do registro usa esse texto.
  - `busca/registro.arquivos_das_bases` lê o arquivo de novo do disco, e por isso
    `Contexto.com_fontes` não substitui o registro no autoteste.
  - `avaliacao/estado` e `dados.pendencias_artefatos` refazem por conta própria o caminho
    ler → agregar → filtrar.
- **Sondagens.** A gravação e a recusa estão em `sondagens.py`. A conferência dos resultados
  já registrados está em `dados.problemas_sondagens_registradas`, que compartilha com a
  gravação só `selo_divergente`.
- **Código sem chamador**, a confirmar na 1.1: `dados.le_json`, `dados.exige_json` e
  `dados.le_registro`. O leitor ativo é `busca/registro.le_registro`.
- **Autoteste.** Em `autoteste/busca.py`, o caminho e a leitura do registro são
  reimplementados (`_caminho_do_registro`, `_execucoes_da_base`), e o registro é montado em
  disco com `write_text`. Há montagem equivalente em `autoteste/corpus.py` e
  `autoteste/zotero.py`.

## Objetivos

- Cada registro da pasta da base tem um só dono, que o lê, grava e confere, e define o
  vocabulário e os predicados dele.
- Nenhum outro módulo monta o caminho do registro nem o do cache, nem decide se uma execução
  é vazia ou ativa.
- O autoteste das regras usa o registro em memória pelo `Contexto`. O disco fica só para os
  casos de leitura e gravação.

Fora dos objetivos:
- mudar o texto gravado, a mensagem, o código de saída ou o comando que executa cada
  conferência;
- esquema declarativo do registro (com `TabelaFonte`), que mudaria as mensagens.

## Decisões

1. **Dois donos, não um pacote.** Uma alternativa seria um único pacote de "registros da
   base". Foi descartada: os dois arquivos não têm vocabulário em comum, e o que compartilham
   (a pasta da base) já pertence a `adaptadores/pasta` e ao `Contexto`. Ficam assim:
   - `busca/registro` é o dono do `execucoes.toml`: absorve `busca/registro_toml`, o
     vocabulário que hoje está em `dados.py` e `problemas_registro`;
   - `sondagens` é o dono dos resultados do `sondagens.toml`: absorve
     `problemas_sondagens_registradas`.

   `dados.py` fica só com o que não é desses registros, ou desaparece se nada sobrar. A
   distribuição final se decide no apply, a partir do que a 06 deixar.

2. **Leitura pelo `Contexto`.** O dono lê o registro a partir do texto que `fonte_bruta` já
   carrega, e não do disco. Assim `com_fontes` substitui o registro, e a cópia em memória
   cobre o registro como já cobre a gramática. A alternativa era manter a leitura do disco em
   `arquivos_das_bases`. Ela foi descartada porque mantém dois caminhos de leitura e obriga o
   autoteste a gravar no disco.

3. **Um predicado da execução vazia, aplicado depois do esquema.** A conferência continua
   reprovando `registros_lidos` que não seja inteiro, com a mesma mensagem. Depois dessa
   checagem, todos os pontos chamam o mesmo predicado. Nos registros que a conferência
   aprova, nenhum comando muda de resultado.

4. **Vocabulário pelo dono.** Status e estados aparecem uma vez só. O nome por extenso
   (`"expurgada"`) fica só no dono e nos textos de mensagem.

5. **Conferência por construção.** O autoteste passa a reprovar quando um módulo de produção
   fora do dono:
   - monta o caminho `arquivo_da_base(..., "execucoes")`;
   - monta o caminho do cache de `temporarios.execucoes`;
   - lê `registros_lidos` para decidir se a execução é vazia.

   A reprovação precisa ser demonstrada com um módulo sintético para cada proibição, como na
   03.

6. **Autoteste.** Os casos de regra passam a montar o registro com `com_fontes`, e os
   auxiliares próprios do autoteste (`_caminho_do_registro`, `_execucoes_da_base`) saem. Os
   casos de leitura e de gravação continuam em pasta temporária.

## Riscos / Trade-offs

- [A 06 muda as mesmas funções] → a 07 só começa com a 06 arquivada. A tarefa 1.1 refaz o
  inventário a partir do código que a 06 deixar.
- [Registro malformado tratado de outro jeito fora da conferência] → a decisão 3 mantém a
  conferência como porta de entrada. As saídas de referência da 1.1 comparam o caso com e sem
  registro malformado.
- [Leitura pelo `Contexto` muda o momento da leitura] → o registro passa a ser lido quando a
  pasta da base é carregada. A gravação continua pelo pacote `arquivos`, e uma releitura
  depois de gravar passa a usar um `Contexto` novo. Isso se confere nos comandos que gravam e
  depois relatam.

## Plano de migração

Sem migração de dados: nenhum arquivo do projeto muda. Para reverter, reverte-se o merge da
branch.

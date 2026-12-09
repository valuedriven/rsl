# Design

## Contexto

`[execucao] registro` é um JSON de 103 KB com 43 execuções; 70 % do volume é o campo `texto`
(a consulta), em que toda aspa vira `\"` (medição de 2026-12-09, na change
`decomposicao-do-protocolo`, de onde esta foi separada). Leitura medida: 1,7 ms.

Dependência: o escritor `toml_texto` e a edição de valor único (`toml_edicao`) vêm da change
`decomposicao-do-protocolo`; esta se aplica depois do merge dela no main.

## Decisões

1. **Mesmo esquema lógico.** `[bases.BDn]` e `[[bases.BDn.execucoes]]`, com os mesmos campos;
   só o formato muda. `texto` em string literal multilinha (`'''`), que guarda a consulta sem
   escape; a consulta que contenha `'''` usa a forma que o escritor `toml_texto` já adota
   quando a literal não a guarda.
2. **Escritor textual.** Escrito pelos comandos de execução que alteram o registro
   (`execucoes importar`, `execucoes versoes --gravar`, o expurgo e a deduplicação), todos pelo
   mesmo escritor, com o escritor TOML que o projeto já usa (`toml_texto`). A gravação troca só
   o trecho que mudou: o valor de campo da base, o bloco da entrada alterada ou retirada, as
   entradas novas no fim da sua base (na base vazia, saindo `execucoes = []`) e a base nova no
   fim do arquivo. Só a reordenação de entradas já gravadas ou a mudança de chave de campo da
   base, que nenhum comando faz, grava o documento inteiro; em qualquer caso, o texto é relido
   e conferido contra o dado antes de gravar.
3. **JSON recusado na configuração.** `[execucao] registro` com extensão `.json` (sem distinção
   de caixa) reprova com CONFIGURACAO, nomeando a chave, o formato TOML e o script de
   conversão. A recusa já foi escrita e provada no worktree da `decomposicao-do-protocolo` e
   retirada de lá na separação: reaplicar com os seus dois casos de autoteste (extensão em
   caixa baixa e alta).
4. **Conversão por script da change.** `scripts/migra_registro.py` converte e confere a
   igualdade das estruturas lidas do JSON e do TOML antes de gravar; sem igualdade, não grava.

## Riscos e compromissos

- [Consulta com `'''`] → decisão 1, com caso no autoteste.
- [O pesquisador importa execução durante a change] → a conversão roda sobre o JSON corrente no
  momento da troca, e a igualdade é refeita ali.

Rollback: `git revert` do commit da conversão; o JSON continua no histórico.

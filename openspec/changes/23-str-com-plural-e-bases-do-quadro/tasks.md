# Tarefas

## 1. Bases e cobertura leem o núcleo do quadro (sem mudança de comportamento)

- [x] 1.1 Em `src/rsl/geracao.py`, expor o núcleo da faceta (hoje `esperada(f, idiomas)`:
  quadro menos subsumidos) por uma função que recebe `d` e `fid`, sem duplicar o cálculo.
  Pronto: `esperada` e o núcleo devolvem os mesmos termos; `--grupo geracao` passa.
- [x] 1.2 Trocar a leitura de `d["strings"][fid]["literais"]` pelo núcleo em
  `geracao.string_generica` (linhas 371 e 387), `adaptadores/composicao.py:28`,
  `adaptadores/selecao.py:31`, `cobertura.py` (linhas 141, 215, 258 e 309) e
  `dominio/termos.py:orfas`. `diferencas`, `problemas_str` e `sementes.py` continuam lendo a
  STR do protocolo. Pronto: `--grupo geracao`, `--grupo derivado` e `--grupo procedimentos`
  passam sem alteração dos casos.
- [x] 1.3 Atualizar o docstring do engine (`string_generica`, `textos_genericos`) e a skill
  `adaptar-base` (linhas 22–27 e 58: a cadeia passa a ser QT → núcleo → engine → adaptador;
  a STR é saída paralela). Pronto: `projeto validar --autoteste` aprovado.
- [x] 1.4 Rodar o autoteste completo e commitar o bloco.

## 2. STR com plural por regra

- [x] 2.1 Em `src/rsl/geracao.py`, a STR esperada passa a ser o núcleo com as formas de
  `dominio.termos.formas` logo depois de cada termo, no idioma de `idiomas_do_termo` e com as
  exceções de `le_excecoes(ctx)`. Sem repetir forma já presente e sem flexionar o termo que já
  é forma de número de outro (como `formas_de_numero`). Ajustar `diferencas`, `problemas_str`
  e `gera` para receber as exceções. Pronto: casos "Locução no singular", "Plural já no
  quadro", "Não contável", "Plural de subsumido" e "STR sem plural no protocolo" em
  `autoteste/geracao.py:casos`, `--grupo geracao`.
- [x] 2.2 Plural indecidível sem exceção reprova `expressoes gerar` e `protocolo validar
  --expressoes`, nomeando faceta, termo, idioma e motivo; `--gravar` não grava. Pronto: casos
  "Locução com preposição em inglês" e "Exceção declarada", com contraprova (a guarda
  desligada faz o caso falhar), `--grupo geracao`.
- [x] 2.3 Regerar a STR do protocolo sintético do autoteste e os fixtures que a trazem
  escrita (`autoteste/dado_protocolo.py`, `autoteste/arquivos_protocolo.py`,
  `autoteste/gravadores_protocolo.py`, conforme o caso). Pronto: `--grupo protocolo` passa.
- [x] 2.4 Casos de `engine-de-derivacao`: base que lematiza não recebe o plural da STR; base
  com plural explícito o recebe uma vez; composição de cada base do sintético idêntica antes e
  depois do plural na STR. Contraprova: ligar o engine à STR do protocolo faz o caso falhar.
  `autoteste/derivado.py` ou `autoteste/geracao.py:engine`, `--grupo derivado` e
  `--grupo geracao`.
- [x] 2.5 Caso "Plural da STR em base que lematiza" da cobertura em `autoteste/derivado.py`,
  `--grupo derivado`.
- [x] 2.5b Na adoção de termo (`termos validar --gravar`), a regravação da STR na mesma
  execução usa as contagens e exceções já atualizadas pela adoção (`registro.ctx_com_termos_gravados`),
  e o caso `termos validar --gravar` exerce um adotável com contagem `nao_contavel`, com
  contraprova (correção desligada reprova). `--grupo validacao`.
- [x] 2.6 Rodar o autoteste completo e commitar o bloco. Se ele reprovar por validar o
  protocolo real (STR sem plural), parar e relatar, sem afrouxar.

## 3. Ensaio e documentação

- [ ] 3.1 Caso "Plural no título" em `autoteste/sementes.py:ensaio`: semente com
  "trilhas de aprendizagem" no título encontra o termo na FCT2 com a marca T. `--grupo
  sementes`.
- [ ] 3.2 Docstring de `src/rsl/sementes.py`: os termos da STR incluem as formas de plural.
- [ ] 3.3 README (linha da `[protocolo] expressoes`) e skill `gerar-strings-de-busca`
  (linhas 20–24): a STR traz o plural por regra, serve à validação visual e ao ensaio, pode ir
  a consulta sem expectativa de sucesso, e nenhuma base parte dela. Se o texto do catálogo
  mudar, editar o guia e regenerar `guia/catalogo.md` (`projeto gerar --catalogo --gravar`),
  nunca o catálogo à mão.
- [ ] 3.4 Rodar o autoteste completo e commitar o bloco.

## 4. Passo do pesquisador: regravar a STR do protocolo

- [x] 4.1 `python3 -m rsl expressoes gerar`: conferir as formas acrescentadas por faceta e a
  ausência de indecidível.
- [x] 4.2 `python3 -m rsl expressoes gerar --gravar`; depois `protocolo validar --expressoes`
  sem reprovação.
- [x] 4.3 `python3 -m rsl buscas gerar` sem `--gravar`: nenhuma diferença em nenhuma base.
- [ ] 4.4 `python3 -m rsl termos ensaiar`: a SE15 traz `trilhas de aprendizagem (T)` na FCT2.

## Workflow follow-up

- Verificar a change e arquivá-la conforme "Git das changes" do `OPENCODE.md`.

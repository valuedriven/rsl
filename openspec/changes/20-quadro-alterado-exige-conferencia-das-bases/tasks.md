## 1. Selo do quadro no procedimento

- [ ] 1.1 Função que calcula o selo do quadro a partir do protocolo lido (`ctx.protocolo()`: termos por faceta, linha e idioma) e das contagens do arquivo de termos (`dominio/termos.le_excecoes`), em forma canônica ordenada; módulo `src/rsl/adaptadores/procedimento.py` ou `src/rsl/dominio/termos.py`. Pronto: comentário e reordenação de tabelas não mudam o selo.
- [ ] 1.2 `src/rsl/adaptadores/esquema.py` (`TEXTO_FIXO["aviso"]`) e a geração em `adaptadores/procedimento.py` (`gera_base`): o aviso traz o selo; a leitura do selo gravado é uma função só, usada por `buscas validar` e por `protocolo validar`. Pronto: `buscas gerar --base eric` (ensaio) mostra o aviso com o selo.
- [ ] 1.3 `buscas validar` (`coerencia.cmd_validar_buscas`, via a conferência do procedimento em `adaptadores/procedimento.py`): procedimento sem selo ou com selo diferente reprova, nomeando a base e o comando de geração.
- [ ] 1.4 Autoteste `--grupo geracao`: aviso com selo; selo igual com comentário e reordenação; procedimento sem selo reprova. `--grupo geracao` aprovado.
- [ ] 1.5 Rodar o autoteste e commitar o bloco.

## 2. Quadro alterado reprova `protocolo validar`

- [ ] 2.1 `src/rsl/coerencia.py` (`cmd_validar_protocolo`): sem atributo e com `termos_atributo`, compara o selo atual com o registrado em cada procedimento (`ctx.procedimento`), sem gerar; reprova nomeando as bases defasadas e mandando `buscas gerar --gravar` e `buscas validar`; base sem procedimento entra como defasada.
- [ ] 2.2 Autoteste `--grupo validacao`: termo retirado do quadro sem regenerar reprova; contagem alterada reprova com `--termos`; `--criterios` não acusa; caso de controle com a comparação desligada, que deixa de reprovar. `--grupo validacao` aprovado.
- [ ] 2.3 `README.md` (fluxo depois de editar o quadro) e a skill `.agents/skills/estabelecer-controle-terminologico/SKILL.md`, se citar o passo seguinte à edição do quadro: a validação do protocolo passa a exigir a regeneração das bases.
- [ ] 2.4 Rodar o autoteste e commitar o bloco.

## 3. Regeneração dos procedimentos (passo do pesquisador)

- [ ] 3.1 Ensaio `buscas gerar` de todas as bases, com o diff (só a linha do aviso deve mudar) entregue ao pesquisador; com a autorização dele, `buscas gerar --gravar`, e `buscas validar` e `protocolo validar` terminam com OK.
- [ ] 3.2 Rodar o autoteste e commitar o bloco.

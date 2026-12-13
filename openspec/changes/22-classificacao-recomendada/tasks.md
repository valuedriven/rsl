Pré-requisito: o `main` está limpo nos três arquivos de `docs/protocolo/`. O pesquisador
commita as alterações em curso (aceites e quadro do QT2 e do QT3) junto com esta proposta,
antes do apply (design, "Riscos").

## 1. Nome, domínio e coerência do campo

- [x] 1.1 `src/rsl/dominio/termos.py`: `D_RECOMENDACAO` passa a ser o campo `classificacao_recomendada`, com domínio `descritor`, `sinônimo`, `sugestão` e `sem sugestões` e descrição atualizada; atualizar também `CAMPOS_DA_CONSULTA`. `src/rsl/termos/registro.py`: `CAMPOS_SCRIPT`, constantes `REC_SUGESTAO` e `REC_SEM_SUGESTOES`, `CABECALHO_TERMOS`. Pronto: `projeto mostrar --gramatica` mostra o nome e os quatro valores.
- [x] 1.2 `registro.le`: no termo consultado sem o campo, derivar `sugestão` ou `sem sugestões` de `termos_localizados`. Valor incoerente com a lista reprova com PROTOCOLO_ILEGIVEL, nomeando o termo e o valor (o termo é identificado na leitura do domínio, `dominio/termos.py`, ou em `registro.le`, o que for mais próximo da conferência de esquema que já existe).
- [x] 1.3 Leitores que testam presença passam a testar valor, com `R.RECOMENDACOES` (`descritor`, `sinônimo`): `termos/decisao.py` (`so_sugestoes`, `linha_da_tabela`, docstring), `registro.py` (cálculo do `termo_recomendado`, l. ~494 e ~557), `termos/validacao.py` (l. ~127, ~303, ~587, ~830, ~884, ~1222), `termos/consistencia.py`, `termos/manifesto.py`.
- [x] 1.4 `termos/consulta.py`: devolver `sugestão` com itens e `sem sugestões` sem item (hoje devolve `""`). `registro.linhas_da_consulta` passa a gravar o campo em todo termo consultado.
- [x] 1.5 Substituição de texto em `docs/protocolo/termos.toml`, `^recomendacao = ` → `classificacao_recomendada = `, sem mexer em outra linha (design, decisão 2). Pronto: `protocolo validar --termos` lê o arquivo.
- [x] 1.6 Autoteste (`src/rsl/autoteste/validacao.py`, `entidades.py`, `versao.py`, `__init__.py`): renomear o campo nos casos existentes e acrescentar os casos dos cenários novos: campo gravado no termo só com sugestões; campo ausente derivado e gravado; valor incoerente reprova; "Sugestão tratada como descritor" e "Campo omitido na gravação", cada um com a contraprova que falha com a regra desligada. Rodar `--grupo validacao` e `--grupo versao`: aprovados.
- [x] 1.7 Rodar o autoteste e commitar o bloco.

## 2. Documentação

- [x] 2.1 `README.md` (linha de `[protocolo] termos`), `.agents/skills/estabelecer-controle-terminologico/SKILL.md` (campos, §4 "Sem casamento exato", "Só com sugestões" e §5.1) e `.agents/skills/destacar-termos-da-questao/SKILL.md`: nome novo, os quatro valores e "sempre gravado no termo consultado". Pronto: `grep -rn "recomendacao" README.md .agents src` só acha `classificacao_recomendada`.
- [x] 2.2 Rodar o autoteste e commitar o bloco.

## 3. Valores derivados no arquivo de termos (passo do pesquisador)

- [x] 3.1 Ensaio: `python3 -m rsl termos validar` (sem `--gravar`) e entrega ao pesquisador da contagem por valor, calculada do arquivo.
- [ ] 3.2 Pelo pesquisador: `python3 -m rsl termos validar --gravar` grava o campo nos termos consultados que não o têm, sem requisição. Conferência: todo termo com `consultado_em` traz `classificacao_recomendada`, e `protocolo validar` termina sem reprovação nova.
- [ ] 3.3 Rodar o autoteste e commitar o bloco.

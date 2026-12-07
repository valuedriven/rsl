# Design

## Context

O registro da validação terminológica já evoluiu por acréscimo: `termo` designa ora o termo
informado, ora o localizado, e `termos_recomendados` guarda tanto o casamento do instrumento
quanto sugestões por prefixo. `parecer_ReT` é texto (`ok`/`não`), o que permite valor fora do
domínio e obriga o script a normalizar caixa. O campo que falta é o que o `--gravar` adota.

O `termos validar` já compartilha com `documentos validar` as validações de termo
(`problemas_classificacao`, `problemas_atribuicao`), mas não conhece duplicata entre idiomas
do mesmo CT, e não consulta os instrumentos — de onde vem a inclusão manual de versões nas
línguas que faltam.

O `data/validacao_terminologica.toml` vigente tem 151 tabelas no layout antigo, com
`parecer_ReT = "ok"` e `termo_adotado` já preenchido em parte. A migração parte dessa versão,
não de uma reconstrução.

## Goals / Non-Goals

**Goals:**

- Separar no registro o termo informado, o localizado e o recomendado, sem perder o histórico
  já gravado.
- Tornar `aceite_ReT` booleano, com ausência como "sem decisão".
- Calcular `termo_recomendado` de forma reprodutível e adotá-lo só com aceite.
- Reprovar e remover duplicata do mesmo CT, com precedência única.
- Fazer o `termos validar` sugerir e, com `--gravar`, incluir versão nas células pendentes.

**Non-Goals:**

- Retirar `termos sugerir`, cuja consulta é reaproveitada.
- Mudar a consulta principal de `termos buscar` nem a geração das STRs.
- Mudar a estrutura do protocolo (blocos, CTs, linhas, cabeçalho).
- Decidir escopo, critério de elegibilidade ou conteúdo do quadro.

## Decisions

### D1. Precedência da duplicata: linha antes de idioma

A duplicata é a mesma forma em mais de uma ocorrência do mesmo CT. O sobrevivente é o da
linha mais forte — "Descritores correspondentes" > "Termos sinônimos ou relacionados" >
"Termo livre" — e, empatada a linha, o do idioma nativo antes dos demais; persistindo empate,
a primeira ocorrência na leitura.

Alternativa rejeitada: idioma nativo sempre primeiro. Ela preservaria `ambiente educacional`
em "Termos sinônimos ou relacionados" no `pt` e retiraria a ocorrência de "Descritores
correspondentes" no `es` — isto é, apagaria o descritor para manter o sinônimo. A linha é o
que dá estatuto ao termo; o idioma só desempata dentro da mesma linha.

### D2. Comparação sensível ao acento entre idiomas, insensível dentro do idioma

Dentro do mesmo idioma, a comparação usa a normalização que já existe (caixa e acento
removidos): `Ontologia` e `ontologia` são a mesma forma. Entre idiomas, a comparação preserva
o acento: `taxonomia` (pt) e `taxonomía` (es) são formas distintas e não constituem
duplicata.

Alternativa rejeitada: normalizar sempre. Ela transformaria em duplicata pares que o
protocolo distingue justamente pela grafia, e a remoção automática apagaria a forma correta de
um dos idiomas.

A comparação por acento preservado é a mesma de `grafia_entre_idiomas` em `coerencia.py`; a
do mesmo idioma é a de `normaliza`. Não se cria normalização nova.

O agrupamento é par a par: uma ocorrência intermediária não une duas formas distintas que só
ela liga. Com `taxonomia` (pt), `taxonomia` (es) e `taxonomía` (es), há duplicata entre as
duas primeiras; a intermediária é retirada e as duas pontas, que o acento distingue,
sobrevivem. A detecção e a remoção usam o mesmo agrupamento (`coerencia.grupos_duplicata`).

### D3. `termo_recomendado` restrito ao grupo da recomendação

Com `recomendacao` preenchida, `termo_recomendado` é o primeiro item de `termos_localizados`,
que é o casamento do instrumento; as sugestões por prefixo não são escolhidas, mesmo que a
lista traga item de consulta anterior. Sem recomendação, é o item mais próximo de
`termo_informado` pela mesma semelhança de grafia que já ordena a lista. Sem sugestões
(`["sem sugestões"]`), é o próprio `termo_informado`.

Alternativa rejeitada: escolher sempre o mais próximo da lista inteira. Com recomendação, a
semelhança de grafia pode preferir uma sugestão por prefixo ao casamento do instrumento, e o
ReT veria adotado um termo que o instrumento não recomendou.

Com `aceite_ReT = true`, a adoção usa `termo_recomendado` haja ou não `recomendacao`: o aceite
é a decisão do ReT sobre a sugestão mais próxima. Por isso o cenário antigo "Sugestões por
similaridade não são adotadas" é substituído por "Sugestão mais próxima adotada" — mantê-lo
contradiria o novo requisito em silêncio.

### D4. `aceite_ReT` booleano, com `true` automático só para "sem sugestões"

`aceite_ReT` passa a ser booleano. A ausência é o estado inicial e significa "sem decisão";
por isso o campo é retirado do arquivo gravado quando não há decisão, em vez de gravado como
`false`. Valor textual, inclusive `"OK"`, reprova: não há mais normalização de caixa.

`termos_localizados = ["sem sugestões"]` com `aceite_ReT` ausente recebe `true` do script:
não há o que decidir, e o silêncio do ReT não deve manter célula pendente para sempre. Aceite
já dado, `true` ou `false`, não é sobrescrito.

Alternativa rejeitada: exigir decisão explícita até para "sem sugestões". Ela manteria
pendência sobre um resultado vazio, que nenhuma consulta futura resolve.

### D5. Rede no `termos validar`, restrita à célula pendente

`termos validar` consulta os instrumentos sempre que há célula pendente de idioma, com ou sem
`--gravar`; sem `--gravar`, só imprime os candidatos. A consulta parte dos termos nativos da
linha e filtra pelo idioma da célula. Termo já no quadro, termo congelado e célula preenchida
não são consultados.

Alternativa rejeitada: manter a rede só no `termos sugerir`. Ela obrigaria o ReT a rodar dois
comandos para completar uma célula, e o `--gravar` não poderia incluir o candidato — que é o
que o pedido quer.

O `--gravar` inclui o candidato mais próximo que não recrie duplicata; sem candidato, a
célula continua pendente. A verificação de duplicata usa a mesma regra de D1/D2 antes de
gravar, para não trocar uma pendência por uma reprovação.

### D6. Migração no `--gravar`, sem reescrever o arquivo na leitura

A leitura converte em memória `termo` → `termo_informado`, `termos_recomendados` →
`termos_localizados`, `parecer_ReT = ok/não` → `aceite_ReT = true/false`, e valor vazio →
ausente. Nome antigo e nome novo na mesma tabela reprovam. O primeiro `--gravar` regrava no
layout novo, preservando `consultado_em`, `recomendacao`, `termo_adotado` e o aceite já
convertido.

Alternativa rejeitada: migrar na leitura. Ela faria `termos validar` sem `--gravar` escrever
arquivo, contra o contrato, e apagaria comentários do arquivo numa execução de inspeção.

O cabeçalho de comentários do arquivo é reescrito pelo `--gravar`; o texto passa a citar os
nomes novos, como já ocorre com a regravação normal.

### D7. Duplicata no `coerencia.py`, com os dois comandos compartilhando a regra

A detecção vai para `coerencia.py`, junto de `problemas_repeticao`, e é consumida por
`problemas_classificacao` (que `termos validar` e `documentos validar` já usam). A remoção,
que altera o quadro, fica no caminho de gravação de `termos/quadro.py`, fora do `coerencia.py`.
Assim `documentos validar` reprova sem poder remover, e `termos validar --gravar` remove sem
duplicar a regra.

Alternativa rejeitada: implementar a regra em `termos/validacao.py`. Ela deixaria
`documentos validar` com outra definição de duplicata.

### D8. Remoção só com `--gravar`, mesmo com a etapa 1 reprovada

Enquanto houver duplicata, a etapa 1 continua reprovando, e `termos buscar --gravar` continua
travado. `termos validar --gravar` remove a duplicata mesmo assim — é a ação que fecha a
reprovação — e revalida. As demais reprovações da etapa 1 continuam bloqueando a edição do
protocolo.

Alternativa rejeitada: só remover com a etapa 1 limpa. Ela criaria impasse: a duplicata é
reprovação da etapa 1, e nada a removeria.

## Risks / Trade-offs

- **Remoção automática apagar ocorrência que o ReT queria** → precedência fixa, publicada na
  spec e na ajuda; sem `--gravar`, a listagem mostra o que será retirado.
- **Rede no `validar` tornar o comando lento** → a consulta é só para célula pendente; sem
  célula pendente, nenhuma requisição é feita.
- **Candidato incluído recriar duplicata** → verificação antes de gravar; sem candidato
  seguro, a célula continua pendente.
- **Migração perder campo** → conversão em memória testada e preservação dos campos conferida
  no autoteste; leitura do layout misto reprova em vez de escolher um nome.
- **`aceite_ReT = true` automático adotar termo sem revisão** → só em "sem sugestões", onde
  `termo_recomendado` é o próprio termo e nada é adotado.
- **`termo_recomendado` divergir do que o ReT vê** → é recalculado no `--gravar` e mostrado na
  listagem antes de adotar.

## Migration Plan

1. Estado anterior: commit corrente, com `data/validacao_terminologica.toml` no layout antigo.
2. Aplicar o código e o autoteste; rodar `autoteste executar` sobre quadros e registros em
   memória.
3. Rodar `termos validar` sem `--gravar` e conferir a listagem: deve mostrar a migração
   pendente e as duplicatas, sem tocar arquivo.
4. Rodar `termos validar --gravar` uma vez: regrava o TOML no layout novo, remove as
   duplicatas do quadro, inclui os candidatos das células pendentes e regenera as STRs.
5. Rodar `documentos validar` e `dados validar` para conferir a coerência final.
6. Atualizar `README.md` e a skill `estabelecer-controle-terminologico` com os nomes novos e
   as duas ações automáticas.

Reversão: `git checkout -- data/validacao_terminologica.toml docs/protocolo_busca.md` e o
commit do código; o arquivo antigo é recuperável do git, e a migração não apaga o histórico.

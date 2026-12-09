"""Ajustes de redação sobre a saída de gera.py: casos sem correspondência única no
mapeamento, decididos pelo pesquisador em 2026-12-09 (pasta de dados diluída por conteúdo;
sondagens na pasta da base; `[analise]` não é seção; plano em `[gestao.plano]`; o antigo guia de
procedimentos é `[protocolo] guia`, e o `procedimento.md` de cada base, `[execucao] buscas`). Cada troca tem de casar exatamente uma vez."""
import pathlib, sys
OUT = pathlib.Path(sys.argv[1])
A = [
 ('catalogo-de-apoio', r"Fonte: \`docs/plano.md\` §1.1", r"Fonte: \`[gestao.plano] introducao\` §1.1"),
 ('analise-da-sensibilidade', "não lê\n  o arquivo de `data/`", "não lê\n  o arquivo antigo"),
 ('analise-da-sensibilidade', "e nada\n  se grava em `data/` com esse conteúdo", "e nada\n  se grava fora de `[execucao] pasta` com esse conteúdo"),
 ('analise-da-sensibilidade', "MUST NOT ficar em `[execucao] pasta` nem em `data/`.", "MUST NOT ficar em `[execucao] pasta` nem em outra pasta versionada."),
 ('analise-da-sensibilidade', "a leitura e a perda em `tmp/` não são", "a leitura e a perda em `[saidas]` não são"),
 ('panorama-do-projeto', "derivada das chaves de `[documentos]`, `[dados]`, `[analise]` e\n`[saidas]`",
  "derivada das chaves de `[protocolo]`, `[gestao]` (e `[gestao.plano]`), `[execucao]`,\n`[temporarios]` e `[saidas]`"),
 ('panorama-do-projeto', "uma chave nova entra em `[documentos]`", "uma chave nova entra em `[protocolo]`"),
 ('panorama-do-projeto', 'a configuração declara `buscas = "buscas/{sigla}"`', "`[execucao] buscas` traz `{sigla}`"),
 ('interface-de-comando', "o do juízo do pesquisador sobre os resultados, de `[analise]`.",
  "o do juízo do pesquisador sobre os resultados, de `[execucao] sensibilidade`."),
 ('interface-de-comando', "- **THEN** o registro da validação se chama `validacao_terminologica.toml`, e não há\n  arquivo de resultado técnico",
  "- **THEN** o arquivo de termos se chama `controle_terminologico.toml` e o registro de\n  consultas, `consultas_terminologicas.toml`, e não há arquivo de resultado técnico"),
 ('derivacao-das-expressoes', "e a visão de leitura em `tmp/`;", "e a visão de leitura em `[saidas]`;"),
 ('derivacao-das-expressoes', "e o arquivo de sensibilidade de `[analise]`.", "e o arquivo de sensibilidade (`[execucao] sensibilidade`)."),
 ('derivacao-das-expressoes', "são gravados em\n  `tmp/`, e nenhum deles se grava em `data/`",
  "são gravados na\n  pasta de `[saidas]`, e nenhum deles se grava em pasta versionada"),
 ('leitura-do-protocolo', "sem os arquivos alimentados de `data/`", "sem os arquivos alimentados das pastas versionadas"),
 ('metadados-das-sementes', "e nada se grava em `data/`", "e nada se grava em pasta versionada"),
 ('sondagens-por-base', "- **WHEN** existe `data/sondagens.json`\n- **THEN** `dados validar` reprova, nomeando o arquivo, porque a pasta dos registros não\n  tem mais chave de sondagens",
  "- **WHEN** existe `sondagens.json` em `[execucao] pasta`, fora da pasta de uma base\n- **THEN** `dados validar` reprova, nomeando o arquivo, porque o resultado de sondagem fica\n  no `sondagens.toml` da pasta da base (`[execucao] buscas`)"),
 ('sondagens-por-base', "o arquivo não existe em `tmp/`", "o arquivo não existe em `[temporarios] pasta`"),
 ('validacao-terminologica', "O caminho e o nome do registro da validação SHALL vir do `config.toml`, em `[dados]\nvalidacao`. No projeto, ele é `data/validacao_terminologica.toml`.",
  "O caminho e o nome do arquivo de termos e do registro de consultas terminológicas SHALL vir\ndo `config.toml`, em `[protocolo] termos` e `[execucao] consultas`."),
 ('validacao-terminologica', "- **THEN** o registro da validação, com recomendação e aceite, se chama\n  `validacao_terminologica.toml`",
  "- **THEN** a decisão sobre o termo, com o aceite do ReT, fica no arquivo de termos\n  (`controle_terminologico.toml`), e a recomendação, no registro de consultas\n  (`consultas_terminologicas.toml`)"),
 ('validacao-terminologica', "- **WHEN** o pesquisador muda `[dados] validacao`", "- **WHEN** o pesquisador muda `[protocolo] termos` ou `[execucao] consultas`"),

 ('avaliacao-do-projeto', "lida do arquivo de `[gestao] avaliacao` (no projeto,\no arquivo de `[gestao] avaliacao`), fonte editada pelo pesquisador, com",
  "lida do arquivo de `[gestao] avaliacao`, fonte editada pelo pesquisador, com"),
 ('pasta-de-busca-por-base', "No projeto, o\npadrão é `[execucao] buscas`. Padrão", "No projeto, a\npasta de cada base fica em `[execucao] pasta`. Padrão"),
 ('interface-de-comando', "nomeando-a. No projeto, o arquivo é a saída de `[saidas] indicadores`.", "nomeando-a."),
 ('interface-de-comando', "o relatório de indicadores resolve a saída de `[saidas] indicadores`",
  "o relatório de indicadores resolve `indicadores_busca.md` na pasta de `[saidas]`"),
 ('cobertura-por-base', 'diz "medido, ver o arquivo de `[execucao] registro`"', 'diz "medido, ver `[execucao] registro`"'),
 ('leitura-do-protocolo', "- **WHEN** o padrão é `[execucao] buscas` e não existe", "- **WHEN** `[execucao] buscas` contém `{sigla}` e não existe"),
]
for cap, a, n in A:
    f = OUT / f'{cap}.md'; t = f.read_text(); k = t.count(a)
    if k != 1:
        sys.exit(f'{cap}: {k} ocorrências de {a!r}')
    f.write_text(t.replace(a, n))
print(len(A), 'ajustes')

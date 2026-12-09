"""Uso (uma vez, da raiz do projeto): python3 gera_deltas.py <raiz>. Não é idempotente: roda sobre
os deltas ainda sem os blocos de 5.2 e para se um deles já estiver presente.

Gera os blocos MODIFIED (tarefa 5.2, design decisão 8): requisitos das specs principais que
descrevem a forma Markdown do protocolo de busca. Cada requisito é copiado da spec principal e
sofre substituições exatas; cada substituição tem de casar exatamente uma vez, ou o script para
sem escrever nada. A redação resultante é conferida na leitura do diff."""
import re, pathlib, sys

RAIZ = pathlib.Path(sys.argv[1])
SPECS = RAIZ / "openspec/specs"
DELTAS = RAIZ / "openspec/changes/decomposicao-do-protocolo/specs"

CHAVES_BUSCA = ("`[protocolo] questoes`, `[protocolo] controle_terminologico`, "
                "`[protocolo] expressoes`, `[protocolo] criterios`, `[protocolo] revocacao`, "
                "`[protocolo] fontes`, `[protocolo] procedimentos` e `[protocolo] instrumentos`")

# capacidade -> requisito -> [(antigo, novo), ...]
R = {
 "interface-de-comando": {
  "Códigos de saída semânticos": [
   ("ou `[protocolo] busca` que aponta arquivo inexistente",
    "ou chave de arquivo do protocolo de busca que aponta arquivo inexistente"),
  ],
  "Documentos do projeto localizados pela configuração": [
   ("O protocolo de busca SHALL ser localizado pela chave `[protocolo] busca` do `config.toml`, e o\nprotocolo de análise, por",
    f"O protocolo de busca SHALL ser localizado pelas chaves de arquivo de `[protocolo]` do\n`config.toml` ({CHAVES_BUSCA}),\ne o protocolo de análise, por"),
   ("- **THEN** o protocolo lido é o arquivo de `[protocolo] busca`, e `configuracao mostrar` exibe\n  o caminho",
    "- **THEN** o protocolo lido são os arquivos dessas oito chaves, e `configuracao mostrar` exibe\n  o caminho de cada uma"),
   ("- **WHEN** `[protocolo] busca` aponta outro arquivo de protocolo, numa cópia\n- **THEN** todos os subcomandos leem esse arquivo, e `configuracao mostrar` exibe o caminho e\n  a chave `[protocolo] busca`",
    "- **WHEN** `[protocolo] expressoes` aponta outro arquivo, numa cópia\n- **THEN** todos os subcomandos leem esse arquivo, e `configuracao mostrar` exibe o caminho e\n  a chave `[protocolo] expressoes`"),
  ],
  "Chave de documento com arquivo ausente reprova": [
   ("`[protocolo] busca` na carga da\nconfiguração, com CONFIGURACAO, porque todo subcomando depende do protocolo de busca; as\ndemais",
    "as oito chaves de arquivo do protocolo\nde busca na carga da configuração, com CONFIGURACAO, porque todo subcomando depende do\nprotocolo de busca; as demais"),
   ("- **WHEN** `[protocolo] busca` aponta arquivo que não existe\n- **THEN** qualquer subcomando que lê a configuração sai com CONFIGURACAO, nomeando\n  `[protocolo] busca` e o caminho",
    "- **WHEN** `[protocolo] criterios` aponta arquivo que não existe\n- **THEN** qualquer subcomando que lê a configuração sai com CONFIGURACAO, nomeando\n  `[protocolo] criterios` e o caminho"),
  ],
  "Chaves antigas dos protocolos retiradas": [
   ("A chave `protocolo` na raiz do `config.toml` e a chave `[documentos] protocolo_analise` MUST\nreprovar a configuração com CONFIGURACAO. A mensagem SHALL nomear a chave nova:\n`[protocolo] busca` e `[protocolo] analise`, respectivamente.",
    "A chave `protocolo` na raiz do `config.toml`, a chave `[protocolo] busca` (um só arquivo\nMarkdown) e a chave `[documentos] protocolo_analise` MUST reprovar a configuração com\nCONFIGURACAO. A mensagem SHALL nomear a chave nova: as de arquivo do protocolo de busca, as\ntrês primeiras, e `[protocolo] analise`, a última."),
   ("- **THEN** qualquer subcomando que lê a configuração sai com CONFIGURACAO, nomeando\n  `[protocolo] busca`\n",
    "- **THEN** qualquer subcomando que lê a configuração sai com CONFIGURACAO, nomeando as\n  chaves de arquivo de `[protocolo]`\n\n#### Scenario: Protocolo de busca num só arquivo\n- **WHEN** o `config.toml` traz `[protocolo] busca`\n- **THEN** qualquer subcomando que lê a configuração sai com CONFIGURACAO, nomeando as\n  chaves de arquivo de `[protocolo]`\n"),
  ],
 },
 "leitura-do-protocolo": {
  "Tabela de facetas fora da forma reprova": [
   ("Valor de âncora fora do domínio, nome vazio, identificador fora da forma ou fora de\nsequência e tabela sem nenhuma âncora MUST reprovar",
    "Valor de âncora que não é booleano, nome vazio, identificador fora da forma ou fora de\nsequência e tabela sem nenhuma âncora MUST reprovar"),
   ("- **WHEN** a célula \"Âncora obrigatória\" de FCT2 traz `Talvez`\n- **THEN** a leitura reprova, nomeando FCT2 e os valores admitidos",
    "- **WHEN** o campo `ancora` de FCT2 traz `\"Talvez\"`, e não um booleano\n- **THEN** a leitura reprova, nomeando FCT2 e `[protocolo] questoes`"),
   ("- **WHEN** todas as facetas estão marcadas `Não`", "- **WHEN** todas as facetas têm `ancora = false`"),
  ],
  "Termo em uma única linha do QT": [
   ("- **WHEN** a célula \"Termo livre\" do QT1 em pt traz `ontologia, Ontologia`",
    "- **WHEN** a lista `livre` de FCT1 em `pt` traz `ontologia` e `Ontologia`"),
  ],
  "Marcador sem equivalente na célula do QT": [
   ("sozinho uma célula de idioma diferente do nativo.", "sozinho a lista de um idioma diferente do nativo."),
   ("- **WHEN** a célula `en` de \"Termos sinônimos ou relacionados\" do QT1 traz só o marcador\n- **THEN** a leitura aceita a célula,",
    "- **WHEN** a lista `en` de `relacionados` de FCT1 traz só o marcador\n- **THEN** a leitura aceita a lista,"),
   ("- **WHEN** a célula `en` de \"Termos sinônimos ou relacionados\" do QT1 traz só `-`\n- **THEN** a leitura a trata como a célula com `—`",
    "- **WHEN** a lista `en` de `relacionados` de FCT1 traz só `-`\n- **THEN** a leitura a trata como a lista com `—`"),
   ("- **WHEN** a célula traz `ensino-aprendizagem`", "- **WHEN** a lista traz o elemento `ensino-aprendizagem`"),
   ("- **WHEN** a célula `es` de \"Termo livre\" do QT2 traz o marcador e `educacional`\n- **THEN** a leitura reprova com PROTOCOLO_ILEGIVEL, nomeando QT2, a linha e `es`",
    "- **WHEN** a lista `es` de `livre` de FCT2 traz o marcador e `educacional`\n- **THEN** a leitura reprova com PROTOCOLO_ILEGIVEL, nomeando FCT2, a linha e `es`"),
   ("- **WHEN** a célula `pt` de \"Descritores correspondentes\" do QT3 traz o marcador\n- **THEN** a leitura reprova com PROTOCOLO_ILEGIVEL, nomeando QT3, a linha e `pt`",
    "- **WHEN** a lista `pt` de `descritores` de FCT3 traz o marcador\n- **THEN** a leitura reprova com PROTOCOLO_ILEGIVEL, nomeando FCT3, a linha e `pt`"),
   ("- **WHEN** a célula `en` de \"Termos sinônimos ou relacionados\" do QT1 traz só um traço que\n  não é uma das grafias do marcador (por exemplo `--` ou `–`)\n- **THEN** a leitura reprova com PROTOCOLO_ILEGIVEL, nomeando a célula e o marcador",
    "- **WHEN** a lista `en` de `relacionados` de FCT1 traz como único elemento um traço que\n  não é uma das grafias do marcador (por exemplo `--` ou `–`)\n- **THEN** a leitura reprova com PROTOCOLO_ILEGIVEL, nomeando a lista e o marcador"),
   ("e o traço não é lido como termo", "e o traço não é lido como termo"),
  ],
 },
 "geracao-das-strings": {
  "STR é a união do quadro da faceta": [
   ("todo termo das linhas \"Termo livre\", \"Descritores\ncorrespondentes\" e \"Termos sinônimos ou relacionados\" do QT dessa faceta, nos idiomas do\ncabeçalho,",
    "todo termo das linhas `livre`, `descritores` e\n`relacionados` do quadro dessa faceta, nos idiomas do quadro,"),
   ("A ordem SHALL ser a dos idiomas do\ncabeçalho;", "A ordem SHALL ser a dos idiomas do\nquadro;"),
  ],
  "Geração exibe antes de gravar": [
   ("MUST reescrever só as células de string da tabela \"Strings de busca por faceta\",\ne nenhum outro trecho do protocolo.",
    "MUST reescrever só o campo `string` de cada entrada de \"Strings de busca por faceta\", em\n`[protocolo] expressoes`, e nenhum outro trecho dos arquivos do protocolo."),
   ("- **THEN** a tabela de STRs do protocolo passa a conter as STRs esperadas; o restante do\n  arquivo fica idêntico, byte a byte;",
    "- **THEN** as entradas de STR do protocolo passam a conter as STRs esperadas; o restante do\n  arquivo e os demais arquivos do protocolo ficam idênticos, byte a byte;"),
  ],
 },
 "validacao-terminologica": {
  "Instrumentos por faceta, lidos da seção do protocolo": [
   ("Os instrumentos de validação SHALL ser lidos da tabela da seção \"Instrumentos para controle\nterminológico\" do protocolo, com as colunas `Sigla | Instrumento | Modo | Caminho | Idiomas\n| FCTs`, uma linha por instrumento. As facetas de cada instrumento são as da coluna `FCTs`,\nseparadas por vírgula.",
    "Os instrumentos de validação SHALL ser lidos de \"Instrumentos para controle terminológico\",\nem `[protocolo] controle_terminologico`, uma entrada `[[instrumentos]]` por instrumento, com\n`sigla`, `instrumento`, `modo`, `caminho`, `idiomas` e `facetas`. As facetas de cada\ninstrumento são as do campo `facetas`, uma lista."),
   ("- **WHEN** a tabela declara FCT2 nas linhas de", "- **WHEN** o arquivo declara FCT2 nas entradas de"),
   ("deixa de constar da coluna `FCTs` de um instrumento", "deixa de constar do campo `facetas` de um instrumento"),
   ("- **WHEN** a seção não existe ou uma faceta do quadro não consta da coluna `FCTs` de nenhum\n  instrumento",
    "- **WHEN** a tabela não existe ou uma faceta do quadro não consta do campo `facetas` de nenhum\n  instrumento"),
   ("- **WHEN** a coluna `FCTs` traz `FCT4s` ou outra grafia",
    "- **WHEN** o campo `facetas` traz `FCT4s` ou outra grafia"),  # título do cenário não se renomeia
  ],
  "Gravação aplica as ações sobre o quadro": [
   ("aplicar ao quadro do protocolo a substituição do termo pelo\n`termo_adotado`, na mesma célula, e a mudança do termo para o fim da célula da linha\nesperada.",
    "aplicar ao quadro, em `[protocolo] controle_terminologico`, a substituição do termo pelo\n`termo_adotado`, na mesma lista, e a mudança do termo para o fim da lista da linha\nesperada."),
   ("e só as linhas de tabela\nalteradas mudam.", "e só os valores alterados mudam, nos arquivos do protocolo."),
   ("- **THEN** o `--gravar` o leva para o fim de \"Descritores correspondentes\" do QT2 en,",
    "- **THEN** o `--gravar` o leva para o fim da lista `en` de `descritores` de FCT2,"),
  ],
 },
}

def blocos(texto):
    for p in re.split(r"(?m)^(?=### Requirement: )", texto):
        m = re.match(r"### Requirement: (.*)", p)
        if m:
            yield m.group(1).strip(), p.rstrip() + "\n"

saidas = {}
for cap, reqs in R.items():
    origem = {n: b for n, b in blocos((SPECS / cap / "spec.md").read_text(encoding="utf8"))}
    out = []
    for nome, trocas in reqs.items():
        b = origem[nome]
        for velho, novo in trocas:
            if b.count(velho) != 1:
                sys.exit(f"{cap} / {nome}: {b.count(velho)} ocorrência(s) de {velho[:70]!r}")
            b = b.replace(velho, novo)
        out.append(b)
    saidas[cap] = out

for cap, out in saidas.items():
    arq = DELTAS / cap / "spec.md"
    texto = arq.read_text(encoding="utf8") if arq.exists() else ""
    ja = {n for n, _ in blocos(texto)}
    repetido = [m.group(1) for b in out for m in [re.match(r"### Requirement: (.*)", b)] if m.group(1).strip() in ja]
    if repetido:
        sys.exit(f"{cap}: já tem {repetido}")
    novo = "".join("\n" + b for b in out)
    if not texto:
        texto = "## MODIFIED Requirements\n" + novo
    elif "## REMOVED Requirements" in texto:
        texto = texto.replace("## REMOVED Requirements", novo.lstrip("\n") + "\n## REMOVED Requirements", 1)
    else:
        texto = texto.rstrip("\n") + "\n" + novo
    arq.parent.mkdir(parents=True, exist_ok=True)
    arq.write_text(texto, encoding="utf8")
    print(f"{cap}: {len(out)} requisito(s)")

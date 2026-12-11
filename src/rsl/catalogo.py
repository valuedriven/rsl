"""Catálogo de apoio: deriva do guia de procedimentos as visões por passo, por skill e por
comando, e confere a integridade das citações.

A fonte é o guia de procedimentos, localizado por `[protocolo] guia`. O fim do guia traz um
bloco gerado entre marcadores, com a contagem de passos e os índices por skill e por comando;
`projeto gerar --catalogo --gravar` regrava só esse bloco, e `projeto gerar --catalogo` reprova quando ele está
defasado. Não existe segundo arquivo de mapeamento.

Gramática de leitura do guia (a forma do guia é contrato, exibida por `projeto mostrar --gramatica`):

- `## M<n> — <título>` abre um módulo; outro título `## ` encerra a leitura dos passos;
- `### E<n> — <título>` abre uma etapa; `#### ` abre um trecho de prosa e tabela da etapa,
  sem passos, até o próximo `###` ou `##`;
- `- <passo>` na coluna 0 é um passo; a marca `(adaptação do projeto)` no fim declara o
  passo de adaptação; sem ela, o passo é do modelo;
- `  - <Rótulo>: <valor>` é um subitem do passo; os rótulos são `Documento`, `Documentos`, `Script`,
  `Scripts`, `Skill`, `Skills`, `Apoio` e `Ordem`, com o plural igual ao singular; é rótulo o
  texto antes do primeiro `:` com até duas palavras e sem crase, e rótulo fora da lista é
  forma ilegível (DADOS);
- os itens de um subitem são o valor na linha do rótulo, se não vazio, e cada linha
  `    - <item>`, em quatro espaços, aninhada sob ele; item sem rótulo acima e indentação
  fora dos dois níveis são forma ilegível (DADOS);
- `  - <subpasso>`, linha sem rótulo no nível do subitem, é subpasso: aparece sob o passo,
  não conta como passo e cobre o passo;
- linha indentada que não começa por `-` continua o último item (ou o subpasso); item de
  script não admite continuação, e o item com continuação reprova;
- em item de script, o primeiro trecho em crase é a citação de comando, com ou sem o prefixo
  `python3 -m rsl`; os demais trechos em crase são texto, e item sem crase é texto livre; o
  caminho são as palavras minúsculas que o parser reconhece, as opções são os `--longos`;
  posicionais, placeholders (`BASE`, `EXPRESSAO`…), valores de opção, colchetes e reticências
  não são caminho nem opção, e reprovam como token fora da citação;
- em item de skill, cada trecho em crase é uma skill;
- `Apoio: manual — <razão>` ou `Apoio: lacuna — <razão>`, só no passo sem skill nem script.

Skill, script, subpasso e `Apoio:` são opcionais: o passo pode ter só a fonte. O bloco
gerado fica entre `BLOCO_INICIO` e `BLOCO_FIM`, no fim do guia; o leitor dos passos e
das seções o ignora. Fora dos módulos, o guia traz a tabela da seção "Conferências
transversais"; a contagem de passos é calculada da estrutura lida, não declarada no topo.

As conferências são funções puras sobre `Entradas`; o autoteste as executa sobre cópias em
memória e com uma regra desligada por vez.
"""

import dataclasses
import json
import re

from . import config as _config
from .erros import DadosInvalidos
from .saida import Saida

SKILLS = ".agents/skills"
LOCK = "skills-lock.json"
COMANDO = "python3 -m rsl projeto gerar --catalogo --gravar"

# O RS Banyan tem 63 passos (plano §1.4). É o modelo, não parâmetro do projeto.
MODELO = 63
GUIA = "guia de procedimentos"

TITULO_MODULO = re.compile(r"^## (M\d+) — (.+)$")
TITULO_ETAPA = re.compile(r"^### (E\d+) — (.+)$")
TITULO_PROSA = "#### "
SUBITEM_GUIA = re.compile(r"^  - (.*)$")      # nível do subitem: dois espaços
ITEM_GUIA = re.compile(r"^    - (.*)$")       # item aninhado sob rótulo: quatro espaços
ROTULOS_GUIA = ("Documento", "Documentos", "Script", "Scripts", "Skill", "Skills", "Apoio", "Ordem")
# O plural tem o mesmo significado do singular: o leitor normaliza antes de classificar.
SINGULAR_GUIA = {"Documentos": "Documento", "Scripts": "Script", "Skills": "Skill"}
MARCA_ADAPTACAO = "(adaptação do projeto)"
BLOCO_INICIO = "<!-- catalogo: gerado por projeto gerar --catalogo --gravar; não editar -->"
BLOCO_FIM = "<!-- catalogo: fim -->"

_FONTE = "documento e seção onde a decisão está; prevalece sobre o guia"
_SCRIPT = ("comando do passo; cada item ocupa uma só linha, sem continuação: o primeiro "
           "trecho em crase é o comando citado, com ou sem `python3 -m rsl`, só com o caminho "
           "e as opções `--longas` que distinguem o uso, sem sinopse; os demais trechos em "
           "crase do item são texto, e item sem crase é texto livre; a ajuda (`-h`) traz a "
           "sinopse e os parâmetros")
_SKILL = "skill que apoia o passo; cada trecho em crase do item é uma skill"
_DESCRICAO_ROTULO = {
    "Documento": _FONTE, "Documentos": _FONTE,
    "Script": _SCRIPT, "Scripts": _SCRIPT,
    "Skill": _SKILL, "Skills": _SKILL,
    "Apoio": "`manual — <razão>` ou `lacuna — <razão>`, só no passo sem skill nem script",
    "Ordem": "sequência de execução dos comandos do passo",
}


def forma_guia():
    """O contrato de forma do guia, gerado das mesmas declarações que o leitor usa."""
    linhas = [
        ("nível de título — módulo", "## M<n> — <título>",
         "outro título `## ` encerra a leitura dos passos"),
        ("nível de título — etapa", "### E<n> — <título>", "título de etapa dentro do módulo"),
        ("nível de título — prosa da etapa", "#### <título>",
         "abre trecho de prosa e tabela da etapa, sem passos, até o próximo `###` ou `##`"),
        ("passo", "- <passo>",
         "na coluna 0, dentro de uma etapa; a marca `(adaptação do projeto)` no fim declara o "
         "passo de adaptação; sem ela, o passo é do modelo"),
    ]
    linhas += [("rótulo de subitem", f"  - {r}: <valor>",
                _DESCRICAO_ROTULO.get(r, "rótulo de subitem do passo"))
               for r in ROTULOS_GUIA]
    linhas += [
        ("item aninhado sob rótulo", "    - <item>",
         "em quatro espaços, sob um rótulo; o valor na linha do rótulo, se houver, também é "
         "item; item sem rótulo acima ou indentação fora dos níveis do subitem e do item "
         "termina com DADOS; linha indentada que não começa por `-` continua o último item"),
        ("subpasso", "  - <subpasso>",
         "linha sem rótulo no nível do subitem; é rótulo o texto antes do primeiro `:` com "
         "até duas palavras e sem crase, e rótulo fora da lista termina com DADOS; o subpasso "
         "não conta como passo e cobre o passo"),
    ]
    linhas += [
        ("marcador — início do bloco gerado", BLOCO_INICIO,
         "o bloco gerado começa aqui; o leitor dos passos não o lê"),
        ("marcador — fim do bloco gerado", BLOCO_FIM,
         "encerra o bloco gerado; ausente, repetido ou fora de ordem termina com DADOS"),
    ]
    return linhas



























TIPOS_APOIO = ("manual", "lacuna")
SECAO_TRANSVERSAIS = "Conferências transversais"

# Regras, na ordem do relato. Cada problema leva a regra que o produziu; o autoteste
# desliga uma por vez.
REGRAS = ("contagem", "cobertura", "skill_existe", "skill_terceiros", "skill_nome",
          "skill_orfa", "script_linha", "comando_existe", "comando_opcao", "comando_citacao",
          "comando_orfao", "marcador", "defasado")


# ------------------------------------------------------------------------ entradas
@dataclasses.dataclass(frozen=True)
class Comando:
    opcoes: frozenset
    ajuda: str = ""


@dataclasses.dataclass(frozen=True)
class Entradas:
    """Tudo o que o catálogo lê. O autoteste substitui um campo por uma cópia alterada."""
    guia: str | None
    skills: dict          # pasta → texto do SKILL.md ("" se ausente)
    grupos: frozenset     # prefixos de caminho que são grupo, como tuplas
    comandos: dict        # caminho (tupla) → Comando, só as folhas
    caminho_guia: str = ""  # arquivo do guia, para a gravação
    nome_guia: str = "[protocolo] guia"   # caminho do guia lido, para as mensagens
    terceiros: frozenset = frozenset()    # pastas com entrada no lock: fora do catálogo


def arvore(ap):
    """(grupos, comandos) a partir do parser: a existência vem do parser, não de lista."""
    import argparse                                                  # noqa: PLC0415
    grupos, comandos = set(), {}

    def percorre(p, caminho):
        subs = [a for a in p._actions if isinstance(a, argparse._SubParsersAction)]
        if not subs:
            opcoes = {o for a in p._actions for o in a.option_strings if o.startswith("--")}
            comandos[caminho] = Comando(frozenset(opcoes), p.description or "")
            return
        if caminho:
            grupos.add(caminho)
        for s in subs:
            for nome, filho in s.choices.items():
                percorre(filho, caminho + (nome,))

    percorre(ap, ())
    return frozenset(grupos), comandos


def _terceiros(raiz):
    """Nomes de pasta com entrada em `skills-lock.json` (ausente → vazio; ilegível →
    DadosInvalidos, para as skills de terceiros não reaparecerem como órfãs sem explicação)."""
    f = raiz / LOCK
    if not f.is_file():
        return frozenset()
    try:
        skills = json.loads(f.read_text(encoding="utf-8")).get("skills")
    except (ValueError, AttributeError, OSError) as exc:
        raise DadosInvalidos(f"{LOCK} ilegível: {exc}") from exc
    if not isinstance(skills, dict):
        raise DadosInvalidos(f"{LOCK} ilegível: `skills` não é uma tabela")
    return frozenset(skills)


def carrega(cfg=None, raiz=None):
    """As entradas do projeto, lidas do disco. O guia é o de `[protocolo] guia` de `cfg`
    (a configuração do projeto, sem `cfg`)."""
    from . import tabela_de_comandos as T                            # noqa: PLC0415
    cfg = cfg or _config.carrega()
    raiz = raiz or cfg.raiz
    guia = cfg.caminho("protocolo.guia")
    nome = cfg.valor("protocolo.guia")
    if not guia.is_file():
        raise DadosInvalidos(f"guia de procedimentos ausente: {nome} "
                             f"(`[protocolo] guia` do {cfg.nome})")
    skills = {}
    pasta = raiz / SKILLS
    terceiros = set()
    lock = _terceiros(raiz)
    if pasta.is_dir():
        for d in sorted(p for p in pasta.iterdir() if p.is_dir()):
            if d.name in lock:
                terceiros.add(d.name)
                continue
            f = d / "SKILL.md"
            skills[d.name] = f.read_text(encoding="utf-8") if f.is_file() else ""
    ap, _ = T.parser()
    grupos, comandos = arvore(ap)
    return Entradas(
        guia=guia.read_text(encoding="utf-8"), skills=skills, grupos=grupos,
        comandos=comandos, caminho_guia=str(guia), nome_guia=nome,
        terceiros=frozenset(terceiros))


# ---------------------------------------------------------------------- leitura do guia
@dataclasses.dataclass
class Citacao:
    texto: str            # o trecho em crase, sem `python3 -m rsl`
    caminho: tuple        # palavras de caminho reconhecidas (ou a tentativa)
    opcoes: tuple
    erro: str = ""        # caminho inexistente ou incompleto
    fora: tuple = ()      # tokens que não são caminho nem opção `--longa`


@dataclasses.dataclass
class Passo:
    modulo: str
    etapa: str
    nome: str
    origem: str
    linha: int
    fonte: list = dataclasses.field(default_factory=list)
    skills: list = dataclasses.field(default_factory=list)    # todas as citadas, na ordem
    scripts: list = dataclasses.field(default_factory=list)   # Citacao
    scripts_itens: list = dataclasses.field(default_factory=list)  # (texto, Citacao | None,
                                                                    # continuou)
    apoio: list = dataclasses.field(default_factory=list)     # textos de Apoio:
    subpassos: list = dataclasses.field(default_factory=list)  # linhas sem rótulo

    @property
    def onde(self):
        return f"{self.modulo.split(' ')[0]}/{self.etapa.split(' ')[0]} › {self.nome}"


@dataclasses.dataclass
class Guia:
    passos: list
    transversais: list           # Citacao, da tabela de conferências transversais
    modulos: list                # títulos, na ordem
    etapas: list                 # (módulo, etapa), na ordem


_CRASE = re.compile(r"`([^`]+)`")
_RSL = re.compile(r"^python3\s+-m\s+rsl\b\s*(.*)$", re.S)
_PALAVRA = re.compile(r"[a-z][a-z0-9-]*")
_OPCAO = re.compile(r"--[a-z][a-z0-9-]*")


def citacao(trecho, grupos, comandos):
    """A citação de comando em `trecho` (texto em crase), com ou sem `python3 -m rsl`.

    Os tokens consumidos pelo caminho e os `--longos` são a citação legítima; o resto
    (placeholder, posicional, valor de opção, colchete, reticência) fica em `fora`, para a
    conferência reprovar."""
    m = _RSL.match(trecho.strip())
    resto = m.group(1) if m else trecho.strip()
    tokens = resto.split()
    caminho, erro, consumidos = (), "", 0
    for i, tok in enumerate(tokens):
        if not _PALAVRA.fullmatch(tok):
            break
        tentativa = caminho + (tok,)
        if tentativa in comandos:
            caminho = tentativa
            consumidos = i + 1
            break
        if tentativa in grupos:
            caminho = tentativa
            consumidos = i + 1
            continue
        erro = f"caminho inexistente: `{' '.join(tentativa)}`"
        caminho = tentativa
        consumidos = i + 1
        break
    if not erro and caminho not in comandos:
        erro = (f"caminho incompleto: `{' '.join(caminho)}` é grupo, não comando" if caminho
                else "citação sem caminho de comando")
    fora = tuple(tok for tok in tokens[consumidos:] if not _OPCAO.fullmatch(tok))
    return Citacao(resto.strip(), caminho, tuple(_OPCAO.findall(resto)), erro, fora=fora)


def _secoes(texto):
    """{título de seção `## `: linhas} fora dos módulos."""
    secoes, atual = {}, None
    for linha in texto.split("\n"):
        if linha.startswith("## "):
            atual = linha[3:].strip()
            secoes[atual] = []
        elif atual is not None:
            secoes[atual].append(linha)
    return secoes


def _celulas(linha):
    return [c.strip() for c in linha.strip().strip("|").split("|")]


def _marcadores(texto):
    """(linha de início, linha de fim, erro) do bloco gerado, 0-based.

    Sem nenhum dos dois marcadores, é a primeira gravação: `(None, None, "")`. Com um só,
    repetido ou fora de ordem, `erro` nomeia o marcador; a recusa cabe a quem chama."""
    linhas = texto.split("\n")
    ini = [n for n, linha in enumerate(linhas) if linha.strip() == BLOCO_INICIO]
    fim = [n for n, linha in enumerate(linhas) if linha.strip() == BLOCO_FIM]
    if not ini and not fim:
        return None, None, ""
    if len(ini) > 1:
        return None, None, f"marcador de início do bloco gerado repetido: `{BLOCO_INICIO}`"
    if not ini:
        return None, None, f"marcador de início do bloco gerado ausente: `{BLOCO_INICIO}`"
    if len(fim) > 1:
        return None, None, f"marcador de fim do bloco gerado repetido: `{BLOCO_FIM}`"
    if not fim:
        return None, None, f"marcador de fim do bloco gerado ausente: `{BLOCO_FIM}`"
    if fim[0] < ini[0]:
        return None, None, (f"marcador de fim do bloco gerado antes do de início: "
                            f"`{BLOCO_FIM}`")
    return ini[0], fim[0], ""


def sem_bloco(texto):
    """O texto do guia sem o bloco gerado, para a leitura dos passos, das seções e da
    contagem. Com marcador deformado, o texto volta inteiro: a recusa é da conferência."""
    ini, fim, erro = _marcadores(texto)
    if erro or ini is None:
        return texto
    linhas = texto.split("\n")
    return "\n".join(linhas[:ini] + linhas[fim + 1:])


def _com_bloco(texto, bloco):
    """`texto` com o bloco gerado substituído (ou acrescentado no fim); o texto fora do bloco
    fica idêntico byte a byte."""
    ini, fim, erro = _marcadores(texto)
    if erro:
        raise DadosInvalidos(erro)
    if ini is None:
        return texto + ("" if texto.endswith("\n") else "\n") + bloco + "\n"
    linhas = texto.split("\n")
    return "\n".join(linhas[:ini] + bloco.split("\n") + linhas[fim + 1:])


def _rotulo(conteudo):
    """(rótulo, valor) se `conteudo` (a linha do subitem sem `  - `) começa por rótulo, senão
    None. É rótulo o texto antes do primeiro `:` com até duas palavras e sem crase."""
    cabeca, dois, valor = conteudo.partition(":")
    if not dois or "`" in cabeca or not cabeca.strip() or len(cabeca.split()) > 2:
        return None
    return cabeca.strip(), valor.strip()


def _trechos_de_comando(valor):
    """Os trechos em crase de um item de script lidos como citação: só o primeiro; os demais
    (`--gravar` na descrição) são texto."""
    return _CRASE.findall(valor)[:1]


def le_guia(texto, grupos, comandos, arquivo="[protocolo] guia"):
    """O guia lido pela gramática do módulo. Forma ilegível levanta DadosInvalidos com a
    linha e o passo. O bloco gerado não é lido."""
    texto = sem_bloco(texto)
    passos, modulos, etapas = [], [], []
    modulo = etapa = None
    prosa = False
    ultimo = None          # [rótulo, [[texto, continuou], ...]] do último subitem, ou
                           # [None, [[subpasso, continuou]]] do último subpasso
    pendentes = []         # (passo, subitem) a fechar no fim

    def erro(n, msg):
        raise DadosInvalidos(f"{arquivo}, linha {n}: {msg}")

    for n, linha in enumerate(texto.split("\n"), 1):
        if linha.startswith("## "):
            m = TITULO_MODULO.match(linha)
            modulo = f"{m.group(1)} — {m.group(2).strip()}" if m else None
            if modulo:
                modulos.append(modulo)
            etapa, prosa, ultimo = None, False, None
            continue
        if modulo is None:
            continue
        if linha.startswith("### "):
            m = TITULO_ETAPA.match(linha)
            if not m:
                erro(n, f"título de etapa fora da forma `### E<n> — <título>`: {linha!r}")
            etapa = f"{m.group(1)} — {m.group(2).strip()}"
            etapas.append((modulo, etapa))
            prosa, ultimo = False, None
            continue
        if linha.startswith(TITULO_PROSA):
            prosa, ultimo = True, None
            continue
        if not linha.strip():
            ultimo = None
            continue
        if prosa:
            continue
        if linha.startswith("- "):
            if etapa is None:
                erro(n, f"passo fora de etapa: {linha!r}")
            nome = linha[2:].strip()
            origem = "modelo"
            if nome.endswith(MARCA_ADAPTACAO):
                nome, origem = nome[: -len(MARCA_ADAPTACAO)].strip(), "adaptação"
            passos.append(Passo(modulo, etapa, nome, origem, n))
            ultimo = None
            continue
        m = SUBITEM_GUIA.match(linha)
        if m:
            if not passos or passos[-1].etapa != etapa or passos[-1].modulo != modulo:
                erro(n, f"subitem fora de passo: {linha!r}")
            r = _rotulo(m.group(1))
            if r is None:
                passos[-1].subpassos.append(m.group(1).strip())
                ultimo = [None, [[passos[-1].subpassos, len(passos[-1].subpassos) - 1]]]
                continue
            rotulo, valor = r
            if rotulo not in ROTULOS_GUIA:
                erro(n, f"passo '{passos[-1].nome}': subitem '{rotulo}' fora da gramática "
                        f"(rótulos: {', '.join(ROTULOS_GUIA)})")
            ultimo = [SINGULAR_GUIA.get(rotulo, rotulo), [[valor, False]] if valor else []]
            pendentes.append((passos[-1], ultimo))
            continue
        m = ITEM_GUIA.match(linha)
        if m:
            if ultimo is None or ultimo[0] is None:
                erro(n, f"item sem rótulo acima: {linha!r}")
            ultimo[1].append([m.group(1).strip(), False])
            continue
        if linha.startswith(" ") and linha.lstrip().startswith("-"):
            erro(n, f"indentação fora dos níveis do subitem (2 espaços) e do item "
                    f"(4 espaços): {linha!r}")
        if linha.startswith("  "):
            if ultimo is None:
                erro(n, f"continuação sem subitem: {linha!r}")
            if ultimo[0] is None:            # subpasso: a lista e o índice
                lista, i = ultimo[1][0]
                lista[i] += " " + linha.strip()
            elif ultimo[1]:
                ultimo[1][-1][0] += " " + linha.strip()
                ultimo[1][-1][1] = True
            else:
                ultimo[1].append([linha.strip(), True])
            continue
        if linha.startswith(("|", "---")) or not linha.startswith((" ", "-")):
            continue            # tabela, separador ou prosa da etapa: não são passos
        erro(n, f"linha fora da gramática do guia: {linha!r}")

    for passo, (rotulo, itens) in pendentes:
        for valor, continuou in itens:
            if rotulo == "Documento":
                passo.fonte.append(valor.strip())
            elif rotulo == "Skill":
                passo.skills.extend(_CRASE.findall(valor))
            elif rotulo == "Script":
                c = None
                for trecho in _trechos_de_comando(valor):
                    c = citacao(trecho, grupos, comandos)
                    passo.scripts.append(c)
                passo.scripts_itens.append((valor, c, continuou))
            elif rotulo == "Apoio":
                passo.apoio.append(valor.strip())

    transversais = []
    for linha in _secoes(texto).get(SECAO_TRANSVERSAIS, []):
        if linha.startswith("|"):
            for trecho in _CRASE.findall(_celulas(linha)[0]):
                transversais.append(citacao(trecho, grupos, comandos))
    return Guia(passos, transversais, modulos, etapas)


def _frontmatter_nome(texto):
    m = re.match(r"---\n(.*?)\n---", texto, re.S)
    if not m:
        return None
    for linha in m.group(1).split("\n"):
        if linha.startswith("name:"):
            return linha[5:].strip().strip("\"'")
    return None


# ------------------------------------------------------------------------ conferência
def _apoio(valor):
    """(tipo, razão) de um `Apoio:`; razão vazia se faltar o travessão ou o texto."""
    m = re.match(r"(\w+)\s*(?:—\s*(.*))?$", valor)
    if not m:
        return valor, ""
    return m.group(1), (m.group(2) or "").strip()


def confere(e, g=None, desligadas=frozenset()):
    """Lista de (regra, mensagem). `g` é o guia já lido; `desligadas`, regras puladas."""
    g = g or le_guia(e.guia, e.grupos, e.comandos, e.nome_guia)
    problemas = []

    def acusa(regra, msg):
        if regra not in desligadas:
            problemas.append((regra, msg))

    # contagem: calculada dos passos, sem declaração no topo do guia
    n_mod = sum(p.origem == "modelo" for p in g.passos)
    if n_mod != MODELO:
        acusa("contagem", f"{n_mod} passos sem a marca {MARCA_ADAPTACAO}, mas o modelo tem "
                          f"{MODELO}: passo sem origem declarada")

    # apoio: opcional; quando declarado, o tipo e a razão são conferidos
    for p in g.passos:
        tem = bool(p.skills or p.scripts)
        for valor in p.apoio:
            tipo, razao = _apoio(valor)
            if tipo not in TIPOS_APOIO:
                acusa("cobertura", f"`Apoio: {valor}` com tipo fora de {TIPOS_APOIO}: "
                                   f"{p.onde}")
            elif not razao:
                acusa("cobertura", f"`Apoio: {tipo}` sem razão: {p.onde}")
            if tem:
                acusa("cobertura", f"`Apoio:` em passo que já tem skill ou script: {p.onde}")

    # skills
    citadas = {}
    for p in g.passos:
        for s in p.skills:
            citadas.setdefault(s, []).append(p)
            if s in e.terceiros:
                acusa("skill_terceiros", f"skill de terceiros `{s}` (com entrada em {LOCK}) "
                                         f"citada fora do catálogo: {p.onde}")
            elif s not in e.skills:
                acusa("skill_existe", f"skill citada inexistente `{s}` em .agents/skills/: "
                                      f"{p.onde}")
    for pasta, texto in sorted(e.skills.items()):
        nome = _frontmatter_nome(texto)
        if nome != pasta:
            acusa("skill_nome", f"skill `{pasta}`: `name` do frontmatter é "
                                f"{nome!r}, diferente do nome da pasta")
        if pasta not in citadas:
            acusa("skill_orfa", f"skill não citada em nenhum passo: `{pasta}`")

    # item de script em uma linha
    for p in g.passos:
        for valor, c, continuou in p.scripts_itens:
            if continuou:
                comando = f"`{c.texto}`" if c else repr(valor)
                acusa("script_linha", f"item de script com linha de continuação — {p.onde}: "
                                      f"{comando}")

    # comandos
    citados = set()
    origem = [(p.onde, c) for p in g.passos for c in p.scripts]
    origem += [(f"seção \"{SECAO_TRANSVERSAIS}\"", c) for c in g.transversais]
    for onde, c in origem:
        if c.erro:
            acusa("comando_existe", f"{c.erro} — {onde}")
            continue
        citados.add(c.caminho)
        for tok in c.fora:
            acusa("comando_citacao", f"token fora da citação `{tok}` em "
                                     f"`python3 -m rsl {c.texto}` — {onde}")
        validas = e.comandos[c.caminho].opcoes
        for o in c.opcoes:
            if o not in validas:
                acusa("comando_opcao", f"opção inexistente `{o}` em "
                                       f"`{' '.join(c.caminho)}` — {onde}")
    for caminho in sorted(e.comandos):
        if caminho not in citados:
            acusa("comando_orfao", f"comando não citado em passo nem declarado transversal: "
                                   f"`{' '.join(caminho)}`")

    # bloco gerado no guia
    if "marcador" not in desligadas:
        ini, fim, erro = _marcadores(e.guia)
        if erro:
            acusa("marcador", f"{e.nome_guia}: {erro}")
        elif "defasado" not in desligadas:
            if ini is None:
                acusa("defasado", f"{e.nome_guia} sem bloco gerado do catálogo: "
                                  f"rode `{COMANDO}`")
            else:
                gravado = "\n".join(e.guia.split("\n")[ini:fim + 1])
                if gravado.replace("\r\n", "\n") != renderiza_bloco(e, g):
                    acusa("defasado", f"bloco gerado de {e.nome_guia} defasado em relação "
                                      f"aos passos: rode `{COMANDO}`")
    return problemas


# ----------------------------------------------------------------------------- visões
def _cel(texto):
    return texto.replace("|", "\\|").replace("\n", " ")


def _lista(itens):
    return "; ".join(f"`{i}`" for i in itens) if itens else "—"


def visoes(e, g):
    """Estrutura do catálogo, usada pelo markdown e pelo JSON."""
    transversais = {c.caminho for c in g.transversais if not c.erro}
    passos = [{
        "modulo": p.modulo, "etapa": p.etapa, "passo": p.nome, "origem": p.origem,
        "fonte": p.fonte,
        "skills": list(dict.fromkeys(p.skills)),
        "comandos": [" ".join(c.caminho) for c in p.scripts],
        "subpassos": p.subpassos,
        "apoio": [dict(zip(("tipo", "razao"), _apoio(a))) for a in p.apoio],
    } for p in g.passos]
    skills = []
    citadas = {x for p in g.passos for x in p.skills} - e.terceiros
    for s in sorted(set(e.skills) | citadas):
        ps = [p for p in g.passos if s in p.skills]
        estado = "inexistente" if s not in e.skills else "citada" if ps else "órfã"
        cmds = sorted({" ".join(c.caminho) for p in ps for c in p.scripts if not c.erro})
        skills.append({"skill": s, "passos": [p.onde for p in ps], "comandos": cmds,
                       "estado": estado})
    comandos = []
    for caminho in sorted(e.comandos):
        ps = [p for p in g.passos if any(c.caminho == caminho for c in p.scripts)]
        estado = "; ".join(x for x, sim in (("citado", ps),
                                            ("transversal", caminho in transversais)) if sim)
        comandos.append({
            "comando": " ".join(caminho), "opcoes": sorted(e.comandos[caminho].opcoes),
            "ajuda": e.comandos[caminho].ajuda,
            "passos": [p.onde for p in ps],
            "skills": sorted({s for p in ps for s in p.skills}),
            "estado": estado or "não citado"})
    cobertura = []
    for mod, et in g.etapas:
        ps = [p for p in g.passos if p.modulo == mod and p.etapa == et]
        tipos = [_apoio(a)[0] for p in ps for a in p.apoio]
        cobertura.append({
            "modulo": mod, "etapa": et, "passos": len(ps),
            "com_skill": sum(bool(p.skills) for p in ps),
            "com_comando": sum(bool(p.scripts) for p in ps),
            "com_subpasso": sum(bool(p.subpassos) for p in ps),
            "manual": tipos.count("manual"), "lacuna": tipos.count("lacuna")})
    contagem = {"modelo": sum(p.origem == "modelo" for p in g.passos),
                "adaptacao": sum(p.origem == "adaptação" for p in g.passos),
                "total": len(g.passos)}
    return {"passos": passos, "skills": skills, "comandos": comandos,
            "cobertura": cobertura, "contagem": contagem}


def _tabela_skills(v):
    out = ["| Skill | Passos que citam | Comandos dos mesmos passos | Estado |",
           "| --- | --- | --- | --- |"]
    for s in v["skills"]:
        out.append(f"| `{s['skill']}` | {_cel('; '.join(s['passos'])) or '—'} | "
                   f"{_lista(s['comandos'])} | {s['estado']} |")
    return out


def _tabela_comandos(v):
    out = ["Caminhos lidos do parser; a ajuda é a do próprio comando (`-h`).", "",
           "| Comando | Ajuda | Passos que citam | Skills dos mesmos passos | Estado |",
           "| --- | --- | --- | --- | --- |"]
    for k in v["comandos"]:
        out.append(f"| `{k['comando']}` | {_cel(k['ajuda'])} | "
                   f"{_cel('; '.join(k['passos'])) or '—'} | {_lista(k['skills'])} | "
                   f"{k['estado']} |")
    return out


def _contagem(c):
    return (f"Passos: {c['modelo']} do modelo + {c['adaptacao']} de adaptação do projeto = "
            f"{c['total']}.")


def renderiza_bloco(e, g):
    """O bloco gerado do guia: contagem e índices por skill e por comando. Sem data: o mesmo
    guia dá o mesmo bloco."""
    v = visoes(e, g)
    out = [
        BLOCO_INICIO,
        "",
        "## Catálogo de apoio — índices por skill e por comando",
        "",
        f"Gerado do guia de procedimentos (`[protocolo] guia`) por `{COMANDO}`. **Não editar à mão**: altera-se o guia e "
        "regenera-se.",
        "",
        _contagem(v["contagem"]),
        "",
        "### Por skill",
        "",
    ]
    out += _tabela_skills(v)
    out += ["", "### Por comando", ""]
    out += _tabela_comandos(v)
    out += [BLOCO_FIM]
    return "\n".join(out)


def renderiza(e, g):
    """O relatório impresso: visão por passo, por skill, por comando, cobertura por etapa e
    passos sem skill nem comando. Sem data: o mesmo guia dá o mesmo texto."""
    v = visoes(e, g)
    out = [
        "# Catálogo de apoio — visão por passo, por skill e por comando",
        "",
        f"Derivado de `{e.nome_guia}`. O guia traz, no fim, só o bloco gerado com a contagem "
        f"e os índices por skill e por comando; as demais visões saem só aqui.",
        "",
        _contagem(v["contagem"]),
        "",
        f"Skills de terceiros fora do catálogo (com entrada em `{LOCK}`): "
        f"{len(e.terceiros)}.",
        "",
        "## Por passo",
    ]
    atual = None
    for p in v["passos"]:
        chave = (p["modulo"], p["etapa"])
        if chave != atual:
            atual = chave
            out += ["", f"### {p['modulo']} › {p['etapa']}", "",
                    "| Passo | Origem | Fonte | Skills | Comandos | Subpassos | Apoio |",
                    "| --- | --- | --- | --- | --- | --- | --- |"]
        apoio = "; ".join(f"{a['tipo']} — {a['razao']}" for a in p["apoio"]) or "—"
        out.append(f"| {_cel(p['passo'])} | {p['origem']} | "
                   f"{_cel('; '.join(p['fonte'])) or '—'} | {_lista(p['skills'])} | "
                   f"{_lista(p['comandos'])} | {_cel('; '.join(p['subpassos'])) or '—'} | "
                   f"{_cel(apoio)} |")
    out += ["", "## Por skill", ""]
    out += _tabela_skills(v)
    out += ["", "## Por comando", ""]
    out += _tabela_comandos(v)
    out += ["", "## Cobertura por etapa", "",
            "| Módulo | Etapa | Passos | Com skill | Com comando | Com subpasso | Manual "
            "| Lacuna |",
            "| --- | --- | --- | --- | --- | --- | --- | --- |"]
    for k in v["cobertura"]:
        out.append(f"| {k['modulo']} | {k['etapa']} | {k['passos']} | {k['com_skill']} | "
                   f"{k['com_comando']} | {k['com_subpasso']} | {k['manual']} | "
                   f"{k['lacuna']} |")
    out += ["", "## Passos sem skill nem comando", "",
            "| Passo | Apoio | Razão |", "| --- | --- | --- |"]
    for p in g.passos:
        if not (p.skills or p.scripts):
            if p.subpassos and not p.apoio:
                out.append(f"| {_cel(p.onde)} | subpasso | "
                           f"{_cel('; '.join(p.subpassos))} |")
            for a in p.apoio or ([] if p.subpassos else ["—"]):
                tipo, razao = _apoio(a)
                out.append(f"| {_cel(p.onde)} | {tipo} | {_cel(razao) or '—'} |")
    return "\n".join(out) + "\n"


# ------------------------------------------------------------------------- comando
def gera(e, gravar=False, como_json=False, caminho=None, saida=print):
    """Imprime o relatório e confere; com `gravar`, regrava o bloco gerado do guia de forma
    atômica.

    Devolve o código de saída. Com `gravar`, a regra de bloco defasado não se aplica (é o que
    se vai corrigir); a recusa por marcador ausente, repetido ou fora de ordem vale sempre e
    termina com DADOS. Qualquer outro problema recusa a gravação."""
    g = le_guia(e.guia, e.grupos, e.comandos, e.nome_guia) if e.guia is not None else None
    if g is None:
        raise DadosInvalidos(f"guia de procedimentos ausente: {e.nome_guia}")
    problemas = confere(e, g, desligadas=frozenset({"defasado"}) if gravar else frozenset())
    marcador = next((m for r, m in problemas if r == "marcador"), None)
    if marcador:
        raise DadosInvalidos(marcador)
    lacunas = [(p, _apoio(a)[1]) for p in g.passos for a in p.apoio
               if _apoio(a)[0] == "lacuna"]
    texto = renderiza(e, g)
    if como_json:
        v = visoes(e, g)
        v["problemas"] = [{"regra": r, "mensagem": m} for r, m in problemas]
        v["lacunas"] = [{"passo": p.onde, "razao": r} for p, r in lacunas]
        saida(json.dumps(v, ensure_ascii=False, indent=2))
    else:
        saida(texto)
    if not como_json:
        if lacunas:
            saida(f"Lacunas declaradas ({len(lacunas)} passo(s); relatadas, não reprovam):")
            for p, r in lacunas:
                saida(f"  - {p.onde} — {r}")
        if problemas:
            saida(f"PROBLEMAS DO CATÁLOGO ({len(problemas)}):")
            for _r, m in problemas:
                saida(f"  - {m}")
    if problemas:
        if gravar:
            saida("Gravação recusada: nada foi gravado.")
        return Saida.REPROVADO
    if gravar:
        from .arquivos import grava                                  # noqa: PLC0415
        destino = caminho or e.caminho_guia
        grava(destino, _com_bloco(e.guia, renderiza_bloco(e, g)))
        saida(f"Gravado: bloco gerado de {e.nome_guia}.")
    return Saida.OK


def cmd_gerar(ctx, a):
    return gera(carrega(ctx.config if ctx else None), gravar=getattr(a, "gravar", False),
                como_json=getattr(a, "json", False))

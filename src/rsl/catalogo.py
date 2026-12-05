"""Catálogo de apoio: deriva do guia de procedimentos as visões por passo, por skill e por
comando, e confere a integridade das citações.

A fonte é o guia de procedimentos, localizado por `[documentos] guia`. O fim do guia traz um
bloco gerado entre marcadores, com a contagem de passos e os índices por skill e por comando;
`catalogo gerar --gravar` regrava só esse bloco, e `catalogo gerar` reprova quando ele está
defasado. Não existe segundo arquivo de mapeamento.

Gramática de leitura do guia (a forma do guia é contrato, exibida por `gramatica mostrar`):

- `## M<n> — <título>` abre um módulo; outro título `## ` encerra a leitura dos passos;
- `### E<n> — <título>` abre uma etapa; `#### ` abre um trecho de prosa e tabela da etapa,
  sem passos, até o próximo `###` ou `##`;
- `- <passo>` na coluna 0 é um passo; a marca `(adaptação do projeto)` no fim declara o
  passo de adaptação; sem ela, o passo é do modelo;
- `  - <Rótulo>: <valor>` é um subitem do passo; os rótulos são `Fonte`, `Script principal`,
  `Script`, `Skill principal`, `Skill`, `Apoio` e `Ordem`; rótulo fora dessa lista é forma
  ilegível (DADOS);
- linha indentada que não começa por `-` continua o subitem anterior; `Script:` e
  `Script principal:` não admitem continuação, e o subitem com continuação reprova;
- em `Script:` e `Script principal:`, cada trecho em crase que começa por `python3 -m rsl` é
  uma citação de comando; o caminho são as palavras minúsculas que o parser reconhece, as
  opções são os `--longos`; posicionais, placeholders (`BASE`, `EXPRESSAO`…), valores de opção,
  colchetes e reticências não são caminho nem opção, e reprovam como token fora da citação;
- em `Skill:` e `Skill principal:`, cada trecho em crase é uma skill;
- a citação sob `Skill principal:` ou `Script principal:` é principal no passo; sob `Skill:` ou
  `Script:`, é de apoio;
- `Apoio: manual — <razão>` ou `Apoio: lacuna — <razão>`, só no passo sem skill nem script.

O bloco gerado fica entre `G.BLOCO_INICIO` e `G.BLOCO_FIM`, no fim do guia; o leitor dos
passos e das seções o ignora. Fora dos módulos, o guia declara a contagem (`<n> passos do
modelo … totalizando <t>`), a tabela da seção "Conferências transversais" (comandos
transversais) e, na seção "Papel das skills", a tabela de papéis (`principal`, `subordinada`
ou `transversal`) e, sob o título `### Skills subordinadas`, a tabela `subordinada | principal
que complementa`.

As conferências são funções puras sobre `Entradas`; o autoteste as executa sobre cópias em
memória e com uma regra desligada por vez.
"""

import dataclasses
import json
import re

from . import config as _config
from . import gramatica as G
from .erros import DadosInvalidos
from .saida import Saida

SKILLS = ".agents/skills"
COMANDO = "python3 -m rsl catalogo gerar --gravar"

# O RS Banyan tem 63 passos (plano §1.4). É o modelo, não parâmetro do projeto.
MODELO = 63
MARCA_ADAPTACAO = G.MARCA_ADAPTACAO
TIPOS_APOIO = ("manual", "lacuna")
PAPEIS = ("principal", "subordinada", "transversal")
SECAO_TRANSVERSAIS = "Conferências transversais"
SECAO_PAPEIS = "Papel das skills"
SUBSECAO_SUBORDINADAS = "Skills subordinadas"

# Regras, na ordem do relato. Cada problema leva a regra que o produziu; o autoteste
# desliga uma por vez.
REGRAS = ("contagem", "cobertura", "skill_existe", "skill_nome", "skill_orfa", "skill_papel",
          "skill_ancora", "passo_principal", "skill_subordinada", "script_linha",
          "comando_existe", "comando_opcao", "comando_citacao", "comando_orfao",
          "comando_ancora", "marcador", "defasado")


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
    nome_guia: str = "[documentos] guia"   # caminho do guia lido, para as mensagens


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


def carrega(cfg=None, raiz=None):
    """As entradas do projeto, lidas do disco. O guia é o de `[documentos] guia` de `cfg`
    (a configuração do projeto, sem `cfg`)."""
    from .__main__ import _parser                                   # noqa: PLC0415
    cfg = cfg or _config.carrega()
    raiz = raiz or _config.RAIZ
    guia = cfg.caminho("documentos.guia")
    nome = cfg.valor("documentos.guia")
    if not guia.is_file():
        raise DadosInvalidos(f"guia de procedimentos ausente: {nome} "
                             f"(`[documentos] guia` do {cfg.nome})")
    skills = {}
    pasta = raiz / SKILLS
    if pasta.is_dir():
        for d in sorted(p for p in pasta.iterdir() if p.is_dir()):
            f = d / "SKILL.md"
            skills[d.name] = f.read_text(encoding="utf-8") if f.is_file() else ""
    ap, _ = _parser()
    grupos, comandos = arvore(ap)
    return Entradas(
        guia=guia.read_text(encoding="utf-8"), skills=skills, grupos=grupos,
        comandos=comandos, caminho_guia=str(guia), nome_guia=nome)


# ---------------------------------------------------------------------- leitura do guia
@dataclasses.dataclass
class Citacao:
    texto: str            # o trecho em crase, sem `python3 -m rsl`
    caminho: tuple        # palavras de caminho reconhecidas (ou a tentativa)
    opcoes: tuple
    erro: str = ""        # caminho inexistente ou incompleto
    principal: bool = False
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
    principais: list = dataclasses.field(default_factory=list)  # as de `Skill principal:`
    scripts: list = dataclasses.field(default_factory=list)   # Citacao
    scripts_subitens: list = dataclasses.field(default_factory=list)  # (rótulo, [Citacao],
                                                                       # continuou)
    apoio: list = dataclasses.field(default_factory=list)     # textos de Apoio:

    @property
    def onde(self):
        return f"{self.modulo.split(' ')[0]}/{self.etapa.split(' ')[0]} › {self.nome}"


@dataclasses.dataclass
class Guia:
    passos: list
    declarada: tuple | None      # (modelo, total) declarados no topo
    transversais: list           # Citacao, da tabela de conferências transversais
    papeis: dict                 # skill → [papéis declarados, reconhecidos ou não]
    subordinadas: dict           # subordinada → [principais que declara complementar]
    modulos: list                # títulos, na ordem
    etapas: list                 # (módulo, etapa), na ordem


_CRASE = re.compile(r"`([^`]+)`")
_RSL = re.compile(r"^python3\s+-m\s+rsl\b\s*(.*)$", re.S)
_PALAVRA = re.compile(r"[a-z][a-z0-9-]*")
_OPCAO = re.compile(r"--[a-z][a-z0-9-]*")


def citacao(trecho, grupos, comandos):
    """A citação de comando em `trecho` (texto em crase), ou None se não for comando.

    Os tokens consumidos pelo caminho e os `--longos` são a citação legítima; o resto
    (placeholder, posicional, valor de opção, colchete, reticência) fica em `fora`, para a
    conferência reprovar."""
    m = _RSL.match(trecho.strip())
    if not m:
        return None
    resto = m.group(1)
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
    ini = [n for n, linha in enumerate(linhas) if linha.strip() == G.BLOCO_INICIO]
    fim = [n for n, linha in enumerate(linhas) if linha.strip() == G.BLOCO_FIM]
    if not ini and not fim:
        return None, None, ""
    if len(ini) > 1:
        return None, None, f"marcador de início do bloco gerado repetido: `{G.BLOCO_INICIO}`"
    if not ini:
        return None, None, f"marcador de início do bloco gerado ausente: `{G.BLOCO_INICIO}`"
    if len(fim) > 1:
        return None, None, f"marcador de fim do bloco gerado repetido: `{G.BLOCO_FIM}`"
    if not fim:
        return None, None, f"marcador de fim do bloco gerado ausente: `{G.BLOCO_FIM}`"
    if fim[0] < ini[0]:
        return None, None, (f"marcador de fim do bloco gerado antes do de início: "
                            f"`{G.BLOCO_FIM}`")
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


def le_guia(texto, grupos, comandos, arquivo="[documentos] guia"):
    """O guia lido pela gramática do módulo. Forma ilegível levanta DadosInvalidos com a
    linha e o passo. O bloco gerado não é lido."""
    texto = sem_bloco(texto)
    passos, modulos, etapas = [], [], []
    modulo = etapa = None
    prosa = False
    ultimo = None          # [rótulo, valor] do último subitem
    pendentes = []         # (passo, rótulo, valor, linha) a fechar no fim

    def erro(n, msg):
        raise DadosInvalidos(f"{arquivo}, linha {n}: {msg}")

    for n, linha in enumerate(texto.split("\n"), 1):
        if linha.startswith("## "):
            m = G.TITULO_MODULO.match(linha)
            modulo = f"{m.group(1)} — {m.group(2).strip()}" if m else None
            if modulo:
                modulos.append(modulo)
            etapa, prosa, ultimo = None, False, None
            continue
        if modulo is None:
            continue
        if linha.startswith("### "):
            m = G.TITULO_ETAPA.match(linha)
            if not m:
                erro(n, f"título de etapa fora da forma `### E<n> — <título>`: {linha!r}")
            etapa = f"{m.group(1)} — {m.group(2).strip()}"
            etapas.append((modulo, etapa))
            prosa, ultimo = False, None
            continue
        if linha.startswith(G.TITULO_PROSA):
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
        m = G.SUBITEM_GUIA.match(linha)
        if m and not linha.startswith("   "):
            if not passos or passos[-1].etapa != etapa or passos[-1].modulo != modulo:
                erro(n, f"subitem fora de passo: {linha!r}")
            rotulo = m.group(1).strip()
            if rotulo not in G.ROTULOS_GUIA:
                erro(n, f"passo '{passos[-1].nome}': subitem '{rotulo}' fora da gramática "
                        f"(rótulos: {', '.join(G.ROTULOS_GUIA)})")
            ultimo = [rotulo, m.group(2), False]
            pendentes.append((passos[-1], ultimo, n))
            continue
        if linha.startswith("  ") and not linha.lstrip().startswith("-"):
            if ultimo is None:
                erro(n, f"continuação sem subitem: {linha!r}")
            ultimo[1] += " " + linha.strip()
            ultimo[2] = True
            continue
        if linha.startswith(("|", "---")) or not linha.startswith((" ", "-")):
            continue            # tabela, separador ou prosa da etapa: não são passos
        erro(n, f"linha fora da gramática do guia: {linha!r}")

    for passo, (rotulo, valor, continuou), _n in pendentes:
        if rotulo == "Fonte":
            passo.fonte.append(valor.strip())
        elif rotulo in ("Skill", "Skill principal"):
            nomes = _CRASE.findall(valor)
            passo.skills.extend(nomes)
            if rotulo == "Skill principal":
                passo.principais.extend(nomes)
        elif rotulo in ("Script", "Script principal"):
            citacoes = []
            for trecho in _CRASE.findall(valor):
                c = citacao(trecho, grupos, comandos)
                if c:
                    c.principal = rotulo == "Script principal"
                    citacoes.append(c)
                    passo.scripts.append(c)
            passo.scripts_subitens.append((rotulo, citacoes, continuou))
        elif rotulo == "Apoio":
            passo.apoio.append(valor.strip())

    cabeca = texto.split("\n## ", 1)[0]
    m = re.search(r"(\d+)\s+passos\s+do\s+modelo.*?totalizando\s+(\d+)", cabeca, re.S)
    declarada = (int(m.group(1)), int(m.group(2))) if m else None

    secoes = _secoes(texto)
    transversais = []
    for linha in secoes.get(SECAO_TRANSVERSAIS, []):
        if linha.startswith("|"):
            for trecho in _CRASE.findall(_celulas(linha)[0]):
                c = citacao(trecho, grupos, comandos)
                if c:
                    transversais.append(c)
    # Linha de tabela sem skill em crase é cabeçalho ou separador. O papel se guarda como
    # escrito: papel fora de PAPEIS reprova na conferência, nomeando a skill.
    papeis, subordinadas, em_sub = {}, {}, False
    for linha in secoes.get(SECAO_PAPEIS, []):
        if linha.startswith("### "):
            em_sub = linha[4:].strip() == SUBSECAO_SUBORDINADAS
            continue
        if not linha.startswith("|"):
            continue
        cel = _celulas(linha)
        if len(cel) < 2:
            continue
        if em_sub:
            for s in _CRASE.findall(cel[0]):
                subordinadas.setdefault(s, []).extend(_CRASE.findall(cel[1]))
        else:
            for s in _CRASE.findall(cel[1]):
                papeis.setdefault(s, []).append(cel[0])
    return Guia(passos, declarada, transversais, papeis, subordinadas, modulos, etapas)


def _frontmatter_nome(texto):
    m = re.match(r"---\n(.*?)\n---", texto, re.S)
    if not m:
        return None
    for linha in m.group(1).split("\n"):
        if linha.startswith("name:"):
            return linha[5:].strip().strip("\"'")
    return None


# ------------------------------------------------------------------------ conferência
def _principal_em(g):
    """{skill: [passos em que é principal]}, cada passo uma vez."""
    em = {}
    for p in g.passos:
        for s in dict.fromkeys(p.principais):
            em.setdefault(s, []).append(p)
    return em


def _comando_principal_em(g):
    """{caminho: [passos em que é principal]}, cada passo uma vez."""
    em = {}
    for p in g.passos:
        for caminho in dict.fromkeys(c.caminho for c in p.scripts
                                     if c.principal and not c.erro):
            em.setdefault(caminho, []).append(p)
    return em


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

    # contagem
    n_mod = sum(p.origem == "modelo" for p in g.passos)
    n_ad = sum(p.origem == "adaptação" for p in g.passos)
    if g.declarada is None:
        acusa("contagem", f"{e.nome_guia} não declara a contagem (`<n> passos do modelo … "
                          f"totalizando <t>`)")
    else:
        dm, dt = g.declarada
        if dm != MODELO:
            acusa("contagem", f"o guia declara {dm} passos do modelo; o modelo tem {MODELO}")
        if dt != len(g.passos):
            acusa("contagem", f"contagem divergente: o guia declara {dt} passos e lista "
                              f"{len(g.passos)}")
        if dt - dm != n_ad:
            acusa("contagem", f"o guia declara {dt - dm} passo(s) de adaptação e marca "
                              f"{n_ad} com {MARCA_ADAPTACAO}")
    if n_mod != MODELO:
        acusa("contagem", f"{n_mod} passos sem a marca {MARCA_ADAPTACAO}, mas o modelo tem "
                          f"{MODELO}: passo sem origem declarada")

    # cobertura
    for p in g.passos:
        tem = bool(p.skills or p.scripts)
        if not tem and not p.apoio:
            acusa("cobertura", f"passo sem skill, script ou marcador `Apoio:`: {p.onde}")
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
            if s not in e.skills:
                acusa("skill_existe", f"skill citada inexistente `{s}` em .agents/skills/: "
                                      f"{p.onde}")
    for s in sorted(set(g.papeis) | set(g.subordinadas)
                    | {x for v in g.subordinadas.values() for x in v}):
        if s not in e.skills:
            acusa("skill_existe", f"skill citada inexistente `{s}` na seção "
                                  f"\"{SECAO_PAPEIS}\"")
    for pasta, texto in sorted(e.skills.items()):
        nome = _frontmatter_nome(texto)
        if nome != pasta:
            acusa("skill_nome", f"skill `{pasta}`: `name` do frontmatter é "
                                f"{nome!r}, diferente do nome da pasta")
        papel = g.papeis.get(pasta, [])
        if pasta not in citadas and "transversal" not in papel:
            acusa("skill_orfa", f"skill não citada em nenhum passo nem declarada "
                                f"transversal: `{pasta}`")
        if len(papel) != 1:
            acusa("skill_papel", f"skill `{pasta}` com {len(papel)} papel(éis) na tabela "
                                 f"\"{SECAO_PAPEIS}\"; exige-se um")
        for x in papel:
            if x not in PAPEIS:
                acusa("skill_papel", f"skill `{pasta}` com papel não reconhecido `{x}`; "
                                     f"papéis: {', '.join(PAPEIS)}")

    # âncora das skills
    papel_de = {s: v[0] for s, v in g.papeis.items() if len(v) == 1 and v[0] in PAPEIS}
    principal_em = _principal_em(g)
    for p in g.passos:
        unicas = list(dict.fromkeys(p.principais))
        if len(unicas) > 1:
            acusa("passo_principal", f"passo com {len(unicas)} skills principais "
                                     f"({_lista(unicas)}); admite-se uma: {p.onde}")
    for s in sorted(e.skills):
        ps = principal_em.get(s, [])
        papel = papel_de.get(s)
        if papel == "principal" and not ps:
            acusa("skill_ancora", f"skill principal `{s}` não é principal em nenhum passo")
        elif papel == "principal" and len(ps) > 1:
            acusa("skill_ancora", f"skill principal `{s}` é principal em {len(ps)} passos: "
                                  f"{'; '.join(p.onde for p in ps)}")
        elif papel in ("subordinada", "transversal"):
            for p in ps:
                acusa("skill_ancora", f"skill `{s}`, de papel {papel}, marcada como "
                                      f"principal: {p.onde}")

    # subordinadas
    for s in sorted(e.skills):
        if papel_de.get(s) != "subordinada":
            continue
        declaradas = list(dict.fromkeys(g.subordinadas.get(s, [])))
        if len(declaradas) != 1:
            acusa("skill_subordinada", f"skill subordinada `{s}` declara {len(declaradas)} "
                                       f"principal(is) em \"{SUBSECAO_SUBORDINADAS}\"; "
                                       f"exige-se uma")
            continue
        pr = declaradas[0]
        if papel_de.get(pr) != "principal":
            acusa("skill_subordinada", f"skill subordinada `{s}` complementa `{pr}`, que não "
                                       f"tem papel principal")
            continue
        for p in principal_em.get(pr, []):
            if s not in p.skills:
                acusa("skill_subordinada", f"skill subordinada `{s}` não citada no passo em "
                                           f"que `{pr}` é principal: {p.onde}")
    for s in sorted(g.subordinadas):
        if s in e.skills and papel_de.get(s) != "subordinada":
            acusa("skill_subordinada", f"skill `{s}` em \"{SUBSECAO_SUBORDINADAS}\" sem "
                                       f"papel subordinada")

    # subitem de script em uma linha
    for p in g.passos:
        for rotulo, citacoes, continuou in p.scripts_subitens:
            if not continuou:
                continue
            comando = "; ".join(f"`python3 -m rsl {c.texto}`" for c in citacoes)
            acusa("script_linha", f"subitem `{rotulo}:` com linha de continuação — {p.onde}"
                                  + (f": {comando}" if comando else ""))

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

    # âncora dos comandos (o não citado é da regra de órfão)
    transversais = {c.caminho for c in g.transversais if not c.erro}
    cmd_principal = _comando_principal_em(g)
    for caminho in sorted(citados):
        nome, ps = " ".join(caminho), cmd_principal.get(caminho, [])
        if caminho in transversais:
            for p in ps:
                acusa("comando_ancora", f"comando `{nome}`, declarado transversal, marcado "
                                        f"como principal: {p.onde}")
        elif not ps:
            acusa("comando_ancora", f"comando sem passo principal nem declaração "
                                    f"transversal: `{nome}`")
        elif len(ps) > 1:
            acusa("comando_ancora", f"comando `{nome}` é principal em {len(ps)} passos: "
                                    f"{'; '.join(p.onde for p in ps)}")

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


def _marcadas(citacoes, chave):
    """Citações de um passo, com a principal marcada."""
    return "; ".join(f"`{c[chave]}`" + (" (principal)" if c["citacao"] == "principal" else "")
                     for c in citacoes) or "—"


def _citacao(principal):
    return "principal" if principal else "apoio"


def visoes(e, g):
    """Estrutura do catálogo, usada pelo markdown e pelo JSON. Cada citação de skill e de
    comando num passo leva o seu papel: `principal` ou `apoio`."""
    transversais = {c.caminho for c in g.transversais if not c.erro}
    passos = [{
        "modulo": p.modulo, "etapa": p.etapa, "passo": p.nome, "origem": p.origem,
        "fonte": p.fonte,
        "skills": [{"skill": s, "citacao": _citacao(s in p.principais)}
                   for s in dict.fromkeys(p.skills)],
        "comandos": [{"comando": " ".join(c.caminho), "citacao": _citacao(c.principal)}
                     for c in p.scripts],
        "apoio": [dict(zip(("tipo", "razao"), _apoio(a))) for a in p.apoio],
    } for p in g.passos]
    skills = []
    for s in sorted(set(e.skills) | {x for p in g.passos for x in p.skills}):
        ps = [p for p in g.passos if s in p.skills]
        papel = g.papeis.get(s, [])
        estado = ("inexistente" if s not in e.skills else
                  "citada" if ps else "transversal" if "transversal" in papel else "órfã")
        cmds = sorted({" ".join(c.caminho) for p in ps for c in p.scripts if not c.erro})
        skills.append({"skill": s, "papel": "; ".join(papel) or "—",
                       "complementa": "; ".join(g.subordinadas.get(s, [])) or None,
                       "principal_em": [p.onde for p in ps if s in p.principais],
                       "apoio_em": [p.onde for p in ps if s not in p.principais],
                       "passos": [p.onde for p in ps], "comandos": cmds, "estado": estado})
    comandos = []
    for caminho in sorted(e.comandos):
        ps = [p for p in g.passos if any(c.caminho == caminho for c in p.scripts)]
        princ = [p for p in ps if any(c.caminho == caminho and c.principal
                                      for c in p.scripts)]
        estado = ("transversal" if caminho in transversais else "principal" if princ
                  else "só apoio" if ps else "não citado")
        comandos.append({
            "comando": " ".join(caminho), "opcoes": sorted(e.comandos[caminho].opcoes),
            "ajuda": e.comandos[caminho].ajuda,
            "principal_em": [p.onde for p in princ],
            "apoio_em": [p.onde for p in ps if p not in princ],
            "passos": [p.onde for p in ps],
            "skills": sorted({s for p in ps for s in p.skills}), "estado": estado})
    cobertura = []
    for mod, et in g.etapas:
        ps = [p for p in g.passos if p.modulo == mod and p.etapa == et]
        tipos = [_apoio(a)[0] for p in ps for a in p.apoio]
        cobertura.append({
            "modulo": mod, "etapa": et, "passos": len(ps),
            "com_skill": sum(bool(p.skills) for p in ps),
            "com_comando": sum(bool(p.scripts) for p in ps),
            "manual": tipos.count("manual"), "lacuna": tipos.count("lacuna")})
    contagem = {"modelo": sum(p.origem == "modelo" for p in g.passos),
                "adaptacao": sum(p.origem == "adaptação" for p in g.passos),
                "total": len(g.passos)}
    return {"passos": passos, "skills": skills, "comandos": comandos,
            "cobertura": cobertura, "contagem": contagem}


def _tabela_skills(v):
    out = ["| Skill | Papel | Principal em | Apoio em | Comandos dos mesmos passos | Estado |",
           "| --- | --- | --- | --- | --- | --- |"]
    for s in v["skills"]:
        papel = s["papel"] + (f" de `{s['complementa']}`" if s["complementa"] else "")
        out.append(f"| `{s['skill']}` | {papel} | "
                   f"{_cel('; '.join(s['principal_em'])) or '—'} | "
                   f"{_cel('; '.join(s['apoio_em'])) or '—'} "
                   f"| {_lista(s['comandos'])} | {s['estado']} |")
    return out


def _tabela_comandos(v):
    out = ["Caminhos lidos do parser; a ajuda é a do próprio comando (`-h`).", "",
           "| Comando | Ajuda | Principal em | Apoio em | Skills dos mesmos passos | Estado |",
           "| --- | --- | --- | --- | --- | --- |"]
    for k in v["comandos"]:
        out.append(f"| `{k['comando']}` | {_cel(k['ajuda'])} | "
                   f"{_cel('; '.join(k['principal_em'])) or '—'} | "
                   f"{_cel('; '.join(k['apoio_em'])) or '—'} | {_lista(k['skills'])} | "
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
        G.BLOCO_INICIO,
        "",
        "## Catálogo de apoio — índices por skill e por comando",
        "",
        f"Gerado de `{e.nome_guia}` por `{COMANDO}`. **Não editar à mão**: altera-se o guia e "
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
    out += [G.BLOCO_FIM]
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
        "## Por passo",
    ]
    atual = None
    for p in v["passos"]:
        chave = (p["modulo"], p["etapa"])
        if chave != atual:
            atual = chave
            out += ["", f"### {p['modulo']} › {p['etapa']}", "",
                    "| Passo | Origem | Fonte | Skills | Comandos | Apoio |",
                    "| --- | --- | --- | --- | --- | --- |"]
        apoio = "; ".join(f"{a['tipo']} — {a['razao']}" for a in p["apoio"]) or "—"
        out.append(f"| {_cel(p['passo'])} | {p['origem']} | "
                   f"{_cel('; '.join(p['fonte'])) or '—'} | "
                   f"{_marcadas(p['skills'], 'skill')} | "
                   f"{_marcadas(p['comandos'], 'comando')} | {_cel(apoio)} |")
    out += ["", "## Por skill", ""]
    out += _tabela_skills(v)
    out += ["", "## Por comando", ""]
    out += _tabela_comandos(v)
    out += ["", "## Cobertura por etapa", "",
            "| Módulo | Etapa | Passos | Com skill | Com comando | Manual | Lacuna |",
            "| --- | --- | --- | --- | --- | --- | --- |"]
    for k in v["cobertura"]:
        out.append(f"| {k['modulo']} | {k['etapa']} | {k['passos']} | {k['com_skill']} | "
                   f"{k['com_comando']} | {k['manual']} | {k['lacuna']} |")
    out += ["", "## Passos sem skill nem comando", "",
            "| Passo | Apoio | Razão |", "| --- | --- | --- |"]
    for p in g.passos:
        if not (p.skills or p.scripts):
            for a in p.apoio or ["—"]:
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
        from .geracao import grava_atomico                          # noqa: PLC0415
        destino = caminho or e.caminho_guia
        grava_atomico(destino, _com_bloco(e.guia, renderiza_bloco(e, g)))
        saida(f"Gravado: bloco gerado de {e.nome_guia}.")
    return Saida.OK


def cmd_gerar(ctx, a):
    return gera(carrega(ctx.config if ctx else None), gravar=getattr(a, "gravar", False),
                como_json=getattr(a, "json", False))

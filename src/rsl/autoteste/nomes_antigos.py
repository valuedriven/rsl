"""Autoteste das mensagens de recusa de uso do parser e da guarda dos nomes antigos (id
concreto de qualquer família da gramática, papel que a classe substituiu). Nome fora da lista
de comandos termina com USO pela recusa do parser, sem teste próprio por nome.
"""

import contextlib
import io
import pathlib
import re
import shutil
import tempfile
import tokenize

from .. import __main__ as M
from .. import contrato as _contrato  # noqa: F401 — registra as famílias da gramática
from ..dominio import sementes as _sementes  # noqa: F401 — registra a família das sementes
from ..dominio.esquema import ELEMENTOS, Identificador
from ..dominio.expressoes import I_EB, I_FCT, ID_STR_EXCLUIDOS
from ..saida import Saida


def mensagens_de_uso(_ctx, g):
    """A opção fora da lista termina com USO pela recusa do parser; o argumento posicional
    traz a opção nomeada que o substitui."""
    ap, _ = M._parser()

    def roda(argv):
        saida, erro = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(saida), contextlib.redirect_stderr(erro):
            try:
                ap.parse_args(argv)
            except SystemExit as x:
                return x.code, saida.getvalue() + erro.getvalue()
        return None, saida.getvalue() + erro.getvalue()

    for argv in (("indicadores", "gerar", "--opcao-alheia"),
                 ("corpus", "contar", "--opcao-alheia")):
        cod, texto = roda(argv)
        g.testa(f"`{' '.join(argv)}`: USO, nomeando a opção",
                cod == int(Saida.USO) and "--opcao-alheia" in texto, f"{cod} {texto[-160:]!r}")

    cod, texto = roda(("buscas", "iniciar", "wos"))
    g.testa("`buscas iniciar wos`: USO, e a mensagem indica `--base`",
            cod == int(Saida.USO) and "--base" in texto, f"{cod} {texto[-160:]!r}")


def literais_do_nome(fonte, nome):
    """[linha] dos literais de texto de `fonte` (código Python) que contêm `nome`, sem
    distinção de caixa. Docstring e comentário não são saída e ficam de fora."""
    achados, anterior = [], tokenize.ENCODING
    for t in tokenize.generate_tokens(io.StringIO(fonte).readline):
        docstring = (t.type == tokenize.STRING and t.string.lstrip("rRbBuU")[:3] in
                     ('"""', "'''") and anterior in (tokenize.ENCODING, tokenize.NEWLINE,
                                                        tokenize.INDENT, tokenize.DEDENT))
        if t.type in (tokenize.STRING, tokenize.FSTRING_MIDDLE) and not docstring \
                and nome.lower() in t.string.lower():
            achados.append(t.start[0])
        if t.type not in (tokenize.NL, tokenize.COMMENT):
            anterior = t.type
    return achados


def _identificadores():
    """Os `Identificador` de todas as famílias da gramática, com os prefixos mais longos
    primeiro (D1)."""
    return sorted((e for e in ELEMENTOS if isinstance(e, Identificador)),
                  key=lambda e: (-len(e.prefixo), e.prefixo))


_IDENTIFICADORES = _identificadores()
# O padrão do identificador vem da gramática; este arquivo não o grava por extenso.
_ID_EXPRESSAO = re.compile(
    rf"\b(?:{'|'.join(re.escape(e.prefixo) for e in _IDENTIFICADORES)})\d")
# Nomes do papel que a classe declarada substituiu, procurados nos literais de texto (a
# saída): a forma por extenso, a chave e o nome interno.
_PAPEL_ANTIGO = ("expressão de " + "controle", "expressao de " + "controle",
                 "expressao_" + "controle", "expressoes_" + "controle")


def _literal_de(ident):
    """Um id concreto da família do `Identificador`."""
    return f"{ident.prefixo}1"


def _achados_da_linha(rel, n, linha):
    """[`arquivo:linha: o quê`] dos ids concretos da linha, nomeando a família pelo rótulo
    do `Identificador`."""
    achados, vistos = [], set()
    for m in _ID_EXPRESSAO.finditer(linha):
        ident = next(e for e in _IDENTIFICADORES if m.group(0).startswith(e.prefixo))
        if ident.prefixo not in vistos:
            vistos.add(ident.prefixo)
            achados.append(f"{rel}:{n}: id concreto da família {ident.rotulo}")
    return achados


def achados_de_nomes_antigos(raiz):
    """[`arquivo:linha: o quê`] do código sob `raiz`: id concreto de qualquer família da
    gramática em qualquer parte do texto (inclusive comentário e docstring, que ficariam
    errados com a troca de id) e o nome do papel antigo em literal de texto."""
    achados = []
    for arq in sorted(raiz.rglob("*.py")):
        fonte = arq.read_text(encoding="utf-8")
        rel = arq.relative_to(raiz)
        for n, linha in enumerate(fonte.splitlines(), 1):
            achados += _achados_da_linha(rel, n, linha)
        for nome in _PAPEL_ANTIGO:
            achados += [f"{rel}:{n}: papel antigo {nome!r}"
                        for n in literais_do_nome(fonte, nome)]
    return achados


def _titulos_substituidos(delta):
    """Títulos dos requisitos que o delta retira ou reescreve (seções REMOVED e MODIFIED)."""
    titulos, secao = set(), ""
    for linha in delta.splitlines():
        if linha.startswith("## "):
            secao = linha[3:].split()[0]
        elif linha.startswith("### Requirement:") and secao in ("REMOVED", "MODIFIED"):
            titulos.add(linha.split(":", 1)[1].strip())
    return titulos


def _linhas_vigentes(texto, substituidos=frozenset()):
    """(número, linha) do texto de uma spec sem os requisitos que um delta substitui: o que
    a sincronização apagaria da spec principal não conta como achado."""
    vigentes, descarta = [], False
    for n, linha in enumerate(texto.splitlines(), 1):
        if linha.startswith("## "):
            descarta = False
        elif linha.startswith("### Requirement:"):
            descarta = linha.split(":", 1)[1].strip() in substituidos
        if not descarta:
            vigentes.append((n, linha))
    return vigentes


def achados_de_id_em_textos(raiz):
    """[`arquivo:linha: o quê`] de id concreto de qualquer família fora do código, sob a
    raiz do repositório: skills, specs principais (sem os requisitos que um delta de change
    ativa retira ou reescreve), deltas das changes ativas e `config.toml`. Ficam fora o
    histórico (`openspec/changes/archive`) e os dados do protocolo e da execução, que
    precisam dos identificadores."""
    texto = {}
    for arq in sorted((raiz / ".agents" / "skills").rglob("*.md")):
        texto[arq] = _linhas_vigentes(arq.read_text(encoding="utf-8"))
    if (raiz / "config.toml").exists():
        arq = raiz / "config.toml"
        texto[arq] = _linhas_vigentes(arq.read_text(encoding="utf-8"))
    ativas = [d for d in sorted((raiz / "openspec" / "changes").glob("*"))
              if d.is_dir() and d.name != "archive"]
    substituidos = {}
    for change in ativas:
        for delta in sorted((change / "specs").glob("*/spec.md")):
            conteudo = delta.read_text(encoding="utf-8")
            texto[delta] = _linhas_vigentes(conteudo)
            substituidos.setdefault(delta.parent.name, set()).update(
                _titulos_substituidos(conteudo))
    for arq in sorted((raiz / "openspec" / "specs").glob("*/spec.md")):
        texto[arq] = _linhas_vigentes(arq.read_text(encoding="utf-8"),
                                      substituidos.get(arq.parent.name, frozenset()))
    achados = []
    for arq, linhas in texto.items():
        rel = arq.relative_to(raiz)
        for n, linha in linhas:
            achados += _achados_da_linha(rel, n, linha)
    return achados


def achados_em_texto(fonte):
    """Os achados de um trecho de código isolado, pela mesma conferência dos arquivos."""
    with tempfile.TemporaryDirectory() as tmp:
        raiz = pathlib.Path(tmp)
        (raiz / "trecho.py").write_text(fonte, encoding="utf-8")
        return achados_de_nomes_antigos(raiz)


def _raiz_sintetica(raiz, id_literal):
    """Árvore mínima com os alvos do texto fora do código, limpa, mais um requisito da spec
    principal que um delta ativo substitui (e que, por isso, pode ter o literal), o histórico
    arquivado e os dados do protocolo e da execução, que citam identificador por
    necessidade."""
    def grava(rel, texto):
        arq = raiz / rel
        arq.parent.mkdir(parents=True, exist_ok=True)
        arq.write_text(texto, encoding="utf-8")
    grava(".agents/skills/s/SKILL.md", "# Skill\n\nSem identificador.\n")
    grava("config.toml", "# Sem identificador.\n[padroes]\n")
    grava("openspec/specs/cap/spec.md",
          "# cap\n\n## Purpose\n\nSem identificador.\n\n## Requirements\n\n"
          "### Requirement: Mantido\nSem identificador.\n\n"
          f"### Requirement: Substituído\nCom {id_literal} no cenário.\n")
    grava("openspec/changes/ativa/specs/cap/spec.md",
          "## ADDED Requirements\n\n### Requirement: Novo\nSem identificador.\n\n"
          "## REMOVED Requirements\n\n### Requirement: Substituído\n**Reason**: x\n")
    grava("openspec/changes/archive/antiga/specs/cap/spec.md",
          f"Histórico com {id_literal}.\n")
    grava("docs/arquivo.toml", f'id = "{id_literal}"\n')


def sem_nome_antigo_em_texto(_ctx, g):
    """Nenhum id concreto de qualquer família em skill, spec principal, delta de change ativa
    nem `config.toml`, com o desconto dos requisitos que o delta substitui. A prova é uma
    árvore sintética que aprova no estado limpo e reprova o id plantado em cada alvo e
    família, e a conferência do repositório real."""
    raiz = pathlib.Path(__file__).resolve().parents[3]
    literal = _literal_de(_IDENTIFICADORES[0])
    alvos = {
        "skill": ".agents/skills/s/SKILL.md",
        "config.toml": "config.toml",
        "spec principal": "openspec/specs/cap/spec.md",
        "delta da change ativa": "openspec/changes/ativa/specs/cap/spec.md",
    }
    with tempfile.TemporaryDirectory() as tmp:
        sint = pathlib.Path(tmp)
        _raiz_sintetica(sint, literal)
        limpa = achados_de_id_em_textos(sint)
        g.testa("texto: o estado limpo aprova, com o id só no requisito substituído, no "
                "histórico arquivado e nos dados do protocolo e da execução", not limpa,
                f"{limpa[:3]}")
        for nome, rel in alvos.items():
            arq = sint / rel
            original = arq.read_text(encoding="utf-8")
            cabecalho = "# linha limpa\n" if nome == "config.toml" else "linha limpa\n"
            for ident in _IDENTIFICADORES:
                id_literal = _literal_de(ident)
                arq.write_text(f"{cabecalho}Aqui o {id_literal} plantado.\n" + original,
                               encoding="utf-8")
                com = achados_de_id_em_textos(sint)
                arq.write_text(original, encoding="utf-8")
                g.testa(f"texto: {ident.rotulo} plantado em {nome} reprova, com arquivo, "
                        "linha e família",
                        len(com) == 1 and com[0].startswith(rel + ":2:")
                        and ident.rotulo in com[0], f"{com[:3]}")
        forma = f"{I_FCT.prefixo}n"
        for nome, rel in alvos.items():
            arq = sint / rel
            original = arq.read_text(encoding="utf-8")
            cabecalho = "# " if nome == "config.toml" else ""
            arq.write_text(f"{cabecalho}Ajuda mostra {forma} e cita {ID_STR_EXCLUIDOS}.\n"
                           + original, encoding="utf-8")
            com = achados_de_id_em_textos(sint)
            arq.write_text(original, encoding="utf-8")
            g.testa(f"texto: {forma} e {ID_STR_EXCLUIDOS} em {nome} aprovam", not com,
                    f"{com[:3]}")
        dados = sint / "docs" / "arquivo.toml"
        original_dados = dados.read_text(encoding="utf-8")
        dados.write_text("".join(f'id = "{_literal_de(i)}"\n' for i in _IDENTIFICADORES)
                         + original_dados, encoding="utf-8")
        com_dados = achados_de_id_em_textos(sint)
        dados.write_text(original_dados, encoding="utf-8")
        g.testa("texto: o id de cada família em dado de `docs/` não é examinado",
                not com_dados, f"{com_dados[:3]}")
        for ident in _IDENTIFICADORES:
            with tempfile.TemporaryDirectory() as tmp_req:
                sub = pathlib.Path(tmp_req)
                _raiz_sintetica(sub, _literal_de(ident))
                limpa_fam = achados_de_id_em_textos(sub)
            g.testa(f"texto: requisito substituído por delta com {ident.rotulo} aprova",
                    not limpa_fam, f"{limpa_fam[:3]}")
        sem_delta = sint / "openspec" / "changes" / "ativa"
        shutil.rmtree(sem_delta)
        sem = achados_de_id_em_textos(sint)
        g.testa("texto: sem o delta que o substitui, o literal da spec principal reprova",
                len(sem) == 1 and sem[0].startswith("openspec/specs/cap/spec.md:"),
                f"{sem[:3]}")
    reais = achados_de_id_em_textos(raiz)
    g.testa("skills, specs, deltas da change ativa e `config.toml` não têm id concreto de "
            "nenhuma família", not reais, f"{reais[:5]}")


def _raiz_de_codigo(raiz):
    """Árvore mínima de código com arquivos limpos nos alvos de código e autoteste."""
    for rel in ("dominio/limpo.py", "autoteste/limpo.py"):
        arq = raiz / rel
        arq.parent.mkdir(parents=True, exist_ok=True)
        arq.write_text("# Sem id concreto nem papel antigo.\n", encoding="utf-8")


def sem_nome_antigo(_ctx, g):
    """Nenhum id concreto de qualquer família da gramática nem nome do papel antigo em
    `src/rsl`, incluindo `src/rsl/autoteste`. A conferência reprova o id de cada família
    plantado em código e em fixture do autoteste: a prova é uma árvore sintética e uma cópia
    do código com o literal."""
    raiz = pathlib.Path(__file__).resolve().parents[1]
    pre, antigo = I_EB.prefixo, _PAPEL_ANTIGO[0]
    g.testa("conferência: literal de identificador em texto de saída é achado",
            bool(achados_em_texto(f'x = "{pre}4"\n')))
    g.testa("conferência: literal de identificador em comentário é achado",
            bool(achados_em_texto(f"# a {pre}2 executada\n")))
    g.testa("conferência: o prefixo sem número não é achado",
            not achados_em_texto(f'x = "{pre}"\n'))
    g.testa("conferência: nome do papel antigo em texto de saída é achado",
            bool(achados_em_texto(f'x = "a {antigo} do protocolo"\n')))
    g.testa("conferência: nome do papel antigo em docstring e comentário não é achado",
            not achados_em_texto(f'def f():\n    """A {antigo}."""\n    # a {antigo}\n'))
    with tempfile.TemporaryDirectory() as tmp:
        sint = pathlib.Path(tmp)
        _raiz_de_codigo(sint)
        limpa_sint = achados_de_nomes_antigos(sint)
        g.testa("código: a árvore limpa aprova", not limpa_sint, f"{limpa_sint[:3]}")
        for nome, rel in (("código", "dominio/plantado.py"),
                          ("autoteste", "autoteste/plantado.py")):
            arq = sint / rel
            for ident in _IDENTIFICADORES:
                literal = _literal_de(ident)
                arq.write_text(f'# arquivo plantado\nMSG = "{literal}"\n', encoding="utf-8")
                com = achados_de_nomes_antigos(sint)
                arq.unlink()
                g.testa(f"código: {ident.rotulo} plantado em {nome} reprova, com arquivo, "
                        "linha e família",
                        len(com) == 1 and com[0].startswith(rel + ":2:")
                        and ident.rotulo in com[0], f"{com[:3]}")
        forma = f"{I_FCT.prefixo}n"
        for nome, rel in (("código", "dominio/forma.py"),
                          ("autoteste", "autoteste/forma.py")):
            arq = sint / rel
            arq.write_text(f'MSG = "{forma} {ID_STR_EXCLUIDOS}"\n', encoding="utf-8")
            com = achados_de_nomes_antigos(sint)
            arq.unlink()
            g.testa(f"código: {forma} e {ID_STR_EXCLUIDOS} em {nome} aprovam", not com,
                    f"{com[:3]}")
    reais = achados_de_nomes_antigos(raiz)
    g.testa("o código de `src/rsl`, incluindo o autoteste, não tem id concreto nem nome do "
            "papel antigo", not reais, f"{reais[:5]}")
    with tempfile.TemporaryDirectory() as tmp:
        copia = pathlib.Path(tmp) / "rsl"
        shutil.copytree(raiz, copia, ignore=shutil.ignore_patterns("__pycache__"))
        limpa = achados_de_nomes_antigos(copia)
        (copia / "dominio" / "plantado.py").write_text(
            f'MSG = "{pre}4 executada"\nPAPEL = "{antigo}"\n', encoding="utf-8")
        com = achados_de_nomes_antigos(copia)
    g.testa("a cópia sem alteração aprova e a cópia com os dois literais plantados reprova",
            not limpa and len(com) == 2 and all("plantado.py" in a for a in com),
            f"limpa={limpa[:2]} com={com[:3]}")

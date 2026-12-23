"""Autoteste do catálogo de apoio: cada conferência reprova o defeito que lhe cabe, e o caso
falha quando a regra correspondente é desligada.

As cópias se geram da estrutura lida — "o primeiro passo", "a primeira linha Skill:", "o
primeiro grupo do parser", "o primeiro passo com marcador de apoio" —, não de literais do
guia vigente. A gravação só acontece em arquivo temporário, nunca no catálogo do projeto.
Nenhum caso depende do registro de execução.
"""

import dataclasses
import json
import os
import re
import tempfile

from .. import arquivos
from .. import catalogo as C
from .. import config
from .. import contrato as CT
from ..saida import Saida
from . import acoes_de, resultado

R, D, OK = Saida.REPROVADO, Saida.DADOS, Saida.OK


def _executa(desligadas=()):
    return lambda e: [m for _r, m in C.confere(e, desligadas=frozenset(desligadas))]


def _texto(e, chave, texto):
    """`e` com o texto de um arquivo autoral de `[guia]` trocado."""
    return dataclasses.replace(e, textos={**e.textos, chave: texto})


def _caso(g, nome, mutante, original, regra, trecho, codigo=R):
    """O defeito reprova com `codigo` e `trecho`; com `regra` desligada, o trecho some."""
    g.espera(nome, mutante, original, _executa(), codigo, trecho)
    if regra and mutante is not None:
        _cod, msgs = resultado(lambda: _executa({regra})(mutante))
        g.testa(f"com a regra '{regra}' desligada, o caso falha: {nome}",
                not any(trecho in m for m in msgs), f"ainda acusa: {msgs[:1]}")


def _apos_linha(texto, n, nova):
    """`texto` com `nova` inserida depois da linha `n` (1-based)."""
    linhas = texto.split("\n")
    return "\n".join(linhas[:n] + [nova] + linhas[n:])


def _troca_linha(texto, n, nova):
    linhas = texto.split("\n")
    linhas[n - 1:n] = [] if nova is None else [nova]
    return "\n".join(linhas)


def _troca_subitem(texto, n, nova):
    """`texto` com o subitem da linha `n` (1-based) trocado por `nova` (ou retirado, com None),
    junto com as suas linhas de continuação: trocar só a primeira deixaria a continuação
    devolver ao subitem o que a injeção retirou."""
    linhas = texto.split("\n")
    fim = n
    while fim < len(linhas) and linhas[fim].startswith("    "):
        fim += 1
    linhas[n - 1:fim] = [] if nova is None else [nova]
    return "\n".join(linhas)


def _primeira(texto, prefixo):
    """Número (1-based) da primeira linha que começa por `prefixo`, ou None."""
    for n, linha in enumerate(texto.split("\n"), 1):
        if linha.startswith(prefixo):
            return n
    return None


def _grava_em(e, caminho, interrompe=False):
    """`catalogo gerar --gravar` sobre `caminho`; com `interrompe`, a renomeação falha."""
    original = arquivos.os.replace
    if interrompe:
        def falha(*_a, **_k):
            raise OSError("renomeação interrompida (autoteste)")
        arquivos.os.replace = falha
    try:
        return C.gera(e, gravar=True, caminho=caminho, saida=lambda *_: None), None
    except OSError as x:
        return None, x
    finally:
        arquivos.os.replace = original


def _linha_de(texto, prefixo):
    """(n, linha) da primeira linha que começa por `prefixo`; falha se não houver."""
    n = _primeira(texto, prefixo)
    if n is None:
        raise AssertionError(f"o guia corrente não tem linha começando por {prefixo!r}")
    return n, texto.split("\n")[n - 1]


def _desligado(alvo, nome, valor, funcao):
    """(código, mensagens) de `funcao` com `alvo.nome` trocado por `valor`: a regra do leitor
    desligada."""
    original = getattr(alvo, nome)
    setattr(alvo, nome, valor)
    try:
        return resultado(funcao)
    finally:
        setattr(alvo, nome, original)


def _casos_forma(g, e, g0, t):
    """Forma do guia: itens aninhados, subpasso, rótulos e indentação, citação no item de
    script. O alvo de cada injeção sai da estrutura lida: "o primeiro passo com skill", "o
    primeiro passo só com `Apoio:`", "o primeiro comando do parser"."""
    com = next(p for p in g0.passos if p.skills)
    sem = next((p for p in g0.passos if not (p.skills or p.scripts)), g0.passos[0])
    skill = com.skills[0]
    folha = " ".join(sorted(e.comandos)[0])
    grupo = " ".join(sorted(e.grupos)[0])
    nova = "skill-nova-autoteste"

    def le(x):
        return C.le_guia(x.textos["fluxo"], x.grupos, x.comandos, x.nome("fluxo"))

    def sem_defasado(x):
        return [m for _r, m in C.confere(x, desligadas=frozenset({"defasado"}))]

    def passo_de(x, alvo):
        return next(p for p in le(x).passos if p.onde == alvo.onde)

    def aceita(nome, m, prova, desliga):
        """`m` passa nas conferências e `prova(m)` vale; com a regra desligada
        (`desliga`: alvo, nome, valor), o caso falha."""
        cod, msgs = resultado(lambda: sem_defasado(m))
        ok = cod == OK and prova(m)
        g.testa(nome, ok, f"código {cod.name}, {msgs[:1]}")
        cod2, _ = _desligado(*desliga, lambda: sem_defasado(m) or (None if prova(m) else 1))
        g.testa(f"com a regra '{desliga[1]}' desligada, o caso falha: {nome}", cod2 != OK,
                f"código {cod2.name}")

    nunca = re.compile(r"(?!)")

    # itens aninhados sob rótulo no plural
    m = dataclasses.replace(e, skills={**e.skills, nova: f"---\nname: {nova}\n---\n"},
                            textos={**e.textos, "fluxo": _apos_linha(
                                t, com.linha, f"  - Skills:\n    - `{nova}`\n"
                                              f"    - `{skill}`")})
    aceita("itens aninhados sob `Skills:` são citados", m,
           lambda x: nova in passo_de(x, com).skills, (C, "ITEM_GUIA", nunca))

    texto = "texto livre aninhado do autoteste"
    m = _texto(e, "fluxo", _apos_linha(t, com.linha, f"  - Documentos:\n    - {texto}"))
    aceita("texto livre aninhado sob `Documentos:` é aceito como documento", m,
           lambda x: texto in passo_de(x, com).fonte, (C, "ITEM_GUIA", nunca))

    # subpasso
    sub = "Subpasso do autoteste, sem rótulo."
    m = _texto(e, "fluxo", _apos_linha(t, sem.linha, f"  - {sub}"))
    aceita("linha sem rótulo é subpasso, fora da contagem, e cobre o passo", m,
           lambda x: sub in passo_de(x, sem).subpassos
           and len(le(x).passos) == len(g0.passos),
           (C, "_rotulo", lambda c: (c.partition(":")[0].strip(), "")))

    # rótulos e indentação: DADOS
    for nome, linha, trecho in (
            ("rótulo de duas palavras fora da lista", f"  - Script auxiliar: `{folha}`",
             f"passo '{com.nome}': subitem 'Script auxiliar' fora da gramática"),
            ("rótulo `Etiqueta:` fora da gramática", f"  - Etiqueta: `{skill}`",
             f"passo '{com.nome}': subitem 'Etiqueta' fora da gramática"),
            ("rótulo `Skill (principal):` fora da forma", f"  - Skill (principal): `{skill}`",
             f"passo '{com.nome}': subitem 'Skill (principal)' fora da gramática"),
            ("rótulo em três espaços (`   - Scripts:`)", "   - Scripts:",
             "indentação fora dos níveis do subitem"),
            ("item aninhado sem rótulo acima", f"    - `{folha}`", "item sem rótulo acima")):
        m = _texto(e, "fluxo", _apos_linha(t, com.linha, linha))
        g.espera(nome, m, e, le, D, trecho)

    # rótulo fora da gramática: DADOS; com a regra desligada (o rótulo na lista), é aceito
    m = _texto(e, "fluxo", _apos_linha(t, com.linha, "  - Anotacao: `docs/plano.md`"))
    g.espera("rótulo `Anotacao:` fora da gramática", m, e, le, D,
             f"passo '{com.nome}': subitem 'Anotacao' fora da gramática")
    cod, _ = _desligado(C, "ROTULOS_GUIA", C.ROTULOS_GUIA + ("Anotacao",), lambda: le(m))
    g.testa("com a regra desligada (`Anotacao` na lista de rótulos), o caso falha: rótulo "
            "`Anotacao:` fora da gramática", cod == OK, f"código {cod.name}")

    # citação no item de script
    m = _texto(e, "fluxo", _apos_linha(
        t, com.linha, f"  - Script: `{folha}` — descrição que cita `--gravar` e `BASE`"))
    aceita("crase da descrição do item de script não é citação", m,
           lambda x: len([c for c in passo_de(x, com).scripts if not c.erro])
           == len(com.scripts) + 1,
           (C, "_trechos_de_comando", C._CRASE.findall))

    m = _texto(e, "fluxo", _apos_linha(t, com.linha,
                                       f"  - Script: `{grupo} inexistente-autoteste`"))
    _caso(g, "citação sem o prefixo `python3 -m rsl` é reconhecida", m, e, "comando_existe",
          f"caminho inexistente: `{grupo} inexistente-autoteste`")

    m = _texto(e, "fluxo", _apos_linha(
        t, com.linha, f"  - Scripts:\n    - `{folha}` — item do autoteste\n"
                      f"      continuação do autoteste"))
    _caso(g, "item aninhado de script com linha de continuação", m, e, "script_linha",
          f"item de script com linha de continuação — {com.onde}: `{folha}`")


def _casos_agregada(g, e):
    """Classificação das linhas da tabela de conferências transversais: cada regra reprova o
    defeito que lhe cabe e, desligada, deixa o caso passar."""
    tc = e.textos["conferencias"]

    def linha_de(comando):
        prefixo = f"| `{comando}` |"
        n = _primeira(tc, prefixo)
        if n is None:
            raise AssertionError(f"a tabela corrente não tem linha começando por {prefixo!r}")
        return n, tc.split("\n")[n - 1]

    def com_classe(comando, classe):
        n, linha = linha_de(comando)
        celulas = C._celulas(linha)
        while len(celulas) < 4:
            celulas.append("")
        celulas[3] = classe
        return _texto(e, "conferencias",
                      _troca_linha(tc, n, "| " + " | ".join(celulas) + " |"))

    m = com_classe("corpus validar", "")
    _caso(g, "linha `corpus validar` sem classificação na validação agregada", m, e,
          "agregada_classe", "corpus validar")

    m = com_classe("termos buscar", "não —")
    _caso(g, "classificação `não —` sem razão na linha `termos buscar`", m, e,
          "agregada_classe", "termos buscar")

    n, linha = linha_de("projeto atualizar")
    celulas = C._celulas(linha)
    while len(celulas) < 4:
        celulas.append("")
    celulas[0] = "`projeto atualizar --gravar`"
    celulas[3] = "conferência"
    m = _texto(e, "conferencias",
               _troca_linha(tc, n, "| " + " | ".join(celulas) + " |"))
    _caso(g, "linha executada que cita `--gravar` (`projeto atualizar --gravar`)", m, e,
          "agregada_gravar", ("projeto atualizar --gravar", "--gravar"))

    linhas = tc.split("\n")
    n_ultima = max(i for i, texto in enumerate(linhas, 1) if texto.startswith("|"))
    nova = ("| `projeto validar --tudo` | ao revisar o projeto inteiro | validação agregada | "
            "conferência |")
    m = _texto(e, "conferencias", _apos_linha(tc, n_ultima, nova))
    _caso(g, "linha `projeto validar --tudo` marcada para execução", m, e,
          "agregada_autoinclusao", "projeto validar --tudo")


def _casos_lock(ctx, g, e):
    """`carrega` sobre uma raiz temporária: o lock separa as skills, e o lock ilegível é
    DADOS."""
    def raiz_com(lock):
        d = tempfile.mkdtemp(prefix="rsl-lock-")
        for nome in ("ferramenta", "propria"):
            os.makedirs(os.path.join(d, C.SKILLS, nome))
            with open(os.path.join(d, C.SKILLS, nome, "SKILL.md"), "w", encoding="utf-8") as fh:
                fh.write(f"---\nname: {nome}\n---\n")
        if lock is not None:
            with open(os.path.join(d, C.LOCK), "w", encoding="utf-8") as fh:
                fh.write(lock)
        return d

    import shutil                                                    # noqa: PLC0415
    from pathlib import Path                                         # noqa: PLC0415
    d = raiz_com('{"skills": {"ferramenta": {}, "sem-pasta": {}}}')
    try:
        x = C.carrega(ctx.config, Path(d))
        g.testa("lock separa a skill de terceiros e ignora entrada sem pasta",
                set(x.skills) == {"propria"} and x.terceiros == {"ferramenta"},
                f"{sorted(x.skills)}, {sorted(x.terceiros)}")
    finally:
        shutil.rmtree(d)
    d = raiz_com(None)
    try:
        x = C.carrega(ctx.config, Path(d))
        g.testa("sem skills-lock.json, toda pasta é skill do catálogo",
                set(x.skills) == {"ferramenta", "propria"} and not x.terceiros,
                f"{sorted(x.skills)}, {sorted(x.terceiros)}")
        m = dataclasses.replace(e, skills={**e.skills, "ferramenta": x.skills["ferramenta"]})
        _caso(g, "sem lock, skill não citada é órfã", m, e, "skill_orfa",
              "skill não citada em nenhum passo: `ferramenta`")
    finally:
        shutil.rmtree(d)
    for nome, lock in (("JSON inválido", "{não é json"), ("`skills` que não é tabela",
                                                         '{"skills": []}')):
        d = raiz_com(lock)
        try:
            cod, msgs = resultado(lambda: C.carrega(ctx.config, Path(d)))
            g.testa(f"lock ilegível ({nome}) é DADOS e nomeia o arquivo",
                    cod == D and any(C.LOCK in m for m in msgs), f"{cod}, {msgs[:1]}")
        finally:
            shutil.rmtree(d)


def _guia_pela_chave(ctx, g, t, g0):
    """O guia é o das chaves de `[guia]`: apontada `[guia] fluxo` para uma cópia, numa
    configuração em memória, o catálogo deriva da cópia. A cópia difere do guia corrente no
    nome do primeiro passo, e o catálogo gerado traz o nome alterado."""
    p0 = g0.passos[0]
    linha = t.split("\n")[p0.linha - 1]
    novo = f"{p0.nome} (cópia do autoteste)"
    with tempfile.TemporaryDirectory() as tmp:
        copia = os.path.join(tmp, "guia_autoteste.md")
        with open(copia, "w", encoding="utf-8") as fh:
            fh.write(_troca_linha(t, p0.linha, linha.replace(p0.nome, novo, 1)))
        cfg = config.Configuracao(ctx.config.com("guia.fluxo", copia), ctx.config.arquivo)
        e2 = C.carrega(cfg)
        g2 = C.le_autorais(e2)
        texto = C.renderiza(e2, g2)
        g.testa("fluxo apontado por `[guia] fluxo` noutra cópia é o lido",
                e2.caminhos["fluxo"] == copia and novo in texto and copia in texto,
                f"lido {e2.caminhos['fluxo']!r}")
    cfg = config.Configuracao(ctx.config.com("guia.fluxo", "guia-ausente-autoteste.md"),
                              ctx.config.arquivo)
    cod, msgs = resultado(lambda: C.carrega(cfg))
    g.testa("`[guia] fluxo` que aponta arquivo ausente sai com DADOS, nomeando o caminho",
            cod == D and any("guia-ausente-autoteste.md" in m for m in msgs),
            f"código {cod.name}, {msgs[:1]}")


def casos(ctx, g):
    e0 = C.carrega(ctx.config)
    g0 = C.le_autorais(e0)
    e = dataclasses.replace(e0, catalogo=C.renderiza_catalogo(e0, g0))
    t = e.textos["fluxo"]

    corrente = _executa()(e)
    g.testa("o guia corrente é aprovado pelas conferências do catálogo", not corrente,
            f"{corrente[:2]}")
    _guia_pela_chave(ctx, g, t, g0)

    # skills
    n_skill = _primeira(t, "  - Skill:")
    inexistente = "skill-inexistente-autoteste"
    m = _texto(e, "fluxo", _troca_linha(
        t, n_skill, t.split("\n")[n_skill - 1] + f"; `{inexistente}`"))
    _caso(g, "skill citada inexistente", m, e, "skill_existe",
          f"skill citada inexistente `{inexistente}`")

    nova = "skill-nova-autoteste"
    m = dataclasses.replace(e, skills={**e.skills, nova: f"---\nname: {nova}\n---\n"})
    _caso(g, "skill existente não citada", m, e, "skill_orfa",
          f"skill não citada em nenhum passo: `{nova}`")

    # skills de terceiros (entrada em skills-lock.json): fora do catálogo
    terc = "skill-terceiros-autoteste"
    m = dataclasses.replace(e, terceiros=e.terceiros | {terc},
                            textos={**e.textos, "fluxo": _troca_linha(
                                t, n_skill, t.split("\n")[n_skill - 1] + f"; `{terc}`")})
    _caso(g, "skill de terceiros citada", m, e, "skill_terceiros",
          f"skill de terceiros `{terc}`")
    gm = C.le_autorais(m)
    g.testa("skill de terceiros citada não aparece no índice por skill",
            all(x["skill"] != terc for x in C.visoes(m, gm)["skills"]), "aparece")
    m = dataclasses.replace(e, terceiros=e.terceiros | {terc})
    g.testa("skill de terceiros não citada é aprovada", not _executa()(m),
            f"{_executa()(m)[:1]}")
    v = C.visoes(m, g0)
    g.testa("skill de terceiros não aparece no índice por skill nem no --json",
            all(x["skill"] != terc for x in v["skills"])
            and terc not in json.dumps(v, ensure_ascii=False), "aparece")
    n = len(m.terceiros)
    g.testa("o relato informa quantas skills de terceiros ficaram fora do catálogo",
            f"fora do catálogo (com entrada em `{C.LOCK}`): {n}." in C.renderiza(m, g0)
            and terc not in C.renderiza(m, g0), f"esperado {n}")

    _casos_lock(ctx, g, e)

    pasta = sorted(e.skills)[0]
    m = dataclasses.replace(e, skills={**e.skills, pasta: re.sub(
        r"(?m)^name:.*$", "name: outro-nome-autoteste", e.skills[pasta], count=1)})
    _caso(g, "`name` do frontmatter diferente da pasta", m, e, "skill_nome",
          f"skill `{pasta}`: `name` do frontmatter")

    _casos_forma(g, e, g0, t)
    _casos_agregada(g, e)

    # comandos
    n_script = _primeira(t, "  - Script:")
    grupo = " ".join(sorted(e.grupos)[0])
    folha = " ".join(sorted(e.comandos)[0])
    m = _texto(e, "fluxo", _apos_linha(
        t, n_script, f"  - Script: `python3 -m rsl {grupo} inexistente`"))
    _caso(g, "comando inexistente", m, e, "comando_existe",
          f"caminho inexistente: `{grupo} inexistente`")

    m = _texto(e, "fluxo", _apos_linha(
        t, n_script, f"  - Script: `python3 -m rsl {folha} --opcao-que-nao-existe`"))
    _caso(g, "opção inexistente", m, e, "comando_opcao",
          "opção inexistente `--opcao-que-nao-existe`")

    m = _texto(e, "fluxo", _apos_linha(
        t, n_script, f"  - Script: `python3 -m rsl {folha} BASE`"))
    msgs = _executa()(m)
    g.testa("placeholder (`BASE`) não é tratado como comando nem como opção, e reprova "
            "como token fora da citação",
            any("token fora da citação `BASE`" in x for x in msgs)
            and not any("caminho inexistente" in x or "opção inexistente" in x for x in msgs),
            f"{msgs[:2]}")

    n_fim = n_script
    linhas_script = t.split("\n")
    while n_fim < len(linhas_script) and linhas_script[n_fim].startswith("    "):
        n_fim += 1

    _caso(g, "citação com placeholder", _texto(e, "fluxo", _apos_linha(
        t, n_fim, f"  - Script: `python3 -m rsl {folha} BASE`")),
        e, "comando_citacao", "token fora da citação `BASE`")

    _caso(g, "subitem de script com linha de continuação", _texto(e, "fluxo", _apos_linha(
        t, n_fim, "  - Script: `python3 -m rsl projeto mostrar`\n"
                  "    continuação do autoteste")),
        e, "script_linha", "com linha de continuação")

    novo = ("grupo-autoteste", "novo")
    m = dataclasses.replace(e, comandos={**e.comandos, novo: C.Comando(frozenset())},
                            grupos=e.grupos | {novo[:1]})
    _caso(g, "comando do parser não citado", m, e, "comando_orfao",
          "nem declarado transversal: `grupo-autoteste novo`")

    # contagem
    primeiro = g0.passos[0]
    extra = f"- Passo extra do autoteste\n  - Skill: `{pasta}`"
    m = _texto(e, "fluxo", _apos_linha(t, primeiro.linha - 1, extra))
    _caso(g, "passo extra sem marca de adaptação", m, e, "contagem",
          f"passos sem a marca {C.MARCA_ADAPTACAO}")

    extra_ad = (f"- Passo extra do autoteste {C.MARCA_ADAPTACAO}\n"
                f"  - Skill: `{pasta}`")
    m = _texto(e, "fluxo", _apos_linha(t, primeiro.linha - 1, extra_ad))
    cod, msgs = resultado(lambda: C.confere(m, desligadas=frozenset({"defasado"})))
    lido = C.le_autorais(m)
    ad = next((p for p in lido.passos if p.nome == "Passo extra do autoteste"), None)
    g.testa("63 passos do modelo + 1 de adaptação é aceito, com a origem registrada",
            cod == OK and not msgs and ad is not None and ad.origem == "adaptação"
            and len(lido.passos) == len(g0.passos) + 1,
            f"{cod.name} {ad and ad.origem} {msgs[:2]}")

    # cobertura: skill, script, subpasso e Apoio são opcionais, e o Apoio, quando
    # declarado, é mutado a partir de uma linha inserida — não de um Apoio do guia.
    ad = (f"- Passo sem apoio do autoteste {C.MARCA_ADAPTACAO}\n"
          f"  - Documento: `docs/plano.md` §1.1")
    m = _texto(e, "fluxo", _apos_linha(t, primeiro.linha - 1, ad))
    cod, msgs = resultado(lambda: C.confere(m, desligadas=frozenset({"defasado"})))
    g.testa("passo sem skill, script, subpasso ou Apoio é aceito",
            cod == OK and not msgs, f"{cod.name} {msgs[:2]}")

    sem = next((p for p in g0.passos if not (p.skills or p.scripts)), None)

    def com_apoio(valor):
        return _texto(e, "fluxo", _apos_linha(t, sem.linha, f"  - {valor}"))

    if sem is None:
        g.nao_executa("nenhum passo sem skill ou script para injetar `Apoio:`", quantos=3)
    else:
        m = com_apoio("Apoio: lacuna — skill a decidir")
        cod, msgs = resultado(lambda: C.confere(m, desligadas=frozenset({"defasado"})))
        saidas = []
        C.gera(m, saida=saidas.append)
        relatado = "\n".join(saidas)
        g.testa("lacuna declarada é relatada e não reprova",
                cod == OK and not msgs and "Lacunas declaradas" in relatado
                and f"- {sem.onde} — skill a decidir" in relatado,
                f"{cod.name} {msgs[:2]} {relatado[-200:]!r}")

        m = com_apoio("Apoio: manual —")
        _caso(g, "marcador de apoio sem razão", m, e, "cobertura",
              f"`Apoio: manual` sem razão: {sem.onde}")

        m = com_apoio("Apoio: tipo-autoteste — razão do autoteste")
        _caso(g, "marcador de apoio com tipo fora de manual/lacuna", m, e, "cobertura",
              f"com tipo fora de {C.TIPOS_APOIO}: {sem.onde}")

    com = next(p for p in g0.passos if p.skills or p.scripts)
    m = _texto(e, "fluxo", _apos_linha(
        t, com.linha, "  - Apoio: manual — razão do autoteste"))
    _caso(g, "marcador de apoio em passo que já tem skill ou script", m, e, "cobertura",
          f"`Apoio:` em passo que já tem skill ou script: {com.onde}")

    # arquivo do catálogo: inteiro saída de geração
    n_conta = _primeira(e.catalogo, "Passos:")
    conta = e.catalogo.split("\n")[n_conta - 1]
    m = dataclasses.replace(e, catalogo=_troca_linha(
        e.catalogo, n_conta, conta.replace("Passos:", "Passos: editado", 1)))
    _caso(g, "arquivo do catálogo editado à mão", m, e, "defasado", e.nome_catalogo)

    alvo = next(p for p in g0.passos if p.skills)
    linha_passo = t.split("\n")[alvo.linha - 1]
    m = _texto(e, "fluxo", _troca_linha(
        t, alvo.linha, linha_passo.replace(alvo.nome, alvo.nome + " (alterado)", 1)))
    _caso(g, "fluxo alterado sem regravar o catálogo", m, e, "defasado", e.nome_catalogo)

    chave_cmd = sorted(e.comandos)[0]
    m = dataclasses.replace(e, comandos={**e.comandos, chave_cmd: C.Comando(
        e.comandos[chave_cmd].opcoes, e.comandos[chave_cmd].ajuda + " (alterada)")})
    _caso(g, "ajuda de comando alterada sem regravar o catálogo", m, e, "defasado",
          e.nome_catalogo)

    m = dataclasses.replace(e, catalogo=None)
    _caso(g, "catálogo ausente", m, e, "defasado", e.nome_catalogo)

    # o arquivo gerado não é lido: uma citação dentro dele não conta como citação
    cmd_fantasma = next(c.caminho for p in g0.passos for c in p.scripts if not c.erro)

    def citam(gx):
        return sum(any(c.caminho == cmd_fantasma for c in p.scripts) for p in gx.passos)
    fantasma = dataclasses.replace(e, catalogo=e.catalogo + (
        "\n- Passo fantasma do catálogo\n"
        f"  - Script: `{' '.join(cmd_fantasma)}`\n"))
    gf = C.le_autorais(fantasma)
    g.testa("citação no arquivo do catálogo não é lida nem conta como citação",
            len(gf.passos) == len(g0.passos) and citam(gf) == citam(g0),
            f"{len(gf.passos)} × {len(g0.passos)} passos, {citam(gf)} × {citam(g0)}")

    # forma do guia
    m = _texto(e, "fluxo", _apos_linha(t, primeiro.linha, "  - Rotulo-errado: x"))
    g.espera("subitem fora da gramática do guia", m, e,
             lambda x: C.gera(x, saida=lambda *_: None), D, "fora da gramática")

    # contrato de forma na gramática
    linhas = CT.contrato()
    g.testa("gramatica mostrar traz o grupo do guia, com títulos e rótulos",
            all(x in linhas for x in (C.GUIA, "## M<n> — ", "### E<n> — ",
                                      *(f"  - {r}: <valor>" for r in C.ROTULOS_GUIA),
                                      "    - <item>")),
            "falta um literal do grupo")
    original = C.ROTULOS_GUIA
    try:
        C.ROTULOS_GUIA = original + ("Rótulo novo",)
        novo = CT.contrato()
    finally:
        C.ROTULOS_GUIA = original
    g.testa("rótulo acrescentado ao leitor aparece na gramática sem editar o guia",
            "  - Rótulo novo: <valor>" in novo, "não apareceu")

    # gravação do arquivo do catálogo
    fd, caminho = tempfile.mkstemp(prefix="rsl_autoteste_", suffix=".md")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write("anterior\n")
        ruim = com_apoio("Apoio: manual —")
        cod, _x = _grava_em(ruim, caminho)
        with open(caminho, encoding="utf-8") as fh:
            g.testa("conferência reprovada durante --gravar deixa o catálogo anterior intacto",
                    cod == R and fh.read() == "anterior\n", f"código {cod}")
        # Com a conferência desligada, a gravação passaria e o arquivo mudaria: o caso acima
        # falharia. É a prova de que é ela que recusa a gravação.
        original_confere = C.confere
        C.confere = lambda *a, **k: []
        try:
            _grava_em(ruim, caminho)
        finally:
            C.confere = original_confere
        with open(caminho, encoding="utf-8") as fh:
            g.testa("com a conferência desligada, a falha gravaria (o caso falharia)",
                    fh.read() != "anterior\n")
        with open(caminho, "w", encoding="utf-8") as fh:
            fh.write("anterior\n")
        cod, erro = _grava_em(e, caminho, interrompe=True)
        with open(caminho, encoding="utf-8") as fh:
            g.testa("gravação interrompida deixa o catálogo anterior intacto",
                    erro is not None and fh.read() == "anterior\n", f"código {cod}")
        saidas = []
        cod = C.gera(e, gravar=True, caminho=caminho, saida=saidas.append)
        with open(caminho, encoding="utf-8") as fh:
            novo = fh.read()
        g.testa("--gravar grava o arquivo do catálogo: os arquivos autorais ficam idênticos",
                cod == OK and novo == C.renderiza_catalogo(e, g0)
                and C.carrega(ctx.config).textos == e0.textos, f"código {cod}")
        g.testa("o arquivo do catálogo não traz a visão por passo nem a cobertura por etapa",
                "## Por passo" not in novo and "## Cobertura por etapa" not in novo,
                "visão por passo ou cobertura no arquivo")
        g.testa("a visão por passo e a cobertura saem na saída impressa de --gravar",
                "## Por passo" in "\n".join(saidas)
                and "## Cobertura por etapa" in "\n".join(saidas), "faltam na saída")
        depois = dataclasses.replace(e, catalogo=novo)
        resto = _executa()(depois)
        g.testa("gravação seguida de conferência sai OK", cod == OK and not resto,
                f"código {cod}, {resto[:1]}")
    finally:
        os.unlink(caminho)

    saidas = []
    cod = C.gera(e, como_json=True, saida=saidas.append)
    try:
        v = json.loads(saidas[0])
        ok = all(k in v for k in ("passos", "skills", "comandos", "cobertura")) and \
            len(v["passos"]) == len(g0.passos)
    except (ValueError, IndexError):
        ok = False
    g.testa("--json emite passos, skills, comandos e cobertura", ok and cod == OK,
            f"código {cod}")

    ruim = com_apoio("Apoio: manual —")
    cod, _texto_c, acoes_c = acoes_de(lambda: C.gera(ruim, saida=lambda *_: None))
    g.testa("catálogo com problema de cobertura declara corrigir o guia nos pontos e gerar",
            cod == R and len(acoes_c) == 1
            and "corrigir o guia de procedimentos nos pontos indicados" in acoes_c[0]
            and "python3 -m rsl projeto gerar --catalogo --gravar" in acoes_c[0],
            f"{cod.name} {acoes_c!r}")
    defasado_c = dataclasses.replace(e, catalogo=None)
    cod, _texto_d, acoes_d = acoes_de(
        lambda: C.gera(defasado_c, saida=lambda *_: None))
    g.testa("catálogo defasado declara executar `projeto gerar --catalogo --gravar`",
            cod == R and len(acoes_d) == 1
            and acoes_d[0] == "executar `python3 -m rsl projeto gerar --catalogo --gravar`",
            f"{cod.name} {acoes_d!r}")
    cod, texto_j, acoes_j = acoes_de(lambda: C.gera(ruim, como_json=True))
    try:
        vj = json.loads(texto_j)
    except ValueError:
        vj = {}
    g.testa("catálogo com problema em --json traz `resumo` no documento, e a ação só no "
            "coletor",
            cod == R and len(acoes_j) == 1
            and "acoes" not in vj
            and isinstance(vj.get("resumo"), list) and bool(vj.get("resumo"))
            and "corrigir o guia de procedimentos" in acoes_j[0],
            f"{cod.name} {acoes_j!r} {str(vj)[:160]}")

    # passo com skill e comando aparece nas três visões
    ambos = next((p for p in g0.passos if p.skills and any(not c.erro for c in p.scripts)),
                 None)
    if ambos is None:
        g.testa("há passo com skill e comando para conferir as três visões", False,
                "nenhum passo do guia cita skill e comando ao mesmo tempo")
    else:
        v = C.visoes(e, g0)
        skill = ambos.skills[0]
        cmd = next(" ".join(c.caminho) for c in ambos.scripts if not c.erro)
        por_passo = any(x["passo"] == ambos.nome and skill in x["skills"]
                        and cmd in x["comandos"] for x in v["passos"])
        por_skill = any(x["skill"] == skill and ambos.onde in x["passos"]
                        and cmd in x["comandos"] for x in v["skills"])
        por_cmd = any(x["comando"] == cmd and ambos.onde in x["passos"]
                      and skill in x["skills"] for x in v["comandos"])
        g.testa(f"passo com skill e comando aparece nas três visões: {ambos.onde}",
                por_passo and por_skill and por_cmd,
                f"por passo {por_passo}, por skill {por_skill}, por comando {por_cmd}")

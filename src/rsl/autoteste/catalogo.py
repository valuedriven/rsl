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

from .. import catalogo as C
from .. import config
from .. import geracao
from .. import gramatica as G
from ..saida import Saida
from . import resultado

R, D, OK = Saida.REPROVADO, Saida.DADOS, Saida.OK


def _executa(desligadas=()):
    return lambda e: [m for _r, m in C.confere(e, desligadas=frozenset(desligadas))]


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
    original = geracao.os.replace
    if interrompe:
        def falha(*_a, **_k):
            raise OSError("renomeação interrompida (autoteste)")
        geracao.os.replace = falha
    try:
        return C.gera(e, gravar=True, caminho=caminho, saida=lambda *_: None), None
    except OSError as x:
        return None, x
    finally:
        geracao.os.replace = original


def _linha_de(texto, prefixo):
    """(n, linha) da primeira linha que começa por `prefixo`; falha se não houver."""
    n = _primeira(texto, prefixo)
    if n is None:
        raise AssertionError(f"o guia corrente não tem linha começando por {prefixo!r}")
    return n, texto.split("\n")[n - 1]


def _casos_ancora(g, e, g0, t):
    """Papel e âncora de skill e de comando. O alvo de cada injeção sai da estrutura lida:
    "a primeira skill principal", "o primeiro passo sem skill principal", "a primeira
    subordinada", "o primeiro comando transversal"."""
    papel_de = {s: v[0] for s, v in g0.papeis.items() if len(v) == 1}
    em = C._principal_em(g0)
    p0 = next(p for p in g0.passos if p.principais)
    principal = p0.principais[0]
    outra = next(s for s in sorted(em) if s != principal)
    livre = next(p for p in g0.passos if not p.principais and p is not p0)
    transversal = sorted(s for s, x in papel_de.items() if x == "transversal")[0]

    # rótulo fora da forma
    m = dataclasses.replace(e, guia=_apos_linha(t, p0.linha, f"  - Skill (principal): "
                                                          f"`{principal}`"))
    g.espera("rótulo `Skill (principal):` fora da forma", m, e,
             lambda x: C.le_guia(x.guia, x.grupos, x.comandos, x.nome_guia), D,
             f"passo '{p0.nome}': subitem 'Skill (principal)'")

    # papel
    n_papel = next(n for n, linha in enumerate(t.split("\n"), 1)
                   if linha.startswith("|") and f"`{principal}`" in linha
                   and C._celulas(linha)[0] in C.PAPEIS)
    m = dataclasses.replace(e, guia=_apos_linha(t, n_papel, f"| artefato | `{principal}` |"))
    _caso(g, "papel antigo (`artefato`)", m, e, "skill_papel",
          f"skill `{principal}` com papel não reconhecido `artefato`")

    # âncora das skills
    n, linha = _linha_de(t, f"  - Skill principal: `{principal}`")
    m = dataclasses.replace(e, guia=_troca_linha(
        t, n, linha.replace("  - Skill principal:", "  - Skill:", 1)))
    _caso(g, "skill principal sem passo", m, e, "skill_ancora",
          f"skill principal `{principal}` não é principal em nenhum passo")

    m = dataclasses.replace(e, guia=_apos_linha(t, livre.linha,
                                                f"  - Skill principal: `{principal}`"))
    _caso(g, "skill principal em dois passos", m, e, "skill_ancora",
          f"skill principal `{principal}` é principal em 2 passos")

    m = dataclasses.replace(e, guia=_apos_linha(t, livre.linha,
                                                f"  - Skill principal: `{transversal}`"))
    _caso(g, "skill transversal marcada como principal", m, e, "skill_ancora",
          f"skill `{transversal}`, de papel transversal, marcada como principal")

    m = dataclasses.replace(e, guia=_apos_linha(t, p0.linha, f"  - Skill principal: `{outra}`"))
    _caso(g, "passo com duas skills principais", m, e, "passo_principal",
          f"passo com 2 skills principais (`{outra}`; `{principal}`); admite-se uma: "
          f"{p0.onde}")

    # subordinadas
    sub = sorted(g0.subordinadas)[0]
    dona = g0.subordinadas[sub][0]
    passo_dona = em[dona][0]
    linhas = t.split("\n")
    n_cita = next(n for n in range(passo_dona.linha + 1, len(linhas) + 1)
                  if linhas[n - 1].startswith("  - Skill:") and f"`{sub}`" in linhas[n - 1])
    sem = re.sub(rf"`{re.escape(sub)}`(;\s*)?|;\s*`{re.escape(sub)}`", "",
                 linhas[n_cita - 1], count=1)
    m = dataclasses.replace(e, guia=_troca_linha(
        t, n_cita, None if sem.strip() == "- Skill:" else sem))
    _caso(g, "subordinada fora do passo da sua principal", m, e, "skill_subordinada",
          f"skill subordinada `{sub}` não citada no passo em que `{dona}` é principal")

    n_decl = next(n for n, linha in enumerate(linhas, 1)
                  if linha.startswith(f"| `{sub}` |"))
    m = dataclasses.replace(e, guia=_troca_linha(t, n_decl, None))
    _caso(g, "subordinada sem principal declarada", m, e, "skill_subordinada",
          f"skill subordinada `{sub}` declara 0 principal(is)")

    # âncora dos comandos
    n, linha = _linha_de(t, "  - Script principal:")
    cmd = " ".join(next(c for c in (C.citacao(x, e.grupos, e.comandos)
                                    for x in C._CRASE.findall(linha)) if c).caminho)
    unico = [p.onde for p in g0.passos
             if any(" ".join(c.caminho) == cmd and c.principal for c in p.scripts)]
    m = dataclasses.replace(e, guia=_troca_linha(
        t, n, linha.replace("  - Script principal:", "  - Script:", 1)))
    if len(unico) != 1 or any(" ".join(c.caminho) == cmd and c.principal
                              for p in g0.passos for c in p.scripts
                              if p.onde not in unico):
        g.testa("o primeiro `Script principal:` é o único do seu comando", False, cmd)
    _caso(g, "comando só de apoio (único `Script principal:` trocado por `Script:`)", m, e,
          "comando_ancora", f"comando sem passo principal nem declaração transversal: `{cmd}`")

    m = dataclasses.replace(e, guia=_apos_linha(
        t, livre.linha, f"  - Script principal: `python3 -m rsl {cmd}`"))
    _caso(g, "comando principal em dois passos", m, e, "comando_ancora",
          f"comando `{cmd}` é principal em 2 passos")

    tcmd = " ".join(sorted(c.caminho for c in g0.transversais if not c.erro)[0])
    m = dataclasses.replace(e, guia=_apos_linha(
        t, livre.linha, f"  - Script principal: `python3 -m rsl {tcmd}`"))
    _caso(g, "comando transversal marcado como principal", m, e, "comando_ancora",
          f"comando `{tcmd}`, declarado transversal, marcado como principal")


def _guia_pela_chave(ctx, g, t, g0):
    """O guia é o de `[documentos] guia`: apontada a chave para uma cópia, numa configuração
    em memória, o catálogo deriva da cópia. A cópia difere do guia corrente no nome do
    primeiro passo, e o catálogo gerado traz o nome alterado."""
    p0 = g0.passos[0]
    linha = t.split("\n")[p0.linha - 1]
    novo = f"{p0.nome} (cópia do autoteste)"
    with tempfile.TemporaryDirectory() as tmp:
        copia = os.path.join(tmp, "guia_autoteste.md")
        with open(copia, "w", encoding="utf-8") as fh:
            fh.write(_troca_linha(t, p0.linha, linha.replace(p0.nome, novo, 1)))
        cfg = config.Configuracao(ctx.config.com("documentos.guia", copia), ctx.config.arquivo)
        e2 = C.carrega(cfg)
        g2 = C.le_guia(e2.guia, e2.grupos, e2.comandos, e2.nome_guia)
        texto = C.renderiza(e2, g2)
        g.testa("guia apontado por `[documentos] guia` noutra cópia é o lido",
                e2.nome_guia == copia and novo in texto and copia in texto,
                f"lido {e2.nome_guia!r}")
    cfg = config.Configuracao(ctx.config.com("documentos.guia", "guia-ausente-autoteste.md"),
                              ctx.config.arquivo)
    cod, msgs = resultado(lambda: C.carrega(cfg))
    g.testa("`[documentos] guia` que aponta arquivo ausente sai com DADOS, nomeando o caminho",
            cod == D and any("guia-ausente-autoteste.md" in m for m in msgs),
            f"código {cod.name}, {msgs[:1]}")


def casos(ctx, g):
    e0 = C.carrega(ctx.config)
    g0 = C.le_guia(e0.guia, e0.grupos, e0.comandos, e0.nome_guia)
    e = dataclasses.replace(e0, guia=C._com_bloco(e0.guia, C.renderiza_bloco(e0, g0)))
    t = e.guia

    corrente = _executa()(e)
    g.testa("o guia corrente é aprovado pelas conferências do catálogo", not corrente,
            f"{corrente[:2]}")
    _guia_pela_chave(ctx, g, t, g0)

    # skills
    n_skill = _primeira(t, "  - Skill:")
    inexistente = "skill-inexistente-autoteste"
    m = dataclasses.replace(e, guia=_troca_linha(
        t, n_skill, t.split("\n")[n_skill - 1] + f"; `{inexistente}`"))
    _caso(g, "skill citada inexistente", m, e, "skill_existe",
          f"skill citada inexistente `{inexistente}`")

    nova = "skill-nova-autoteste"
    m = dataclasses.replace(e, skills={**e.skills, nova: f"---\nname: {nova}\n---\n"})
    _caso(g, "skill existente não citada", m, e, "skill_orfa",
          f"nem declarada transversal: `{nova}`")

    pasta = sorted(e.skills)[0]
    m = dataclasses.replace(e, skills={**e.skills, pasta: re.sub(
        r"(?m)^name:.*$", "name: outro-nome-autoteste", e.skills[pasta], count=1)})
    _caso(g, "`name` do frontmatter diferente da pasta", m, e, "skill_nome",
          f"skill `{pasta}`: `name` do frontmatter")

    s_papel = sorted(g0.papeis)[0]
    n_papel = next(n for n, linha in enumerate(t.split("\n"), 1)
                   if linha.startswith("|") and C._celulas(linha)[0] in C.PAPEIS
                   and f"`{s_papel}`" in linha)
    linha_papel = t.split("\n")[n_papel - 1]
    sem_papel = re.sub(rf"`{re.escape(s_papel)}`(;\s*)?|;\s*`{re.escape(s_papel)}`", "",
                       linha_papel, count=1)
    m = dataclasses.replace(e, guia=_troca_linha(t, n_papel, sem_papel))
    _caso(g, "skill sem papel declarado", m, e, "skill_papel",
          f"skill `{s_papel}` com 0 papel(éis)")

    _casos_ancora(g, e, g0, t)

    # comandos
    n_script = _primeira(t, "  - Script:")
    linha_script = t.split("\n")[n_script - 1]
    grupo = " ".join(sorted(e.grupos)[0])
    folha = " ".join(sorted(e.comandos)[0])
    m = dataclasses.replace(e, guia=_troca_linha(
        t, n_script, linha_script + f"; `python3 -m rsl {grupo} inexistente`"))
    _caso(g, "comando inexistente", m, e, "comando_existe",
          f"caminho inexistente: `{grupo} inexistente`")

    m = dataclasses.replace(e, guia=_troca_linha(
        t, n_script, linha_script + f"; `python3 -m rsl {folha} --opcao-que-nao-existe`"))
    _caso(g, "opção inexistente", m, e, "comando_opcao",
          "opção inexistente `--opcao-que-nao-existe`")

    m = dataclasses.replace(e, guia=_troca_linha(
        t, n_script, linha_script + f"; `python3 -m rsl {folha} SIGLA`"))
    msgs = _executa()(m)
    g.testa("placeholder (`SIGLA`) não é tratado como comando nem como opção, e reprova "
            "como token fora da citação",
            any("token fora da citação `SIGLA`" in x for x in msgs)
            and not any("caminho inexistente" in x or "opção inexistente" in x for x in msgs),
            f"{msgs[:2]}")

    n_fim = n_script
    linhas_script = t.split("\n")
    while n_fim < len(linhas_script) and linhas_script[n_fim].startswith("    "):
        n_fim += 1

    _caso(g, "citação com placeholder", dataclasses.replace(
        e, guia=_apos_linha(t, n_fim, f"  - Script: `python3 -m rsl {folha} SIGLA`")),
        e, "comando_citacao", "token fora da citação `SIGLA`")

    _caso(g, "subitem de script com linha de continuação", dataclasses.replace(
        e, guia=_apos_linha(t, n_fim, "  - Script: `python3 -m rsl projeto panorama`\n"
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
    m = dataclasses.replace(e, guia=_apos_linha(t, primeiro.linha - 1, extra))
    _caso(g, "passo extra sem marca de adaptação", m, e, "contagem",
          f"passos sem a marca {C.MARCA_ADAPTACAO}")

    _dm, dt = g0.declarada
    m = dataclasses.replace(e, guia=re.sub(rf"totalizando(\s+){dt}\b",
                                           rf"totalizando\g<1>{dt + 1}", t, count=1))
    _caso(g, "contagem declarada divergente da listada", m, e, "contagem",
          f"contagem divergente: o guia declara {dt + 1} passos e lista {len(g0.passos)}")

    # cobertura
    sem = next(p for p in g0.passos if p.apoio and not (p.skills or p.scripts))
    n_apoio = next(n for n in range(sem.linha + 1, len(t.split("\n")) + 1)
                   if t.split("\n")[n - 1].startswith("  - Apoio:"))
    m = dataclasses.replace(e, guia=_troca_subitem(t, n_apoio, None))
    _caso(g, "passo sem skill, script ou marcador", m, e, "cobertura",
          f"passo sem skill, script ou marcador `Apoio:`: {sem.onde}")

    m = dataclasses.replace(e, guia=_troca_subitem(t, n_apoio, "  - Apoio: manual —"))
    _caso(g, "marcador de apoio sem razão", m, e, "cobertura",
          f"`Apoio: manual` sem razão: {sem.onde}")

    m = dataclasses.replace(e, guia=_troca_subitem(
        t, n_apoio, "  - Apoio: tipo-autoteste — razão do autoteste"))
    _caso(g, "marcador de apoio com tipo fora de manual/lacuna", m, e, "cobertura",
          f"com tipo fora de {C.TIPOS_APOIO}: {sem.onde}")

    com = next(p for p in g0.passos if p.skills or p.scripts)
    m = dataclasses.replace(e, guia=_apos_linha(
        t, com.linha, "  - Apoio: manual — razão do autoteste"))
    _caso(g, "marcador de apoio em passo que já tem skill ou script", m, e, "cobertura",
          f"`Apoio:` em passo que já tem skill ou script: {com.onde}")

    # bloco gerado do guia
    ini, fim, _erro = C._marcadores(t)
    n_conta = _primeira(t, "Passos:")
    conta = t.split("\n")[n_conta - 1]
    m = dataclasses.replace(e, guia=_troca_linha(
        t, n_conta, conta.replace("Passos:", "Passos: editado", 1)))
    _caso(g, "bloco gerado editado à mão", m, e, "defasado",
          f"bloco gerado de {e.nome_guia} defasado")

    alvo = next(p for p in g0.passos if p.skills)
    linha_passo = t.split("\n")[alvo.linha - 1]
    m = dataclasses.replace(e, guia=_troca_linha(
        t, alvo.linha, linha_passo.replace(alvo.nome, alvo.nome + " (alterado)", 1)))
    _caso(g, "passo alterado sem regravar o bloco", m, e, "defasado",
          f"bloco gerado de {e.nome_guia} defasado")

    # o bloco não é lido: uma citação dentro dele não conta como âncora
    cmd_fantasma = next(" ".join(c.caminho) for p in g0.passos for c in p.scripts
                        if c.principal)
    dentro = _apos_linha(t, fim, "- Passo fantasma do bloco gerado\n"
                                  f"  - Script principal: `python3 -m rsl {cmd_fantasma}`")
    g1 = C.le_guia(dentro, e.grupos, e.comandos, e.nome_guia)
    fantasma = [p for p in g1.passos if "fantasma" in p.nome]
    ancoras = C._comando_principal_em(g1).get(tuple(cmd_fantasma.split()), [])
    g.testa("citação de comando dentro do bloco não é lida nem conta como âncora",
            not fantasma and len(g1.passos) == len(g0.passos)
            and len(ancoras) == 1, f"{len(fantasma)} passo(s), {len(ancoras)} âncora(s)")

    # marcador ausente, repetido ou fora de ordem: DADOS, sem gravar
    def _caso_marcador(nome, mutante, trecho):
        g.espera(nome, mutante, e, lambda x: C.gera(x, gravar=True, saida=lambda *_: None),
                 D, trecho)
        _cod, msgs = resultado(lambda: _executa({"marcador"})(mutante))
        g.testa(f"com a conferência 'marcador' desligada, o caso falha: {nome}",
                not any(trecho in x for x in msgs), f"ainda acusa: {msgs[:1]}")

    m = dataclasses.replace(e, guia=_troca_linha(t, fim + 1, None))
    _caso_marcador("marcador de fim ausente", m, G.BLOCO_FIM)

    m = dataclasses.replace(e, guia=_apos_linha(t, ini + 1, G.BLOCO_INICIO))
    _caso_marcador("marcador de início repetido", m, "marcador de início do bloco gerado "
                                                     "repetido")

    linhas = t.split("\n")
    linhas[ini], linhas[fim] = linhas[fim], linhas[ini]
    m = dataclasses.replace(e, guia="\n".join(linhas))
    _caso_marcador("marcadores fora de ordem", m, "antes do de início")

    # forma do guia
    m = dataclasses.replace(e, guia=_apos_linha(t, primeiro.linha, "  - Rotulo-errado: x"))
    g.espera("subitem fora da gramática do guia", m, e,
             lambda x: C.gera(x, saida=lambda *_: None), D, "fora da gramática")
    m = dataclasses.replace(e, guia=None)
    g.espera("guia ausente", m, e, lambda x: C.gera(x, saida=lambda *_: None), D,
             e.nome_guia)

    # contrato de forma na gramática
    linhas = G.contrato()
    g.testa("documentos gramatica traz o grupo do guia, com títulos, rótulos e marcadores",
            all(x in linhas for x in (G.GUIA, "## M<n> — ", "### E<n> — ",
                                      *G.ROTULOS_GUIA, G.BLOCO_INICIO, G.BLOCO_FIM)),
            "falta um literal do grupo")
    original = G.ROTULOS_GUIA
    try:
        G.ROTULOS_GUIA = original + ("Rótulo novo",)
        novo = G.contrato()
    finally:
        G.ROTULOS_GUIA = original
    g.testa("rótulo acrescentado ao leitor aparece na gramática sem editar o guia",
            "  - Rótulo novo: <valor>" in novo, "não apareceu")

    # gravação
    fd, caminho = tempfile.mkstemp(prefix="rsl_autoteste_", suffix=".md")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write("anterior\n")
        ruim = dataclasses.replace(e, guia=_troca_subitem(t, n_apoio, None))
        cod, _x = _grava_em(ruim, caminho)
        with open(caminho, encoding="utf-8") as fh:
            g.testa("conferência reprovada durante --gravar deixa o guia anterior intacto",
                    cod == R and fh.read() == "anterior\n", f"código {cod}")
        cod, erro = _grava_em(e, caminho, interrompe=True)
        with open(caminho, encoding="utf-8") as fh:
            g.testa("gravação interrompida deixa o guia anterior intacto",
                    erro is not None and fh.read() == "anterior\n", f"código {cod}")
        saidas = []
        cod, _x = C.gera(e, gravar=True, caminho=caminho, saida=saidas.append), None
        with open(caminho, encoding="utf-8") as fh:
            novo = fh.read()
        fora = C.sem_bloco(novo)
        g.testa("--gravar grava só o bloco: o texto autoral fica idêntico byte a byte",
                cod == OK and fora == C.sem_bloco(t), f"fora difere em "
                f"{len(fora)} × {len(C.sem_bloco(t))} bytes")
        g.testa("o guia gravado não traz a visão por passo nem a cobertura por etapa",
                "## Por passo" not in novo and "## Cobertura por etapa" not in novo,
                "visão por passo ou cobertura no guia")
        g.testa("a visão por passo e a cobertura saem na saída impressa de --gravar",
                "## Por passo" in "\n".join(saidas)
                and "## Cobertura por etapa" in "\n".join(saidas), "faltam na saída")
        depois = dataclasses.replace(e, guia=novo)
        resto = _executa()(depois)
        g.testa("gravação seguida de conferência sai OK", cod == OK and not resto,
                f"código {cod}, {resto[:1]}")
    finally:
        os.unlink(caminho)

    # primeira gravação: sem marcadores, o bloco é acrescentado no fim
    fd, caminho = tempfile.mkstemp(prefix="rsl_autoteste_", suffix=".md")
    autoral = C.sem_bloco(t)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(autoral)
        sem = dataclasses.replace(e, guia=autoral)
        cod, _x = _grava_em(sem, caminho)
        with open(caminho, encoding="utf-8") as fh:
            novo = fh.read()
        g.testa("guia sem marcadores recebe o bloco no fim, com os dois marcadores",
                cod == OK and novo.startswith(autoral)
                and novo.count(G.BLOCO_INICIO) == 1 and novo.count(G.BLOCO_FIM) == 1,
                f"código {cod}")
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
        por_passo = any(x["passo"] == ambos.nome
                        and skill in [c["skill"] for c in x["skills"]]
                        and cmd in [c["comando"] for c in x["comandos"]] for x in v["passos"])
        por_skill = any(x["skill"] == skill and ambos.onde in x["passos"]
                        and cmd in x["comandos"] for x in v["skills"])
        por_cmd = any(x["comando"] == cmd and ambos.onde in x["passos"]
                      and skill in x["skills"] for x in v["comandos"])
        g.testa(f"passo com skill e comando aparece nas três visões: {ambos.onde}",
                por_passo and por_skill and por_cmd,
                f"por passo {por_passo}, por skill {por_skill}, por comando {por_cmd}")

"""Autoteste das conferências dos arquivos alimentados.

Os casos são declarados antes de rodar: sem os arquivos alimentados, nenhum roda, e todos
são contados como não executados — nunca como aprovados. O relato do registro ausente, em
`pendencias mostrar`, roda sempre, com o registro apontado para um diretório temporário.
"""

import contextlib
import copy
import io
import pathlib
import tempfile

from ..dominio.fontes import I_BD
from ..config import Configuracao
from . import ident
from ..busca import registro as BR
from ..busca.registro import problemas_registro
from ..dados import CMD_IMPORTAR, cmd_pendencias, problemas_citacoes_execucoes
from .fontes import com_fonte, fonte_de


def _com_fechamento_desligado(caso):
    """Roda `caso` com o fechamento do conjunto de campos da execução desligado."""
    original = BR.campos_fora_do_conjunto
    BR.campos_fora_do_conjunto = lambda e: []
    try:
        return caso()
    finally:
        BR.campos_fora_do_conjunto = original


def registro_ausente(ctx, g):
    """Sem nenhum `execucoes.toml` nas pastas das bases, `pendencias mostrar` orienta
    registrar a primeira execução com `execucoes importar`, e não reconstituir o registro."""
    cfg = ctx.config
    with tempfile.TemporaryDirectory() as tmp:
        # A pasta das bases é temporária e está vazia: nenhuma base tem o seu arquivo.
        pasta = pathlib.Path(tmp) / "buscas"
        cx = ctx.com_config(Configuracao(
            cfg.com("execucao.buscas", str(pasta / "{sigla}")), cfg.arquivo))
        saida = io.StringIO()
        with contextlib.redirect_stdout(saida):
            cmd_pendencias(cx)
    linha = next((x.strip() for x in saida.getvalue().splitlines()
                  if "[ausente]" in x and "execucoes.toml" in x), "")
    g.testa("registro ausente: `pendencias mostrar` orienta a primeira execução com "
            "`execucoes importar`",
            CMD_IMPORTAR in linha and "reconstitu" not in linha,
            linha or "a ausência não foi relatada")


def _so_as_chaves(cx, entidade, siglas):
    """Remove da cópia o que está fora das chaves da entidade, deixando a pasta como a regra
    a espera. Desce nas pastas que só contêm chaves, como `fora_das_chaves`, e remove o que
    nelas não é chave — o registro central deixado na pasta, por exemplo. O estado do projeto
    é conferido por `dados validar`, e o caso dedicado o injeta de novo."""
    import shutil                                                   # noqa: PLC0415
    from .. import dados as DA                                      # noqa: PLC0415
    pasta, aceitos = DA.admitidos(cx, entidade, siglas)

    def limpa(diretorio):
        for arq in sorted(diretorio.iterdir()):
            r = arq.resolve()
            if r in aceitos:
                continue
            if arq.is_dir() and any(a.is_relative_to(r) for a in aceitos):
                limpa(arq)
                continue
            if arq.is_dir():
                shutil.rmtree(arq)
            else:
                arq.unlink()

    limpa(pasta)


def pasta_fechada(ctx, g):
    """A pasta de cada entidade fechada, numa cópia: o que é de chave não reprova; arquivo de
    apoio e transcrição em subpasta reprovam, nomeando a entidade e o caminho; chave sem
    arquivo não reprova. Com a conferência desligada, o arquivo de apoio passaria."""
    import shutil                                                   # noqa: PLC0415
    from .. import adaptadores as AD                                # noqa: PLC0415
    from .. import dados as DA                                      # noqa: PLC0415
    from . import copia_da_entidade                                 # noqa: PLC0415
    cfg = ctx.config
    siglas = [b["sigla"] for b in ctx.protocolo()["bases"]]
    for entidade in ("protocolo", "gestao", "execucao"):
        with tempfile.TemporaryDirectory() as tmp:
            pasta = pathlib.Path(tmp) / entidade
            dado = copy.deepcopy(cfg.dado)
            copia_da_entidade(dado, entidade, pasta)
            cx = Configuracao(dado, cfg.arquivo)
            # A cópia parte só com o que é de chave: o que o projeto corrente tem fora delas
            # (um registro central, por exemplo) é conferido por
            # `dados validar`, e o caso dedicado o injeta de novo mais abaixo.
            _so_as_chaves(cx, entidade, siglas)

            def da_entidade(feitas=None, cx=cx, entidade=entidade):
                return [x for e, x in DA.fora_das_chaves(cx, siglas) if e == entidade]

            g.testa(f"pasta de `[{entidade}]` só com o que é de chave: não reprova",
                    da_entidade() == [], f"{da_entidade()}")
            if entidade == "execucao":
                # O registro central deixado na pasta: `dados validar` o reprova como caminho
                # fora das chaves, nomeando onde o arquivo está e a seção.
                central = pasta / "auditoria_corpus" / "registro_coleta.toml"
                central.parent.mkdir(parents=True, exist_ok=True)
                central.write_text(f"[bases.{ident(I_BD, 1)}]\n", encoding="utf-8")
                probs = DA.problemas_pasta_fechada(cx, siglas)
                g.testa("registro central esquecido na pasta de `[execucao]`: reprova, "
                        "nomeando o caminho e `[execucao]`",
                        any("[execucao] fechada" in str(p) and "auditoria_corpus" in str(p)
                            for p in probs), f"{probs[:1]}")
                shutil.rmtree(central.parent)
            apoio = pasta / "apoio_autoteste.md"
            apoio.write_text("leitura de apoio", encoding="utf-8")
            fora = da_entidade()
            g.testa(f"arquivo de apoio na pasta de `[{entidade}]`: reprova, nomeando o arquivo",
                    len(fora) == 1 and apoio.name in fora[0], f"{fora}")
            original = DA.fora_das_chaves
            DA.fora_das_chaves = lambda c, s=(): []
            try:
                desligada = DA.problemas_pasta_fechada(cx, siglas)
            finally:
                DA.fora_das_chaves = original
            g.testa(f"com a conferência da pasta fechada desligada, o arquivo de apoio em "
                    f"`[{entidade}]` passa (o caso falharia)", desligada == [],
                    f"{desligada[:1]}")
            apoio.unlink()
            transcricao = (pasta / "evidencia" / "sondagens"
                           / f"{AD.I_SD.prefixo}1_autoteste.md")
            transcricao.parent.mkdir(parents=True)
            transcricao.write_text("| consulta | retorno |", encoding="utf-8")
            fora = da_entidade()
            g.testa(f"transcrição em subpasta de `[{entidade}]`: reprova, nomeando a pasta",
                    any(x.startswith("pasta ") and x.endswith("evidencia/") for x in fora),
                    f"{fora}")
            probs = DA.problemas_pasta_fechada(cx, siglas)
            g.testa(f"a pasta fechada de `[{entidade}]` reprova com REPROVADO",
                    bool(probs) and all(p.codigo == DA.Saida.REPROVADO for p in probs),
                    f"{probs[:1]}")
            from .. import coerencia as CO                          # noqa: PLC0415
            from ..saida import acoes as acoes_do_coletor, bloco_acoes, em_acoes  # noqa: PLC0415
            buf = io.StringIO()
            with em_acoes():
                with contextlib.redirect_stdout(buf):
                    CO.imprime_problemas(CO.Resultado(probs), cx)
                acoes_ = acoes_do_coletor()
            bloco_acoes_txt = "\n".join(bloco_acoes(acoes_))
            g.testa(f"problemas de `[{entidade}]` saem sem orientação no bloco PROBLEMAS e "
                    "com a ação no coletor para o bloco AÇÕES CORRETIVAS",
                    acoes_ and "PROBLEMAS:" in buf.getvalue()
                    and "→" not in buf.getvalue()
                    and "AÇÕES CORRETIVAS" in bloco_acoes_txt
                    and "fora das chaves" in bloco_acoes_txt,
                    f"{acoes_!r} {buf.getvalue()[-200:]!r}")


def _contexto_do_registro(ctx, pasta):
    """Contexto de ensaio com a pasta de `[execucao]` copiada para `pasta` e o registro
    sintético das execuções gravado nela, sobre os temporários do processo de grupo. É dele
    que a conferência lê; o registro do projeto não é lido nem gravado."""
    from . import copia_da_entidade                                 # noqa: PLC0415
    from . import sinteticos                                         # noqa: PLC0415
    dado = copy.deepcopy(ctx.config.dado)
    copia_da_entidade(dado, "execucao", pasta / "execucao")
    cfg = Configuracao(dado, ctx.config.arquivo)
    cx = ctx.com_config(cfg)
    sinteticos.grava(cx, cfg)
    return cx


def casos(ctx, g):
    registro_ausente(ctx, g)
    pasta_fechada(ctx, g)
    from .. import adaptadores as A                                 # noqa: PLC0415
    from ..busca.registro import arquivos_das_bases                # noqa: PLC0415
    d = ctx.protocolo()
    # A conferência parte de um cenário próprio: a pasta de `[execucao]` é copiada para uma
    # pasta do grupo e o registro sintético das execuções é gravado nela. O registro do
    # projeto não é lido nem gravado.
    temporarios = tempfile.TemporaryDirectory(prefix="rsl-dados-")
    cx = _contexto_do_registro(ctx, pathlib.Path(temporarios.name))
    bases = d["bases"]
    bds = [b["id"] for b in bases]
    siglas = [b["sigla"] for b in bases]
    bd_de = dict(zip(siglas, bds))
    caminho_reg = A.arquivo("execucoes")
    arquivos, erros = arquivos_das_bases(cx, bases)
    com_arquivo = [bd for bd, dado in arquivos.items() if dado is not None]

    def registro_reprova(transforma, trecho=None):
        """Com `trecho`, exige um problema novo que o contenha: o registro corrente pode já
        reprovar por outro motivo, e então qualquer problema aprovaria o caso."""
        def caso():
            copia = copy.deepcopy(arquivos)
            transforma(copia)
            probs = problemas_registro(cx, copia, bases)
            if trecho is None:
                return bool(probs)
            novos = set(probs) - set(base_pr)
            return any(trecho in x for x in novos)
        return caso

    def arquivo_reprova(transforma, trecho=None):
        """O mesmo, sobre os arquivos das bases: um arquivo ausente não reprova."""
        def caso():
            copia = copy.deepcopy(arquivos)
            transforma(copia)
            probs = problemas_registro(cx, copia, bases)
            if trecho is None:
                return bool(probs)
            novos = set(probs) - set(base_pr)
            return any(trecho in x for x in novos)
        return caso

    def acrescenta(c, entrada):
        """Acrescenta a execução e materializa o estado do par, como `execucoes versoes`
        faria: o `estado` da entrada nova e das vizinhas não vira problema de coerência."""
        base = c.get(bd) or {"execucoes": []}
        base.setdefault("execucoes", []).append(entrada)
        c[bd] = base
        sigla_bd = next(b["sigla"] for b in bases if b["id"] == bd)
        BR.Registro(cx, bases, c).recalcula(sigla_bd, d["expressao_geral"])

    def execucao_extra(cache, lidos, **extra):
        return lambda c: acrescenta(c, {
            "id": "EX-autoteste", "identificador": "autoteste0000",
            "expressao": d["expressao_geral"], "texto": "T", "filtros": {"ano": "2020"},
            "data_hora": "2026-01-01T00:00", "retorno": lidos,
            "registros_lidos": lidos, "colecao_zotero": "COL",
            "duplicatas_removidas": 0, "duplicatas": [],
            "status": "valida", "estado": "ativa", **extra})

    def registro_aceita(transforma, trecho=None):
        """Sem problema novo na cópia; com `trecho`, também nenhum problema novo o contém."""
        def caso():
            copia = copy.deepcopy(arquivos)
            transforma(copia)
            novos = set(problemas_registro(cx, copia, bases)) - set(base_pr)
            return not any(trecho in x for x in novos) if trecho is not None else not novos
        return caso

    def execucao_sem(campo):
        return lambda c: acrescenta(c, {
            "id": "EX-sem", "expressao": d["expressao_geral"], **{
                k: v for k, v in {
                    "identificador": "autoteste0001", "texto": "T",
                    "filtros": {"ano": "2020"}, "data_hora": "2026-01-01T00:00",
                    "retorno": 1, "registros_lidos": 1, "colecao_zotero": "COL",
                    "duplicatas_removidas": 0, "duplicatas": [], "status": "valida",
                    "estado": "ativa"}.items()
                if k != campo}})

    def so_a_base(alvo, linha):
        """A citação injetada na fonte de `alvo` (nota do primeiro elemento de sintaxe)
        reprova só essa base."""
        def caso():
            dado = fonte_de(cx, d, alvo)
            dado["sintaxe"][0]["nota"] = linha
            p = problemas_citacoes_execucoes(com_fonte(cx, alvo, dado), d, reg)
            return bool(p) and not [x for x in p if not x.startswith(alvo + ":")]
        return caso

    def inexistente():
        ids = {c.get("execucao_id") for c in reg.consultas()}
        x = "execucao-inexistente-99"
        while x in ids:
            x += "-x"
        return x

    def outra_bd(sigla):
        """BDn de uma base diferente da de `sigla` (com uma só base, um BDn inexistente)."""
        return next((x for x in bds if x != bd_de[sigla]),
                    f"{I_BD.prefixo}{len(bds) + 1}")

    if erros:
        g.nao_executa(next(iter(erros.values())), quantos=24)
        temporarios.cleanup()
        return
    if not com_arquivo:
        g.nao_executa("nenhum `execucoes.toml` nas pastas das bases", quantos=24)
        temporarios.cleanup()
        return
    bd = com_arquivo[0]
    reg = BR.Registro(cx, bases, arquivos, erros)
    base_pr = problemas_registro(cx, arquivos, bases)
    if base_pr:
        g.falha(f"o arquivo alimentado corrente já está reprovado: {base_pr[0]}")

    alvo = [siglas[k % len(siglas)] for k in range(4)]
    lista = [
        ("arquivo da base sem a lista `execucoes`",
         lambda: arquivo_reprova(lambda c: c.__setitem__(bd, {"observacao": []}),
                                 "sem a lista `execucoes`")()),
        ("base só com a chave `sondagens`",
         lambda: arquivo_reprova(lambda c: c.__setitem__(bd, {"sondagens": []}),
                                 "sem a lista `execucoes`")()),
        ("arquivo da base com a chave `sondagens`",
         lambda: arquivo_reprova(lambda c: c[bd].update(sondagens=[]),
                                 "fora do esquema ['sondagens']")()),
        ("arquivo da base com uma chave alheia qualquer",
         lambda: arquivo_reprova(lambda c: c[bd].update(observacao="x"),
                                 "fora do esquema ['observacao']")()),
        ("base sem arquivo não reprova (o arquivo nasce na primeira importação)",
         (lambda: not [x for x in problemas_registro(
             cx, {**arquivos, bd: None}, bases) if x not in base_pr])()),
        ("execução com identificador e exportação ausente do cache é aceita: a conferência não "
         "exige o cache (a leitura recupera)",
         lambda: registro_aceita(execucao_extra(None, 1))()),
        ("execução sem `filtros`",
         lambda: registro_reprova(execucao_sem("filtros"))()),
        ("execução com `registros_lidos` que não é inteiro",
         lambda: registro_reprova(execucao_extra(None, "um"))()),
        ("execução sem `colecao_zotero`",
         lambda: registro_reprova(execucao_sem("colecao_zotero"))()),
        ("execução com registros e `colecao_zotero` vazio",
         lambda: registro_reprova(execucao_extra(None, 1, colecao_zotero=""),
                                   "sem `colecao_zotero`")()),
        ("execução de retorno zero com `colecao_zotero` vazio é aceita",
         lambda: registro_aceita(execucao_extra(None, 0, colecao_zotero=""))()),
        ("execução com campo fora do conjunto (`campo_alheio`), nomeando o campo",
         lambda: registro_reprova(execucao_extra(None, 1, campo_alheio="x"),
                                  "fora do conjunto ['campo_alheio']")()),
        ("execução com campo fora do conjunto passa com o fechamento desligado (o caso falharia)",
         lambda: _com_fechamento_desligado(
             registro_aceita(execucao_extra(None, 1, campo_alheio="x"),
                             "fora do conjunto"))),
        ("execução sem `status` nem `justificativa_divergencia` é aceita",
         lambda: registro_aceita(execucao_sem("status"), "sem [")()),
        ("execução sem a lista `duplicatas` reprova, nomeando o campo",
         lambda: registro_reprova(execucao_sem("duplicatas"), "sem ['duplicatas']")()),
        (f"citação do registro sem identificador de execução ({alvo[0]})",
         lambda: so_a_base(alvo[0], f"Verificado por medição — `{caminho_reg}` "
                                    f"({bd_de[alvo[0]]})")()),
        (f"citação de execução inexistente no registro ({alvo[1]})",
         lambda: so_a_base(alvo[1], f"Medido — `{caminho_reg}` "
                                    f"({bd_de[alvo[1]]}/{inexistente()})")()),
        (f"citação de execução de outra base ({alvo[2]})",
         lambda: so_a_base(alvo[2], f"Medido — `{caminho_reg}` "
                                    f"({outra_bd(alvo[2])}/de-outra-base)")()),
        (f"citação do registro em prosa sem identificador ({alvo[3]})",
         lambda: so_a_base(alvo[3], f"Comportamento apurado por medição, com as sondagens "
                                    f"em `{caminho_reg}`.")()),
        # A citação sem o caminho do registro (a nota de lematização que sustenta
        # `pela lematização`) se confere do mesmo modo.
        (f"citação de execução inexistente na linha Lematização, sem o caminho ({alvo[0]})",
         lambda: so_a_base(alvo[0], f"Lematização verificada por medição "
                                    f"({bd_de[alvo[0]]}/{inexistente()})")()),
        (f"citação de outra base na linha Lematização, sem o caminho ({alvo[1]})",
         lambda: so_a_base(alvo[1], f"Lematização verificada por medição "
                                    f"({outra_bd(alvo[1])}/de-outra-base)")()),
        ("execução com id na forma reservada às sondagens",
         lambda: registro_reprova(execucao_extra(
             None, 1,
             id=f"{A.I_SD.prefixo.lower()}1-2026-01-01"),
             "forma reservada")()),
    ]
    for nome, caso in lista:
        g.testa(f"reprovou: {nome}", caso() if callable(caso) else caso,
                "aprovou indevidamente")
    temporarios.cleanup()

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

from .. import gramatica as G
from ..config import Configuracao
from ..dados import (CMD_IMPORTAR, cmd_pendencias, le_json, problemas_citacoes_execucoes,
                     problemas_registro)
from .fontes import com_fonte, fonte_de


def registro_ausente(ctx, g):
    """Sem o registro de execução, `pendencias mostrar` orienta registrar a primeira
    execução com `execucoes importar`, e não reconstituir o registro."""
    cfg = ctx.config
    with tempfile.TemporaryDirectory() as tmp:
        ausente = pathlib.Path(tmp) / pathlib.Path(cfg.valor("dados.registro")).name
        cx = ctx.com_config(Configuracao(cfg.com("dados.registro", str(ausente)), cfg.arquivo))
        saida = io.StringIO()
        with contextlib.redirect_stdout(saida):
            cmd_pendencias(cx)
    linha = next((x.strip() for x in saida.getvalue().splitlines()
                  if "[ausente]" in x and ausente.name in x), "")
    g.testa("registro ausente: `pendencias mostrar` orienta a primeira execução com "
            "`execucoes importar`",
            CMD_IMPORTAR in linha and "reconstitu" not in linha,
            linha or "a ausência não foi relatada")


def pasta_fechada(ctx, g):
    """A pasta dos registros fechada, numa cópia: arquivo de chave e reservado não reprovam;
    leitura de apoio e transcrição em subpasta reprovam, nomeando o caminho; chave sem arquivo
    não reprova. Com a conferência desligada, a leitura de apoio passaria."""
    from .. import dados as DA                                      # noqa: PLC0415
    cfg = ctx.config
    with tempfile.TemporaryDirectory() as tmp:
        pasta = pathlib.Path(tmp) / "data"
        pasta.mkdir()
        dado = copy.deepcopy(cfg.dado)
        dado["dados"]["pasta"] = str(pasta)
        for chave in ("registro", "validacao", "flexoes"):
            dado["dados"][chave] = str(pasta / pathlib.Path(cfg.valor(f"dados.{chave}")).name)
        cx = Configuracao(dado, cfg.arquivo)
        # Chaves com arquivo e reservados; `flexoes` fica sem arquivo.
        for chave in ("registro", "validacao"):
            cx.caminho(f"dados.{chave}").write_text("{}", encoding="utf-8")
        for nome in cx.valor("dados.reservados"):
            (pasta / nome).write_text("x", encoding="utf-8")
        g.testa("pasta dos registros só com chaves e reservados, e uma chave sem arquivo: "
                "não reprova", DA.fora_das_chaves(cx) == [], f"{DA.fora_das_chaves(cx)}")
        leitura = pasta / "leitura_sensibilidade_autoteste.md"
        leitura.write_text("leitura de apoio", encoding="utf-8")
        fora = DA.fora_das_chaves(cx)
        g.testa("leitura de apoio em data/: reprova, nomeando o arquivo",
                len(fora) == 1 and leitura.name in fora[0], f"{fora}")
        # O resultado técnico retirado (`[dados] consulta_terminologica`) que sobrar na pasta
        # é arquivo fora das chaves: a retirada da chave obriga a do arquivo.
        sobra = pasta / "consultas_terminologicas.json"
        sobra.write_text('{"linhas": []}', encoding="utf-8")
        fora_sobra = DA.fora_das_chaves(cx)
        sobra.unlink()
        g.testa("resultado técnico retirado que sobrou em data/: reprova, nomeando o arquivo",
                any(sobra.name in x for x in fora_sobra), f"{fora_sobra}")
        # O arquivo de sondagens antigo remanescente: a pasta dos registros não tem mais chave
        # de sondagens (o resultado fica no `sondagens.toml` da pasta da base).
        antigo = pasta / "sondagens.json"
        antigo.write_text('{"bases": {}}', encoding="utf-8")
        fora_antigo = DA.fora_das_chaves(cx)
        antigo.unlink()
        g.testa("arquivo de sondagens antigo (`sondagens.json`) em data/: reprova, nomeando o "
                "arquivo", any(antigo.name in x for x in fora_antigo), f"{fora_antigo}")
        original = DA.fora_das_chaves
        DA.fora_das_chaves = lambda c: []
        try:
            desligada = DA.problemas_pasta_fechada(cx)
        finally:
            DA.fora_das_chaves = original
        g.testa("com a conferência da pasta fechada desligada, a leitura de apoio passa (o "
                "caso falharia)", desligada == [], f"{desligada[:1]}")
        leitura.unlink()
        transcricao = pasta / "evidencia" / "sondagens" / "eric" / "SD1_autoteste.md"
        transcricao.parent.mkdir(parents=True)
        transcricao.write_text("| consulta | retorno |", encoding="utf-8")
        fora = DA.fora_das_chaves(cx)
        g.testa("transcrição de sondagem em subpasta de data/: reprova, nomeando o caminho",
                any("evidencia/sondagens/eric/SD1_autoteste.md" in x for x in fora)
                and any(x.startswith("pasta ") and x.endswith("sondagens/") for x in fora),
                f"{fora}")
        probs = DA.problemas_pasta_fechada(cx)
        g.testa("a pasta fechada reprova com REPROVADO",
                bool(probs) and all(p.codigo == DA.Saida.REPROVADO for p in probs),
                f"{probs[:1]}")


def casos(ctx, g):
    registro_ausente(ctx, g)
    pasta_fechada(ctx, g)
    d = ctx.protocolo()
    cfg = ctx.config
    bds = [b["id"] for b in d["bases"]]
    siglas = [b["sigla"] for b in d["bases"]]
    caminho_reg = str(cfg.valor("dados.registro"))
    reg = None

    def registro_reprova(transforma, trecho=None):
        """Com `trecho`, exige um problema novo que o contenha: o registro corrente pode já
        reprovar por outro motivo, e então qualquer problema aprovaria o caso."""
        def caso():
            copia = copy.deepcopy(reg)
            transforma(copia)
            probs = problemas_registro(ctx, copia, bds)
            if trecho is None:
                return bool(probs)
            novos = set(probs) - set(problemas_registro(ctx, reg, bds))
            return any(trecho in x for x in novos)
        return caso

    def acrescenta(c, entrada):
        """Acrescenta a execução e materializa o estado do par, como `execucoes versoes`
        faria: o `estado` da entrada nova e das vizinhas não vira problema de coerência."""
        from ..busca.registro import recalcula_par                    # noqa: PLC0415
        c["bases"][bds[0]]["execucoes"].append(entrada)
        recalcula_par(c, bds[0], d["executada"])

    def execucao_extra(cache, lidos, **extra):
        return lambda c: acrescenta(c, {
            "id": "EX-autoteste", "identificador": "autoteste0000",
            "expressao": d["executada"], "texto": "T", "filtros": {"ano": "2020"},
            "data_hora": "2026-01-01T00:00", "retorno": lidos,
            "registros_lidos": lidos, "colecao_zotero": "COL",
            "duplicatas_removidas": 0, "duplicatas": [],
            "status": "valida", "estado": "ativa", **extra})

    def registro_aceita(transforma, trecho=None):
        """Sem problema novo na cópia; com `trecho`, também nenhum problema novo o contém."""
        def caso():
            copia = copy.deepcopy(reg)
            transforma(copia)
            novos = set(problemas_registro(ctx, copia, bds)) \
                - set(problemas_registro(ctx, reg, bds))
            return not any(trecho in x for x in novos) if trecho is not None else not novos
        return caso

    def execucao_sem(campo):
        return lambda c: acrescenta(c, {
            "id": "EX-sem", "expressao": d["executada"], **{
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
            dado = fonte_de(ctx, d, alvo)
            dado["sintaxe"][0]["nota"] = linha
            p = problemas_citacoes_execucoes(com_fonte(ctx, alvo, dado), d, reg)
            return bool(p) and not [x for x in p if not x.startswith(alvo + ":")]
        return caso

    def inexistente():
        ids = {e.get("id") for base in reg.get("bases", {}).values()
               for e in base.get("execucoes", []) if isinstance(e, dict)}
        x = "execucao-inexistente-99"
        while x in ids:
            x += "-x"
        return x

    def outra_bd(sigla):
        """BDn de uma base diferente da de `sigla` (com uma só base, um BDn inexistente)."""
        return next((x for x in bds if x != bd_de[sigla]),
                    f"{G.I_BD.prefixo}{len(bds) + 1}")

    alvo = [siglas[k % len(siglas)] for k in range(4)]
    bd_de = dict(zip(siglas, bds))
    lista = [
        ("registro sem uma das bases",
         lambda: registro_reprova(lambda c: c["bases"].pop(bds[0]))()),
        ("execução com identificador e exportação ausente do cache de `[dados] execucoes`",
         lambda: registro_reprova(execucao_extra(None, 1))()),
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
        ("execução com campo retirado `arquivo`",
         lambda: registro_reprova(execucao_extra(None, 1, arquivo="data/execucoes/x.ris"))()),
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
        # Esquema fechado da base: a chave `sondagens` reprova como qualquer chave alheia,
        # sem regra própria (o registro das execuções não conhece as sondagens).
        ("registro das execuções com a chave `sondagens` numa base",
         lambda: registro_reprova(lambda c: c["bases"][bds[0]].update(sondagens=[]),
                                  "fora do esquema da base ['sondagens']")()),
        ("registro das execuções com uma chave alheia qualquer numa base",
         lambda: registro_reprova(lambda c: c["bases"][bds[0]].update(observacao="x"),
                                  "fora do esquema da base ['observacao']")()),
        ("registro das execuções com uma base só com `sondagens`",
         lambda: registro_reprova(lambda c: c["bases"].__setitem__(
             bds[0], {"base": c["bases"][bds[0]].get("base"), "sondagens": []}),
             "sem a lista `execucoes`")()),
        ("execução com id na forma reservada às sondagens",
         lambda: registro_reprova(execucao_extra(None, 1, id="sd1-2026-01-01"),
                                  "forma reservada")()),
    ]

    reg, erro_r = le_json(cfg.caminho("dados.registro"))
    if erro_r:
        g.nao_executa(erro_r, quantos=len(lista))
        return
    base_pr = problemas_registro(ctx, reg, bds)
    if base_pr:
        g.falha(f"o arquivo alimentado corrente já está reprovado: {base_pr[0]}")
    for nome, caso in lista:
        g.testa(f"reprovou: {nome}", caso(), "aprovou indevidamente")

"""Autoteste das conferências dos arquivos alimentados.

Os casos são declarados antes de rodar: sem os arquivos alimentados, nenhum roda, e todos
são contados como não executados — nunca como aprovados. O relato do registro ausente, em
`projeto pendencias`, roda sempre, com o registro apontado para um diretório temporário.
"""

import contextlib
import copy
import io
import pathlib
import shutil
import subprocess
import tempfile

from .. import gramatica as G
from ..config import Configuracao
from ..dados import (CMD_IMPORTAR, cmd_pendencias, le_json, problemas_citacoes_execucoes,
                     problemas_registro)
from .fontes import com_fonte, fonte_de


def registro_ausente(ctx, g):
    """Sem o registro de execução, `projeto pendencias` orienta registrar a primeira
    execução com `busca importar`, e não reconstituir o registro."""
    cfg = ctx.config
    with tempfile.TemporaryDirectory() as tmp:
        ausente = pathlib.Path(tmp) / pathlib.Path(cfg.valor("dados.registro")).name
        cx = ctx.com_config(Configuracao(cfg.com("dados.registro", str(ausente)), cfg.arquivo))
        saida = io.StringIO()
        with contextlib.redirect_stdout(saida):
            cmd_pendencias(cx)
    linha = next((x.strip() for x in saida.getvalue().splitlines()
                  if "[ausente]" in x and ausente.name in x), "")
    g.testa("registro ausente: `projeto pendencias` orienta a primeira execução com "
            "`busca importar`",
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


def indice_sensibilidade(ctx, g):
    """`dados conferir --indice` lê a versão do índice: entrada com `resumo` reprova,
    nomeando o arquivo e a chave; sem resumo passa; o resumo só na cópia de trabalho não
    conta; arquivo fora do índice não é lido. Com a leitura do `resumo` desligada, o caso
    falharia."""
    from .. import dados as DA                                      # noqa: PLC0415
    from ..busca import sensibilidade as S                          # noqa: PLC0415
    cfg = ctx.config
    with tempfile.TemporaryDirectory() as tmp:
        pasta = pathlib.Path(tmp) / "analise"
        dado = copy.deepcopy(cfg.dado)
        dado["analise"]["pasta"] = str(pasta)
        cx = ctx.com_config(Configuracao(dado, cfg.arquivo))
        sigla = ctx.protocolo()["bases"][0]["sigla"]
        rel = cx.config.analise("sensibilidade", base=sigla)
        com_resumo = (f'[[amostra]]\ndoi = "10.0000/autoteste.indice"\n'
                      f'titulo = "Registro do índice"\nelegivel = "no"\n'
                      f'resumo = "texto de apoio"\n')
        sem_resumo = (f'[[amostra]]\ndoi = "10.0000/autoteste.indice"\n'
                      f'titulo = "Registro do índice"\nelegivel = "no"\n')

        def indice_para(texto):
            def le(caminho):
                return texto.encode("utf-8") if pathlib.Path(caminho) == rel else None
            return le

        original = DA._blob_no_indice
        try:
            DA._blob_no_indice = indice_para(com_resumo)
            probs = DA.problemas_indice(cx)
        finally:
            DA._blob_no_indice = original
        g.testa("`dados conferir --indice` reprova a entrada com `resumo` no índice, "
                "nomeando o arquivo e a chave",
                bool(probs) and all(p.codigo == DA.Saida.REPROVADO for p in probs)
                and rel.name in probs[0] and "doi:10.0000/autoteste.indice" in probs[0],
                f"{[str(p) for p in probs]}")

        # A cópia de trabalho com resumo não importa: o que vale é o índice.
        pasta.mkdir(parents=True, exist_ok=True)
        rel.write_text(com_resumo, encoding="utf-8")
        original = DA._blob_no_indice
        try:
            DA._blob_no_indice = indice_para(sem_resumo)
            probs_trabalho = DA.problemas_indice(cx)
        finally:
            DA._blob_no_indice = original
        g.testa("`dados conferir --indice` passa com o resumo só na cópia de trabalho, "
                "porque o que se versiona é o índice", probs_trabalho == [],
                f"{[str(p) for p in probs_trabalho]}")

        # Fora do índice não é lido, ainda que a cópia de trabalho tenha resumo.
        original = DA._blob_no_indice
        try:
            DA._blob_no_indice = lambda caminho: None
            probs_fora = DA.problemas_indice(cx)
        finally:
            DA._blob_no_indice = original
        g.testa("arquivo fora do índice não é lido, ainda que a cópia de trabalho tenha "
                "`resumo`", probs_fora == [], f"{[str(p) for p in probs_fora]}")

        # Com a leitura do campo desligada, a mesma entrada com resumo passaria: o caso
        # depende da recusa.
        original_blob = DA._blob_no_indice
        original_resumo = S.chaves_com_resumo
        try:
            DA._blob_no_indice = indice_para(com_resumo)
            S.chaves_com_resumo = lambda dado: []
            probs_desligado = DA.problemas_indice(cx)
        finally:
            DA._blob_no_indice = original_blob
            S.chaves_com_resumo = original_resumo
        g.testa("com a leitura do `resumo` desligada, o arquivo do índice passaria (o caso "
                "falharia)", probs_desligado == [],
                f"{[str(p) for p in probs_desligado]}")

        # O caminho real do índice (`git show :<caminho>`), que os casos acima substituem:
        # um repositório temporário prova que se lê o blob do índice, não a cópia de trabalho.
        if shutil.which("git") is None:
            g.nao_executa("git não está no PATH — o caminho real do índice não foi "
                          "exercitado", quantos=3)
        else:
            def git(*args, cwd):
                subprocess.run(["git", "-C", str(cwd), *args], capture_output=True,
                               text=True, check=True)

            with tempfile.TemporaryDirectory() as tmp_git:
                raiz_git = pathlib.Path(tmp_git)
                git("init", "-q", cwd=raiz_git)
                arq_git = raiz_git / "analise" / "sensibilidade_git.toml"
                arq_git.parent.mkdir()
                do_indice = '[[amostra]]\ntitulo = "do índice"\n'
                arq_git.write_text(do_indice, encoding="utf-8")
                git("add", "analise/sensibilidade_git.toml", cwd=raiz_git)
                blob = DA._blob_no_indice(arq_git)
                arq_git.write_text('[[amostra]]\ntitulo = "da cópia de trabalho"\n',
                                   encoding="utf-8")
                g.testa("`_blob_no_indice` devolve o blob do índice, não a cópia de "
                        "trabalho", blob == do_indice.encode("utf-8"), repr(blob))
                git("rm", "-q", "--cached", "-f", "analise/sensibilidade_git.toml",
                    cwd=raiz_git)
                g.testa("arquivo retirado do índice devolve None",
                        DA._blob_no_indice(arq_git) is None)

            with tempfile.TemporaryDirectory() as tmp_fora:
                arq_fora = pathlib.Path(tmp_fora) / "sensibilidade_git.toml"
                arq_fora.write_text('[[amostra]]\ntitulo = "sem repositório"\n',
                                    encoding="utf-8")
                g.testa("diretório sem repositório git devolve None",
                        DA._blob_no_indice(arq_fora) is None)
        rel.unlink()


def casos(ctx, g):
    registro_ausente(ctx, g)
    pasta_fechada(ctx, g)
    indice_sensibilidade(ctx, g)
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

    def execucao_extra(cache, lidos, **extra):
        return lambda c: c["bases"][bds[0]]["execucoes"].append({
            "id": "EX-autoteste", "identificador": "autoteste0000",
            "expressao": d["executada"], "texto": "T", "filtros": {"ano": "2020"},
            "data_hora": "2026-01-01T00:00", "retorno": lidos,
            "registros_lidos": lidos, "colecao_zotero": "COL",
            "duplicatas_removidas": 0, "duplicatas": [],
            "status": "valida", **extra})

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
        return lambda c: c["bases"][bds[0]]["execucoes"].append({
            "id": "EX-sem", "expressao": d["executada"], **{
                k: v for k, v in {
                    "identificador": "autoteste0001", "texto": "T",
                    "filtros": {"ano": "2020"}, "data_hora": "2026-01-01T00:00",
                    "retorno": 1, "registros_lidos": 1, "colecao_zotero": "COL",
                    "duplicatas_removidas": 0, "duplicatas": [], "status": "valida"}.items()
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

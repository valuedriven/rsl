"""Autoteste da configuração: ausente, inválida, incompleta ou com chave fora do esquema
reprova com CONFIGURACAO e mensagem que nomeia a chave ou o arquivo."""

import pathlib
import tempfile

from .. import config as C
from ..saida import Saida
from . import resultado


def casos(ctx, g):
    cfg = ctx.config
    sigla = ctx.protocolo()["bases"][0]["sigla"]

    def testa(nome, funcao, espera):
        cod, msgs = resultado(funcao)
        textos = (espera,) if isinstance(espera, str) else tuple(espera)
        if cod == Saida.CONFIGURACAO and all(x in " ".join(msgs) for x in textos):
            g.ok(f"reprovou ({cod.name}): {nome} — {msgs[0][:80]}")
        elif cod == Saida.CONFIGURACAO:
            g.falha(f"{nome}: reprovou por outro motivo — {msgs[:1]}")
        else:
            g.falha(f"{nome}: código {cod.name}, esperado CONFIGURACAO — {msgs[:1]}")

    def valida(dado):
        return lambda: C.valida(dado, cfg.nome)

    testa("chave exigida ausente", valida(cfg.sem("padroes.limiar_aderencia")),
          "padroes.limiar_aderencia")
    testa("registro da validação ausente", valida(cfg.sem("dados.validacao")),
          "dados.validacao")
    # O resultado técnico foi absorvido pelo registro único: a chave reprova e nomeia a que o
    # substitui. A chave e a seção do formato mais antigo também nomeiam `[dados] validacao`.
    testa("chave `[dados] consulta_terminologica` retirada",
          valida(cfg.com("dados.consulta_terminologica", "data/consultas_terminologicas.json")),
          ("dados.consulta_terminologica", "absorvido", "[dados] validacao"))
    testa("chave `planilha.campos_validacao` retirada",
          valida(cfg.com("planilha", {"campos_validacao": ["status_proposto"]})),
          "[dados] validacao")
    testa("seção `[planilha]` retirada",
          valida(cfg.com("planilha", {"outra_chave": "x"})),
          "[dados] validacao")
    testa("caminho do protocolo ausente", valida(cfg.sem("protocolo")), "`protocolo`")
    testa("padrão de caminho do procedimento de busca ausente",
          valida(cfg.sem("documentos.procedimento")), "documentos.procedimento")
    testa("padrão de caminho do procedimento de busca sem o marcador da sigla",
          valida(cfg.com("documentos.procedimento", "docs/procedimentos_busca.md")),
          C.MARCADORES["documentos.procedimento"])
    # Chave antiga, renomeada: reprova no lugar da canônica e nomeia a canônica.
    antiga = cfg.sem("documentos.procedimento")
    antiga["documentos"]["ficha"] = cfg.valor("documentos.procedimento")
    testa("chave antiga `[documentos] ficha` no lugar da canônica", valida(antiga),
          "`[documentos] procedimento`")
    # A correção indicada é renomear, não retirar: retirada, a chave canônica faltaria.
    testa("chave antiga `[documentos] ficha` indica renomear, não retirar", valida(antiga),
          "renomeá-la")
    # Chave movida de seção: a antiga reprova e nomeia a nova seção.
    movida = cfg.sem("dados.flexoes")
    movida["documentos"]["flexoes"] = cfg.valor("dados.flexoes")
    testa("chave antiga `[documentos] flexoes` no lugar de `[dados] flexoes`", valida(movida),
          ("`documentos.flexoes`", "`[dados] flexoes`"))
    for chave in ("documentos.plano", "documentos.informacoes_gerais",
                  "documentos.protocolo_analise", "documentos.guia"):
        testa(f"documento do projeto sem chave ({chave})", valida(cfg.sem(chave)), chave)
    for marca in C.MARCADORES["saidas.fidelidade"]:
        sem_marca = cfg.valor("saidas.fidelidade").replace(marca, "")
        testa(f"saída de fidelidade sem o marcador {marca}",
              valida(cfg.com("saidas.fidelidade", sem_marca)), marca)
    testa(f"[fichas.{sigla}] na configuração",
          valida(cfg.com("fichas", {sigla: {"execucao": "unica"}})), "`fichas`")
    # Toda chave retirada, de volta à configuração, é segunda fonte: reprova.
    for chave in (c for c in C.RETIRADAS if c != "fichas"):
        testa(f"chave retirada `{chave}` na configuração",
              valida(cfg.com(chave, ["valor do autoteste"])), f"`{chave}`")
    # Caso nomeado, e não só o laço acima: o laço percorre RETIRADAS e deixaria de ver a chave
    # que voltasse ao esquema saindo de RETIRADAS.
    testa("mínimo de termos por string, retirado, na configuração",
          valida(cfg.com("conferencia.minimo_termos_string", 20)), "minimo_termos_string")
    testa("chave da planilha de aderência, retirada, na configuração",
          valida(cfg.com("saidas.aderencia", "semente_aderencia.csv")),
          "a planilha de aderência foi retirada")
    testa("biblioteca do Zotero fora da forma groups/<id> ou users/<id>",
          valida(cfg.com("zotero.biblioteca", "fatores")), "zotero.biblioteca")
    testa("chave fora do esquema", valida(cfg.com("padroes.chave_inventada", 1)),
          "chave desconhecida")
    testa("faixa padrão invertida",
          valida(cfg.com("padroes.sensibilidade",
                         list(reversed(cfg.valor("padroes.sensibilidade"))))), "inferior")
    testa("faixa padrão com inferior igual ao superior",
          valida(cfg.com("padroes.sensibilidade",
                         [cfg.valor("padroes.sensibilidade")[0]] * 2)), "inferior")
    baixo, alto = cfg.valor("padroes.sensibilidade")
    testa("faixa padrão acima de 100%",
          valida(cfg.com("padroes.sensibilidade", [baixo, alto + 1])), "0–1")
    with tempfile.TemporaryDirectory() as tmp:
        ruim = pathlib.Path(tmp) / C.NOME
        ruim.write_text("protocolo = \n", encoding="utf-8")
        testa("arquivo que não é TOML", lambda: C.carrega(ruim), "não é TOML válido")
        testa("arquivo ausente", lambda: C.carrega(pathlib.Path(tmp) / "nada.toml"),
              "ausente")
        sem_protocolo = pathlib.Path(tmp) / "sem_protocolo.toml"
        texto = cfg.arquivo.read_text(encoding="utf-8")
        texto = texto.replace(f'"{cfg.valor("protocolo")}"',
                              f'"{cfg.valor("protocolo")}.inexistente"', 1)
        sem_protocolo.write_text(texto, encoding="utf-8")
        testa("chave `protocolo` apontando arquivo inexistente",
              lambda: C.carrega(sem_protocolo), "que não existe")

    # Via de acesso, pasta de temporários e cache das exportações (acesso-ao-zotero). Cada
    # recusa tem o controle: a mesma configuração, sem a mutação, passa.
    def passa(nome, funcao):
        cod, msgs = resultado(funcao)
        g.testa(f"controle: {nome} passa", cod == Saida.OK, f"{cod.name} — {msgs[:1]}")

    testa("`[zotero] acesso` fora de local/web", valida(cfg.com("zotero.acesso", "nuvem")),
          "`[zotero] acesso`")
    for via in C.ACESSOS:
        passa(f"`[zotero] acesso = {via!r}`", valida(cfg.com("zotero.acesso", via)))
    # Cada cache fora da pasta de temporários reprova nomeando a própria chave; o controle de
    # cada um é a mesma configuração com a chave dentro da pasta.
    fora_de_temporarios = {"execucoes": "data/execucoes", "zotero": "data/zotero_sementes.json",
                           "metadados": "data/evidencia", "restauracao": "data/evidencia/zotero"}
    g.testa("autoteste cobre cada chave que tem de ficar em `[dados] temporarios`",
            set(fora_de_temporarios) == set(C.DENTRO_DE_TEMPORARIOS),
            f"{sorted(set(C.DENTRO_DE_TEMPORARIOS) ^ set(fora_de_temporarios))}")
    for chave, valor in fora_de_temporarios.items():
        testa(f"`[dados] {chave}` em data/",
              valida(cfg.com(f"dados.{chave}", valor)), f"`[dados] {chave}`")
        passa(f"`[dados] {chave}` dentro da pasta de temporários",
              valida(cfg.com(f"dados.{chave}",
                             f"{cfg.valor('dados.temporarios')}/{pathlib.Path(valor).name}")))
    pasta = cfg.valor("dados.temporarios").strip("/")
    with tempfile.TemporaryDirectory() as tmp:
        sem = pathlib.Path(tmp) / ".gitignore"
        sem.write_text("*.ris\n.env\n", encoding="utf-8")
        com = pathlib.Path(tmp) / "gitignore_com"
        com.write_text(f"*.ris\n.env\n{pasta}/\n", encoding="utf-8")
        testa("pasta de temporários fora do .gitignore",
              lambda: C.valida(cfg.dado, cfg.nome, sem), "não está listada")
        passa("pasta de temporários listada no .gitignore",
              lambda: C.valida(cfg.dado, cfg.nome, com))
        # Pasta fora da raiz dispensa o .gitignore; o caso acima, com o mesmo .gitignore e a
        # pasta dentro da raiz, é o controle que mostra que a dispensa não é geral.
        fora = cfg.com("dados.temporarios", str(pathlib.Path(tmp) / "tmp"))
        for chave in C.DENTRO_DE_TEMPORARIOS:
            fora["dados"][chave] = str(pathlib.Path(tmp) / "tmp" / chave)
        fora["saidas"]["pasta"] = str(pathlib.Path(tmp) / "tmp" / "saidas")
        passa("pasta de temporários fora da raiz do projeto, sem linha no .gitignore",
              lambda: C.valida(fora, cfg.nome, sem))
        # `nome/` no .gitignore só casa com pasta: não protege o arquivo `.env`.
        so_pasta = pathlib.Path(tmp) / "gitignore_barra"
        so_pasta.write_text(".env/\n", encoding="utf-8")
        g.testa("`.env/` no .gitignore não conta como arquivo ignorado",
                not C.linha_ignorada(so_pasta, ".env")
                and C.linha_ignorada(com, ".env"), "a linha com barra final foi aceita")
    # Saídas regeneráveis nos temporários e juízo do pesquisador versionado
    # (avaliacao-dos-resultados-da-busca, D1). Cada recusa tem o controle e o desligamento.
    temporarios = cfg.valor("dados.temporarios").strip("/")
    saidas_em_data = cfg.com("saidas.pasta", cfg.valor("dados.pasta"))
    testa("`[saidas] pasta` em data/", valida(saidas_em_data), "`[saidas] pasta`")
    passa("`[saidas] pasta` dentro da pasta de temporários",
          valida(cfg.com("saidas.pasta", temporarios)))
    analise_em_tmp = cfg.com("analise.pasta", f"{temporarios}/analise")
    testa("`[analise] pasta` dentro dos temporários", valida(analise_em_tmp),
          ("`[analise] pasta`", "versionado"))
    passa("`[analise] pasta` fora dos temporários", valida(cfg.com("analise.pasta", "analise")))
    with tempfile.TemporaryDirectory() as tmp:
        ignora = pathlib.Path(tmp) / "gitignore_analise"
        ignora.write_text(f"*.ris\n.env\n{temporarios}/\nanalise/\n", encoding="utf-8")
        nao_ignora = pathlib.Path(tmp) / "gitignore_sem_analise"
        nao_ignora.write_text(f"*.ris\n.env\n{temporarios}/\n", encoding="utf-8")
        com_analise = cfg.com("analise.pasta", "analise")
        testa("`[analise] pasta` listada no .gitignore",
              lambda: C.valida(com_analise, cfg.nome, ignora), ("`[analise] pasta`", ".gitignore"))
        passa("`[analise] pasta` fora do .gitignore",
              lambda: C.valida(com_analise, cfg.nome, nao_ignora))
        # Desligada a conferência dos temporários (`_temporarios`), as três recusas passariam:
        # é ela, e não outra regra, que as reprova.
        original = C._temporarios
        C._temporarios = lambda *a, **k: None
        try:
            desligadas = [resultado(f)[0] for f in (
                valida(saidas_em_data), valida(analise_em_tmp),
                lambda: C.valida(com_analise, cfg.nome, ignora))]
        finally:
            C._temporarios = original
        g.testa("com a conferência dos temporários desligada, `[saidas] pasta` em data/, "
                "`[analise] pasta` nos temporários e no .gitignore passam (os casos falhariam)",
                desligadas == [Saida.OK] * 3, f"{[c.name for c in desligadas]}")
    sens_antiga = cfg.com("saidas.sensibilidade", "sensibilidade_{base}.csv")
    testa("chave retirada `[saidas] sensibilidade`, com a nova nomeada e a extensão `.toml`",
          valida(sens_antiga), ("`[analise] sensibilidade`", ".toml"))
    retiradas = dict(C.RETIRADAS)
    C.RETIRADAS.pop("saidas.sensibilidade")
    try:
        cod, msgs = resultado(valida(sens_antiga))
    finally:
        C.RETIRADAS.clear()
        C.RETIRADAS.update(retiradas)
    g.testa("sem a recusa da chave retirada, `[saidas] sensibilidade` não nomearia "
            "`[analise] sensibilidade` (o caso falharia)",
            "`[analise] sensibilidade`" not in " ".join(msgs), f"{cod.name} {msgs[:1]}")
    g.testa("`[analise] sensibilidade` resolve analise/sensibilidade_<base>.toml",
            C.relativo(cfg.analise("sensibilidade", base=sigla))
            == f"{cfg.valor('analise.pasta')}/"
               f"{cfg.valor('analise.sensibilidade').format(base=sigla.lower())}",
            C.relativo(cfg.analise("sensibilidade", base=sigla)))
    g.testa("as saídas da sensibilidade resolvem em `[saidas] pasta`",
            C.relativo(cfg.saida("leitura_sensibilidade", base=sigla))
            == f"{cfg.valor('saidas.pasta')}/"
               f"{cfg.valor('saidas.leitura_sensibilidade').format(base=sigla.lower())}"
            and C.relativo(cfg.saida("perda", base=sigla))
            == f"{cfg.valor('saidas.pasta')}/"
               f"{cfg.valor('saidas.perda').format(base=sigla.lower())}",
            C.relativo(cfg.saida("perda", base=sigla)))
    testa("chave retirada `[dados] evidencia`, dizendo onde fica cada evidência",
          valida(cfg.com("dados.evidencia", "data/evidencia")),
          ("`dados.evidencia`", "resposta bruta da consulta aos termos não é versionada",
           "resultado registrado", "`[dados] temporarios`"))
    testa("`[dados] reservados` que não é lista", valida(cfg.com("dados.reservados", "x")),
          "`[dados] reservados`")

    sem_buscas = C.Configuracao(cfg.sem("zotero.search_collection")
                                if "search_collection" in cfg.dado["zotero"] else cfg.dado,
                                cfg.arquivo)
    testa("coleção das buscas ausente, pedida por quem precisa dela",
          lambda: sem_buscas.exige("zotero.search_collection"), "search_collection")
    passa("coleção das buscas ausente não reprova a carga",
          valida(sem_buscas.dado))
    testa("coleção das buscas vazia", valida(cfg.com("zotero.search_collection", " ")),
          "zotero.search_collection")

    # Biblioteca e coleção das buscas: a biblioteca na forma da API ou pelo endereço do site;
    # sem `library`, a das sementes.
    url = "https://www.zotero.org/groups/6781444/modelagem-educacional"
    g.testa("endereço da biblioteca de grupo no site vale como groups/<id>",
            C.biblioteca_zotero(url) == "groups/6781444"
            and C.biblioteca_zotero("groups/6781444") == "groups/6781444"
            and C.biblioteca_zotero("https://www.zotero.org/usuario/library") is None,
            f"{C.biblioteca_zotero(url)!r}")
    testa("`[zotero] library` fora da forma",
          valida(cfg.com("zotero.library", "modelagem-educacional")), "zotero.library")
    passa("`[zotero] library` pelo endereço do site", valida(cfg.com("zotero.library", url)))
    com_buscas = C.Configuracao(cfg.com("zotero.search_collection", "buscas"), cfg.arquivo)
    com_url = C.Configuracao(C.Configuracao(com_buscas.com("zotero.library", url),
                                            cfg.arquivo).dado, cfg.arquivo)
    sem_lib = C.Configuracao(com_buscas.sem("zotero.library")
                             if "library" in com_buscas.dado["zotero"] else com_buscas.dado,
                             cfg.arquivo)
    g.testa("coleção das buscas: nome de `search_collection` e biblioteca de `library`",
            com_url.buscas() == ("groups/6781444", "buscas"), f"{com_url.buscas()}")
    g.testa("sem `library`, a coleção das buscas fica na biblioteca de `[zotero] biblioteca`",
            sem_lib.buscas() == (sem_lib.biblioteca(), "buscas"), f"{sem_lib.buscas()}")
    _documentos_ausentes(ctx, g)


def _documentos_ausentes(ctx, g):
    """`documentos conferir` reprova chave de `[documentos]` com arquivo ausente, nomeando a
    chave e o caminho; com a regra desligada, o caso falha. O caminho ausente deriva do
    corrente (o mesmo nome, com prefixo do autoteste), e não de literal."""
    from .. import coerencia                                        # noqa: PLC0415
    cfg = ctx.config
    chaves = [k for k in C.ESQUEMA["documentos"] if f"documentos.{k}" not in C.MARCADORES]
    g.testa("a regra de documento ausente cobre plano, informações gerais e guia",
            {"plano", "informacoes_gerais", "guia"} <= set(chaves), f"{chaves}")
    for chave in chaves:
        completa = f"documentos.{chave}"
        atual = pathlib.PurePosixPath(cfg.valor(completa))
        ausente = str(atual.with_name(f"ausente_autoteste_{atual.name}"))
        copia = ctx.com_config(C.Configuracao(cfg.com(completa, ausente), cfg.arquivo))
        trechos = (f"`[documentos] {chave}`", ausente)
        g.espera(f"`[documentos] {chave}` com arquivo ausente", copia, ctx,
                 coerencia.conferir, Saida.REPROVADO, trechos)
        original = coerencia.problemas_documentos
        coerencia.problemas_documentos = lambda c, ligada=True: original(c, ligada=False)
        try:
            cod, msgs = resultado(lambda: coerencia.conferir(copia))
        finally:
            coerencia.problemas_documentos = original
        g.testa(f"com a regra de documento ausente desligada, o caso falha: "
                f"`[documentos] {chave}`",
                not any(all(t in m for t in trechos) for m in msgs),
                f"ainda acusa: {msgs[:1]}")

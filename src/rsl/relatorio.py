"""Exibição: o resumo do que foi lido (`projeto mostrar --configuracao`) e o contrato da gramática
(`projeto mostrar --gramatica`)."""

from . import cache
from . import config as _config
from . import contrato as CT
from .dominio.controle_terminologico import MODO_MANUAL, endereco
from .dominio.criterios import ACAO_EXCLUIR, ACAO_INCLUIR, ACAO_NAO_APLICAVEL
from .dominio.expressoes import (ID_STR_EXCLUIDOS, I_STR, PAPEL_COMPLEMENTARES,
                                 PAPEL_GERAL, exclusao_de)
from .integracoes.zotero.copia import origem_das_sementes
from .config import rotulo
from .erros import ProtocoloInvalido
from .adaptadores import da_base
from .dominio.sementes import referencia
from .saida import Saida, imprime_json, largura, registra_resumo


def composicao_legivel(grupos):
    """Grupos de STRn na forma estrita do protocolo, com o número da STR: grupo unitário
    vira o número; grupo com mais de uma, a disjunção entre parênteses."""
    partes = []
    for g in grupos:
        nomes = [x[len(I_STR.prefixo):] for x in g]
        partes.append(nomes[0] if len(nomes) == 1 else "(" + " OR ".join(nomes) + ")")
    return " AND ".join(partes)


def _legivel(valor):
    if isinstance(valor, float):
        return f"{valor:.0%}"
    if isinstance(valor, list) and valor and all(isinstance(x, float) for x in valor):
        return " a ".join(f"{x:.0%}" for x in valor)
    if isinstance(valor, dict):
        return ", ".join(f"{k}={composicao_legivel(v)}" for k, v in sorted(valor.items()))
    if isinstance(valor, list):
        return ", ".join(str(x) for x in valor)
    return str(valor)


def execucao_dos_procedimentos(ctx, d):
    """Forma de execução de cada base, com origem na fonte: (nome, valor, origem).

    Fonte ilegível nesse ponto aparece como tal, sem derrubar a exibição das demais.
    """
    saida = []
    for b in d["bases"]:
        try:
            valor = da_base(ctx, d, b["sigla"]).forma_execucao
        except (ProtocoloInvalido, OSError) as e:
            valor = f"ILEGÍVEL — {e}"
        saida.append((f"execucao.{b['sigla']}", valor, f"fonte {b['fonte']}"))
    return saida


def _chaves_de_caminho(cfg):
    """Uma linha por entidade e por seção de temporários, com cada chave de caminho e o valor
    resolvido; `[gestao.plano]` na linha própria. Derivado do esquema, sem lista própria."""
    L = []
    for secao in (*_config.ENTIDADES, "gestao.plano", "temporarios"):
        raiz, _, resto = secao.partition(".")
        alvo = cfg.dado[raiz][resto] if resto else cfg.dado[raiz]
        itens = [(k, v) for k, v in alvo.items() if isinstance(v, str)]
        L.append(f"  [{secao}]: " + "; ".join(f"{k} {v}" for k, v in itens))
    return L


def _linha_tabular(tabular, lista):
    """A linha tabular, quando cabe na largura em uso; senão, a forma `chave: valor`
    (decisão 2 do design)."""
    return tabular if len(tabular) <= largura() else lista


def relatorio(ctx, d):
    cfg = ctx.config
    L = [f"  protocolo: " + "; ".join(f"{c} {p}" for c, p in ctx.caminhos_do_protocolo.items())
         + f"  (chaves de `[protocolo]` do {cfg.nome})"]
    L.extend(_chaves_de_caminho(cfg))
    L.append(f"  questão: 1 geral, {len(d['questoes']['questoes_especificas'])} específicas")
    for f in d["tabelas"]:
        n_string = len(d["strings"][f["id"]]["termos"])
        n_bruto = sum(len(f["termos"][i]) for i in d["idiomas"])
        insts = ", ".join(f"{i['sigla']}({'/'.join(i['idiomas'])}"
                          f"{', manual' if i['modo'] == MODO_MANUAL else ''})"
                          for i in d["instrumentos_por_faceta"][f["id"]])
        L.append(_linha_tabular(
            f"  faceta {f['id']} — {f['nome'][:52]:<54} "
            f"tabela {n_bruto:>3} formas / string {n_string:>3} termos   "
            f"instrumentos: {insts}",
            f"  faceta {f['id']} — {f['nome']}: tabela {n_bruto} formas / string "
            f"{n_string} termos; instrumentos: {insts}"))
    crit = d["criterios"]
    L.append(f"  critérios: {len(crit)} "
             f"({sum(1 for c in crit if c['acao'] == ACAO_INCLUIR)} incluir, "
             f"{sum(1 for c in crit if c['acao'] == ACAO_EXCLUIR)} excluir, "
             f"{sum(1 for c in crit if c['acao'] == ACAO_NAO_APLICAVEL)} não aplicável)")
    L.append(f"  fontes: {len(d['fontes']['bases'])} bases, ordem "
             f"{d['fontes']['ordem_execucao']}")
    dist = d["distribuicao"]
    L.append(f"  sementes: {len(d['sementes'])}  "
             f"incidências: {dist['incidencias']}  "
             f"por base: " + ", ".join(f"{b} {v}" for b, v in dist["por_base"].items()))
    L.append(f"  zotero: sementes em {cfg.biblioteca()}, coleção "
             f"{cfg.valor('zotero.seeds_collection')}  [{cfg.nome}: [zotero] seeds_library, "
             f"seeds_collection]; instantâneo em {cache.valor_das_sementes(cfg)}, "
             + ("usado e conferido no modo cache" if cache.modo(cfg)
                else "lido com --copia fora do modo cache")
             + f"  [{cfg.nome}: [temporarios] zotero]")
    acesso = cfg.valor("zotero.acesso")
    L.append(f"  zotero: via de acesso {acesso}  [{cfg.nome}: [zotero] acesso]; "
             + ("chave da API web em ZOTERO_API_KEY ou no .env da raiz (não impressa)"
                if acesso == "web" else "sem chave (Zotero aberto, acesso local habilitado)"))
    bib, chave = cfg.buscas()
    L.append(f"  zotero: coleção das buscas {chave} na raiz de {bib}  [{cfg.nome}: "
             f"[zotero] search_collection, search_library]")
    nomes = ", ".join(f"{k}={v}" for k, v in cfg.dado["saidas"].items() if k != "pasta")
    L.append(f"  saídas regeneráveis: {cfg.valor('saidas.pasta')} ({nomes})  [{cfg.nome}: "
             f"[saidas], pasta dentro de [temporarios] pasta]")
    L.append(f"  temporários das sementes: respostas da OpenAlex e do Crossref "
             f"{cache.valor_dos_metadados(cfg)}  [{cfg.nome}: [temporarios] metadados]; pontos de "
             f"restauração {cfg.valor('temporarios.restauracao')}  [{cfg.nome}: [temporarios] restauracao]")
    L.append(f"  modo cache local: {'true' if cache.modo(cfg) else 'false'}  "
             f"[{cfg.nome}: [temporarios] usar_cache]")
    L.append(f"  largura da saída textual: {cfg.largura()}  "
             f"[{cfg.nome}: [apresentacao] largura]")
    L.append(f"  sementes em uso ({origem_das_sementes(d['zotero'])}); "
             f"{len(d['zotero']['fora'])} item(ns) fora do arquivo de sementes")
    L.append("  sementes (referência montada do item do Zotero, ligado pelo DOI; só exibição):")
    for e in d["sementes"]:
        L.append(f"    {e['id']:>4} {referencia(e)}")
    L.append(f"  pausa entre requisições ao TemaTres: {cfg.valor('termos.pausa')} s  "
             f"[{cfg.nome}: [termos] pausa]")
    L.append(f"  novas tentativas no erro de rede transitório do TemaTres: "
             f"{cfg.valor('termos.novas_tentativas')}, espera base "
             f"{cfg.valor('termos.espera_nova_tentativa')} s, dobrando a cada uma  "
             f"[{cfg.nome}: [termos] novas_tentativas, espera_nova_tentativa]")
    L.append("  instrumentos (endereço resolvido por idioma):")
    for s, i in d["instrumentos"].items():
        for x in i["idiomas"]:
            L.append(_linha_tabular(
                f"    {s:<8} {i['modo']:<11} {x:<3} {endereco(i, x)}",
                f"    {s} ({x}, {i['modo']}): {endereco(i, x)}"))
    exclusao = exclusao_de(d)
    sufixo = f" AND NOT ({ID_STR_EXCLUIDOS})" if exclusao else ""
    L.append("  expressões: " + ", ".join(
        f"{n}=" + composicao_legivel(c) + sufixo
        for n, c in sorted(d["expressoes"].items())) +
        f"   {PAPEL_GERAL}: {d[PAPEL_GERAL]}   {PAPEL_COMPLEMENTARES}: {d[PAPEL_COMPLEMENTARES]}")
    recorte = (f"{d['recorte']['ano_min']} a {d['recorte']['ano_max']}"
               if d["recorte"]["ano_max"]
               else f"{d['recorte']['ano_min']} até a data de execução")
    L.append(f"  recorte: {recorte}   limiar: {d['limiar']:.0%}")
    L.append("  parâmetros em uso:")
    for nome, p in d["parametros"].items():
        valor = _legivel(p["valor"])
        L.append(_linha_tabular(
            f"    {nome:<24} {valor[:70]:<72} [{p['origem']}]",
            f"    {nome}: {valor} [{p['origem']}]"))
    for nome, valor, origem in execucao_dos_procedimentos(ctx, d):
        L.append(_linha_tabular(
            f"    {nome:<24} {valor[:70]:<72} [{origem}]",
            f"    {nome}: {valor} [{origem}]"))
    return "\n".join(L)


def cmd_mostrar(ctx, a=None):
    d = ctx.protocolo()
    registra_resumo(f"mostrado: configuração e protocolo; {len(d['bases'])} base(s), "
                    f"{len(d['tabelas'])} faceta(s), {len(d['sementes'])} semente(s); "
                    f"nada foi gravado")
    if getattr(a, "json", False):
        imprime_json({"caminhos_do_protocolo": ctx.caminhos_do_protocolo,
                      "configuracao": ctx.config.dado,
                      "protocolo": d,
                      "codigo": int(Saida.OK)})
        return Saida.OK
    print(relatorio(ctx, d))
    return Saida.OK


def cmd_gramatica(ctx=None, a=None):
    texto = CT.contrato()
    registra_resumo("mostrado: contrato de forma da gramática; nada foi gravado")
    if getattr(a, "json", False):
        imprime_json({"gramatica": texto, "codigo": int(Saida.OK)})
        return Saida.OK
    print(texto)
    return Saida.OK

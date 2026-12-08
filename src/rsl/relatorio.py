"""Exibição: o resumo do que foi lido (`configuracao mostrar`) e o contrato da gramática
(`gramatica mostrar`)."""

from . import gramatica as G
from .config import PROTOCOLO_BUSCA, rotulo
from .erros import ProtocoloInvalido
from .derivado import forma_execucao
from .leitura import endereco, referencia
from .saida import Saida


def composicao_legivel(grupos):
    """Grupos de STRn na forma estrita do protocolo, com o número da STR: grupo unitário
    vira o número; grupo com mais de uma, a disjunção entre parênteses."""
    partes = []
    for g in grupos:
        nomes = [x[len(G.I_STR.prefixo):] for x in g]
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
            valor = forma_execucao(ctx, d, b["sigla"])
        except (ProtocoloInvalido, OSError) as e:
            valor = f"ILEGÍVEL — {e}"
        saida.append((f"execucao.{b['sigla']}", valor, f"fonte {b['fonte']}"))
    return saida


def relatorio(ctx, d):
    cfg = ctx.config
    L = [f"  protocolo: {ctx.caminho_protocolo}  (chave `{rotulo(PROTOCOLO_BUSCA)}` do "
         f"{cfg.nome})"]
    L.append("  documentos: " + "; ".join(
        f"{rotulo} {cfg.valor(f'documentos.{k}')}" for k, rotulo in
        (("plano", "plano"), ("informacoes_gerais", "informações gerais"),
         ("protocolo.analise", "protocolo de análise"), ("guia", "guia"),
         ("avaliacao", "avaliação")))
        + f"  [{cfg.nome}: [documentos] plano, informacoes_gerais, guia, avaliacao; "
          f"[documentos.protocolo] analise]")
    L.append(f"  exceções de flexão: {cfg.valor('dados.flexoes')}  [{cfg.nome}: "
             f"[dados] flexoes]")
    L.append(f"  questão: 1 geral, {len(d['questoes']['questoes_especificas'])} específicas")
    for f in d["tabelas"]:
        n_string = len(d["strings"][f["id"]]["termos"])
        n_bruto = sum(len(f["termos"][i]) for i in d["idiomas"])
        insts = ", ".join(f"{i['sigla']}({'/'.join(i['idiomas'])}"
                          f"{', manual' if i['modo'] == G.MODO_MANUAL else ''})"
                          for i in d["instrumentos_por_faceta"][f["id"]])
        L.append(f"  faceta {f['id']} — {f['nome'][:52]:<54} "
                 f"tabela {n_bruto:>3} formas / string {n_string:>3} termos   "
                 f"instrumentos: {insts}")
    crit = d["criterios"]
    L.append(f"  critérios: {len(crit)} "
             f"({sum(1 for c in crit if c['acao'] == G.ACAO_INCLUIR)} incluir, "
             f"{sum(1 for c in crit if c['acao'] == G.ACAO_EXCLUIR)} excluir, "
             f"{sum(1 for c in crit if c['acao'] == G.ACAO_NAO_APLICAVEL)} não aplicável)")
    L.append(f"  fontes: {len(d['fontes']['bases'])} bases, ordem "
             f"{d['fontes']['ordem_execucao']}")
    dist = d["distribuicao"]
    L.append(f"  sementes: {len(d['sementes'])}  "
             f"incidências: {dist['incidencias']}  "
             f"por base: " + ", ".join(f"{b} {v}" for b, v in dist["por_base"].items()))
    L.append(f"  zotero: sementes em {cfg.biblioteca()}, coleção "
             f"{cfg.valor('zotero.seeds_collection')}  [{cfg.nome}: [zotero] seeds_library, "
             f"seeds_collection]; cópia {cfg.valor('dados.zotero')}  [{cfg.nome}: [dados] "
             f"zotero]")
    acesso = cfg.valor("zotero.acesso")
    L.append(f"  zotero: via de acesso {acesso}  [{cfg.nome}: [zotero] acesso]; "
             + ("chave da API web em ZOTERO_API_KEY ou no .env da raiz (não impressa)"
                if acesso == "web" else "sem chave (Zotero aberto, acesso local habilitado)"))
    bib, chave = cfg.buscas()
    L.append(f"  zotero: coleção das buscas {chave} na raiz de {bib}  [{cfg.nome}: "
             f"[zotero] search_collection, search_library]")
    L.append(f"  pasta dos registros: {cfg.valor('dados.pasta')}, fechada; reservados "
             f"{', '.join(cfg.valor('dados.reservados'))}  [{cfg.nome}: [dados] pasta, "
             f"[dados] reservados]")
    nomes = ", ".join(f"{k}={v}" for k, v in cfg.dado["saidas"].items() if k != "pasta")
    L.append(f"  saídas regeneráveis: {cfg.valor('saidas.pasta')} ({nomes})  [{cfg.nome}: "
             f"[saidas], pasta dentro de [dados] temporarios]")
    L.append(f"  juízo do pesquisador: {cfg.valor('analise.pasta')}, versionada; "
             f"sensibilidade {cfg.valor('analise.pasta')}/{cfg.valor('analise.sensibilidade')}"
             f"  [{cfg.nome}: [analise] pasta, [analise] sensibilidade]")
    L.append(f"  arquivos alimentados: registro {cfg.valor('dados.registro')}  [{cfg.nome}: "
             f"[dados] registro]; resultados das sondagens no bloco do sondagens.toml de "
             f"cada pasta de base ({cfg.valor('documentos.buscas')})  [{cfg.nome}: "
             f"[documentos] buscas]")
    L.append(f"  temporários: {cfg.valor('dados.temporarios')}  [{cfg.nome}: [dados] "
             f"temporarios, fora do controle de versão]; cache das exportações "
             f"{cfg.valor('dados.execucoes')}  [{cfg.nome}: [dados] execucoes]")
    L.append(f"  temporários das sementes: respostas da OpenAlex e do Crossref "
             f"{cfg.valor('dados.metadados')}  [{cfg.nome}: [dados] metadados]; pontos de "
             f"restauração {cfg.valor('dados.restauracao')}  [{cfg.nome}: [dados] restauracao]")
    L.append(f"  cópia da coleção em uso: versão {d['zotero']['versao']}, lida em "
             f"{d['zotero']['lida_em']}; {len(d['zotero']['fora'])} item(ns) fora do arquivo "
             f"de sementes")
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
            L.append(f"    {s:<8} {i['modo']:<11} {x:<3} {endereco(i, x)}")
    L.append("  expressões: " + ", ".join(
        f"{n}=" + composicao_legivel(c)
        for n, c in sorted(d["expressoes"].items())) +
        f"   {G.PAPEL_EXECUTADA}: {d[G.PAPEL_EXECUTADA]}   {G.PAPEL_CONTROLE}: {d[G.PAPEL_CONTROLE]}")
    recorte = (f"{d['recorte']['ano_min']} a {d['recorte']['ano_max']}"
               if d["recorte"]["ano_max"]
               else f"{d['recorte']['ano_min']} até a data de execução")
    L.append(f"  recorte: {recorte}   limiar: {d['limiar']:.0%}")
    L.append("  parâmetros em uso:")
    for nome, p in d["parametros"].items():
        L.append(f"    {nome:<24} {_legivel(p['valor'])[:70]:<72} [{p['origem']}]")
    for nome, valor, origem in execucao_dos_procedimentos(ctx, d):
        L.append(f"    {nome:<24} {valor[:70]:<72} [{origem}]")
    return "\n".join(L)


def cmd_mostrar(ctx, a=None):
    print(relatorio(ctx, ctx.protocolo()))
    return Saida.OK


def cmd_gramatica(ctx=None, a=None):
    print(G.contrato())
    return Saida.OK

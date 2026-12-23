"""Análise da sensibilidade: o que os elegíveis perdidos têm que a restrição não alcança.

Lê a amostra classificada da perda da restrição e a exportação registrada da geral. A perda
são os registros da geral que nenhuma complementar alcança (`sensibilidade.perda_da_restricao`),
chaveados como na sensibilidade.
O casamento local, com o vocabulário da base, diz quais facetas reconhece em cada registro
da amostra; as palavras-chave dos elegíveis, menos as que o vocabulário já reconhece, são os
candidatos (`indicadores diagnosticar --sensibilidade`), e `indicadores simular --sensibilidade --termo` simula
a restrição ampliada sobre a perda. O alcance de um
candidato ou de um termo simulado se mede com as suas formas de número, pela mesma flexão
que dá as formas do vocabulário da base: a string emendada as traria.

O comando não altera string, protocolo nem fonte: informa a decisão do pesquisador.
"""

import csv
import io

from ..dominio import comum as C
from ..arquivos import grava
from ..config import relativo
from ..erros import DadosInvalidos, Uso
from ..dominio.termos import FACETA_EXCLUIDOS, Indecidivel, formas, le_excecoes
from ..markdown import normaliza
from ..saida import Saida, detalhe, registra_resumo
from . import Busca
from .derivacao import carrega_facetas, facetas_atingidas, padrao, segmentos_do
from .registro import (chave_dedup, relata_defasagens, une_defasagens)
from .copias import relata_status, resumo_status
from .sensibilidade import le_arquivo_sensibilidade, perda_da_restricao

SIM = ("yes",)
NAO = ("no",)


def elegivel(linha):
    """A classificação da amostra como booleano; valor fora de yes/no sai com DADOS."""
    v = (linha.get("elegivel") or "").strip().lower()
    if v in SIM:
        return True
    if v in NAO:
        return False
    raise DadosInvalidos(f"amostra, chave {linha.get('chave')!r}: `elegivel` = "
                         f"{linha.get('elegivel')!r} fora de yes/no")


def le_amostra(b, sigla):
    """Entradas de `[[amostra]]` do TOML, todas classificadas; DADOS se faltar."""
    rel = b.config.execucao("sensibilidade", base=sigla)
    if not rel.exists():
        raise DadosInvalidos(f"{relativo(rel)} não existe (`[execucao] sensibilidade`): rode "
                             f"`python3 -m rsl indicadores medir --sensibilidade {sigla}` e "
                             f"classifique a amostra nele")
    amostra = le_arquivo_sensibilidade(rel, b)["amostra"]
    if not amostra:
        raise DadosInvalidos(f"{relativo(rel)}: nenhuma tabela `[[amostra]]`; não há "
                             f"amostra a analisar")
    faltam = [x for x in amostra if not (x.get("elegivel") or "").strip()]
    if faltam:
        raise DadosInvalidos(
            f"{relativo(rel)}: {len(amostra) - len(faltam)} de {len(amostra)} entradas da "
            f"amostra classificadas — a análise exige a amostra inteira. Preencha "
            f"`elegivel` com `yes` ou `no` (primeira pendente: {faltam[0].get('chave')!r})")
    return amostra


def leitura_da_perda(b, sigla, leitura_geral=None):
    """(registros da geral, perda por chave).

    A leitura vem da `Leitura` (as últimas informações disponíveis); a exportação ausente no
    cache é defasagem registrada, com o que houver, não DADOS. A leitura pode ser entregue já
    construída, para o comando não a carregar duas vezes. Sem complementar, DADOS."""
    leitura_geral = leitura_geral or b.registro.leitura(sigla, b.geral)
    if not leitura_geral.execucoes:
        raise DadosInvalidos(f"{sigla}: sem execução registrada de {b.geral} (a "
                             f"{C.NOME_DA_CLASSE[C.CLASSE_GERAL]}); a perda é o que a geral "
                             f"tem fora de toda complementar")
    geral = leitura_geral.registros()
    return geral, perda_da_restricao(b, sigla, geral)


def casa_amostra(amostra, perda, sigla):
    """[(linha, registro da perda)] na ordem da amostra; linha sem par sai com DADOS."""
    pares, faltam = [], []
    for linha in amostra:
        reg = perda.get(linha.get("chave", ""))
        if reg is None:
            faltam.append(linha.get("chave", ""))
        else:
            pares.append((linha, reg))
    if faltam:
        raise DadosInvalidos(
            f"{len(faltam)} linha(s) da amostra sem par na perda (geral fora de toda complementar): "
            f"{', '.join(faltam[:5])}{' …' if len(faltam) > 5 else ''}. A amostra e as "
            f"exportações registradas não são do mesmo conjunto: refaça `sensibilidade "
            f"medir {sigla}` sobre as execuções correntes e reclassifique")
    return pares


def facetas_reconhecidas(b, sigla, pares):
    """({fid: {"elegivel": n, "nao": n}}, divergências). A divergência é o elegível que a
    classificação marca `true` em faceta não âncora: o pesquisador viu a faceta que o
    casamento local, com o vocabulário da base, não reconheceu."""
    vocab = carrega_facetas(b, [sigla])
    contagem = {f["id"]: {"elegivel": 0, "nao": 0} for f in b.d["facetas"]}
    divergencias = []
    for linha, reg in pares:
        fac = facetas_atingidas(reg, vocab, memo=getattr(b, "memo", None))
        e = elegivel(linha)
        for fid in fac:
            if fid in contagem:
                contagem[fid]["elegivel" if e else "nao"] += 1
        marcadas = sorted(fid for fid, v in (linha.get("facetas") or {}).items()
                          if v is True and fid not in b.ancoras and fid in contagem)
        if e and marcadas:
            divergencias.append((linha.get("chave", ""), marcadas,
                                 sorted(fac - {FACETA_EXCLUIDOS})))
    return contagem, divergencias


def relata_facetas(b, amostra, pares, contagem, divergencias):
    """Imprime o casamento local na amostra e as divergências."""
    elegiveis = sum(1 for x in amostra if elegivel(x))
    nao = len(amostra) - elegiveis
    print(f"\nCASAMENTO LOCAL NA AMOSTRA — {len(amostra)} registros ({elegiveis} elegíveis, "
          f"{nao} não elegíveis)")
    for f in b.d["facetas"]:
        c = contagem[f["id"]]
        papel = "âncora" if f["id"] in b.ancoras else "não âncora"
        print(f"  {f['id']} ({papel}): {c['elegivel']:>2} elegíveis, {c['nao']:>2} não "
              f"elegíveis")
    nao_ancora = [f["id"] for f in b.d["facetas"] if f["id"] not in b.ancoras]
    if divergencias:
        print(f"\n  DIVERGÊNCIA DO CASAMENTO LOCAL — {len(divergencias)} elegível(is) com "
              f"faceta não âncora `true` na classificação ({', '.join(nao_ancora)}):")
        for chave, marcadas, reconhecidas in divergencias:
            print(f"    {chave}: {', '.join(marcadas)} (reconhecidas pelo casamento local: "
                  f"{', '.join(reconhecidas) or 'nenhuma'})")
        print("  O pesquisador viu a faceta que o vocabulário da base não reconheceu: conferir "
              "à mão.")
    else:
        detalhe(f"\n  Nenhum elegível tem faceta não âncora `true` na classificação "
                f"({', '.join(nao_ancora)}).")


def palavras_chave(reg):
    """Palavras-chave do registro, separadas como o leitor as une."""
    return [x.strip() for x in (reg.get("palavras_chave") or "").split(";") if x.strip()]


def motivo_de_exclusao(t, nao_ancora, ancora):
    """Por que a palavra-chave normalizada `t` não é candidata, ou None se é.

    Exclui-se a que um termo de faceta não âncora reconhece (`search`) e a que um termo de
    âncora casa inteira (`fullmatch`, com as formas de número da base). A que só CONTÉM
    termo de âncora continua candidata: todo registro da perda já passa pelas âncoras, e
    isso não diz que as facetas não âncora cobrem o conceito."""
    reconhece = sorted({fid for fid, p in nao_ancora if p.search(t)})
    if reconhece:
        return f"reconhecida por {', '.join(reconhece)} (não âncora)"
    igual = sorted({fid for fid, p in ancora if p.fullmatch(t)})
    if igual:
        return f"igual a termo de {', '.join(igual)} (âncora)"
    return None


def formas_do_termo(termo, idiomas, excecoes):
    """O termo e as suas formas de número (regra regular ou exceção declarada) em cada
    idioma do protocolo, como `vocabulario_da_base` as gera para os termos da string. O
    idioma de uma palavra-chave não se conhece, e por isso se aplicam todos; o que a regra
    não decide (`curriculum`, terminação -s) não acrescenta forma."""
    saida = {termo}
    for i in idiomas:
        try:
            saida |= {f for f, _ in formas(termo, i, excecoes)}
        except Indecidivel:
            pass
    return saida


def agrupa_por_numero(termos, idiomas, excecoes):
    """{representante: formas} dos candidatos: a palavra-chave que é forma de número de
    outra candidata entra no grupo dela (`students` no de `student`). O representante é o
    membro que não é forma de outro; as formas do grupo, as de todos os membros."""
    termos = set(termos)
    formas_de = {t: {normaliza(f) for f in formas_do_termo(t, idiomas, excecoes)}
                 for t in termos}
    pai = {t: t for t in termos}

    def raiz(t):
        while pai[t] != t:
            t = pai[t]
        return t

    for t in sorted(termos):
        for f in formas_de[t] - {t}:
            if f in termos:
                a, c = raiz(t), raiz(f)
                if a != c:
                    pai[max(a, c)] = min(a, c)
    membros = {}
    for t in termos:
        membros.setdefault(raiz(t), set()).add(t)
    grupos = {}
    for grupo in membros.values():
        flexionados = {f for t in grupo for f in formas_de[t] - {t}}
        base = sorted(t for t in grupo if t not in flexionados) or sorted(grupo)
        grupos[base[0]] = set().union(*(formas_de[t] for t in grupo))
    return grupos


def presentes(formas_, textos):
    """As formas que casam em algum dos textos, em ordem: as que contribuíram para a
    contagem. A regra aplicada em idioma que não é o da palavra dá forma que não existe
    (`curriculuns`), que não casa em nada e não se relata. O padrão se compila uma vez por
    forma: compilá-lo dentro do laço de textos multiplica o custo pelo tamanho da perda."""
    saida = []
    for f in sorted(formas_):
        p = padrao(f)
        if any(p.search(x) for x in textos):
            saida.append(f)
    return saida


def candidatos(b, sigla, pares, perda):
    """([(termo, elegíveis, não elegíveis, acréscimo, formas)] na ordem do relato, número de
    elegíveis sem palavras-chave, {palavra-chave excluída: motivo}, número de palavras-chave
    candidatas antes do agrupamento). As palavras-chave que
    são forma de número uma da outra formam um candidato só, e o alcance se mede com
    `padrao` de cada forma sobre os trechos de `segmentos_do`."""
    vocab = {fid: f for fid, f in carrega_facetas(b, [sigla])[sigla].items()
             if fid != FACETA_EXCLUIDOS}
    nao_ancora = [(fid, p) for fid, f in vocab.items() if fid not in b.ancoras
                  for p in f["padroes"]]
    ancora = [(fid, p) for fid, f in vocab.items() if fid in b.ancoras
              for p in f["padroes"]]
    elegiveis = [(linha, reg, segmentos_do(reg)) for linha, reg in pares
                 if elegivel(linha)]
    nao_elegiveis = [(linha, reg, segmentos_do(reg)) for linha, reg in pares
                     if not elegivel(linha)]
    perdidos = [segmentos_do(reg) for reg in perda.values()]
    sem_palavras = sum(1 for _, reg, _ in elegiveis
                       if not (reg.get("palavras_chave") or "").strip())
    termos, excluidas = set(), {}
    for _, reg, _ in elegiveis:
        for kw in palavras_chave(reg):
            t = normaliza(kw)
            if not t or t in termos or t in excluidas:
                continue
            motivo = motivo_de_exclusao(t, nao_ancora, ancora)
            if motivo:
                excluidas[t] = motivo
            else:
                termos.add(t)
    grupos = agrupa_por_numero(termos, b.d["idiomas"], le_excecoes(b.ctx))
    # Os trechos em que as formas podem casar não mudam de candidato para candidato:
    # montá-los dentro do laço custa um percurso e uma alocação da perda inteira por grupo.
    textos = [t for _, _, ts in elegiveis + nao_elegiveis for t in ts]
    textos += [t for ts in perdidos for t in ts]
    linhas = []
    for t, todas in grupos.items():
        ps = [padrao(f) for f in sorted(todas)]
        el = sum(1 for _, _, trechos in elegiveis
                 if any(p.search(t) for p in ps for t in trechos))
        ne = sum(1 for _, _, trechos in nao_elegiveis
                 if any(p.search(t) for p in ps for t in trechos))
        acrescimo = sum(1 for trechos in perdidos
                        if any(p.search(t) for p in ps for t in trechos))
        linhas.append((t, el, ne, acrescimo, presentes(todas - {t}, textos)))
    linhas.sort(key=lambda x: (-x[1], x[3], x[0]))
    return linhas, sem_palavras, excluidas, len(termos)


def grava_candidatos(b, sigla, linhas):
    rel = b.config.saida("candidatos", base=sigla)
    buf = io.StringIO(newline="")
    w = csv.writer(buf, delimiter=";")
    w.writerow(["termo", "elegiveis", "nao_elegiveis", "acrescimo", "formas"])
    for t, el, ne, acrescimo, outras in linhas:
        w.writerow([t, el, ne, acrescimo, "; ".join(outras)])
    grava(rel, buf.getvalue(), encoding="utf-8-sig")
    return rel


def valida_termos(b, termos):
    """[(FCTn, termo)] conferidos: a faceta existe e não é âncora; o termo não é vazio."""
    nao_ancora = [f["id"] for f in b.d["facetas"] if f["id"] not in b.ancoras]
    facetas = [f["id"] for f in b.d["facetas"]]
    saida = []
    for fct, termo in termos:
        if fct not in facetas:
            raise Uso(f"faceta {fct!r} não existe; as facetas não âncora do protocolo são "
                      f"{', '.join(nao_ancora)}")
        if fct in b.ancoras:
            raise Uso(f"{fct} é âncora obrigatória: a perda está dentro das âncoras da "
                      f"geral, e ampliar âncora não se simula sobre ela. As facetas não "
                      f"âncora são {', '.join(nao_ancora)}")
        t = (termo or "").strip()
        if not t:
            raise Uso(f"--termo {fct}: termo vazio")
        saida.append((fct, t))
    return saida


def simula(b, termos, pares, perda, geral):
    """Relato da restrição ampliada: para cada termo e para o conjunto, os elegíveis e não
    elegíveis da amostra que passariam à restrição e os registros da perda acrescentados a ela."""
    elegiveis = [segmentos_do(reg) for linha, reg in pares if elegivel(linha)]
    nao_elegiveis = [segmentos_do(reg) for linha, reg in pares if not elegivel(linha)]
    perdidos = [segmentos_do(reg) for reg in perda.values()]
    total_exec = len({chave_dedup(r) for r in geral}) - len(perda)
    idiomas, excecoes = b.d["idiomas"], le_excecoes(b.ctx)
    todos = [t for ts in elegiveis + nao_elegiveis + perdidos for t in ts]
    itens = []
    for fct, t in termos:
        todas = formas_do_termo(t, idiomas, excecoes)
        itens.append((fct, t, presentes(todas - {t}, todos),
                      [padrao(f) for f in sorted(todas)]))

    def conta(padroes):
        el = sum(1 for trechos in elegiveis
                 if any(p.search(t) for p in padroes for t in trechos))
        ne = sum(1 for trechos in nao_elegiveis
                 if any(p.search(t) for p in padroes for t in trechos))
        acrescimo = sum(1 for trechos in perdidos
                        if any(p.search(t) for p in padroes for t in trechos))
        return el, ne, acrescimo

    print(f"\nSIMULAÇÃO DA RESTRIÇÃO AMPLIADA — as complementares com os termos acrescentados")
    print(f"  restrição atual: {total_exec} registros da {b.geral}; amostra: {len(elegiveis)} elegíveis, "
          f"{len(nao_elegiveis)} não elegíveis")
    for fct, t, outras, ps in itens:
        el, ne, acrescimo = conta(ps)
        com = f" (com {', '.join(repr(x) for x in outras)})" if outras else ""
        print(f"  {fct} + {t!r}{com}: {el}/{len(elegiveis)} elegíveis, "
              f"{ne}/{len(nao_elegiveis)} não elegíveis, +{acrescimo} registros "
              f"(total {total_exec + acrescimo})")
    el, ne, acrescimo = conta([p for *_, ps in itens for p in ps])
    print(f"  CONJUNTO: {el}/{len(elegiveis)} elegíveis, "
          f"{ne}/{len(nao_elegiveis)} não elegíveis, +{acrescimo} registros "
          f"(total {total_exec + acrescimo})")
    return el, acrescimo


def relata_limites(amostra):
    """Os limites do cálculo: casamento local, amostra e remissão à fidelidade."""
    print("\nLIMITES DO RELATO")
    print("  Os números vêm do casamento local, que aproxima a base: não reproduz "
          "proximidade, campo nem lematização além do vocabulário da base.")
    print(f"  A fração de elegíveis é medida na amostra de {len(amostra)} registros, não no "
          f"conjunto da perda; o acréscimo é contado no conjunto inteiro da perda.")
    print("  O alcance de cada candidato e de cada termo simulado inclui as formas de número "
          "da regra regular dos idiomas do protocolo e das exceções declaradas, e o relato "
          "mostra as que casaram em algum registro. A forma que a regra não decide (ex.: "
          "-um, -s) fica de fora até haver exceção, e as duas palavras-chave continuam "
          "candidatas separadas (`curriculum` e `curricula`).")
    print("  A medida da aproximação é `python3 -m rsl indicadores medir --fidelidade`.")


def _prepara(b, base, termos=()):
    """(sigla, termos, amostra, geral, perda, pares): a base conferida, os termos
    validados, a amostra casada com a perda. As defasagens da leitura são relatadas e o
    comando prossegue com o que há (D4); nada é gravado."""
    _, sigla = b.exige_bd(base)
    termos = valida_termos(b, termos) if termos else ()
    leitura_geral = b.registro.leitura(sigla, b.geral)
    relata_defasagens(une_defasagens([leitura_geral]))
    amostra = le_amostra(b, sigla)
    geral, perda = leitura_da_perda(b, sigla, leitura_geral)
    pares = casa_amostra(amostra, perda, sigla)
    return sigla, termos, amostra, geral, perda, pares


def _decisao():
    print("\n  A escolha dos termos, a validação terminológica e a emenda são decisão do "
          "pesquisador; este comando não altera string, protocolo nem fonte.")


def diagnostica(b, base):
    """`indicadores diagnosticar --sensibilidade`: facetas reconhecidas, termos candidatos (gravados em
    `[saidas] candidatos`) e palavras-chave excluídas."""
    sigla, _, amostra, _, perda, pares = _prepara(b, base)
    contagem, divergencias = facetas_reconhecidas(b, sigla, pares)
    relata_facetas(b, amostra, pares, contagem, divergencias)
    linhas, sem_palavras, excluidas, n_palavras = candidatos(b, sigla, pares, perda)
    print(f"\nTERMOS CANDIDATOS — {len(linhas)} candidato(s), de {n_palavras} palavras-chave "
          f"de elegíveis novas para as facetas não âncora (as formas de número de uma mesma "
          f"palavra formam um candidato só)")
    if sem_palavras:
        print(f"  {sem_palavras} elegível(is) sem palavras-chave na exportação: não "
              f"contribuem candidatos.")
    for t, el, ne, acrescimo, outras in linhas[:40]:
        com = f"  (com {', '.join(outras)})" if outras else ""
        print(f"  {t:<40} {el:>2} elegíveis  {ne:>2} não elegíveis  +{acrescimo} "
              f"registros{com}")
    if len(linhas) > 40:
        print(f"  … e mais {len(linhas) - 40}; o arquivo traz todos.")
    rel = grava_candidatos(b, sigla, linhas)
    print(f"  Candidatos em {relativo(rel)}.")
    print(f"\nPALAVRAS-CHAVE EXCLUÍDAS — {len(excluidas)} (reconhecidas por faceta não "
          f"âncora, ou iguais a termo de âncora; a que só contém termo de âncora é candidata)")
    for t in sorted(excluidas):
        print(f"  {t:<40} {excluidas[t]}")
    relata_limites(amostra)
    _decisao()
    registra_resumo(f"gerado e gravado: análise da sensibilidade de {sigla}; "
                    f"{len(linhas)} candidato(s), {len(excluidas)} palavra(s)-chave "
                    f"excluída(s), {len(divergencias)} divergência(s) do casamento local; "
                    f"candidatos em {relativo(rel)}")
    return Saida.OK


SEM_TERMO = ("`indicadores simular --sensibilidade` exige ao menos um `--termo FCTn TERMO`; a análise da "
             "perda (facetas reconhecidas e termos candidatos) é de `python3 -m rsl "
             "indicadores diagnosticar --sensibilidade --base BASE`")


def simula_base(b, base, termos):
    """`indicadores simular --sensibilidade`: só a restrição ampliada pelos termos, sem gravar."""
    if not termos:
        raise Uso(SEM_TERMO)
    _, termos, amostra, geral, perda, pares = _prepara(b, base, termos)
    el, acrescimo = simula(b, termos, pares, perda, geral)
    relata_limites(amostra)
    _decisao()
    elegiveis = sum(1 for linha, _ in pares if elegivel(linha))
    registra_resumo(f"medido: simulação da restrição ampliada em {base} com "
                    f"{len(termos)} termo(s); CONJUNTO: {el}/{elegiveis} elegíveis, "
                    f"+{acrescimo} registros; nada foi gravado")
    return Saida.OK


def cmd_diagnosticar(ctx, a):
    b = Busca(ctx, force=getattr(a, "rebaixar", False))
    codigo = diagnostica(b, a.base)
    relata_status(ctx)
    status = resumo_status(ctx)
    if status:
        registra_resumo(status)
    return codigo


def cmd_simular(ctx, a):
    # Sem termo, USO antes de qualquer leitura: nem a conferência das cópias roda.
    if not getattr(a, "termo", None):
        raise Uso(SEM_TERMO)
    b = Busca(ctx, force=getattr(a, "rebaixar", False))
    codigo = simula_base(b, a.base, a.termo)
    relata_status(ctx)
    status = resumo_status(ctx)
    if status:
        registra_resumo(status)
    return codigo

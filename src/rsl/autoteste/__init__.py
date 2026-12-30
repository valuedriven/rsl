"""Autoteste: prova que cada conferência reprova o defeito que lhe cabe, com o código esperado.

Cada defeito é injetado numa cópia em memória — do protocolo, da fonte de um procedimento,
da configuração ou do arquivo de sementes — gerada a partir da estrutura lida do documento
corrente (a última semente lida, a primeira base da tabela, a linha da expressão executada),
não de literais do texto vigente. Defeito não detectado, detectado por outro
motivo ou com outro código faz o autoteste falhar; mutação que não se aplica também.

Grupos executados numa só chamada, cada um com a sua contagem: defeitos injetados no
protocolo, precedência, configuração, arquivo de sementes, leitura estrutural que aprova,
sincronização das sementes com o Zotero, planejamento da validação, cliente TemaTres,
precedência e rede, linha esperada pelo aceite do ReT, registro por termo, sincronia e congelamento, comandos `validar` e `buscar` do controle
terminológico, padronização e outros idiomas, marcador "sem equivalente", trava da etapa 1,
conferência da versão, arquivos alimentados, cobertura por base, fonte do
procedimento, citação de semente pelo DOI, geração dos procedimentos, sondagens, consulta de
sondagem por referência, restrição às sementes, flexão dos termos,
composição da derivação, recuperação das sementes sobre o conjunto, pré-filtro do
casamento por termo, casamento local pelos termos da base,
corpus da derivação, anatomia da perda, análise da sensibilidade, geração das strings, gramática do protocolo, arquivos do protocolo,
catálogo de apoio e contagem dos casos não executados.

Sem os arquivos alimentados, os casos que dependem deles não rodam: o resultado é PARCIAL,
nunca OK.
"""

import contextlib
import io
import os
import pathlib
import signal
import sys
import time
import traceback

from ..coerencia import conferir
from ..config import DENTRO_DE_TEMPORARIOS
from ..erros import ErroRSL
from ..saida import (Saida, LIMITE_RESUMO, em_resumo, registra_acao, registra_resumo,
                     reprova)
from .. import adaptadores as A


class Grupo:
    """Contagem e relato dos casos de um grupo.

    `ok` não imprime: o aprovado fica guardado e o relator só o mostra com `--detalhado`.
    `falha` e `nao_executa` imprimem na saída do grupo, que só vai à tela com `--verbose`;
    o texto de cada falha fica também guardado, para o relato padrão trazê-lo sob o grupo."""

    def __init__(self, nome, chave=None):
        self.nome = nome
        self.chave = chave
        self.falhas = 0
        self.n = 0
        self.nao_executados = 0
        self.blocos_pulados = 0
        self.motivos = []
        self.aprovados = []
        self.textos_falha = []
        self.segundos = 0.0

    def ok(self, texto):
        self.n += 1
        self.aprovados.append(texto)

    def falha(self, texto):
        self.n += 1
        self.falhas += 1
        self.textos_falha.append(texto)
        print(f"  [FALHA] {texto}")

    def testa(self, nome, condicao, detalhe=""):
        if condicao:
            self.ok(nome)
        else:
            # O detalhe sai como texto, seja qual for o tipo: a falha nunca vira exceção.
            self.falha(f"{nome}{' — ' + str(detalhe) if detalhe else ''}")

    def nao_executa(self, motivo, *, quantos=None):
        """Casos que não rodam, com o motivo.

        Com `quantos`, os casos são contados: um caso trocado pelo aviso (1), ou um número
        calculado dos dados. Sem `quantos`, o restante do bloco não roda e não se conta: um
        número escrito à mão ao lado de um retorno antecipado desatualiza a cada caso novo
        do bloco, e o relato diria menos do que deixou de provar."""
        if not isinstance(motivo, str):
            raise TypeError(f"nao_executa: o motivo é texto, não {motivo!r}; o número de "
                            f"casos, quando se conta, vai em `quantos=`")
        self.motivos.append(motivo)
        if quantos is None:
            self.blocos_pulados += 1
            print(f"  [--] restante do bloco NÃO executado: {motivo}")
        else:
            self.nao_executados += quantos
            print(f"  [--] {quantos} caso(s) NÃO executado(s): {motivo}")

    @property
    def pulou(self):
        return bool(self.nao_executados or self.blocos_pulados)

    def espera(self, nome, mutante, original, executa, codigo, trecho=None):
        """Executa `executa(mutante)` e exige o `codigo` com uma mensagem que contenha
        `trecho` (texto ou tupla de textos, todos exigidos)."""
        if mutante is None or mutante == original:
            self.falha(f"mutação não aplicada: {nome}")
            return
        cod, mensagens = resultado(lambda: executa(mutante))
        trechos = (trecho,) if isinstance(trecho, str) else tuple(trecho or ())
        faltam = [x for x in trechos if not any(x in m for m in mensagens)]
        achados = [m for m in mensagens if any(x in m for x in trechos)] or mensagens
        if cod != codigo:
            self.falha(f"{nome}: código {cod.name}, esperado {Saida(codigo).name} — "
                       f"{mensagens[:1]}")
        elif faltam:
            self.falha(f"não reprovou pelo motivo esperado ({faltam}): {nome} — "
                       f"{mensagens[:1]}")
        else:
            self.ok(f"reprovou ({cod.name}): {nome} — {achados[0][:88] if achados else ''}")


def temporarios_em(dado, pasta, **nomes):
    """Aponta, na configuração `dado` (já copiada), a pasta de `[temporarios] pasta` e cada
    cache que tem de ficar dentro dela para `pasta`, mantendo o nome atual de cada um, ou o
    nome dado em `nomes` (chave → nome); as saídas regeneráveis vão para `pasta/saidas`.
    Devolve `dado`. A configuração reprova cache ou saída fora da pasta de temporários: o
    caso que grava num diretório temporário move as três juntas. As pastas das entidades
    versionadas não mudam; para movê-las, `entidade_em`."""
    pasta = pathlib.Path(pasta)
    dado["temporarios"]["pasta"] = str(pasta)
    for chave in DENTRO_DE_TEMPORARIOS:
        nome = nomes.get(chave, pathlib.Path(dado["temporarios"][chave]).name)
        dado["temporarios"][chave] = str(pasta / nome)
    dado["saidas"]["pasta"] = str(pasta / "saidas")
    return dado


def entidade_em(dado, entidade, pasta):
    """Aponta, na configuração `dado` (já copiada), a pasta da entidade (`protocolo`, `gestao` ou
    `execucao`) e cada chave de caminho dela para `pasta`, mantendo o caminho de cada chave
    relativo à pasta antiga: a pasta é fechada, e a chave que sai dela reprova. A chave que o caso já pôs fora da pasta antiga fica onde está. Devolve `dado`."""
    pasta = pathlib.Path(pasta)
    antiga = pathlib.PurePosixPath(dado[entidade]["pasta"])

    def move(secao):
        for chave, valor in list(secao.items()):
            if isinstance(valor, dict):
                move(valor)
            elif isinstance(valor, str) and chave != "pasta":
                try:
                    secao[chave] = str(pasta / pathlib.PurePosixPath(valor).relative_to(antiga))
                except ValueError:
                    pass        # já movida para fora da pasta (diretório temporário do caso)
    move(dado[entidade])
    dado[entidade]["pasta"] = str(pasta)
    return dado


def copia_da_entidade(dado, entidade, pasta):
    """Copia a pasta da entidade para `pasta` (a que se cria) e aponta, em `dado`, a pasta e cada
    chave dela para a cópia: o caso grava na cópia, e o projeto não é tocado. Devolve `dado`."""
    import shutil                                                   # noqa: PLC0415
    from ..config import RAIZ                                       # noqa: PLC0415
    shutil.copytree(RAIZ / dado[entidade]["pasta"], pasta, dirs_exist_ok=True)
    return entidade_em(dado, entidade, pasta)


def resultado(funcao):
    """(código, mensagens) de uma conferência ou leitura: o Resultado devolvido, ou a
    exceção tipada levantada."""
    try:
        r = funcao()
    except ErroRSL as e:
        return Saida(e.codigo), [str(e)]
    if isinstance(r, list):
        return getattr(r, "codigo", Saida.REPROVADO if r else Saida.OK), [str(x) for x in r]
    if isinstance(r, int):
        return Saida(r), []
    return Saida.OK, []


def ident(identificador, n):
    """Identificador da fixture, montado pelo prefixo da gramática: a fixture não grava o
    identificador da composição real."""
    return f"{identificador.prefixo}{n}"


def acoes_de(funcao):
    """(código, texto, ações) de `funcao` dentro de um coletor, como no ponto de entrada:
    a exceção `Reprovado` é relatada ao ser capturada."""
    from ..erros import Reprovado                                    # noqa: PLC0415
    from ..saida import acoes as do_coletor, em_acoes                # noqa: PLC0415
    out = io.StringIO()
    texto = ""
    with em_acoes():
        try:
            with contextlib.redirect_stdout(out):
                r = funcao()
            codigo = Saida(r) if isinstance(r, (int, Saida)) else getattr(r, "codigo",
                                                                           Saida.OK)
        except ErroRSL as e:
            if isinstance(e, Reprovado):
                e.relata()
            codigo = Saida(e.codigo)
            texto = str(e)
        return codigo, out.getvalue() + texto, do_coletor()


# As `[[palavras]]` do arquivo de termos da base do autoteste: contagem de palavra principal,
# que não é decisão sobre termo e sem a qual a flexão do quadro ficaria indecidível. Fixadas
# por `_executa`; `escreve` as acrescenta a todo registro de ensaio.
_PALAVRAS = [""]


def escreve(tabelas, atuais=None):
    """O texto (`registro.Textos`) do arquivo de termos para `tabelas`, com todos os campos de
    cada tabela (consulta, decisão e contagem) e as `[[palavras]]` do arquivo de termos de `atuais`, ou,
    sem ele, as da base do autoteste. É o `registro.escreve` do ensaio: este preserva o texto
    atual do arquivo de termos e não regrava a decisão que o caso altera."""
    from ..termos import registro as R                              # noqa: PLC0415
    cru = R.escreve(tabelas)
    if atuais is not None and atuais.termos is not None:
        palavras = "".join(b for tp, b in R._blocos_do_texto(atuais.termos)[1]
                           if tp == "palavras")
    else:
        palavras = _PALAVRAS[0]
    termos = cru.termos.rstrip("\n") + "\n" + ("\n" + palavras if palavras else "")
    return R.Textos(termos)


def registro_coerente(d, extras=(), atuais=None, caminhos=None):
    """Texto de um registro da validação sincronizado com o quadro de `d` e coerente com a
    classificação corrente e com a validação completa: termo em "Descritores
    correspondentes" com `aceite_ReT = true` + `descritor`, em "Termos sinônimos ou
    relacionados" com `true` + `sinônimo`, os demais consultados sem sugestões, com `true`.
    `extras`: [(faceta, idioma, termo, linha interna)] acrescentados ao quadro numa cópia. É
    a base do autoteste: o registro real é conferido por `documentos validar`, e os aceites
    ainda não dados não impedem o autoteste de provar as conferências. Pela mesma razão, o
    termo com proposta de padronização no quadro corrente traz `recusa_padronizacao`: a
    proposta real é listada por `termos validar`, e não trava o `--gravar` dos casos que
    provam a etapa 2; os casos da padronização partem de termos sem proposta. `atuais`
    (`registro.Textos`) e `caminhos`: o arquivo de termos corrente, de que o registro sintético
    conserva as decisões de contagem (`contagem`, `formas`, `origem` e as `[[palavras]]`), que
    não são resultado de consulta e sem as quais a flexão do quadro ficaria indecidível."""
    from ..dominio.controle_terminologico import R_DESCRITORES, R_RELACIONADOS  # noqa: PLC0415
    from ..termos import registro as R                              # noqa: PLC0415
    rec = {R_DESCRITORES.interno: R.REC_DESCRITOR,
           R_RELACIONADOS.interno: R.REC_SINONIMO}
    linha_de = {}
    for f in d["tabelas"]:
        for i in d["idiomas"]:
            for c, termos in f["linhas"][i].items():
                for x in termos:
                    linha_de.setdefault(R.chave(f["id"], i, x), c)
    from ..termos import padronizacao as P                          # noqa: PLC0415
    # Só o que o arquivo de termos tem de contagem e de nota (`CAMPOS_TERMOS`): a consulta e a
    # decisão reais não entram no registro sintético, que as monta abaixo.
    lidas = [{c: t[c] for c in R.CAMPOS_ID + R.CAMPOS_TERMOS if c in t}
             for t in (R.le(atuais, caminhos) if atuais is not None else [])]
    tabelas = R.sincroniza(d, lidas)
    com_proposta = {R.chave(x["fid"], x["idioma"], x["termo"])
                    for x in P.achados(d, {}) if x["termo"]}
    for fid, idioma, termo, c in extras:
        tabelas.append({"faceta": fid, "idioma": idioma, "termo_informado": termo})
        linha_de[R.chave(fid, idioma, termo)] = c
    from ..dominio.termos import FACETA_EXCLUIDOS                   # noqa: PLC0415
    # O termo excluído não é consultado nem padronizado: o esquema dele (`CAMPOS_EXCLUIDOS`)
    # não admite os campos da consulta e da decisão, que por isso não se sintetizam nele.
    consultaveis = [t for t in tabelas if t["faceta"] != FACETA_EXCLUIDOS]
    for t in consultaveis:
        if R.chave_de(t) in com_proposta:
            t["recusa_padronizacao"] = "autoteste: proposta do quadro corrente"
    for t in consultaveis:
        r = rec.get(linha_de.get(R.chave_de(t)))
        t.update({"consultado_em": "2026-01-01T00:00:00-03:00",
                  "origem_da_consulta": R.ORIGEM_AUTOMATICA, "aceite_ReT": True,
                  "termos_localizados": [R.sugerido(t["termo_informado"], "autoteste")] if r
                  else [R.SEM_SUGESTOES]})
        if r:
            t["classificacao_recomendada"] = r
    return escreve(tabelas, atuais)


def grupos():
    from . import (adaptadores, arquivos, arquivos_protocolo, gravadores_protocolo,
                   atualizacao, avaliacao,
                   busca, cache, catalogo, configuracao, corpus,
                   dados, derivado, direcao, dominio_do_protocolo, entidades, garantia_leitura,
                   geracao, gramatica,
                   indicadores, independencia, interface, lote,
                   nomes_antigos, plano_legivel, procedimentos, protocolo, protocolo_legivel,
                   sementes, sincronizacao,
                   rede, registros, validacao,
                   versao, zotero)
    return [
        ("defeitos injetados no protocolo", "protocolo", protocolo.mutacoes),
        ("validação por componente do protocolo", "protocolo",
         protocolo.validacao_por_componente),
        ("precedência", "protocolo", protocolo.precedencia),
        ("parâmetro fora do domínio recusado", "protocolo", protocolo.parametro_fora_do_dominio),
        ("configuração", "configuracao", configuracao.casos),
        ("caminho literal fora do config.toml", "configuracao", entidades.caminho_literal),
        ("dessincronia do quadro e do arquivo de termos", "validacao", entidades.dessincronia),
        ("equivale entre idiomas", "validacao", entidades.equivale),
        ("reducao e subconjuntos no termo", "validacao", entidades.escolha_por_base),
        ("forma radical derivada e subconjuntos do arquivo de termos", "procedimentos",
         entidades.forma_radical_derivada),
        ("gravação do arquivo de termos", "validacao", entidades.gravacao_dos_termos),
        ("arquivo de sementes", "sementes", sementes.casos),
        ("junção com a cópia do Zotero", "sementes", sementes.juncao),
        ("regra do et al.", "sementes", sementes.et_al),
        ("ensaio seco por campo", "sementes", sementes.ensaio),
        ("Zotero e OpenAlex, com servidor simulado", "zotero", zotero.casos),
        ("leitura das sementes: viva e instantâneo", "zotero",
         zotero.leitura_das_sementes),
        ("campos opcionais do marcador da cópia", "zotero",
         zotero.verificacao_do_marcador),
        ("instantâneo das sementes renovado no modo cache", "sementes",
         busca.instantaneo_renovado_em_cache),
        ("sincronização das sementes, com servidor simulado", "sementes",
         sincronizacao.casos),
        ("leitura estrutural que aprova", "protocolo", protocolo.estrutural),
        ("termos excluídos no controle terminológico", "protocolo", protocolo.excluidos),
        ("STRX e exclusão nas expressões", "protocolo", protocolo.strx_e_exclusao),
        ("planejamento da validação", "validacao", validacao.casos),
        ("cliente TemaTres, precedência e rede", "validacao", validacao.cliente),
        ("linha esperada pelo aceite do ReT", "validacao", validacao.classificacao),
        ("conferência estrutural do QT", "validacao", validacao.estruturais),
        ("orientação dos achados", "validacao", validacao.orientacao),
        ("forma textual dos blocos de achados", "validacao", validacao.forma_dos_blocos),
        ("relato da classificação nos dois comandos", "validacao",
         validacao.relato_da_classificacao),
        ("registro por termo, sincronia e congelamento", "validacao", validacao.registros),
        ("comandos validar e buscar do controle terminológico", "validacao",
         validacao.comando),
        ("`termos validar --sem-consulta` sem rede", "validacao",
         validacao.sem_consulta),
        ("manifesto da consulta manual e origem", "validacao", validacao.manifesto),
        ("edição do quadro pelo --gravar", "validacao", validacao.edicao),
        ("padronização e outros idiomas", "validacao", validacao.fases),
        ("aplicação e recusa da padronização", "validacao", validacao.padronizacao_aplicada),
        ("termos excluídos no arquivo, na listagem e na padronização", "validacao",
         validacao.excluidos),
        ("marcador sem equivalente na leitura", "versao", versao.marcador),
        ("trava da etapa 1 do --gravar", "versao", versao.trava),
        ("conferência efêmera da versão (`versoes validar`)", "versao", versao.versao),
        ("listagem por termo e busca separada", "versao", versao.relatorio),
        ("conferências dos arquivos alimentados", "dados", dados.casos),
        ("contagens do fluxograma PRISMA", "corpus", corpus.casos),
        ("geração das strings", "geracao", geracao.casos),
        ("engine de derivação", "geracao", geracao.engine),
        ("STR de exclusão e exclusão nas expressões", "geracao", geracao.strx),
        ("cobertura por base, sobre a fonte", "derivado", derivado.casos),
        ("fonte do procedimento de busca", "procedimentos", procedimentos.fonte),
        ("citação de semente pelo DOI na fonte", "procedimentos",
         procedimentos.citacao_por_doi),
        ("geração dos procedimentos", "procedimentos", procedimentos.geracao),
        ("resumo da diferença no ensaio", "procedimentos",
         procedimentos.diferenca_do_ensaio),
        ("variantes previstas na §6", "procedimentos", procedimentos.variantes_geradas),
        ("sondagens por base", "procedimentos", procedimentos.sondagens),
        ("leitura calculada das sondagens", "lote", lote.leitura_calculada),
        ("folha de sessão e registro em lote das sondagens", "lote", lote.sondagens_em_lote),
        ("consulta de sondagem por referência", "procedimentos", procedimentos.referencias),
        ("restrição às sementes", "procedimentos", procedimentos.restricao_as_sementes),
        ("flexão dos termos", "procedimentos", procedimentos.flexao),
        ("prova da composição da derivação", "busca", busca.composicao),
        ("recuperação das sementes sobre o conjunto", "busca", busca.recuperacao),
        ("pré-filtro do casamento por termo", "busca", busca.pre_filtro_do_padrao),
        ("casamento local pelos termos da base", "busca", busca.casamento),
        ("corpus da derivação é a executada", "busca", busca.corpus),
        ("fidelidade entre bases no registro comum", "busca",
         busca.fidelidade_entre_bases),
        ("ações da derivação gravam só a sua saída", "busca", busca.acoes_da_derivacao),
        ("recorte local na leitura das exportações", "busca", busca.recorte_local),
        ("anatomia da perda", "busca", busca.anatomia),
        ("análise da sensibilidade", "busca", busca.sensibilidade_analise),
        ("indicadores da busca", "indicadores", indicadores.casos),
        ("exportação do cache, sem consultar o Zotero", "busca",
         busca.exportacao_do_cache),
        ("leitura RIS do original e da reexportação do Zotero", "busca", busca.leitor_ris),
        ("leitura MEDLINE (.nbib) do ERIC", "busca", busca.leitor_nbib),
        ("identificador da execução", "busca", busca.identificador),
        ("plano de duplicatas", "busca", busca.plano_de_duplicatas),
        ("registro, importação e deduplicação", "busca", busca.registro_e_dedup),
        ("registro das execuções em TOML", "busca", busca.registro_em_toml),
        ("registro das execuções como módulo", "busca", busca.registro_como_modulo),
        ("gravação no registro da base afetada", "busca", busca.registro_por_base),
        ("versão ativa, estado e `execucoes versoes`", "busca",
         busca.versoes_das_execucoes),
        ("lotes de uma consulta coerentes no registro", "busca",
         busca.lotes_de_uma_consulta),
        ("conferência das cópias das execuções", "busca", busca.copias_conferidas),
        ("modo cache nas cópias de execução", "busca", busca.modo_cache_das_execucoes),
        ("recuperação com a cópia das sementes renovada", "busca",
         busca.recuperacao_com_copia_renovada),
        ("recuperação na execução mais recente da geral", "busca",
         busca.recuperacao_na_geral),
        ("importação por manifesto, com servidor simulado", "busca",
         busca.importacao_por_manifesto),
        ("importação da execução de retorno zero", "busca", busca.importacao_sem_registros),
        ("leitura da execução de retorno zero", "busca", busca.leitura_sem_registros),
        ("deduplicação e reobtenção da execução de retorno zero", "busca",
         busca.dedup_e_obtencao_sem_registros),
        ("importação recusa STR e procedimento defasados", "busca",
         busca.defasagem_na_importacao),
        ("leitura da cadeia e defasagem registrada", "busca", busca.leitura_da_cadeia),
        ("garantia por construção: execuções só pela `Leitura`", "busca",
         garantia_leitura.casos),
        ("dono do registro das execuções: caminhos e predicado da vazia", "busca",
         registros.casos),
        ("ponto único dos caches locais: fora de `cache.py`", "configuracao", cache.casos),
        ("independência do estado local do projeto: leitura do instantâneo, do cache e do "
         "registro", "configuracao", independencia.casos),
        ("direção das dependências: `termos` não importa `coerencia`", "validacao",
         direcao.casos),
        *((f"gramática do protocolo: TOML da estratégia, parte {k + 1}", "gramatica", f)
          for k, f in enumerate(gramatica.casos_toml_estrategia)),
        ("gramática do protocolo: TOML dos termos", "gramatica", gramatica.casos_toml_termos),
        ("gramática do protocolo: TOML das sondagens", "gramatica",
         gramatica.casos_toml_sondagens),
        ("gramática do protocolo: avaliação", "gramatica", gramatica.casos_avaliacao),
        ("gramática do protocolo: corpus", "gramatica", gramatica.casos_corpus),
        ("gramática do protocolo: demais elementos", "gramatica", gramatica.casos_genericos),
        ("gramática do protocolo: contrato de `gramatica mostrar`", "gramatica",
         gramatica.casos_contrato),
        ("arquivos do protocolo: elementos e conferências", "arquivos-do-protocolo",
         arquivos_protocolo.casos),
        ("gravadores sobre os arquivos do protocolo", "arquivos-do-protocolo",
         gravadores_protocolo.casos),
        ("protocolo legível gerado dos arquivos", "protocolo-legivel", protocolo_legivel.casos),
        ("plano legível gerado do modelo e das fontes", "plano-legivel", plano_legivel.casos),
        ("rubrica e grafo da avaliação", "avaliacao", avaliacao.casos),
        ("índice e cobertura da avaliação", "avaliacao", avaliacao.indice),
        ("cascata e impacto", "avaliacao", avaliacao.cascata),
        ("ações corretivas da avaliação", "avaliacao", avaliacao.acoes_corretivas),
        ("atribuição da reprovação na cascata", "atualizacao", atualizacao.atribuicao),
        ("comando de regeneração das arestas", "atualizacao", atualizacao.comando_da_aresta),
        ("atualização das saídas defasadas", "atualizacao", atualizacao.atualizar),
        ("defasagem das métricas", "avaliacao", avaliacao.defasagem),
        ("contrato de --json", "avaliacao", avaliacao.cli_json),
        ("retrato datado do dossiê", "avaliacao", avaliacao.retrato),
        ("panorama e degradação", "avaliacao", avaliacao.panorama),
        ("validação agregada e relato orientado ao conserto", "avaliacao",
         avaliacao.validacao_agregada),
        ("panorama: resumo e falhas", "atualizacao", atualizacao.panorama_resumo_falhas),
        ("catálogo de apoio", "catalogo", catalogo.casos),
        ("mensagem da recusa de uso", "nomes-antigos", nomes_antigos.mensagens_de_uso),
        ("nenhum id concreto nem papel antigo literal", "nomes-antigos",
         nomes_antigos.sem_nome_antigo),
        ("nenhum id concreto em skill, spec, delta nem config", "nomes-antigos",
         nomes_antigos.sem_nome_antigo_em_texto),
        ("garantia por construção da interface de comando", "interface", interface.casos),
        ("acesso à rede só em `integracoes/`", "interface", rede.casos),
        ("só a interface do pacote de adaptadores é importada de fora", "interface",
         adaptadores.casos),
        ("garantia por construção do pacote de arquivos", "interface", arquivos.casos),
        ("garantia por construção do domínio do protocolo", "interface",
         dominio_do_protocolo.casos),
        ("contagem dos casos não executados", "contagem", contagem),
        ("execução dos grupos em processos isolados", "contagem", execucao_isolada),
    ]


def lastro_sintetico(ctx):
    """(contexto, {sigla: [id de sondagem]}) com lastro sintético: para cada base bloqueada por
    capacidade usada sem lastro, um resultado sintético, em memória, da primeira leitura de
    medição de cada sondagem que a sustentaria, e o procedimento dela gerado em memória.
    Decisão do pesquisador (2026-12-01), como o registro da validação sintético: a base
    bloqueada não impede a prova das conferências, e `documentos validar` continua a
    reprová-la no documento real. O caso do bloqueio retira o lastro para prová-lo."""
    from ..erros import ProtocoloInvalido, Reprovado                # noqa: PLC0415
    from ..adaptadores import le_fonte                                    # noqa: PLC0415
    from ..adaptadores import Composicao, gera_base               # noqa: PLC0415
    from .fontes import com_fonte, fonte_de, resultado_sintetico    # noqa: PLC0415
    d = ctx.protocolo()
    sinteticas = {}
    for b in d["bases"]:
        sigla = b["sigla"]
        try:
            comp = Composicao(ctx, d, le_fonte(ctx, d, sigla), lastro=False)
        except (ProtocoloInvalido, Reprovado):
            continue
        sds = sorted({sd for *_, sd in comp.sem_lastro if sd})
        if not sds:
            continue
        dado = fonte_de(ctx, d, sigla)
        roteiro = {s["id"]: s for s in dado.get("sondagens", [])}
        resultados = list(dado.get(A.TABELA_RESULTADOS, []))
        for sd in sds:
            k = next((i for i, x in enumerate(roteiro[sd]["leituras"], 1)
                      if x["estado"] == A.SITUACAO_MEDICAO), None)
            if k is None:
                continue
            resultados = [r for r in resultados if r.get("sondagem") != sd]
            resultados.append(resultado_sintetico(roteiro[sd], k, "2026-01-01T00:00"))
        dado[A.TABELA_RESULTADOS] = resultados
        ctx = com_fonte(ctx, sigla, dado)
        sinteticas[sigla] = sds
    for sigla in sinteticas:
        try:
            _, _, texto = gera_base(ctx, d, sigla)
        except (ProtocoloInvalido, Reprovado):
            continue
        ctx = ctx.com_procedimentos({sigla: texto})
    return ctx, sinteticas


def cmd_autoteste(ctx, a=None):
    from ..contexto import Contexto                                 # noqa: PLC0415
    from ..integracoes.memoria import integracoes_do_autoteste       # noqa: PLC0415
    # O contexto do autoteste nasce com as integrações em memória, que recusam a rede real:
    # nenhum caso consulta fonte externa a não ser que entregue o adapter que a simula.
    # Os cenários não acessam a rede: cópias de contexto criadas sem opção explícita leem o
    # instantâneo em memória do arquivo, como antes da leitura viva. A leitura viva é provada
    # pelos cenários que passam `copia=False` e o cliente simulado.
    padrao = Contexto.copia_padrao
    # O valor bruto da classe: lido pelo atributo, o `staticmethod` já viria como função e,
    # restaurado sem o descritor, seria ligado ao contexto na chamada seguinte.
    integracoes = Contexto.__dict__.get("integracoes_padrao")
    Contexto.copia_padrao = True
    Contexto.integracoes_padrao = staticmethod(integracoes_do_autoteste)
    try:
        if getattr(a, "json", False):
            import contextlib                                                # noqa: PLC0415
            import io                                                        # noqa: PLC0415
            from ..saida import imprime_json                                 # noqa: PLC0415
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                codigo = _executa(ctx, a)
            # Fora do redirecionamento: o stdout corrente é o do `em_json` (o stderr), e o
            # documento vai ao destino reservado.
            imprime_json({"saida": buf.getvalue().splitlines(), "codigo": int(codigo)})
            return codigo
        return _executa(ctx, a)
    finally:
        Contexto.copia_padrao = padrao
        Contexto.integracoes_padrao = integracoes


def _acoes_das_falhas(feitos):
    """As ações corretivas do autoteste reprovado: repetir só a chave de cada grupo que
    falhou, com `--detalhado`, ou o autoteste inteiro quando o grupo não tem chave."""
    acoes = []
    for g in feitos:
        if not g.falhas:
            continue
        if g.chave:
            acoes.append(f"corrigir os casos que falharam na chave `{g.chave}` e repetir "
                         f"`python3 -m rsl projeto validar --autoteste --grupo {g.chave} "
                         f"--detalhado`")
        else:
            acoes.append("corrigir os casos que falharam e repetir "
                         "`python3 -m rsl projeto validar --autoteste --detalhado`")
    return list(dict.fromkeys(acoes))


def seleciona(lista, chave=None):
    """(selecionados, fora) de `--grupo`: os grupos da chave `chave` e quantos ficaram fora;
    sem `chave`, todos e nenhum fora. Chave inexistente devolve `(None, 0)`."""
    if chave is None:
        return list(lista), 0
    escolhidos = [t for t in lista if t[1] == chave]
    if not escolhidos:
        return None, 0
    return escolhidos, len(lista) - len(escolhidos)


def _situacao(g):
    """Resultado de um grupo numa palavra: FALHA, PARCIAL (casos não executados) ou OK."""
    return "FALHA" if g.falhas else ("PARCIAL" if g.pulou else "OK")


def relatorio(feitos, *, verbose=False, detalhado=False, tempo=False, escopo=None, fora=0,
              decorrido=None):
    """Relato por grupo. Por padrão, uma linha por grupo, com a chave de área, o nome e o
    resultado, e os casos que falharam sob o grupo dele, sem contagem. Com `verbose`, o
    resumo com a contagem e a chave de área de cada grupo; os aprovados só com `detalhado`,
    que implica `verbose`. O tempo de cada grupo e o total só com `tempo`. `escopo` e `fora`
    anunciam o recorte de `--grupo`."""
    verbose = verbose or detalhado
    if fora:
        print(f"\nEscopo reduzido: {fora} grupo(s) ficaram fora de --grupo {escopo!r}; o "
              f"resultado sem falha termina PARCIAL.")
    if not verbose:
        print()
        for g in feitos:
            linha = f"  [{g.chave}] {g.nome:<42} {_situacao(g)}"
            if tempo:
                linha += f" {g.segundos:7.1f}s"
            print(linha)
            for texto in g.textos_falha:
                print("      [FALHA] " + texto.replace("\n", "\n      "))
        _tempo_total(feitos, tempo, decorrido)
        return
    print("\nResumo por grupo:")
    for g in feitos:
        if detalhado:
            for texto in g.aprovados:
                print(f"  [ok] {texto}")
        extra = f", {g.nao_executados} NÃO executado(s)" if g.nao_executados else ""
        extra += (f", {g.blocos_pulados} bloco(s) NÃO executado(s)" if g.blocos_pulados
                  else "")
        falhou = f", {g.falhas} FALHA(S)" if g.falhas else ""
        linha = f"  [{g.chave}] {g.nome:<42} {g.n:>3} executado(s){falhou}{extra}"
        if tempo:
            linha += f" {g.segundos:7.1f}s"
        print(linha)
    _tempo_total(feitos, tempo, decorrido)


def _tempo_total(feitos, tempo, decorrido):
    if tempo:
        soma = sum(g.segundos for g in feitos)
        if decorrido is None:
            print(f"  Tempo total: {soma:.1f}s")
        else:
            print(f"  Tempo total: {decorrido:.1f}s decorridos; soma dos grupos: {soma:.1f}s, "
                  f"em até {processos()} processo(s) simultâneo(s)")


def _executa(ctx, a=None):
    """Executa o autoteste num contexto-base hermético: pasta temporária própria, fora do
    projeto, com `[temporarios]`, `[saidas]` e o instantâneo sintético das sementes gravados
    nela. Cada processo de grupo recebe outra pasta, também própria (ver `_roda_grupo`)."""
    import tempfile                                                  # noqa: PLC0415
    with tempfile.TemporaryDirectory(prefix="rsl-autoteste-") as tmp:
        return _executa_hermetico(_contexto_hermetico(ctx, pathlib.Path(tmp)), a)


def _executa_hermetico(ctx, a=None):
    # A base do autoteste é o documento corrente com um registro da validação sintético,
    # coerente com o quadro: os aceites que o ReT ainda não deu reprovam o projeto em
    # `documentos validar`, e não impedem a prova das conferências. Com lastro sintético
    # nas bases bloqueadas por capacidade sem lastro (decisão de 2026-12-01).
    #
    # As sementes vêm do instantâneo sintético em memória, preparado em cada processo de
    # grupo (pasta temporária própria, fora do projeto, com o instantâneo gravado para os
    # casos que leem com `--copia`). O padrão dos comandos é a leitura viva, e o autoteste não
    # acessa rede: os cenários de leitura viva e de `--copia` constroem o contexto com
    # `copia=False` e injetam o cliente ou o documento de que precisam.
    detalhado = bool(getattr(a, "detalhado", False))
    verbose = bool(getattr(a, "verbose", False)) or detalhado
    tempo = bool(getattr(a, "tempo", False))
    escopo = getattr(a, "grupo", None)
    selecionados, fora = seleciona(grupos(), escopo)
    if selecionados is None:
        chaves = ", ".join(sorted({c for _, c, _ in grupos()}))
        print(f"Chave de grupo inexistente: {escopo!r}; as chaves são: {chaves}.")
        print("Nenhum caso foi executado.")
        registra_acao("consultar a ajuda do comando com `python3 -m rsl projeto validar "
                      "--autoteste -h`")
        registra_resumo(f"erro de uso: chave de grupo inexistente {escopo!r}; nenhum caso "
                        f"foi executado")
        return Saida.USO
    if ctx.texto_validacao is not None and ctx.texto_validacao.termos is not None:
        from ..termos import registro as R                          # noqa: PLC0415
        _PALAVRAS[0] = "".join(b for tp, b in R._blocos_do_texto(ctx.texto_validacao.termos)[1]
                               if tp == "palavras")
    ctx = ctx.com_validacao(registro_coerente(ctx.protocolo(), atuais=ctx.texto_validacao,
                                              caminhos=ctx.caminhos_termos))
    ctx, sinteticas = lastro_sintetico(ctx)
    if verbose:
        print("Base do autoteste: o documento corrente com registro da validação sintético, "
              "coerente com o quadro; o registro real é conferido por `documentos validar`.")
    if verbose and sinteticas:
        print("Lastro sintético, em memória, nas bases bloqueadas por capacidade sem lastro: "
              + "; ".join(f"{s} ({', '.join(sds)})" for s, sds in sinteticas.items())
              + ". O bloqueio real é conferido por `documentos validar`.")
    corrente = conferir(ctx)
    if corrente:
        for p in corrente:
            print("  -", p)
        print("O documento corrente já está reprovado; o autoteste não teria o que provar.")
        registra_resumo(f"conferido: o documento corrente já está reprovado "
                        f"({len(corrente)} problema(s)); autoteste não executado")
        return reprova("corrigir os problemas apontados no documento corrente e repetir "
                       "`python3 -m rsl projeto validar --autoteste`")
    z = ctx.protocolo()["zotero"]
    if verbose:
        print(f"Cópia da coleção do Zotero: versão {z['versao']}, lida em {z['lida_em']}.")
    inicio = time.perf_counter()
    feitos = executa_grupos(ctx, selecionados, verbose)
    decorrido = time.perf_counter() - inicio
    relatorio(feitos, verbose=verbose, detalhado=detalhado, tempo=tempo, escopo=escopo, fora=fora,
              decorrido=decorrido)
    codigo, texto = conclusao(feitos, fora)
    linhas_conclusao = [x for x in texto.splitlines() if x.strip()]
    if len(linhas_conclusao) > LIMITE_RESUMO:
        linhas_conclusao = (linhas_conclusao[:LIMITE_RESUMO - 1]
                            + [" ".join(linhas_conclusao[LIMITE_RESUMO - 1:])])
    registra_resumo(*linhas_conclusao)
    if codigo == Saida.REPROVADO:
        registra_acao(*_acoes_das_falhas(feitos))
    elif codigo == Saida.PARCIAL:
        registra_acao("repetir o autoteste completo com "
                      "`python3 -m rsl projeto validar --autoteste`")
    return codigo


# Nomes dos grupos que custam mais (medidos com `--tempo`), iniciados antes dos demais.
CAROS = (*(f"gramática do protocolo: TOML da estratégia, parte {k + 1}" for k in range(4)),
         "gramática do protocolo: TOML dos termos", "gramática do protocolo: TOML das sondagens",
         "gramática do protocolo: avaliação",
         "gramática do protocolo: corpus", "gramática do protocolo: demais elementos",
         "gramática do protocolo: contrato de `gramatica mostrar`", "linha esperada pelo aceite do ReT", "configuração",
         "arquivo de sementes", "indicadores da busca", "panorama e degradação",
         "sondagens por base", "defeitos injetados no protocolo")


def processos():
    """Quantos grupos rodam ao mesmo tempo: um por núcleo, onde há `os.fork`; senão, um."""
    return (os.cpu_count() or 1) if hasattr(os, "fork") else 1


def _contexto_hermetico(ctx, pasta):
    """Cópia de `ctx` para um processo de grupo, hermética e no modo cache: `[temporarios]`
    e `[saidas]` apontando para `pasta` (`temporarios_em`), com `[temporarios] usar_cache`
    verdadeira, o instantâneo sintético das sementes com o seu marcador e as respostas
    sintéticas de metadados gravados nela, e o cliente do Zotero em memória sobre a coleção
    sintética. A pasta é do processo e é apagada com ele."""
    import copy                                                      # noqa: PLC0415
    from ..config import Configuracao                                 # noqa: PLC0415
    from .sinteticos import (cliente_do_zotero, grava_instantaneo,   # noqa: PLC0415
                             grava_metadados)
    dado = copy.deepcopy(ctx.config.dado)
    temporarios_em(dado, pasta)
    dado["temporarios"]["usar_cache"] = True
    cfg = Configuracao(dado, ctx.config.arquivo)
    doc = grava_instantaneo(ctx, cfg.caminho("temporarios.zotero"))
    cx = ctx.com_config(cfg).com_integracoes(zotero=cliente_do_zotero(doc))
    grava_metadados(cx, doc=doc)
    return cx


def _roda_grupo(ctx, nome, chave, funcao):
    """(grupo, saída impressa, traceback ou None) de um grupo, com a saída capturada e o
    contexto hermético do processo: pasta temporária própria, apagada ao fim. Com `ctx` nulo,
    o grupo recebe `None` e nenhuma pasta é criada: é o percurso dos casos da interface, que
    provam o encaminhamento da saída sem contexto."""
    import tempfile                                                  # noqa: PLC0415
    g = Grupo(nome, chave)
    saida = io.StringIO()
    erro = None
    with contextlib.ExitStack() as pilha:
        cx = None
        if ctx is not None:
            tmp = pilha.enter_context(
                tempfile.TemporaryDirectory(prefix="rsl-autoteste-"))
            cx = _contexto_hermetico(ctx, pathlib.Path(tmp))
        with contextlib.redirect_stdout(saida):
            print(f"\n== [{chave}] {nome}")
            inicio = time.perf_counter()
            try:
                # O resumo dos comandos executados pelos casos é descartado aqui: o resumo
                # do autoteste é só a sua conclusão, e a chamada aninhada que abre o próprio
                # coletor continua registrando.
                with em_resumo(descartavel=True):
                    funcao(cx, g)
            except Exception:                                   # noqa: BLE001
                erro = traceback.format_exc()
            g.segundos = time.perf_counter() - inicio
    return g, saida.getvalue(), erro


def _registra(g, saida, erro, verbose=True):
    """Imprime a saída do grupo, só com `verbose`, e conta a exceção não tratada como falha,
    com o traceback: o grupo que não terminou não aprova nada do que deixou de executar."""
    if verbose:
        print(saida, end="")
    if erro is not None:
        with contextlib.redirect_stdout(sys.stdout if verbose else io.StringIO()):
            g.falha(f"exceção não tratada no grupo; os casos seguintes não rodaram:\n{erro}")
    return g


def executa_grupos(ctx, selecionados, verbose=True):
    """Executa os grupos e devolve a lista de `Grupo`, na ordem de `selecionados`, imprimindo
    a saída de cada um nessa mesma ordem, só com `verbose`.

    Cada grupo roda num processo próprio, criado por `os.fork` a partir do estado já
    preparado (contexto, registro sintético, portão de coerência), com até `processos()`
    simultâneos: nenhum grupo vê o que outro alterou em memória, e a ordem de execução não
    muda o resultado. Sem `os.fork`, ou com um só núcleo, os grupos rodam em sequência, no
    mesmo isolamento de saída."""
    n = processos()
    if n <= 1 or len(selecionados) <= 1:
        return [_registra(*_roda_grupo(ctx, *s), verbose) for s in selecionados]
    import pickle                                                    # noqa: PLC0415
    import tempfile                                                  # noqa: PLC0415
    resultados, feitos, rodando = {}, [], {}
    # Os grupos mais caros entram primeiro, para não ficarem sozinhos no fim; a ordem de
    # início só muda o tempo decorrido, nunca o resultado nem a ordem do relato.
    fila = sorted(enumerate(selecionados), key=lambda x: x[1][0] not in CAROS)
    sys.stdout.flush()
    sys.stderr.flush()
    with tempfile.TemporaryDirectory(prefix="rsl-autoteste-") as tmp:
        pasta = pathlib.Path(tmp)
        try:
            while fila or rodando:
                while fila and len(rodando) < n:
                    i, (nome, chave, funcao) = fila.pop(0)
                    pid = os.fork()
                    if pid == 0:                                         # processo filho
                        codigo = 0
                        try:
                            dado = _roda_grupo(ctx, nome, chave, funcao)
                            (pasta / f"{i}.pkl").write_bytes(pickle.dumps(dado))
                        except BaseException:                    # noqa: BLE001
                            codigo = 1
                        finally:
                            os._exit(codigo)
                    rodando[pid] = (i, nome, chave)
                pid, estado = os.wait()
                if pid not in rodando:
                    continue
                i, nome, chave = rodando.pop(pid)
                arq = pasta / f"{i}.pkl"
                if arq.exists():
                    resultados[i] = pickle.loads(arq.read_bytes())
                else:
                    resultados[i] = (Grupo(nome, chave), f"\n== [{chave}] {nome}\n",
                                     f"o processo do grupo terminou sem resultado "
                                     f"(estado {estado}).")
                while len(feitos) in resultados:
                    feitos.append(_registra(*resultados.pop(len(feitos)), verbose))
                    sys.stdout.flush()
        finally:
            for pid in rodando:
                try:
                    os.kill(pid, signal.SIGTERM)
                    os.waitpid(pid, 0)
                except OSError:
                    pass
    return feitos


def conclusao(feitos, fora=0):
    """(código, última mensagem) do autoteste a partir dos grupos executados. O número de
    casos não executados é só o contado (`quantos=`); o bloco pulado se relata como bloco,
    sem número. `fora` é o número de grupos que `--grupo` deixou de fora."""
    falhas = sum(g.falhas for g in feitos)
    executados = sum(g.n for g in feitos)
    nao_exec = sum(g.nao_executados for g in feitos)
    blocos = sum(g.blocos_pulados for g in feitos)
    partes = []
    if nao_exec:
        partes.append(f"{nao_exec} caso(s) contado(s)")
    if blocos:
        partes.append(f"{blocos} bloco(s) inteiro(s), de tamanho não contado")
    if fora:
        partes.append(f"{fora} grupo(s) fora do escopo de --grupo")
    parcial = ""
    if partes:
        motivos = "; ".join(f"{g.nome}: {' / '.join(g.motivos)}" for g in feitos if g.pulou)
        onde = f" ({motivos})" if motivos else ""
        parcial = (f"\nAUTOTESTE PARCIAL: NÃO foram executados {' e '.join(partes)}{onde}. "
                   f"Esses casos não foram aprovados nem reprovados: "
                   f"não se sabe se as conferências correspondentes reprovam os defeitos que "
                   f"deveriam.")
    if falhas:
        por_chave, sem_chave = {}, []
        for g in feitos:
            if not g.falhas:
                continue
            if g.chave:
                por_chave.setdefault(g.chave, []).append(g.nome)
            else:
                sem_chave.append(g.nome)
        repetir = ""
        for chave, nomes in por_chave.items():
            repetir += (f"\nGrupo(s) com falha na chave `{chave}`: "
                        f"`python3 -m rsl projeto validar --autoteste --grupo {chave} "
                        f"--detalhado` ({'; '.join(nomes)})")
        if sem_chave:
            repetir += f"\nGrupo(s) com falha: {'; '.join(sem_chave)}"
        return (Saida.REPROVADO,
                f"{falhas} de {executados} caso(s) executado(s) falharam.{parcial}{repetir}")
    if partes:
        return (Saida.PARCIAL,
                f"Os {executados} casos executados tiveram o resultado esperado.{parcial}")
    return Saida.OK, f"Todos os {executados} casos tiveram o resultado esperado."


def contagem(ctx, g):
    """Contrato dos casos não executados, com grupos fictícios em memória: o bloco pulado
    dá PARCIAL sem número, o número só vem de `quantos=`, a falha prevalece e a forma
    antiga, com o número escrito à mão como primeiro argumento, é recusada."""
    import contextlib
    import io

    def fictício(*chamadas, falha=False):
        f = Grupo("fictício")
        with contextlib.redirect_stdout(io.StringIO()):
            f.ok("caso que passa")
            if falha:
                f.falha("caso que falha")
            for motivo, quantos in chamadas:
                f.nao_executa(motivo, quantos=quantos)
        return conclusao([f])

    cod, texto = fictício(("sem dado de ensaio", None))
    g.testa("bloco pulado: PARCIAL, relatado como bloco, sem número de casos",
            cod == Saida.PARCIAL and "1 bloco(s) inteiro(s), de tamanho não contado" in texto
            and "caso(s) contado(s)" not in texto, f"{cod.name} {texto[:160]}")
    cod, texto = fictício(("dois casos trocados", 2))
    g.testa("casos contados: PARCIAL com o número de `quantos=`",
            cod == Saida.PARCIAL and "2 caso(s) contado(s)" in texto
            and "bloco(s)" not in texto, f"{cod.name} {texto[:160]}")
    cod, texto = fictício(("bloco", None), ("um caso", 1))
    g.testa("bloco e contagem juntos: PARCIAL com os dois",
            cod == Saida.PARCIAL and "1 caso(s) contado(s) e 1 bloco(s)" in texto,
            f"{cod.name} {texto[:160]}")
    cod, texto = fictício(("um caso", 1), falha=True)
    g.testa("falha com casos não executados: REPROVADO, informando os não executados",
            cod == Saida.REPROVADO and "1 caso(s) contado(s)" in texto,
            f"{cod.name} {texto[:160]}")
    cod, texto = fictício()
    g.testa("contraprova: sem caso pulado nem falha, OK", cod == Saida.OK, cod.name)
    for nome, chamada in (("nao_executa(3, \"…\")", lambda f: f.nao_executa(3, "…")),
                          ("nao_executa(3)", lambda f: f.nao_executa(3))):
        f = Grupo("fictício")
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                chamada(f)
            recusada = False
        except TypeError:
            recusada = True
        g.testa(f"forma antiga recusada: {nome}", recusada and not f.pulou,
                f"aceita: {f.nao_executados} contado(s), {f.blocos_pulados} bloco(s)")


_COMPARTILHADO = []


def execucao_isolada(ctx, g):
    """Contrato do executor dos grupos, com grupos fictícios: o relato sai na ordem da lista,
    qualquer que seja a ordem de término; a exceção não tratada conta como falha, com o
    traceback; o que um grupo altera em memória não chega a outro."""
    def lento(_c, f):
        time.sleep(0.3)
        f.ok("lento")

    def rapido(_c, f):
        f.ok("rápido")

    def quebra(_c, f):
        f.ok("antes da exceção")
        raise ValueError("defeito injetado")

    def altera(_c, f):
        _COMPARTILHADO.append("alterado")
        f.ok("alterou")

    def le(_c, f):
        f.testa("vazio", not _COMPARTILHADO)

    lista = [("lento", "x", lento), ("rápido", "x", rapido), ("quebra", "x", quebra),
             ("altera", "x", altera), ("lê", "x", le)]
    saida = io.StringIO()
    with contextlib.redirect_stdout(saida):
        feitos = executa_grupos(ctx, lista, True)
    texto = saida.getvalue()
    g.testa("o relato sai na ordem da lista, não na de término",
            [f.nome for f in feitos] == [n for n, _, _ in lista]
            and texto.index("== [x] lento") < texto.index("== [x] rápido"),
            f"{[f.nome for f in feitos]}")
    q = feitos[2]
    g.testa("exceção não tratada no grupo conta como falha, com o traceback",
            q.falhas == 1 and q.n == 2 and "ValueError: defeito injetado" in texto,
            f"falhas={q.falhas} n={q.n}")
    cod, _ = conclusao(feitos)
    g.testa("a exceção leva o autoteste a REPROVADO", cod == Saida.REPROVADO, cod.name)
    cod, _ = conclusao([f for f in feitos if f.nome != "quebra"])
    g.testa("contraprova: sem o grupo que quebra, OK", cod == Saida.OK, cod.name)
    if processos() > 1:
        g.testa("o que um grupo altera em memória não chega a outro",
                feitos[4].falhas == 0 and not _COMPARTILHADO, f"{_COMPARTILHADO}")
    else:
        g.nao_executa("um só processo: os grupos rodam em sequência, sem isolamento de "
                      "memória", quantos=1)

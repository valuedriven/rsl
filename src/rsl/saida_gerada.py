"""Ensaio e gravação de documento gerado: a diferença, a recusa por releitura divergente e
a gravação atômica, num ponto único usado pelo protocolo legível e pelo plano.

O gerado é saída: o ensaio compara com o arquivo atual e mostra a diferença; a gravação
relê as fontes e o modelo do disco imediatamente antes de gravar e recusa se a nova geração
difere da que foi mostrada.
"""

import difflib

from .arquivos import grava
from .config import rotulo as rotulo_de_chave
from .saida import Saida, detalhe, registra_resumo, reprova


def diferenca(atual, novo, limite=40):
    """As linhas da diferença entre o gerado atual e o novo, limitadas por `limite`."""
    linhas = list(difflib.unified_diff((atual or "").splitlines(), novo.splitlines(),
                                       "gravado", "gerado", lineterm="", n=0))
    saida = [f"  {x[:160]}" for x in linhas[:limite]]
    if len(linhas) > limite:
        saida.append(f"  … mais {len(linhas) - limite} linha(s) de diferença")
    return saida


def problema_do_defasado(atual, novo, *, chave, comando, fonte, assunto):
    """Texto do problema se o gerado de `chave` não é o que `novo` traz (ou não existe);
    None se confere. `fonte` é a seção das fontes (sem colchetes) e `assunto`, o documento
    gerado nomeado na mensagem."""
    if atual == novo:
        return None
    rotulo = rotulo_de_chave(chave)
    if atual is None:
        return f"`{rotulo}` não existe; {assunto} é saída — gerar com `{comando}`"
    a, b = atual.splitlines(), novo.splitlines()
    k = next((i for i, (x, y) in enumerate(zip(a + [None] * len(b), b + [None] * len(a)), 1)
              if x != y), 1)
    return (f"`{rotulo}` difere da geração a partir da linha {k}; {assunto} é saída — "
            f"corrigir o arquivo de `[{fonte}]` e gerar com `{comando}`")


def releitura(ctx, preservar=None):
    """Contexto que relê do disco; `preservar(novo, antigo)` repõe as fontes em memória do
    autoteste que não devem ser trocadas pelo arquivo configurado."""
    from .contexto import Contexto                                  # noqa: PLC0415
    novo = Contexto(ctx.config)
    return preservar(novo, ctx) if preservar is not None else novo


def gera(ctx, gravar=False, saida=print, *, chave, montador, comando, fonte, assunto,
         texto_atual, releitura):
    """Ensaio (diferença) ou gravação do documento gerado de `chave`. `montador(ctx)` monta
    o texto novo (None: modelo ausente na releitura); `texto_atual()` lê o gerado atual;
    `releitura(ctx)` relê as fontes e o modelo. Devolve o código de saída."""
    novo = montador(ctx)
    atual = texto_atual()
    rotulo = rotulo_de_chave(chave)
    if atual == novo:
        detalhe(f"Sem diferença: `{rotulo}` é o gerado; nada mudaria e nada foi gravado.",
                emite=saida)
        registra_resumo(f"conferido: `{rotulo}` é o gerado; nada foi gravado")
        return Saida.OK
    saida(f"`{rotulo}` {'não existe' if atual is None else 'difere do gerado'}:")
    for linha in diferenca(atual, novo):
        saida(linha)
    if not gravar:
        saida("Ensaio: nada foi gravado.")
        registra_resumo(f"conferido: `{rotulo}` {'não existe' if atual is None else 'difere do gerado'}; "
                        f"ensaio, nada foi gravado")
        return reprova(f"executar `{comando}` para gravar o documento gerado")
    # Relê os arquivos e o modelo do disco imediatamente antes de gravar: o que mudou depois
    # da leitura recusa a gravação, e a edição do pesquisador não se perde.
    r = releitura(ctx)
    if r is None or montador(r) != novo:
        registra_resumo(f"gravação recusada: a fonte de `[{fonte}]` ou o modelo mudou "
                        f"durante a execução; nada foi gravado")
        saida(f"Gravação recusada: um arquivo de `[{fonte}]` ou o modelo mudou durante a "
              "execução. Nada foi gravado.")
        return reprova(f"corrigir a causa da mudança na fonte de `[{fonte}]` e repetir "
                       f"`{comando}`")
    caminho = ctx.config.caminho(chave)
    caminho.parent.mkdir(parents=True, exist_ok=True)
    grava(caminho, novo)
    registra_resumo(f"gerado e gravado: `{rotulo}` em `{ctx.config.valor(chave)}`")
    saida(f"Gravado: {ctx.config.valor(chave)}")
    return Saida.OK

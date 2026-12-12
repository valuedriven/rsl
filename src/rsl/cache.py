"""Ponto único de acesso aos caches locais de `[temporarios]`: o instantâneo das sementes, as
cópias de execução (com o marcador) e as respostas de metadados.

Resolve o caminho de cada cache a partir de `[temporarios]` e o modo a partir de
`[temporarios] usar_cache`. A leitura e a gravação continuam nos módulos de integração, donos
da forma dos arquivos (`integracoes/zotero/copia.py` para a cópia e o marcador,
`integracoes/metadados.py` para a resposta e o marcador de 404). Fora daqui, nenhum módulo de
produção monta esses caminhos: a garantia é a varredura de `autoteste/cache.py`.
"""


def modo(cfg):
    """O modo de cache local (`[temporarios] usar_cache`), lido só aqui."""
    return cfg.usar_cache()


def caminho_das_sementes(cfg):
    """O instantâneo da coleção de sementes: `[temporarios] zotero`."""
    return cfg.caminho("temporarios.zotero")


def valor_das_sementes(cfg):
    """O caminho do instantâneo como está no `config.toml`, para a exibição."""
    return cfg.valor("temporarios.zotero")


def caminho_da_execucao(cfg, sigla, identificador):
    """A cópia de uma execução: `<[temporarios] execucoes>/<sigla>/<identificador>.ris`."""
    return (cfg.caminho("temporarios.execucoes") / str(sigla or "")
            / f"{identificador}.ris")


def caminho_do_marcador_da_execucao(cfg, sigla, identificador):
    """O marcador que acompanha a cópia de uma execução; o nome do marcador é da integração."""
    from .integracoes.zotero.copia import caminho_do_marcador   # noqa: PLC0415
    return caminho_do_marcador(caminho_da_execucao(cfg, sigla, identificador))


def pasta_dos_metadados(cfg):
    """A pasta das respostas de metadados: `[temporarios] metadados`."""
    return cfg.caminho("temporarios.metadados")


def valor_dos_metadados(cfg):
    """A pasta das respostas como está no `config.toml`, para a exibição."""
    return cfg.valor("temporarios.metadados")


def caminho_da_resposta(cfg, fonte, doi):
    """A resposta gravada de um DOI numa fonte: a subpasta da fonte e o nome derivado do DOI
    são da integração (`integracoes/metadados.py`), que continua dona da forma do arquivo."""
    from .dominio.comum import nome_arquivo                       # noqa: PLC0415
    from .integracoes.metadados import FONTES                     # noqa: PLC0415
    return pasta_dos_metadados(cfg) / FONTES[fonte]["subpasta"] / nome_arquivo(doi)

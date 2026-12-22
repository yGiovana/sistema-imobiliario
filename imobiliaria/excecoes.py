class ImobiliariaErro(Exception):
    """Erro de regra de negócio. O menu mostra a mensagem ao usuário."""


class ImovelIndisponivelErro(ImobiliariaErro):
    """O imóvel não pode ser vendido ou alugado."""


class NaoEncontradoErro(ImobiliariaErro):
    """O código informado não existe."""

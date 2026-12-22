from abc import ABC, abstractmethod
from calendar import monthrange
from datetime import date
from decimal import ROUND_HALF_UP, Decimal

from .excecoes import ImobiliariaErro, ImovelIndisponivelErro

CENTAVOS = Decimal("0.01")


def arredondar(valor):
    return valor.quantize(CENTAVOS, rounding=ROUND_HALF_UP)


def somar_meses(data, meses):
    total = data.month - 1 + meses
    ano, mes = data.year + total // 12, total % 12 + 1
    return date(ano, mes, min(data.day, monthrange(ano, mes)[1]))


class Contrato(ABC):
    """Liga um imóvel, um cliente e um corretor.

    O valor é copiado do imóvel na assinatura: se o preço do imóvel mudar
    depois, o contrato continua com o valor combinado.
    """

    tipo = "Contrato"

    def __init__(self, codigo, imovel, cliente, corretor, valor, data):
        self.codigo = codigo
        self.imovel = imovel
        self.cliente = cliente
        self.corretor = corretor
        self.valor = Decimal(valor)
        self.data = data

    @abstractmethod
    def comissao(self):
        """Valor que o corretor recebe pelo contrato."""

    def __str__(self):
        return (f"[{self.codigo}] {self.tipo} - {self.imovel.tipo} em {self.imovel.endereco} "
                f"- cliente: {self.cliente.nome} - corretor: {self.corretor.nome}")


class ContratoVenda(Contrato):
    tipo = "Venda"
    PERCENTUAL_COMISSAO = Decimal("0.06")

    @classmethod
    def assinar(cls, codigo, imovel, cliente, corretor, data):
        if not imovel.disponivel:
            raise ImovelIndisponivelErro(f"O imóvel está {imovel.status.value}.")
        if imovel.valor_venda is None:
            raise ImovelIndisponivelErro("Este imóvel não está à venda.")
        contrato = cls(codigo, imovel, cliente, corretor, imovel.valor_venda, data)
        imovel.vender()
        return contrato

    def comissao(self):
        return arredondar(self.valor * self.PERCENTUAL_COMISSAO)


class ContratoAluguel(Contrato):
    tipo = "Aluguel"
    ALUGUEIS_DE_MULTA = 3

    def __init__(self, codigo, imovel, cliente, corretor, valor, data, meses, encerrado_em=None):
        if meses <= 0:
            raise ImobiliariaErro("O prazo deve ter pelo menos 1 mês.")
        super().__init__(codigo, imovel, cliente, corretor, valor, data)
        self.meses = meses
        self.encerrado_em = encerrado_em

    @classmethod
    def assinar(cls, codigo, imovel, cliente, corretor, data, meses):
        if not imovel.disponivel:
            raise ImovelIndisponivelErro(f"O imóvel está {imovel.status.value}.")
        if imovel.valor_aluguel is None:
            raise ImovelIndisponivelErro("Este imóvel não está para alugar.")
        contrato = cls(codigo, imovel, cliente, corretor, imovel.valor_aluguel, data, meses)
        imovel.alugar()
        return contrato

    @property
    def fim(self):
        return somar_meses(self.data, self.meses)

    @property
    def ativo(self):
        return self.encerrado_em is None

    def comissao(self):
        """A comissão do aluguel é o valor do primeiro mês."""
        return arredondar(self.valor)

    def multa(self, data):
        """Multa por sair antes do fim, proporcional aos dias que faltam."""
        dias_restantes = max((self.fim - data).days, 0)
        dias_totais = (self.fim - self.data).days
        return arredondar(self.valor * self.ALUGUEIS_DE_MULTA * dias_restantes / dias_totais)

    def encerrar(self, data):
        if not self.ativo:
            raise ImobiliariaErro("Este contrato já foi encerrado.")
        if data < self.data:
            raise ImobiliariaErro("O encerramento não pode ser antes do início do contrato.")
        multa = self.multa(data)
        self.encerrado_em = data
        self.imovel.liberar()
        return multa

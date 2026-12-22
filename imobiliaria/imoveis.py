from abc import ABC, abstractmethod
from decimal import Decimal
from enum import Enum

from .excecoes import ImobiliariaErro


class Status(Enum):
    DISPONIVEL = "disponível"
    ALUGADO = "alugado"
    VENDIDO = "vendido"


class Imovel(ABC):
    """Base de todos os imóveis. Não pode ser instanciada diretamente."""

    tipo = "Imóvel"

    def __init__(self, codigo, endereco, bairro, area, valor_venda=None, valor_aluguel=None):
        if not endereco.strip() or not bairro.strip():
            raise ImobiliariaErro("Endereço e bairro são obrigatórios.")
        if area <= 0:
            raise ImobiliariaErro("A área deve ser maior que zero.")
        if valor_venda is None and valor_aluguel is None:
            raise ImobiliariaErro("Informe o valor de venda, o de aluguel ou os dois.")

        self.codigo = codigo
        self.endereco = endereco
        self.bairro = bairro
        self.area = area
        self.valor_venda = valor_venda
        self.valor_aluguel = valor_aluguel
        self._status = Status.DISPONIVEL

    # O valor só muda pelo setter, que valida antes de guardar.
    @property
    def valor_venda(self):
        return self._valor_venda

    @valor_venda.setter
    def valor_venda(self, valor):
        self._valor_venda = self._validar_valor(valor)

    @property
    def valor_aluguel(self):
        return self._valor_aluguel

    @valor_aluguel.setter
    def valor_aluguel(self, valor):
        self._valor_aluguel = self._validar_valor(valor)

    # Sem setter: o status só muda pelos métodos vender, alugar e liberar.
    @property
    def status(self):
        return self._status

    @property
    def disponivel(self):
        return self._status is Status.DISPONIVEL

    @staticmethod
    def _validar_valor(valor):
        if valor is None:
            return None
        valor = Decimal(valor)
        if valor <= 0:
            raise ImobiliariaErro("O valor deve ser maior que zero.")
        return valor

    @abstractmethod
    def detalhes(self):
        """Texto com as características próprias de cada tipo."""

    def custo_mensal(self):
        """Quanto o inquilino paga por mês. Subclasses podem somar taxas."""
        return self.valor_aluguel

    def vender(self):
        self._status = Status.VENDIDO

    def alugar(self):
        self._status = Status.ALUGADO

    def liberar(self):
        self._status = Status.DISPONIVEL

    def __str__(self):
        return (f"[{self.codigo}] {self.tipo} - {self.endereco}, {self.bairro} "
                f"({self.area:g} m², {self.detalhes()}) - {self.status.value}")


class Casa(Imovel):
    tipo = "Casa"

    def __init__(self, codigo, endereco, bairro, area, quartos, tem_quintal=False, **valores):
        super().__init__(codigo, endereco, bairro, area, **valores)
        self.quartos = quartos
        self.tem_quintal = tem_quintal

    def detalhes(self):
        quintal = "com quintal" if self.tem_quintal else "sem quintal"
        return f"{self.quartos} quarto(s), {quintal}"


class Apartamento(Imovel):
    tipo = "Apartamento"

    def __init__(self, codigo, endereco, bairro, area, quartos, andar, condominio=0, **valores):
        super().__init__(codigo, endereco, bairro, area, **valores)
        self.quartos = quartos
        self.andar = andar
        self.condominio = Decimal(condominio)
        if self.condominio < 0:
            raise ImobiliariaErro("O condomínio não pode ser negativo.")

    def detalhes(self):
        return f"{self.quartos} quarto(s), {self.andar}º andar"

    def custo_mensal(self):
        if self.valor_aluguel is None:
            return None
        return self.valor_aluguel + self.condominio


class Terreno(Imovel):
    """Neste sistema, terrenos só podem ser vendidos."""

    tipo = "Terreno"

    def __init__(self, codigo, endereco, bairro, area, murado=False, **valores):
        if valores.get("valor_aluguel") is not None:
            raise ImobiliariaErro("Terrenos não podem ser alugados.")
        super().__init__(codigo, endereco, bairro, area, **valores)
        self.murado = murado

    def detalhes(self):
        return "murado" if self.murado else "sem muro"

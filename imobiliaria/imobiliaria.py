from datetime import date
from decimal import Decimal

from .contratos import ContratoAluguel, ContratoVenda
from .excecoes import ImobiliariaErro, NaoEncontradoErro
from .pessoas import Cliente, Corretor


class Imobiliaria:
    """Reúne os cadastros e coordena vendas e aluguéis."""

    def __init__(self, nome):
        self.nome = nome
        self.imoveis = {}
        self.clientes = {}
        self.corretores = {}
        self.contratos = {}

    @staticmethod
    def _proximo_codigo(colecao):
        return max(colecao, default=0) + 1

    @staticmethod
    def _buscar_por_codigo(colecao, codigo, nome):
        if codigo not in colecao:
            raise NaoEncontradoErro(f"{nome} de código {codigo} não encontrado.")
        return colecao[codigo]

    # Cadastros

    def cadastrar_imovel(self, classe, **dados):
        """Recebe a classe do imóvel (Casa, Apartamento ou Terreno) e seus dados."""
        imovel = classe(self._proximo_codigo(self.imoveis), **dados)
        self.imoveis[imovel.codigo] = imovel
        return imovel

    def cadastrar_cliente(self, nome, telefone, email=""):
        cliente = Cliente(self._proximo_codigo(self.clientes), nome, telefone, email)
        self.clientes[cliente.codigo] = cliente
        return cliente

    def cadastrar_corretor(self, nome, telefone, creci):
        corretor = Corretor(self._proximo_codigo(self.corretores), nome, telefone, creci)
        self.corretores[corretor.codigo] = corretor
        return corretor

    # Consultas

    def buscar_imoveis(self, bairro=None, aluguel_maximo=None, venda_maxima=None):
        """Imóveis disponíveis que atendem a todos os filtros informados."""
        encontrados = []
        for imovel in self.imoveis.values():
            if not imovel.disponivel:
                continue
            if bairro and bairro.lower() not in imovel.bairro.lower():
                continue
            if aluguel_maximo is not None and (
                    imovel.valor_aluguel is None or imovel.custo_mensal() > aluguel_maximo):
                continue
            if venda_maxima is not None and (
                    imovel.valor_venda is None or imovel.valor_venda > venda_maxima):
                continue
            encontrados.append(imovel)
        return encontrados

    def comissoes_por_corretor(self):
        totais = {corretor: Decimal(0) for corretor in self.corretores.values()}
        for contrato in self.contratos.values():
            totais[contrato.corretor] += contrato.comissao()
        return totais

    # Contratos

    def _partes(self, cod_imovel, cod_cliente, cod_corretor):
        return (self._buscar_por_codigo(self.imoveis, cod_imovel, "Imóvel"),
                self._buscar_por_codigo(self.clientes, cod_cliente, "Cliente"),
                self._buscar_por_codigo(self.corretores, cod_corretor, "Corretor"))

    def _registrar(self, contrato):
        self.contratos[contrato.codigo] = contrato
        return contrato

    def vender(self, cod_imovel, cod_cliente, cod_corretor, data=None):
        partes = self._partes(cod_imovel, cod_cliente, cod_corretor)
        codigo = self._proximo_codigo(self.contratos)
        return self._registrar(ContratoVenda.assinar(codigo, *partes, data or date.today()))

    def alugar(self, cod_imovel, cod_cliente, cod_corretor, meses, data=None):
        partes = self._partes(cod_imovel, cod_cliente, cod_corretor)
        codigo = self._proximo_codigo(self.contratos)
        return self._registrar(
            ContratoAluguel.assinar(codigo, *partes, data or date.today(), meses))

    def encerrar_aluguel(self, cod_contrato, data=None):
        """Encerra o contrato, libera o imóvel e devolve a multa."""
        contrato = self._buscar_por_codigo(self.contratos, cod_contrato, "Contrato")
        if not isinstance(contrato, ContratoAluguel):
            raise ImobiliariaErro("Só contratos de aluguel podem ser encerrados.")
        return contrato.encerrar(data or date.today())

import re
from decimal import Decimal, InvalidOperation

from .contratos import ContratoAluguel
from .excecoes import ImobiliariaErro
from .imoveis import Apartamento, Casa, Terreno


def formatar_real(valor):
    texto = f"{valor:,.2f}".replace(",", "_").replace(".", ",").replace("_", ".")
    return f"R$ {texto}"


def converter_valor(texto):
    """Aceita 1500, 1500,50, 1.500,50 e 1500.50."""
    texto = texto.replace("R$", "").strip()
    # o ponto só é separador de milhar com vírgula no texto ou grupos de três dígitos
    if "," in texto or re.fullmatch(r"\d{1,3}(\.\d{3})+", texto):
        texto = texto.replace(".", "").replace(",", ".")
    try:
        valor = Decimal(texto)
    except InvalidOperation:
        raise ValueError("Valor inválido. Exemplo: 1.500,00") from None
    if not valor.is_finite():
        raise ValueError("Valor inválido. Exemplo: 1.500,00")
    return valor


def converter_inteiro(texto):
    try:
        return int(texto)
    except ValueError:
        raise ValueError("Digite um número inteiro.") from None


class Menu:
    """Interface no terminal. Só lê e mostra dados; as regras ficam nas outras classes."""

    def __init__(self, imobiliaria, repositorio=None):
        self.imobiliaria = imobiliaria
        self.repositorio = repositorio
        self.opcoes = {
            "1": ("Listar imóveis", self.listar_imoveis),
            "2": ("Buscar imóveis disponíveis", self.buscar_imoveis),
            "3": ("Cadastrar imóvel", self.cadastrar_imovel),
            "4": ("Cadastrar cliente", self.cadastrar_cliente),
            "5": ("Cadastrar corretor", self.cadastrar_corretor),
            "6": ("Vender imóvel", self.vender),
            "7": ("Alugar imóvel", self.alugar),
            "8": ("Encerrar aluguel", self.encerrar_aluguel),
            "9": ("Listar contratos e comissões", self.listar_contratos),
        }

    def executar(self):
        while True:
            print(f"\n=== {self.imobiliaria.nome} ===")
            for tecla, (titulo, _) in self.opcoes.items():
                print(f"{tecla} - {titulo}")
            print("0 - Sair")

            try:
                escolha = input("Opção: ").strip()
                if escolha == "0":
                    break
                if escolha not in self.opcoes:
                    print("Opção inválida.")
                    continue
                print()
                self.opcoes[escolha][1]()
                if self.repositorio:
                    self.repositorio.salvar(self.imobiliaria)
            except ImobiliariaErro as erro:
                print(f"Erro: {erro}")
            except (EOFError, KeyboardInterrupt):
                print()
                break
        print("Até logo!")

    # Leitura de dados

    @staticmethod
    def _ler(mensagem, conversor=str, opcional=False):
        while True:
            texto = input(mensagem).strip()
            if not texto:
                if opcional:
                    return None
                print("Campo obrigatório.")
                continue
            try:
                return conversor(texto)
            except ValueError as erro:
                print(erro)

    @staticmethod
    def _confirmar(mensagem):
        return input(f"{mensagem} (s/n): ").strip().lower().startswith("s")

    def _escolher(self, titulo, itens):
        if not itens:
            raise ImobiliariaErro(f"Nenhum registro em: {titulo.lower()}.")
        print(f"{titulo}:")
        for item in itens:
            print(f"  {item}")
        return self._ler("Código: ", converter_inteiro)

    # Ações

    @staticmethod
    def _mostrar_imoveis(imoveis):
        if not imoveis:
            print("Nenhum imóvel encontrado.")
        for imovel in imoveis:
            print(imovel)
            if imovel.valor_venda is not None:
                print(f"    Venda: {formatar_real(imovel.valor_venda)}")
            if imovel.valor_aluguel is not None:
                print(f"    Aluguel: {formatar_real(imovel.valor_aluguel)} "
                      f"(total por mês: {formatar_real(imovel.custo_mensal())})")

    def listar_imoveis(self):
        self._mostrar_imoveis(list(self.imobiliaria.imoveis.values()))

    def buscar_imoveis(self):
        print("Deixe em branco para não filtrar.")
        self._mostrar_imoveis(self.imobiliaria.buscar_imoveis(
            bairro=self._ler("Bairro: ", opcional=True),
            aluguel_maximo=self._ler("Total por mês até: ", converter_valor, opcional=True),
            venda_maxima=self._ler("Venda até: ", converter_valor, opcional=True),
        ))

    def cadastrar_imovel(self):
        classes = {"1": Casa, "2": Apartamento, "3": Terreno}
        classe = classes.get(input("Tipo (1 - Casa, 2 - Apartamento, 3 - Terreno): ").strip())
        if classe is None:
            raise ImobiliariaErro("Tipo inválido.")

        dados = {
            "endereco": self._ler("Endereço: "),
            "bairro": self._ler("Bairro: "),
            "area": float(self._ler("Área em m²: ", converter_valor)),
        }
        if classe is not Terreno:
            dados["quartos"] = self._ler("Quartos: ", converter_inteiro)
        if classe is Casa:
            dados["tem_quintal"] = self._confirmar("Tem quintal?")
        elif classe is Apartamento:
            dados["andar"] = self._ler("Andar: ", converter_inteiro)
            dados["condominio"] = self._ler("Condomínio: ", converter_valor)
        else:
            dados["murado"] = self._confirmar("É murado?")

        if classe is Terreno:
            dados["valor_venda"] = self._ler("Valor de venda: ", converter_valor)
        else:
            dados["valor_venda"] = self._ler(
                "Valor de venda (em branco se não vende): ", converter_valor, opcional=True)
            dados["valor_aluguel"] = self._ler(
                "Valor do aluguel (em branco se não aluga): ", converter_valor, opcional=True)

        print(f"Cadastrado: {self.imobiliaria.cadastrar_imovel(classe, **dados)}")

    def cadastrar_cliente(self):
        cliente = self.imobiliaria.cadastrar_cliente(
            self._ler("Nome: "), self._ler("Telefone: "),
            self._ler("E-mail (opcional): ", opcional=True) or "")
        print(f"Cadastrado: {cliente}")

    def cadastrar_corretor(self):
        corretor = self.imobiliaria.cadastrar_corretor(
            self._ler("Nome: "), self._ler("Telefone: "), self._ler("CRECI: "))
        print(f"Cadastrado: {corretor}")

    def _escolher_partes(self, imoveis):
        return (self._escolher("Imóveis disponíveis", imoveis),
                self._escolher("Clientes", list(self.imobiliaria.clientes.values())),
                self._escolher("Corretores", list(self.imobiliaria.corretores.values())))

    def vender(self):
        imoveis = [i for i in self.imobiliaria.buscar_imoveis() if i.valor_venda is not None]
        contrato = self.imobiliaria.vender(*self._escolher_partes(imoveis))
        print(f"Venda registrada por {formatar_real(contrato.valor)}. "
              f"Comissão: {formatar_real(contrato.comissao())}")

    def alugar(self):
        imoveis = [i for i in self.imobiliaria.buscar_imoveis() if i.valor_aluguel is not None]
        partes = self._escolher_partes(imoveis)
        meses = self._ler("Prazo em meses: ", converter_inteiro)
        contrato = self.imobiliaria.alugar(*partes, meses)
        print(f"Aluguel registrado até {contrato.fim:%d/%m/%Y}. "
              f"Comissão: {formatar_real(contrato.comissao())}")

    def encerrar_aluguel(self):
        ativos = [c for c in self.imobiliaria.contratos.values()
                  if isinstance(c, ContratoAluguel) and c.ativo]
        multa = self.imobiliaria.encerrar_aluguel(self._escolher("Aluguéis ativos", ativos))
        print(f"Contrato encerrado. Multa: {formatar_real(multa)}")

    def listar_contratos(self):
        if not self.imobiliaria.contratos:
            print("Nenhum contrato registrado.")
            return
        for contrato in self.imobiliaria.contratos.values():
            print(f"{contrato} - {formatar_real(contrato.valor)}")
        print("\nComissões:")
        for corretor, total in self.imobiliaria.comissoes_por_corretor().items():
            print(f"  {corretor.nome}: {formatar_real(total)}")

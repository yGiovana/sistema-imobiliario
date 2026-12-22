import sys

from .imobiliaria import Imobiliaria
from .imoveis import Apartamento, Casa, Terreno
from .menu import Menu
from .repositorio import RepositorioJson

NOME = "Imobiliária"


def criar_exemplo():
    """Dados fictícios para experimentar o sistema."""
    imob = Imobiliaria(NOME)
    imob.cadastrar_imovel(Casa, endereco="Rua das Flores, 10", bairro="Centro", area=120,
                          quartos=3, tem_quintal=True, valor_venda="350000", valor_aluguel="1800")
    imob.cadastrar_imovel(Apartamento, endereco="Av. Brasil, 500", bairro="Jardim", area=65,
                          quartos=2, andar=4, condominio="350", valor_aluguel="1200")
    imob.cadastrar_imovel(Terreno, endereco="Rua do Sol, 77", bairro="Centro", area=300,
                          murado=True, valor_venda="90000")
    imob.cadastrar_cliente("Ana Souza", "0000-0001", "ana@exemplo.com")
    imob.cadastrar_corretor("Carlos Lima", "0000-0002", "00000")
    return imob


def main():
    if "--exemplo" in sys.argv[1:]:
        Menu(criar_exemplo()).executar()  # sem repositório: nada é salvo
    else:
        repositorio = RepositorioJson("dados.json")
        Menu(repositorio.carregar(NOME), repositorio).executar()


if __name__ == "__main__":
    main()

import tempfile
import unittest
from datetime import date
from decimal import Decimal
from pathlib import Path

from imobiliaria.__main__ import criar_exemplo
from imobiliaria.excecoes import (ImobiliariaErro, ImovelIndisponivelErro, NaoEncontradoErro)
from imobiliaria.imoveis import Apartamento, Casa, Imovel, Status, Terreno
from imobiliaria.menu import converter_valor, formatar_real
from imobiliaria.repositorio import RepositorioJson

CASA, APARTAMENTO, TERRENO = 1, 2, 3


class ImovelTest(unittest.TestCase):
    def test_imovel_e_abstrato(self):
        with self.assertRaises(TypeError):
            Imovel(1, "Rua A", "Centro", 50, valor_venda=1)

    def test_custo_mensal_do_apartamento_soma_condominio(self):
        casa = Casa(1, "Rua A", "Centro", 50, quartos=1, valor_aluguel=1000)
        ap = Apartamento(2, "Rua B", "Centro", 50, quartos=1, andar=1,
                         condominio=300, valor_aluguel=1000)
        self.assertEqual(casa.custo_mensal(), 1000)
        self.assertEqual(ap.custo_mensal(), 1300)

    def test_terreno_nao_pode_ser_alugado(self):
        with self.assertRaises(ImobiliariaErro):
            Terreno(1, "Rua A", "Centro", 200, valor_aluguel=500)

    def test_valor_invalido_e_recusado(self):
        casa = Casa(1, "Rua A", "Centro", 50, quartos=1, valor_venda=1000)
        with self.assertRaises(ImobiliariaErro):
            casa.valor_venda = -1
        self.assertEqual(casa.valor_venda, 1000)

    def test_status_nao_pode_ser_alterado_diretamente(self):
        casa = Casa(1, "Rua A", "Centro", 50, quartos=1, valor_venda=1000)
        with self.assertRaises(AttributeError):
            casa.status = Status.VENDIDO


class ImobiliariaTest(unittest.TestCase):
    def setUp(self):
        self.imob = criar_exemplo()

    def test_venda_muda_status_e_gera_comissao(self):
        contrato = self.imob.vender(CASA, 1, 1)
        self.assertIs(self.imob.imoveis[CASA].status, Status.VENDIDO)
        self.assertEqual(contrato.comissao(), Decimal("21000.00"))

    def test_imovel_vendido_nao_pode_ser_negociado_de_novo(self):
        self.imob.vender(CASA, 1, 1)
        with self.assertRaises(ImovelIndisponivelErro):
            self.imob.alugar(CASA, 1, 1, 12)
        self.assertEqual(len(self.imob.contratos), 1)

    def test_imovel_sem_valor_de_venda_nao_e_vendido(self):
        with self.assertRaises(ImovelIndisponivelErro):
            self.imob.vender(APARTAMENTO, 1, 1)

    def test_prazo_invalido_nao_altera_o_imovel(self):
        with self.assertRaises(ImobiliariaErro):
            self.imob.alugar(CASA, 1, 1, 0)
        self.assertTrue(self.imob.imoveis[CASA].disponivel)

    def test_codigo_inexistente(self):
        with self.assertRaises(NaoEncontradoErro):
            self.imob.vender(99, 1, 1)

    def test_fim_do_aluguel_respeita_o_ultimo_dia_do_mes(self):
        contrato = self.imob.alugar(CASA, 1, 1, 1, date(2026, 1, 31))
        self.assertEqual(contrato.fim, date(2026, 2, 28))

    def test_encerrar_antes_do_prazo_cobra_multa_proporcional(self):
        contrato = self.imob.alugar(CASA, 1, 1, 12, date(2026, 1, 1))
        # faltam 184 de 365 dias: 1800 * 3 * 184 / 365
        self.assertEqual(self.imob.encerrar_aluguel(contrato.codigo, date(2026, 7, 1)),
                         Decimal("2722.19"))
        self.assertTrue(self.imob.imoveis[CASA].disponivel)
        with self.assertRaises(ImobiliariaErro):
            self.imob.encerrar_aluguel(contrato.codigo, date(2026, 7, 2))

    def test_encerrar_no_fim_do_prazo_nao_tem_multa(self):
        contrato = self.imob.alugar(CASA, 1, 1, 12, date(2026, 1, 1))
        self.assertEqual(self.imob.encerrar_aluguel(contrato.codigo, date(2027, 1, 1)), 0)

    def test_contrato_mantem_o_valor_combinado(self):
        contrato = self.imob.alugar(CASA, 1, 1, 12)
        self.imob.imoveis[CASA].valor_aluguel = 9999
        self.assertEqual(contrato.valor, 1800)

    def test_busca_combina_filtros(self):
        codigos = [i.codigo for i in self.imob.buscar_imoveis(bairro="centro")]
        self.assertEqual(codigos, [CASA, TERRENO])
        # o apartamento custa 1200 + 350 de condomínio
        self.assertEqual(self.imob.buscar_imoveis(aluguel_maximo=1500), [])
        self.assertEqual(len(self.imob.buscar_imoveis(aluguel_maximo=1550)), 1)

    def test_comissoes_somam_venda_e_aluguel(self):
        self.imob.vender(TERRENO, 1, 1)
        self.imob.alugar(APARTAMENTO, 1, 1, 12)
        corretor = self.imob.corretores[1]
        self.assertEqual(self.imob.comissoes_por_corretor()[corretor], Decimal("6600.00"))


class RepositorioTest(unittest.TestCase):
    def test_salvar_e_carregar_preserva_tudo(self):
        original = criar_exemplo()
        original.vender(TERRENO, 1, 1, date(2026, 1, 5))
        aluguel = original.alugar(APARTAMENTO, 1, 1, 12, date(2026, 1, 1))
        encerrado = original.alugar(CASA, 1, 1, 12, date(2026, 1, 1))
        original.encerrar_aluguel(encerrado.codigo, date(2026, 3, 1))

        with tempfile.TemporaryDirectory() as pasta:
            repositorio = RepositorioJson(Path(pasta) / "dados.json")
            repositorio.salvar(original)
            copia = repositorio.carregar()

        for colecao in ("imoveis", "clientes", "corretores", "contratos"):
            antes = [str(x) for x in getattr(original, colecao).values()]
            depois = [str(x) for x in getattr(copia, colecao).values()]
            self.assertEqual(antes, depois)
        self.assertEqual(copia.contratos[aluguel.codigo].fim, date(2027, 1, 1))
        self.assertFalse(copia.contratos[encerrado.codigo].ativo)
        self.assertIs(copia.contratos[aluguel.codigo].imovel, copia.imoveis[APARTAMENTO])
        self.assertEqual(copia.imoveis[APARTAMENTO].custo_mensal(), 1550)

    def test_sem_arquivo_comeca_vazia(self):
        with tempfile.TemporaryDirectory() as pasta:
            imob = RepositorioJson(Path(pasta) / "nada.json").carregar("Nova")
        self.assertEqual((imob.nome, imob.imoveis), ("Nova", {}))


class FormatacaoTest(unittest.TestCase):
    def test_valores_em_reais(self):
        self.assertEqual(formatar_real(Decimal("1234567.5")), "R$ 1.234.567,50")
        self.assertEqual(converter_valor("1.500,50"), Decimal("1500.50"))
        self.assertEqual(converter_valor("1.500"), 1500)
        self.assertEqual(converter_valor("70.5"), Decimal("70.5"))
        for invalido in ("abc", "NaN", ""):
            with self.assertRaises(ValueError):
                converter_valor(invalido)


if __name__ == "__main__":
    unittest.main()

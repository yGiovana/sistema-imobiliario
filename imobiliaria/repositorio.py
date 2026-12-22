import json
from datetime import date
from pathlib import Path

from .contratos import ContratoAluguel, ContratoVenda
from .imobiliaria import Imobiliaria
from .imoveis import Apartamento, Casa, Status, Terreno
from .pessoas import Cliente, Corretor

TIPOS_IMOVEL = {classe.__name__: classe for classe in (Casa, Apartamento, Terreno)}

CAMPOS_COMUNS = ("codigo", "endereco", "bairro", "area", "valor_venda", "valor_aluguel")
CAMPOS_PROPRIOS = {
    "Casa": ("quartos", "tem_quintal"),
    "Apartamento": ("quartos", "andar", "condominio"),
    "Terreno": ("murado",),
}


class RepositorioJson:
    """Salva e carrega a imobiliária em um arquivo JSON.

    Fica separado das regras de negócio: para usar um banco de dados,
    basta criar outra classe com os métodos salvar e carregar.
    """

    def __init__(self, caminho):
        self.caminho = Path(caminho)

    def salvar(self, imobiliaria):
        dados = {
            "nome": imobiliaria.nome,
            "imoveis": [self._imovel_para_dict(i) for i in imobiliaria.imoveis.values()],
            "clientes": [vars(c) for c in imobiliaria.clientes.values()],
            "corretores": [vars(c) for c in imobiliaria.corretores.values()],
            "contratos": [self._contrato_para_dict(c) for c in imobiliaria.contratos.values()],
        }
        # Grava em um arquivo temporário para não perder os dados se algo falhar.
        temporario = self.caminho.with_name(self.caminho.name + ".tmp")
        # default=str converte Decimal e date em texto
        texto = json.dumps(dados, ensure_ascii=False, indent=2, default=str)
        temporario.write_text(texto, encoding="utf-8")
        temporario.replace(self.caminho)

    def carregar(self, nome_padrao="Imobiliária"):
        if not self.caminho.exists():
            return Imobiliaria(nome_padrao)

        dados = json.loads(self.caminho.read_text(encoding="utf-8"))
        imobiliaria = Imobiliaria(dados["nome"])
        for d in dados["imoveis"]:
            imobiliaria.imoveis[d["codigo"]] = self._dict_para_imovel(d)
        for d in dados["clientes"]:
            imobiliaria.clientes[d["codigo"]] = Cliente(**d)
        for d in dados["corretores"]:
            imobiliaria.corretores[d["codigo"]] = Corretor(**d)
        for d in dados["contratos"]:
            imobiliaria.contratos[d["codigo"]] = self._dict_para_contrato(d, imobiliaria)
        return imobiliaria

    @staticmethod
    def _imovel_para_dict(imovel):
        tipo = type(imovel).__name__
        dados = {campo: getattr(imovel, campo) for campo in CAMPOS_COMUNS + CAMPOS_PROPRIOS[tipo]}
        return {"tipo": tipo, "status": imovel.status.name, **dados}

    @staticmethod
    def _dict_para_imovel(dados):
        dados = dict(dados)
        classe = TIPOS_IMOVEL[dados.pop("tipo")]
        status = Status[dados.pop("status")]
        imovel = classe(**dados)
        if status is Status.VENDIDO:
            imovel.vender()
        elif status is Status.ALUGADO:
            imovel.alugar()
        return imovel

    @staticmethod
    def _contrato_para_dict(contrato):
        dados = {
            "tipo": contrato.tipo,
            "codigo": contrato.codigo,
            "imovel": contrato.imovel.codigo,
            "cliente": contrato.cliente.codigo,
            "corretor": contrato.corretor.codigo,
            "valor": contrato.valor,
            "data": contrato.data,
        }
        if isinstance(contrato, ContratoAluguel):
            dados["meses"] = contrato.meses
            dados["encerrado_em"] = contrato.encerrado_em
        return dados

    @staticmethod
    def _dict_para_contrato(dados, imobiliaria):
        comuns = (
            dados["codigo"],
            imobiliaria.imoveis[dados["imovel"]],
            imobiliaria.clientes[dados["cliente"]],
            imobiliaria.corretores[dados["corretor"]],
            dados["valor"],
            date.fromisoformat(dados["data"]),
        )
        if dados["tipo"] == ContratoVenda.tipo:
            return ContratoVenda(*comuns)
        encerrado_em = dados["encerrado_em"]
        return ContratoAluguel(
            *comuns, dados["meses"], date.fromisoformat(encerrado_em) if encerrado_em else None)

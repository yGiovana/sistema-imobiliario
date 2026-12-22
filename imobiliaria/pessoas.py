from .excecoes import ImobiliariaErro


class Pessoa:
    def __init__(self, codigo, nome, telefone):
        if not nome.strip():
            raise ImobiliariaErro("O nome é obrigatório.")
        self.codigo = codigo
        self.nome = nome
        self.telefone = telefone

    def __str__(self):
        return f"[{self.codigo}] {self.nome} - {self.telefone}"


class Cliente(Pessoa):
    def __init__(self, codigo, nome, telefone, email=""):
        super().__init__(codigo, nome, telefone)
        self.email = email


class Corretor(Pessoa):
    def __init__(self, codigo, nome, telefone, creci):
        super().__init__(codigo, nome, telefone)
        self.creci = creci

    def __str__(self):
        return f"{super().__str__()} - CRECI {self.creci}"

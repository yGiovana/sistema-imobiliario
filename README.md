# 🏠 Sistema de Imobiliária

Sistema de imobiliária em Python, para o terminal, com cadastro de imóveis, vendas, aluguéis e comissões. Feito para praticar **orientação a objetos**, usando só a biblioteca padrão.

## Funcionalidades

- Cadastro de casas, apartamentos, terrenos, clientes e corretores
- Busca de imóveis disponíveis por bairro, valor mensal e valor de venda
- Venda e aluguel, com bloqueio de imóveis já negociados
- Encerramento de aluguel com multa proporcional ao tempo que falta
- Comissão por corretor: 6% na venda e um mês de aluguel na locação
- Dados salvos automaticamente em arquivo JSON

Os percentuais e a multa são regras de exemplo, definidas em `contratos.py`.

## Como rodar

É preciso ter o Python 3.8 ou superior. Na raiz do projeto:

```bash
python -m imobiliaria            # salva os dados em dados.json
python -m imobiliaria --exemplo  # abre com dados fictícios, sem salvar
```

Exemplo da listagem:

```
[1] Casa - Rua das Flores, 10, Centro (120 m², 3 quarto(s), com quintal) - disponível
    Venda: R$ 350.000,00
    Aluguel: R$ 1.800,00 (total por mês: R$ 1.800,00)
[2] Apartamento - Av. Brasil, 500, Jardim (65 m², 2 quarto(s), 4º andar) - disponível
    Aluguel: R$ 1.200,00 (total por mês: R$ 1.550,00)
```

## Testes

```bash
python -m unittest
```

## Classes

```
Imovel (abstrata)        Pessoa            Contrato (abstrata)
├── Casa                 ├── Cliente       ├── ContratoVenda
├── Apartamento          └── Corretor      └── ContratoAluguel
└── Terreno
```

| Arquivo | Responsabilidade |
|---|---|
| `imoveis.py` | Tipos de imóvel, valores e status |
| `pessoas.py` | Clientes e corretores |
| `contratos.py` | Venda, aluguel, comissão e multa |
| `imobiliaria.py` | Cadastros, buscas e negociações |
| `repositorio.py` | Leitura e gravação em JSON |
| `menu.py` | Interface no terminal |

## Conceitos aplicados

- **Abstração:** `Imovel` e `Contrato` são classes abstratas
- **Herança:** cada tipo de imóvel, pessoa e contrato reaproveita a classe base
- **Polimorfismo:** `custo_mensal()` e `comissao()` mudam conforme o tipo
- **Encapsulamento:** valores validados com `@property`, e status alterado só por métodos
- **Composição:** a `Imobiliaria` reúne imóveis, pessoas e contratos
- **Exceções personalizadas** para as regras de negócio

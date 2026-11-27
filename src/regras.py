"""
Regras de negócio da Clínica Médica & Agendamento.

Funções:
1. validar_nome_paciente
2. validar_idade
3. validar_horario
4. calcular_valor_consulta
5. aplicar_desconto_idade
6. calcular_multa_cancelamento
"""

# Tabela de preços das consultas (valor sem convênio)
PRECOS_ESPECIALIDADES = {
    "clinico_geral": 150.0,
    "pediatria": 180.0,
    "dermatologia": 200.0,
    "cardiologia": 250.0,
}

# Desconto para quem tem convênio (50%)
DESCONTO_CONVENIO = 0.5

# Horário de funcionamento da clínica
HORA_ABERTURA = 8   
HORA_FECHAMENTO = 18  


def validar_nome_paciente(nome: str) -> str:
    """O nome deve ter entre 3 e 100 letras (sem contar espaços nas pontas)."""
    if not isinstance(nome, str):
        raise ValueError("Nome deve ser um texto")

    nome_limpo = nome.strip()

    if len(nome_limpo) < 3:
        raise ValueError("Nome deve ter pelo menos 3 caracteres")
    if len(nome_limpo) > 100:
        raise ValueError("Nome deve ter no máximo 100 caracteres")

    return nome_limpo


def validar_idade(idade: int) -> int:
    """A idade deve estar entre 0 e 120 anos."""
    if idade < 0:
        raise ValueError("Idade não pode ser negativa")
    if idade > 120:
        raise ValueError("Idade não pode ser maior que 120")

    return idade


def validar_horario(horario: str) -> str:
    """
    A clínica atende das 08:00 às 17:30, de 30 em 30 minutos.
    """
    partes = horario.split(":")
    if len(partes) != 2 or not partes[0].isdigit() or not partes[1].isdigit():
        raise ValueError("Horário deve estar no formato HH:MM")

    hora = int(partes[0])
    minuto = int(partes[1])

    if minuto not in (0, 30):
        raise ValueError("Consultas só podem começar em :00 ou :30")
    if hora < HORA_ABERTURA or hora >= HORA_FECHAMENTO:
        raise ValueError("Horário fora do funcionamento da clínica (08:00 às 17:30)")

    return f"{hora:02d}:{minuto:02d}"


def calcular_valor_consulta(especialidade: str, tem_convenio: bool) -> float:
    """Busca o preço da especialidade. Com convênio, paga 50%."""
    if especialidade not in PRECOS_ESPECIALIDADES:
        raise ValueError("Especialidade não atendida pela clínica")

    valor = PRECOS_ESPECIALIDADES[especialidade]

    if tem_convenio:
        valor = valor * (1 - DESCONTO_CONVENIO)

    return round(valor, 2)


def aplicar_desconto_idade(valor: float, idade: int) -> float:
    """
    Idosos (60 anos ou mais): 20% de desconto.
    Crianças (menos de 12 anos): 10% de desconto.
    Demais idades: sem desconto.
    """
    if valor < 0:
        raise ValueError("Valor não pode ser negativo")
    validar_idade(idade)

    if idade >= 60:
        return round(valor * 0.8, 2)
    if idade < 12:
        return round(valor * 0.9, 2)
    return round(valor, 2)


def calcular_multa_cancelamento(valor: float, horas_antecedencia: float) -> float:
    """
    24 horas ou mais de antecedência: sem multa.
    De 12 a menos de 24 horas: multa de 30%.
    Menos de 12 horas: multa de 50%.
    """
    if valor < 0:
        raise ValueError("Valor não pode ser negativo")
    if horas_antecedencia < 0:
        raise ValueError("Antecedência não pode ser negativa")

    if horas_antecedencia >= 24:
        return 0.0
    if horas_antecedencia >= 12:
        return round(valor * 0.3, 2)
    return round(valor * 0.5, 2)

"""API REST da Clínica Médica & Agendamento."""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from src.regras import (
    aplicar_desconto_idade,
    calcular_multa_cancelamento,
    calcular_valor_consulta,
    validar_horario,
    validar_idade,
    validar_nome_paciente,
)

app = FastAPI(title="Clínica Médica & Agendamento")

# "Banco de dados" em memória (é apagado quando a API reinicia)
AGENDAMENTOS_DB: list[dict] = []


class AgendamentoInput(BaseModel):
    paciente: str
    idade: int
    especialidade: str
    horario: str
    tem_convenio: bool = False


def buscar_agendamento(agendamento_id: int) -> dict:

    """Procura o agendamento pelo id. Se não achar, devolve 404."""
    
    for agendamento in AGENDAMENTOS_DB:
        if agendamento["id"] == agendamento_id:
            return agendamento
    raise HTTPException(status_code=404, detail="Agendamento não encontrado")


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.post("/agendamentos", status_code=201)
def criar_agendamento(dados: AgendamentoInput):
    try:
        paciente = validar_nome_paciente(dados.paciente)
        idade = validar_idade(dados.idade)
        horario = validar_horario(dados.horario)
        valor_base = calcular_valor_consulta(dados.especialidade, dados.tem_convenio)
        valor_final = aplicar_desconto_idade(valor_base, idade)
    except ValueError as erro:
        raise HTTPException(status_code=400, detail=str(erro))

    # Regra: não pode haver dois agendamentos no mesmo horário e especialidade
    for agendamento in AGENDAMENTOS_DB:
        if (
            agendamento["horario"] == horario
            and agendamento["especialidade"] == dados.especialidade
        ):
            raise HTTPException(status_code=400, detail="Horário já ocupado")

    # O novo id é o maior id existente + 1 (não repete mesmo após cancelamentos)
    
    novo_id = max([a["id"] for a in AGENDAMENTOS_DB], default=0) + 1

    novo = {
        "id": novo_id,
        "paciente": paciente,
        "idade": idade,
        "especialidade": dados.especialidade,
        "horario": horario,
        "tem_convenio": dados.tem_convenio,
        "valor_base": valor_base,
        "valor_final": valor_final,
    }
    AGENDAMENTOS_DB.append(novo)
    return novo


@app.get("/agendamentos")
def listar_agendamentos():
    return AGENDAMENTOS_DB


@app.get("/agendamentos/{agendamento_id}")
def obter_agendamento(agendamento_id: int):
    return buscar_agendamento(agendamento_id)


@app.delete("/agendamentos/{agendamento_id}")
def cancelar_agendamento(agendamento_id: int, horas_antecedencia: float):
    agendamento = buscar_agendamento(agendamento_id)

    try:
        multa = calcular_multa_cancelamento(
            agendamento["valor_final"], horas_antecedencia
        )
    except ValueError as erro:
        raise HTTPException(status_code=400, detail=str(erro))

    AGENDAMENTOS_DB.remove(agendamento)
    return {"mensagem": "Agendamento cancelado", "id": agendamento_id, "multa": multa}

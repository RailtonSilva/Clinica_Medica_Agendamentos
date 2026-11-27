"""
TESTES DE INTEGRAÇÃO / API - Clínica Médica & Agendamento
Usamos o TestClient para chamar a API como se fosse um navegador.
"""

from fastapi.testclient import TestClient

from src.app import app

client = TestClient(app)


# Pedido válido usado em vários testes
AGENDAMENTO_VALIDO = {
    "paciente": "Maria Silva",
    "idade": 65,
    "especialidade": "cardiologia",
    "horario": "09:00",
    "tem_convenio": False,
}


def criar_agendamento(**alteracoes):
    """Atalho: cria um agendamento (dá para trocar campos)."""
    dados = {**AGENDAMENTO_VALIDO, **alteracoes}
    return client.post("/agendamentos", json=dados)



# GET /health


def test_health_retorna_ok():
    resposta = client.get("/health")

    assert resposta.status_code == 200
    assert resposta.json() == {"status": "ok"}


# POST /agendamentos


def test_criar_agendamento_idoso_sem_convenio():
    # Act
    resposta = criar_agendamento()
    dados = resposta.json()

    # Assert
    assert resposta.status_code == 201
    assert dados["id"] == 1
    assert dados["paciente"] == "Maria Silva"
    assert dados["valor_base"] == 250.0    # cardiologia
    assert dados["valor_final"] == 200.0   # idoso: 20% de desconto


def test_criar_agendamento_crianca_com_convenio():
    resposta = criar_agendamento(
        paciente="Pedro", idade=8, especialidade="pediatria", tem_convenio=True
    )
    dados = resposta.json()

    assert resposta.status_code == 201
    assert dados["valor_base"] == 90.0     # 180 com 50% de convênio
    assert dados["valor_final"] == 81.0    # criança: mais 10% de desconto


def test_criar_agendamento_horario_fora_do_expediente():
    resposta = criar_agendamento(horario="19:00")

    assert resposta.status_code == 400
    assert "fora do funcionamento" in resposta.json()["detail"]


def test_criar_agendamento_especialidade_invalida():
    resposta = criar_agendamento(especialidade="ortopedia")

    assert resposta.status_code == 400
    assert resposta.json()["detail"] == "Especialidade não atendida pela clínica"


def test_criar_agendamento_nome_curto():
    resposta = criar_agendamento(paciente="Jo")

    assert resposta.status_code == 400
    assert resposta.json()["detail"] == "Nome deve ter pelo menos 3 caracteres"


def test_criar_agendamento_horario_ja_ocupado():
    # Arrange: o primeiro agendamento ocupa o horário
    criar_agendamento()

    # Act: tenta marcar outro no mesmo horário e especialidade
    resposta = criar_agendamento(paciente="José Santos")

    # Assert
    assert resposta.status_code == 400
    assert resposta.json()["detail"] == "Horário já ocupado"



# GET /agendamentos


def test_listar_sem_agendamentos_retorna_lista_vazia():
    resposta = client.get("/agendamentos")

    assert resposta.status_code == 200
    assert resposta.json() == []


def test_listar_mostra_agendamentos_criados():
    # Arrange
    criar_agendamento()
    criar_agendamento(paciente="Pedro", idade=8, especialidade="pediatria")

    # Act
    resposta = client.get("/agendamentos")
    lista = resposta.json()

    # Assert
    assert resposta.status_code == 200
    assert len(lista) == 2
    assert lista[0]["paciente"] == "Maria Silva"
    assert lista[1]["paciente"] == "Pedro"



# GET /agendamentos/{id}


def test_buscar_agendamento_existente():
    criado = criar_agendamento().json()

    resposta = client.get(f"/agendamentos/{criado['id']}")

    assert resposta.status_code == 200
    assert resposta.json() == criado


def test_buscar_agendamento_inexistente_retorna_404():
    resposta = client.get("/agendamentos/999")

    assert resposta.status_code == 404
    assert resposta.json()["detail"] == "Agendamento não encontrado"


# DELETE /agendamentos/{id}

def test_cancelar_com_antecedencia_sem_multa():
    criado = criar_agendamento().json()

    resposta = client.delete(f"/agendamentos/{criado['id']}?horas_antecedencia=48")

    assert resposta.status_code == 200
    assert resposta.json()["multa"] == 0.0

    # Depois de cancelar, o agendamento não existe mais
    assert client.get(f"/agendamentos/{criado['id']}").status_code == 404


def test_cancelar_em_cima_da_hora_cobra_multa():
    criado = criar_agendamento().json()   # valor_final = 200

    resposta = client.delete(f"/agendamentos/{criado['id']}?horas_antecedencia=2")

    assert resposta.status_code == 200
    assert resposta.json()["multa"] == 100.0   # 50% de 200


def test_cancelar_agendamento_inexistente_retorna_404():
    resposta = client.delete("/agendamentos/999?horas_antecedencia=48")

    assert resposta.status_code == 404


def test_cancelar_com_antecedencia_negativa_retorna_400():
    criado = criar_agendamento().json()

    resposta = client.delete(f"/agendamentos/{criado['id']}?horas_antecedencia=-5")

    assert resposta.status_code == 400
    assert resposta.json()["detail"] == "Antecedência não pode ser negativa"

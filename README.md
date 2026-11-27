# Clínica Médica & Agendamento — Testes e Qualidade de Software

Projeto de testes com pytest, FastAPI e GitHub Actions.

## Integrantes

| Nome |
|---|
| Railton da Silva Maranhão |
| Nicolas Andrade de Albuquerque |

## Regras de negócio (`src/regras.py`)

| Função | Regra |
|---|---|
| `validar_nome_paciente` | Nome com 3 a 100 caracteres (sem espaços nas pontas) |
| `validar_idade` | Idade de 0 a 120 anos |
| `validar_horario` | Formato HH:MM, das 08:00 às 17:30, só em :00 ou :30 |
| `calcular_valor_consulta` | Clínico geral R$150, Pediatria R$180, Dermatologia R$200, Cardiologia R$250. Convênio: 50% |
| `aplicar_desconto_idade` | 60+ anos: 20% de desconto. Menos de 12 anos: 10% |
| `calcular_multa_cancelamento` | 24h+ de antecedência: sem multa. 12h a 24h: 30%. Menos de 12h: 50% |

Entradas inválidas geram `ValueError`.

## Rotas da API (`src/app.py`)

| Método | Rota | O que faz |
|---|---|---|
| GET | `/health` | Verifica se a API está no ar |
| POST | `/agendamentos` | Cria um agendamento (201) |
| GET | `/agendamentos` | Lista os agendamentos |
| GET | `/agendamentos/{id}` | Busca um agendamento (404 se não existir) |
| DELETE | `/agendamentos/{id}?horas_antecedencia=N` | Cancela e calcula a multa |

## Como rodar

```bash
python -m venv .venv
# Windows: .venv\Scripts\Activate.ps1   |   Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt

pytest tests/unit -v  #testes unitarios
pytest tests/integration -v  #testes de integração
pytest --cov=src --cov-report=html --cov-report=term-missing   #cobertura
```

Para rodar a API: `uvicorn src.app:app --reload` e abra http://127.0.0.1:8000/docs

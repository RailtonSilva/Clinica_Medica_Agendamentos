import pytest

from src.app import AGENDAMENTOS_DB


@pytest.fixture(autouse=True)
def limpar_banco():
    """Antes de cada teste, esvazia a lista de agendamentos.
    Assim um teste não interfere no outro."""
    AGENDAMENTOS_DB.clear()
    yield
    AGENDAMENTOS_DB.clear()

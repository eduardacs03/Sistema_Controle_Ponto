import pytest
from app.main import create_app
from app.database import get_db_connection

@pytest.fixture
def client(tmp_path):
    db_file = str(tmp_path / "test_ponto.db")
    app = create_app(db_path=db_file)
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client

# TI01 - Integração entre cadastro e registro de ponto
def test_cadastro_e_registro_ponto(client):
    client.post(
        "/funcionarios",
        data={
            "nome": "Ana Souza",
            "cpf": "12345678901",
            "carga_diaria": "480",
            "carga_semanal": "2400"
        }
    )

    resposta = client.post(
        "/ponto",
        data={
            "funcionario_id": "1",
            "data": "2026-12-01",
            "entrada": "08:00",
            "inicio_intervalo": "12:00",
            "fim_intervalo": "13:00",
            "saida": "17:00"
        },
        follow_redirects=True
    )
    assert resposta.status_code == 200
    assert b"Marca" in resposta.data

    conn = get_db_connection(client.application.config["DB_PATH"])
    registro = conn.execute("SELECT * FROM registros_ponto WHERE funcionario_id = 1").fetchone()
    conn.close()
    assert registro is not None
    assert registro["minutos_trabalhados"] == 480

# TI02 - Integração entre registros de dois dias e espelho mensal
def test_gerar_espelho_mensal(client):
    client.post(
        "/funcionarios",
        data={
            "nome": "Bruno Lima",
            "cpf": "98765432100",
            "carga_diaria": "480",
            "carga_semanal": "2400"
        }
    )

    client.post(
        "/ponto",
        data={
            "funcionario_id": "1",
            "data": "2026-12-01",
            "entrada": "08:00",
            "inicio_intervalo": "12:00",
            "fim_intervalo": "13:00",
            "saida": "17:00"
        }
    )

    client.post(
        "/ponto",
        data={
            "funcionario_id": "1",
            "data": "2026-12-02",
            "entrada": "08:00",
            "inicio_intervalo": "12:00",
            "fim_intervalo": "13:00",
            "saida": "17:30"
        }
    )

    resposta = client.get("/espelho?funcionario_id=1&mes=12&ano=2026")
    assert resposta.status_code == 200
    assert b"08:00" in resposta.data
    assert b"08:30" in resposta.data
    assert b"Total: 16:30" in resposta.data
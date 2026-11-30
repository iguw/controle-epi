def test_raiz(client):
    resposta = client.get("/")
    assert resposta.status_code == 200


def test_listar_epis(client):
    resposta = client.get("/epis")
    assert resposta.status_code == 200
    assert resposta.json() == []


def test_buscar_epi_que_nao_existe(client):
    resposta = client.get("/epis/999")
    assert resposta.status_code == 404


def test_criar_epi_sem_token(client):
    resposta = client.post("/epis", json={"nome": "Capacete", "tipo": "Cabeça"})
    assert resposta.status_code == 401


def test_criar_usuario(client):
    resposta = client.post(
        "/usuarios", json={"email": "novo@email.com", "senha": "123456"}
    )
    assert resposta.status_code == 201
    assert "senha" not in resposta.json()


def test_login_com_senha_errada(client):
    client.post("/usuarios", json={"email": "teste@email.com", "senha": "123456"})
    resposta = client.post(
        "/login", data={"username": "teste@email.com", "password": "errada"}
    )
    assert resposta.status_code == 401


def test_criar_epi_com_token(client, headers):
    resposta = client.post(
        "/epis",
        json={"nome": "Capacete", "tipo": "Cabeça", "quantidade": 20},
        headers=headers,
    )
    assert resposta.status_code == 201
    assert resposta.json()["nome"] == "Capacete"


def test_quantidade_negativa_da_422(client, headers):
    resposta = client.post(
        "/epis",
        json={"nome": "Capacete", "tipo": "Cabeça", "quantidade": -1},
        headers=headers,
    )
    assert resposta.status_code == 422


def test_filtro_estoque_baixo(client, headers):
    client.post(
        "/epis",
        json={"nome": "Luva", "tipo": "Mãos", "quantidade": 2, "quantidade_minima": 10},
        headers=headers,
    )
    client.post(
        "/epis",
        json={"nome": "Capacete", "tipo": "Cabeça", "quantidade": 50, "quantidade_minima": 10},
        headers=headers,
    )

    resposta = client.get("/epis?estoque_baixo=true")
    assert resposta.status_code == 200
    assert len(resposta.json()) == 1
    assert resposta.json()[0]["nome"] == "Luva"


def test_apagar_epi(client, headers):
    client.post("/epis", json={"nome": "Óculos", "tipo": "Olhos"}, headers=headers)

    resposta = client.delete("/epis/1", headers=headers)
    assert resposta.status_code == 204

    resposta = client.get("/epis/1")
    assert resposta.status_code == 404
# API de Controle de EPIs

Projeto pessoal feito com FastAPI, SQLAlchemy e SQLite para controlar o estoque de EPIs. Tem login com JWT: as rotas GET são públicas e as de escrita (POST, PUT e DELETE) exigem token. Dá para filtrar os EPIs com estoque baixo.

## Como rodar

1. Baixe o projeto:
   ```
   git clone https://github.com/iguw/controle-epi-api.git
   cd controle-epi-api
   ```

2. Crie e ative o ambiente virtual:
   ```
   python -m venv venv
   venv\Scripts\activate
   ```
   (no Linux ou Mac: `source venv/bin/activate`)

3. Instale as dependências:
   ```
   pip install -r requirements.txt
   ```

4. Crie o banco com a migração:
   ```
   alembic upgrade head
   ```

5. Rode a API:
   ```
   uvicorn main:app --reload
   ```

6. Abra a documentação em http://127.0.0.1:8000/docs

## Como rodar os testes

```
pytest
```

## Como usar o login

1. Crie um usuário em `POST /usuarios`.
2. Clique em **Authorize** no Swagger e entre com o e-mail (no campo username) e a senha.
3. Agora o POST, PUT e DELETE de `/epis` funcionam. Sem o token, retornam 401.

## Estoque baixo

`GET /epis?estoque_baixo=true` mostra os EPIs com quantidade igual ou menor que a quantidade mínima.

## Autor

Guilherme Alves - [@iguw](https://github.com/iguw)
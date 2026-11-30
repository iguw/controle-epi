from sqlalchemy import Column, Integer, String
from database import Base


class EpiModel(Base):
    __tablename__ = "epis"

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String(100), nullable=False)
    tipo = Column(String(50), nullable=False)
    quantidade = Column(Integer, default=0)
    quantidade_minima = Column(Integer, default=5)


class UsuarioModel(Base):
    __tablename__ = "usuarios"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(100), unique=True, nullable=False, index=True)
    senha_hash = Column(String(200), nullable=False)
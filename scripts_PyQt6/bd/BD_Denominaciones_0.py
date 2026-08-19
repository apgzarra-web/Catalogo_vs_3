from sqlalchemy import Column, Integer, String
from scripts_PyQt6.bd.BD_Productos import Base

class Denominacion(Base):
    __tablename__ = 'denominacion'

    # Código numérico manual (ej: 1 para Rioja, 2 para Ribera...)
    id = Column(Integer, primary_key=True, autoincrement=False)
    nombre = Column(String, nullable=False)
    descripcion = Column(String)
    logo = Column(String)

    def __repr__(self):
        return f"<Denominacion(id={self.id}, nombre='{self.nombre}')>"
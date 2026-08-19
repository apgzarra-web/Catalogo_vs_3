from sqlalchemy import Column, Integer, String
from scripts_PyQt6.bd.BD_Productos import Base # Importamos la Base común

class Familia(Base):
    __tablename__ = 'familias'

    # Código manual (coincide con el ForeignKey('familias.codigo') de Productos)
    codigo = Column(Integer, primary_key=True, autoincrement=False)
    nombre = Column(String, nullable=False)
    descripcion = Column(String)
    logo = Column(String)
    orden = Column(Integer, default=0) # Para organizar el catálogo después

    def __repr__(self):
        return f"<Familia(codigo={self.codigo}, nombre='{self.nombre}')>"
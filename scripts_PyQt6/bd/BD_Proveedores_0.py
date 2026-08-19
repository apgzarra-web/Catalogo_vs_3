from sqlalchemy import Column, Integer, String, CheckConstraint
from scripts_PyQt6.bd.BD_Productos import Base # Importante: usamos la misma Base para que compartan el .db

class Proveedor(Base):
    __tablename__ = 'proveedores'

    # ID manual y positivo (Es la 'puerta' a la que llama el producto)
    id = Column(Integer, primary_key=True, autoincrement=False)
    nombre = Column(String, nullable=False)
    
    # Campo con validación especial para el motor
    web = Column(String, info={'tipo_control': 'url'})
    
    tagline = Column(String)
    
    # Logo puede ser el nombre del archivo o un código
    logo = Column(String)

    # Restricción para asegurar que el ID no sea negativo o cero
    __table_args__ = (
        CheckConstraint('id > 0', name='check_id_positivo'),
    )

    def __repr__(self):
        return f"<Proveedor(id={self.id}, nombre='{self.nombre}')>"
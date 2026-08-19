from sqlalchemy import Column, Integer, String, Float, CheckConstraint, ForeignKey
from sqlalchemy.orm import relationship, declarative_base

# AQUÍ DEFINIMOS LA BASE (solo una vez en todo el proyecto)
Base = declarative_base()

class Producto(Base):
    __tablename__ = 'productos'

    # 1. Identificación básica
    codigo = Column(Integer, primary_key=True, autoincrement=False)
    nombre = Column(String, nullable=False)
    unidades = Column(Integer, default=0)
    precio = Column(Float, default=0.0)

    # 2. Claves Foráneas (Columnas físicas que guardan el número)
    # Importante: El texto en ForeignKey debe coincidir con el __tablename__ de los otros archivos
    proveedor_id = Column(Integer, ForeignKey('proveedores.id'), nullable=False)
    familia_id = Column(Integer, ForeignKey('familias.codigo'), nullable=False)
    denominacion_id = Column(Integer, ForeignKey('denominacion.id'), nullable=True)

    # 3. Relaciones (Para acceder a los objetos completos desde Python)
    # Usamos nombres distintos a las columnas anteriores para no sobrescribirlas
    proveedor = relationship("Proveedor")
    familia = relationship("Familia")
    denominacion = relationship("Denominacion")

    # 4. Campos adicionales
    promocion = Column(Integer, nullable=True)
    sin_cargo = Column(Integer, nullable=True)
    hoja = Column(String)
    
    # Metadatos para el Motor de Tratamiento
    filtros = Column(String, info={
        'tipo_control': 'seleccion', 
        'opciones': {'1': 'AS', '2': 'LE', '3': 'AS, LE'}
    })
    metadata_url = Column(String, info={'tipo_control': 'url'})
    foto = Column(String)

    # 5. Restricciones de seguridad
    __table_args__ = (
        CheckConstraint('precio >= 0', name='check_precio_positivo'),
        CheckConstraint('unidades >= 0', name='check_unidades_positivo'),
    )

    def __repr__(self):
        return f"<Producto(codigo={self.codigo}, nombre='{self.nombre}', precio={self.precio})>"
"""
models.py
---------
Modelos SQLAlchemy que representan las tablas de gestion.db.

IMPORTANTE: Los tipos aquí declarados coinciden con la BD real (verificado).
  - Todos los 'codigo' son INTEGER en SQLite → Column(Integer)
  - promocion y sin_cargo son INTEGER en SQLite → Column(Integer)
  - Las relaciones entre tablas se navegan via relationship()
"""

from sqlalchemy import Column, String, Integer, Float, ForeignKey, Date, Text
from sqlalchemy.orm import declarative_base, relationship


Base = declarative_base()


# ---------------------------------------------------------------------------
# Proveedor
# ---------------------------------------------------------------------------

class Proveedor(Base):
    __tablename__ = "proveedores"

    codigo  = Column(Integer, primary_key=True)
    nombre  = Column(String,  nullable=False)
    web     = Column(String,  nullable=True)
    tagline = Column(String,  nullable=True)
    logo    = Column(String,  nullable=True)  # nombre base del archivo, sin extensión

    productos = relationship("Producto", back_populates="proveedor")

    def __repr__(self):
        return f"<Proveedor(codigo={self.codigo}, nombre='{self.nombre}')>"


# ---------------------------------------------------------------------------
# Familia
# ---------------------------------------------------------------------------

class Familia(Base):
    __tablename__ = "familias"

    codigo      = Column(Integer, primary_key=True)
    nombre      = Column(String,  nullable=False)
    descripcion = Column(String,  nullable=True)
    orden       = Column(Integer, nullable=True, default=0)
    logo        = Column(String,  nullable=True)

    productos = relationship("Producto", back_populates="familia")

    def __repr__(self):
        return f"<Familia(codigo={self.codigo}, nombre='{self.nombre}', orden={self.orden})>"


# ---------------------------------------------------------------------------
# Denominacion
# ---------------------------------------------------------------------------

class Denominacion(Base):
    __tablename__ = "denominacion"  # nombre exacto de la tabla en SQLite

    codigo      = Column(Integer, primary_key=True)
    nombre      = Column(String,  nullable=False)
    descripcion = Column(String,  nullable=True)
    logo        = Column(String,  nullable=True)

    productos = relationship("Producto", back_populates="denominacion")

    def __repr__(self):
        return f"<Denominacion(codigo={self.codigo}, nombre='{self.nombre}')>"


# ---------------------------------------------------------------------------
# Hoja
# ---------------------------------------------------------------------------

class Hoja(Base):
    __tablename__ = "hojas"

    id     = Column(Integer, primary_key=True, autoincrement=True)
    nombre = Column(String,  nullable=False)
    orden  = Column(Integer, nullable=True, default=0)

    def __repr__(self):
        return f"<Hoja(id={self.id}, nombre='{self.nombre}', orden={self.orden})>"


# ---------------------------------------------------------------------------
# Producto
# ---------------------------------------------------------------------------

class Producto(Base):
    __tablename__ = "productos"

    codigo          = Column(Integer, primary_key=True)
    nombre          = Column(String,  nullable=False)
    unidades        = Column(Integer, nullable=True)
    precio          = Column(Float,   nullable=True, default=0.0)

    proveedor_id    = Column(Integer, ForeignKey("proveedores.codigo"), nullable=False)
    familia_id      = Column(Integer, ForeignKey("familias.codigo"),    nullable=False)
    denominacion_id = Column(Integer, ForeignKey("denominacion.codigo"), nullable=True)
    # INTEGER en BD — valores numéricos (ej: 5 unidades de promoción)
    promocion       = Column(Integer, nullable=True)
    sin_cargo       = Column(Integer, nullable=True)

    filtros         = Column(String,  nullable=True)   # ej: "AS, LE"
    metadata_url    = Column(String,  nullable=True)
    foto            = Column(String,  nullable=True)
    hoja            = Column(String,  nullable=True)   # nombre de hoja (legado)
    precio_compra   = Column(Float,   nullable=True)   # P.M.E. — confidencial

    # Relaciones
    proveedor    = relationship("Proveedor",    back_populates="productos")
    familia      = relationship("Familia",      back_populates="productos")
    denominacion = relationship("Denominacion", back_populates="productos")

    def __repr__(self):
        return f"<Producto(codigo={self.codigo}, nombre='{self.nombre}', precio={self.precio})>"


# ---------------------------------------------------------------------------
# Promocion
# ---------------------------------------------------------------------------

class Promocion(Base):
    __tablename__ = "promociones"

    id            = Column(Integer, primary_key=True, autoincrement=True)
    nombre        = Column(String,  nullable=False)
    fecha_inicio  = Column(Date,    nullable=False)
    fecha_fin     = Column(Date,    nullable=False)
    observaciones = Column(Text,    nullable=True)

    lineas = relationship("PromocionLinea", back_populates="promocion",
                          cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Promocion(id={self.id}, nombre='{self.nombre}')>"


# ---------------------------------------------------------------------------
# PromocionLinea
# ---------------------------------------------------------------------------

TIPOS_PROMO = ("unidades", "descuento", "precio_fijo")

class PromocionLinea(Base):
    __tablename__ = "promocion_lineas"

    id            = Column(Integer, primary_key=True, autoincrement=True)
    promocion_id  = Column(Integer, ForeignKey("promociones.id"), nullable=False)
    producto_id   = Column(Integer, ForeignKey("productos.codigo"), nullable=False)

    # Tipo de promoción: "unidades" | "descuento" | "precio_fijo"
    tipo          = Column(String,  nullable=False)

    # Campos según tipo
    uds_compra    = Column(Integer, nullable=True)   # tipo = unidades
    uds_regalo    = Column(Integer, nullable=True)   # tipo = unidades
    descuento_pct = Column(Float,   nullable=True)   # tipo = descuento
    precio_fijo   = Column(Float,   nullable=True)   # tipo = precio_fijo

    # Relaciones
    promocion = relationship("Promocion", back_populates="lineas")
    producto  = relationship("Producto")

    def precio_nuevo(self, precio_tarifa: float) -> float:
        """Calcula el precio promocional a partir del precio de tarifa."""
        if self.tipo == "unidades" and self.uds_compra and self.uds_regalo:
            total_uds = self.uds_compra + self.uds_regalo
            return round(precio_tarifa * self.uds_compra / total_uds, 2)
        elif self.tipo == "descuento" and self.descuento_pct:
            return round(precio_tarifa * (1 - self.descuento_pct / 100), 2)
        elif self.tipo == "precio_fijo" and self.precio_fijo is not None:
            return self.precio_fijo
        return precio_tarifa

    def descripcion_promo(self) -> str:
        """Texto descriptivo de la promoción para mostrar en la slide."""
        if self.tipo == "unidades":
            return f"{self.uds_compra} + {self.uds_regalo}"
        elif self.tipo == "descuento":
            return f"−{self.descuento_pct:.0f}%"
        elif self.tipo == "precio_fijo":
            return "PRECIO ESPECIAL"
        return ""

    def __repr__(self):
        return f"<PromocionLinea(id={self.id}, producto_id={self.producto_id}, tipo='{self.tipo}')>"

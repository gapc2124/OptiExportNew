from pydantic import BaseModel
from typing import List, Optional

# 1. Modelo base de un Producto (Este es el que faltaba)
class ProductoInput(BaseModel):
    id: str = "UNKNOWN"
    nombre: str
    largo: float
    ancho: float
    alto: float
    cantidad: int = 1
    grupo: str = "General"

# 2. Modelo de una Caja ya colocada
class CajaColocada(BaseModel):
    producto_id: str
    nombre: str
    grupo: str
    # Dimensiones
    largo: float
    ancho: float
    alto: float
    # Coordenadas exactas
    x: float
    y: float
    z: float
    rotacion: int = 0

# 3. Modelo del Resultado Final
class ResultadoContenedor(BaseModel):
    contenedor_id: int
    tipo: str = "20ft Standard"
    items: List[CajaColocada] = []
    volumen_total_ocupado: float = 0.0
    porcentaje_uso: float = 0.0
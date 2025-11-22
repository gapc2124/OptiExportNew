from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from app.database import Neo4jDriver
from app.algorithms import optimizar_contenedor
from app.models import ResultadoContenedor
from typing import List

app = FastAPI(title="Nuevo OptiExport 3D API")

# Configuración CORS (Para que el Frontend pueda hablar con este Backend)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Permite cualquier origen (útil para desarrollo)
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def read_root():
    return {"mensaje": "🚀 Backend OptiExport 3D Operativo"}

@app.post("/optimizar/{pedido_id}", response_model=List[ResultadoContenedor])
def generar_plan_carga(pedido_id: str):
    print(f"📩 Recibida solicitud para optimizar pedido: {pedido_id}")
    
    driver = None
    try:
        # 1. Conectar a Base de Datos
        driver = Neo4jDriver()
        
        # 2. Obtener productos del pedido
        # OJO: Actualizamos la query aquí para traernos también el ID del producto
        query = """
        MATCH (ped:Pedido {id: $pedido_id})-[r:CONTIENE]->(p:Producto)
        MATCH (p)-[:PERTENECE_A]->(g:GrupoCompatibilidad)
        RETURN p.id as id, 
               p.nombre as producto, 
               p.largo as l, p.ancho as w, p.alto as h,
               r.cantidad as cantidad_pedida,
               g.nombre as tipo
        """
        with driver.driver.session() as session:
            result = session.run(query, pedido_id=pedido_id)
            productos_raw = [record.data() for record in result]

        if not productos_raw:
            raise HTTPException(status_code=404, detail=f"Pedido {pedido_id} no encontrado o vacío")

        print(f"📦 Productos recuperados: {len(productos_raw)} tipos de items.")

        # 3. Ejecutar Algoritmo de Estiba
        resultados = optimizar_contenedor(productos_raw)
        
        print(f"✅ Optimización completada: {len(resultados)} contenedores generados.")
        return resultados

    except Exception as e:
        print(f"🔥 Error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    
    finally:
        if driver:
            driver.close()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="127.0.0.1", port=8000, reload=True)
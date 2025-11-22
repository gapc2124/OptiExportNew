from neo4j import GraphDatabase
import os
from dotenv import load_dotenv

# Mensaje inicial para confirmar ejecución
print("📂 Cargando módulo de base de datos...")

# 1. Cargar las credenciales
load_dotenv()

URI = os.getenv("NEO4J_URI")
USER = os.getenv("NEO4J_USER")
PASSWORD = os.getenv("NEO4J_PASSWORD")

class Neo4jDriver:
    def __init__(self):
        # Validación básica de variables
        if not URI:
            print("❌ ERROR: La variable NEO4J_URI está vacía o no se leyó.")
            raise ValueError("Revisa el archivo .env")
        if not PASSWORD:
            print("❌ ERROR: La variable NEO4J_PASSWORD está vacía.")
            raise ValueError("Revisa el archivo .env")

        print(f"🔌 Intentando conectar a: {URI} (Usuario: {USER})")
        
        try:
            # Intentamos conectar
            self.driver = GraphDatabase.driver(URI, auth=(USER, PASSWORD))
            
            # Verificación de conectividad (Ping)
            self.driver.verify_connectivity()
            print("✅ ¡CONEXIÓN EXITOSA! Neo4j respondió correctamente.")
            
        except Exception as e:
            print(f"\n❌ FALLÓ LA CONEXIÓN. Detalles del error:")
            print(f"{e}")
            print("-" * 30)
            print("💡 PISTA: Si estás en Mac, podría ser un problema de certificados SSL.")
            raise e

    def close(self):
        if hasattr(self, 'driver') and self.driver:
            self.driver.close()
            print("🔒 Conexión cerrada.")

    def obtener_productos_de_pedido(self, pedido_id):
        query = """
        MATCH (ped:Pedido {id: $pedido_id})-[r:CONTIENE]->(p:Producto)
        MATCH (p)-[:PERTENECE_A]->(g:GrupoCompatibilidad)
        RETURN p.nombre as producto, 
               p.largo as l, p.ancho as w, p.alto as h,
               r.cantidad as cantidad_pedida,
               g.nombre as tipo
        """
        with self.driver.session() as session:
            result = session.run(query, pedido_id=pedido_id)
            return [record.data() for record in result]

# ==========================================
# BLOQUE DE PRUEBA
# ==========================================
if __name__ == "__main__":
    print("🚀 Iniciando script de prueba...")
    try:
        db = Neo4jDriver()
        
        pedido_prueba = "ORD-2025-001"
        print(f"🔍 Consultando pedido: {pedido_prueba}...")
        items = db.obtener_productos_de_pedido(pedido_prueba)
        
        if items:
            print(f"📦 Resultados encontrados: {len(items)}")
            print(items)
        else:
            print("⚠️ No se encontraron datos (¿El pedido existe en la DB?).")
            
        db.close()
    except Exception:
        print("🔥 El programa terminó por un error.")
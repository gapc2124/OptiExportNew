from app.database import Neo4jDriver

def cargar_datos_prueba():
    print("🌱 Iniciando siembra de datos (Seeding)...")
    
    # Las instrucciones Cypher para crear todo desde cero
    comandos = """
    // 1. Limpiar DB
    MATCH (n) DETACH DELETE n;
    
    // 2. Crear Grupos
    CREATE (gSeco:GrupoCompatibilidad {nombre: 'General_Seco'});
    CREATE (gRefri:GrupoCompatibilidad {nombre: 'Perecible_Refrigerado'});

    // 3. Crear Productos
    CREATE (p1:Producto {id: 'PROD-001', nombre: 'Caja Grande Textil', largo: 1.0, ancho: 1.0, alto: 1.0})
    MERGE (p1)-[:PERTENECE_A]->(gSeco);

    CREATE (p2:Producto {id: 'PROD-002', nombre: 'Caja Pequeña Electrónica', largo: 0.5, ancho: 0.5, alto: 0.5})
    MERGE (p2)-[:PERTENECE_A]->(gSeco);

    // 4. Crear el Pedido ORD-2025-001
    CREATE (ped:Pedido {id: 'ORD-2025-001', cliente: 'Supermercados Lima', fecha: '2025-11-22'});

    // 5. Relacionar Pedido con Productos
    WITH ped
    MATCH (p1:Producto {id: 'PROD-001'})
    CREATE (ped)-[:CONTIENE {cantidad: 10}]->(p1);

    WITH ped
    MATCH (p2:Producto {id: 'PROD-002'})
    CREATE (ped)-[:CONTIENE {cantidad: 50}]->(p2);
    """

    try:
        driver = Neo4jDriver()
        # Dividimos los comandos por punto y coma si fuera necesario, 
        # pero Neo4j driver suele aceptar bloques si están bien formados.
        # Para asegurar, ejecutamos todo el bloque como una sola transacción.
        
        with driver.driver.session() as session:
            # Ejecutamos el bloque Cypher
            # Nota: En Python a veces es mejor ejecutar comando por comando si son complejos,
            # pero para este script de inicio, un bloque suele funcionar.
            
            # Hack: Ejecutamos por partes para evitar errores de sintaxis en bloque
            session.run("MATCH (n) DETACH DELETE n")
            print("   🧹 Limpieza completada.")
            
            session.run("CREATE (g:GrupoCompatibilidad {nombre: 'General_Seco'})")
            session.run("CREATE (g:GrupoCompatibilidad {nombre: 'Perecible_Refrigerado'})")
            print("   🏷️  Grupos creados.")
            
            session.run("""
                MATCH (g:GrupoCompatibilidad {nombre: 'General_Seco'})
                CREATE (p:Producto {id: 'PROD-001', nombre: 'Caja Grande Textil', largo: 1.0, ancho: 1.0, alto: 1.0})
                CREATE (p)-[:PERTENECE_A]->(g)
            """)
            session.run("""
                MATCH (g:GrupoCompatibilidad {nombre: 'General_Seco'})
                CREATE (p:Producto {id: 'PROD-002', nombre: 'Caja Pequeña Electrónica', largo: 0.5, ancho: 0.5, alto: 0.5})
                CREATE (p)-[:PERTENECE_A]->(g)
            """)
            print("   📦 Productos creados.")
            
            session.run("CREATE (ped:Pedido {id: 'ORD-2025-001', cliente: 'Supermercados Lima'})")
            
            session.run("""
                MATCH (ped:Pedido {id: 'ORD-2025-001'}), (p:Producto {id: 'PROD-001'})
                CREATE (ped)-[:CONTIENE {cantidad: 10}]->(p)
            """)
            session.run("""
                MATCH (ped:Pedido {id: 'ORD-2025-001'}), (p:Producto {id: 'PROD-002'})
                CREATE (ped)-[:CONTIENE {cantidad: 50}]->(p)
            """)
            print("   📝 Pedido generado correctamente.")

        driver.close()
        print("\n✅ ¡Base de datos poblada con éxito!")

    except Exception as e:
        print(f"\n🔥 Error al poblar datos: {e}")

if __name__ == "__main__":
    cargar_datos_prueba() 
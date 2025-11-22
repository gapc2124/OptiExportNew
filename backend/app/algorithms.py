from app.models import ProductoInput, CajaColocada, ResultadoContenedor
from typing import List

# Dimensiones de un Contenedor Estándar de 20 pies (en metros)
CONT_LARGO = 5.9  # Dejamos un margen de seguridad (real es 6.0)
CONT_ANCHO = 2.35 # Margen (real es 2.4)
CONT_ALTO = 2.39  # Margen (real es 2.4 o 2.6 en High Cube)

def se_superponen(caja1: CajaColocada, caja2: CajaColocada) -> bool:
    """
    Matemática pura: Verifica si dos cajas chocan en el espacio 3D.
    Retorna True si hay colisión.
    """
    # Verificar eje X (Largo)
    no_x = (caja1.x + caja1.largo <= caja2.x) or (caja2.x + caja2.largo <= caja1.x)
    # Verificar eje Y (Ancho/Profundidad)
    no_y = (caja1.y + caja1.ancho <= caja2.y) or (caja2.y + caja2.ancho <= caja1.y)
    # Verificar eje Z (Alto)
    no_z = (caja1.z + caja1.alto <= caja2.z) or (caja2.z + caja2.alto <= caja1.z)

    # Si NO chocan en X, ni en Y, ni en Z -> No hay colisión
    if no_x or no_y or no_z:
        return False
    return True

def encontrar_posicion(candidata: CajaColocada, colocadas: List[CajaColocada]) -> bool:
    """
    Intenta encontrar coordenadas (x, y, z) válidas para la candidata
    probando puntos de anclaje generados por las cajas ya puestas.
    """
    # Puntos potenciales: El origen + las esquinas de las cajas existentes
    puntos_potenciales = [(0.0, 0.0, 0.0)]
    
    for c in colocadas:
        # Generamos puntos "pegados" a las cajas existentes (Estrategia Deepest Bottom Left)
        puntos_potenciales.append((c.x + c.largo, c.y, c.z)) # A la derecha
        puntos_potenciales.append((c.x, c.y + c.ancho, c.z)) # Atrás
        puntos_potenciales.append((c.x, c.y, c.z + c.alto)) # Arriba

    # Ordenamos los puntos para llenar primero al fondo, abajo y a la izquierda
    # Orden de prioridad: Z (piso), Y (fondo), X (izquierda)
    puntos_potenciales.sort(key=lambda p: (p[2], p[1], p[0]))

    for px, py, pz in puntos_potenciales:
        # 1. Verificar si la caja se sale del contenedor
        if (px + candidata.largo > CONT_LARGO) or \
           (py + candidata.ancho > CONT_ANCHO) or \
           (pz + candidata.alto > CONT_ALTO):
            continue # Se sale, probamos otro punto

        # 2. Asignar temporalmente la posición
        candidata.x = px
        candidata.y = py
        candidata.z = pz

        # 3. Verificar colisión con TODAS las cajas ya puestas
        choca = False
        for existente in colocadas:
            if se_superponen(candidata, existente):
                choca = True
                break
        
        if not choca:
            return True # ¡Encontramos lugar!

    return False # No cupo en ningún lado

def optimizar_contenedor(productos_db: List[dict]) -> List[ResultadoContenedor]:
    """
    Algoritmo Principal: Recibe datos crudos de Neo4j y retorna contenedores llenos.
    """
    # 1. Convertir diccionarios a objetos y expandir cantidades
    cola_items = []
    for item in productos_db:
        cantidad = item.get('cantidad_pedida', 1)
        for _ in range(cantidad):
            # Creamos una "CajaColocada" pero sin coordenadas todavía
            caja = CajaColocada(
                producto_id=item.get('id', 'UNK'), # Aseguramos que el ID venga de la query
                nombre=item['producto'],
                grupo=item['tipo'],
                largo=item['l'], ancho=item['w'], alto=item['h'],
                x=0, y=0, z=0 # Temporales
            )
            cola_items.append(caja)

    # 2. Ordenar: Las más voluminosas primero (Heurística clave)
    cola_items.sort(key=lambda c: c.largo * c.ancho * c.alto, reverse=True)

    contenedores = []
    contenedor_actual_id = 1
    items_contenedor_actual = []
    
    # 3. Llenado
    while cola_items:
        caja_a_procesar = cola_items.pop(0)
        
        # Intentar colocar en el contenedor actual
        colocada = encontrar_posicion(caja_a_procesar, items_contenedor_actual)
        
        if colocada:
            items_contenedor_actual.append(caja_a_procesar)
        else:
            # Si no cabe, cerramos este contenedor y abrimos uno nuevo
            # Guardamos el actual
            vol_ocupado = sum(c.largo * c.ancho * c.alto for c in items_contenedor_actual)
            vol_total = CONT_LARGO * CONT_ANCHO * CONT_ALTO
            
            contenedores.append(ResultadoContenedor(
                contenedor_id=contenedor_actual_id,
                items=items_contenedor_actual,
                volumen_total_ocupado=round(vol_ocupado, 2),
                porcentaje_uso=round((vol_ocupado / vol_total) * 100, 2)
            ))
            
            # Nuevo contenedor
            contenedor_actual_id += 1
            items_contenedor_actual = []
            
            # Reintentamos colocar la caja en el nuevo contenedor vacío (ahora sí cabrá)
            # Reset de coordenadas a 0,0,0 para probar
            caja_a_procesar.x = 0
            caja_a_procesar.y = 0
            caja_a_procesar.z = 0
            encontrar_posicion(caja_a_procesar, items_contenedor_actual)
            items_contenedor_actual.append(caja_a_procesar)

    # Guardar el último contenedor si tiene algo
    if items_contenedor_actual:
        vol_ocupado = sum(c.largo * c.ancho * c.alto for c in items_contenedor_actual)
        vol_total = CONT_LARGO * CONT_ANCHO * CONT_ALTO
        contenedores.append(ResultadoContenedor(
            contenedor_id=contenedor_actual_id,
            items=items_contenedor_actual,
            volumen_total_ocupado=round(vol_ocupado, 2),
            porcentaje_uso=round((vol_ocupado / vol_total) * 100, 2)
        ))

    return contenedores
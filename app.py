import random
import math

# --- 1. Generación del Problema y Cálculo de Distancia ---

def crear_ubicaciones(num_ubicaciones):
    """
    Crea una lista de coordenadas (x, y) aleatorias para las ubicaciones.
    La primera ubicación (índice 0) es la central de la empresa (origen).
    """
    # Usaremos coordenadas entre 0 y 200 para el mapa 2D
    return [(random.randint(0, 200), random.randint(0, 200)) for _ in range(num_ubicaciones)]

def calcular_distancia(u1, u2):
    """Calcula la distancia euclidiana entre dos ubicaciones (coordenadas)."""
    return math.sqrt((u1[0] - u2[0])**2 + (u1[1] - u2[1])**2)

def calcular_distancia_total(ruta, ubicaciones):
    """
    Calcula la distancia total de una ruta (cromosoma).
    La ruta es una permutación de índices de ubicaciones.
    """
    distancia = 0
    # Empezamos en la central (índice 0) y vamos a la primera de la ruta
    distancia += calcular_distancia(ubicaciones[0], ubicaciones[ruta[0]])

    # Sumamos las distancias entre las ubicaciones de la ruta
    for i in range(len(ruta) - 1):
        distancia += calcular_distancia(ubicaciones[ruta[i]], ubicaciones[ruta[i+1]])

    # Volvemos desde la última ubicación de la ruta hasta la central (origen)
    distancia += calcular_distancia(ubicaciones[ruta[-1]], ubicaciones[0])
    
    return distancia

# --- 2. Representación y Población Inicial ---

def crear_cromosoma(num_ubicaciones):
    """
    Crea un cromosoma (ruta). Es una permutación aleatoria de las
    ubicaciones *a visitar* (es decir, todas menos la central, índice 0).
    """
    # Los índices van de 1 a num_ubicaciones-1
    ruta = list(range(1, num_ubicaciones))
    random.shuffle(ruta)
    return ruta

def crear_poblacion(tamano_poblacion, num_ubicaciones):
    """Crea la población inicial de rutas aleatorias."""
    return [crear_cromosoma(num_ubicaciones) for _ in range(tamano_poblacion)]

# --- 3. Función de Aptitud ---

def calcular_aptitud(poblacion, ubicaciones):
    """
    Calcula la aptitud de cada cromosoma en la población.
    Devuelve una lista de tuplas (cromosoma, aptitud).
    """
    poblacion_con_aptitud = []
    for cromosoma in poblacion:
        distancia = calcular_distancia_total(cromosoma, ubicaciones)
        # Aptitud = 1 / distancia. Evitamos dividir por cero si la distancia fuera 0.
        aptitud = 1.0 / (distancia + 1e-6) 
        poblacion_con_aptitud.append((cromosoma, aptitud))
    
    # Ordenamos la población por aptitud (de mayor a menor)
    return sorted(poblacion_con_aptitud, key=lambda x: x[1], reverse=True)

# --- 4. Operadores Genéticos ---

def seleccion_por_torneo(poblacion_con_aptitud, k=5):
    """
    Selecciona un padre usando selección por torneo.
    'k' es el tamaño del torneo.
    """
    # Seleccionamos 'k' individuos aleatorios de la población
    torneo = random.sample(poblacion_con_aptitud, k)
    
    # El ganador del torneo es el de mayor aptitud
    ganador = max(torneo, key=lambda x: x[1])
    return ganador[0] # Devolvemos solo el cromosoma (la ruta)

def cruce_por_orden(padre1, padre2):
    """
    Implementa el Cruce por Orden (Order Crossover - OX).
    """
    tamano = len(padre1)
    hijo = [None] * tamano
    
    # 1. Seleccionar un subsegmento aleatorio del padre1
    inicio, fin = sorted(random.sample(range(tamano), 2))
    
    # 2. Copiar el subsegmento del padre1 al hijo
    hijo[inicio:fin+1] = padre1[inicio:fin+1]
    
    # 3. Rellenar los genes restantes del padre2
    puntero_padre2 = 0
    puntero_hijo = 0
    
    genes_en_hijo = set(hijo[inicio:fin+1])
    
    while None in hijo:
        # Si el puntero del hijo está en el segmento copiado, lo saltamos
        if puntero_hijo >= inicio and puntero_hijo <= fin:
            puntero_hijo += 1
            continue
            
        # Buscamos el siguiente gen en padre2 que NO esté ya en el hijo
        gen_padre2 = padre2[puntero_padre2]
        puntero_padre2 += 1
        
        if gen_padre2 not in genes_en_hijo:
            hijo[puntero_hijo] = gen_padre2
            puntero_hijo += 1
            
    return hijo

def mutacion_intercambio(cromosoma, prob_mutacion):
    """
    Mutación por intercambio de posiciones (Swap Mutation).
    """
    if random.random() < prob_mutacion:
        # Seleccionar dos índices aleatorios para intercambiar
        idx1, idx2 = random.sample(range(len(cromosoma)), 2)
        
        # Intercambiar
        cromosoma[idx1], cromosoma[idx2] = cromosoma[idx2], cromosoma[idx1]
        
    return cromosoma

# --- 5. Algoritmo Genético Principal ---

def algoritmo_genetico(num_ubicaciones, tamano_poblacion, num_generaciones, prob_mutacion, tamano_torneo, elitismo=True):
    
    # 1. Crear ubicaciones (el mapa)
    ubicaciones = crear_ubicaciones(num_ubicaciones)
    
    # 2. Crear población inicial
    poblacion = crear_poblacion(tamano_poblacion, num_ubicaciones)
    
    mejor_ruta_global = None
    mejor_distancia_global = float('inf')

    print(f"--- Iniciando AG para {num_ubicaciones} ubicaciones ---")
    print(f"Ubicación Central (Origen): {ubicaciones[0]}")

    for gen in range(num_generaciones):
        # 3. Calcular aptitud
        poblacion_con_aptitud = calcular_aptitud(poblacion, ubicaciones)
        
        # Guardar el mejor de esta generación
        mejor_ruta_gen, mejor_aptitud_gen = poblacion_con_aptitud[0]
        mejor_distancia_gen = 1.0 / mejor_aptitud_gen
        
        if mejor_distancia_gen < mejor_distancia_global:
            mejor_distancia_global = mejor_distancia_gen
            mejor_ruta_global = mejor_ruta_gen
            
        if (gen + 1) % 20 == 0:
            print(f"Generación {gen+1}/{num_generaciones} | Mejor Distancia: {mejor_distancia_global:.2f}")

        # 4. Crear nueva generación
        nueva_poblacion = []
        
        # Elitismo: Conservamos al mejor individuo
        if elitismo:
            nueva_poblacion.append(mejor_ruta_gen)
            
        # Rellenar el resto de la población
        while len(nueva_poblacion) < tamano_poblacion:
            # 5. Selección
            padre1 = seleccion_por_torneo(poblacion_con_aptitud, tamano_torneo)
            padre2 = seleccion_por_torneo(poblacion_con_aptitud, tamano_torneo)
            
            # 6. Cruce
            hijo = cruce_por_orden(padre1, padre2)
            
            # 7. Mutación
            hijo = mutacion_intercambio(hijo, prob_mutacion)
            
            nueva_poblacion.append(hijo)
            
        poblacion = nueva_poblacion
        
    print("--- Simulación Finalizada ---")
    print(f"Mejor ruta encontrada: [0] -> {mejor_ruta_global} -> [0]")
    print(f"Mejor distancia total: {mejor_distancia_global:.2f}")
    return mejor_ruta_global, mejor_distancia_global, ubicaciones

# --- 6. Ejecución y Pruebas ---

# Parámetros del Algoritmo Genético
TAMANO_POBLACION = 100
NUM_GENERACIONES = 200
PROBABILIDAD_MUTACION = 0.02
TAMANO_TORNEO = 5

# --- Prueba con 10 ubicaciones ---
NUM_UBICACIONES_10 = 10
algoritmo_genetico(
    num_ubicaciones=NUM_UBICACIONES_10,
    tamano_poblacion=TAMANO_POBLACION,
    num_generaciones=NUM_GENERACIONES,
    prob_mutacion=PROBABILIDAD_MUTACION,
    tamano_torneo=TAMANO_TORNEO
)

print("\n" + "="*30 + "\n")

# --- Prueba con 20 ubicaciones ---
NUM_UBICACIONES_20 = 20
algoritmo_genetico(
    num_ubicaciones=NUM_UBICACIONES_20,
    tamano_poblacion=TAMANO_POBLACION,
    num_generaciones=NUM_GENERACIONES,
    prob_mutacion=PROBABILIDAD_MUTACION,
    tamano_torneo=TAMANO_TORNEO
)

print("\n" + "="*30 + "\n")

# --- Prueba con 30 ubicaciones ---
NUM_UBICACIONES_50 = 50
algoritmo_genetico(
    num_ubicaciones=NUM_UBICACIONES_50,
    tamano_poblacion=TAMANO_POBLACION,
    num_generaciones=NUM_GENERACIONES,
    prob_mutacion=PROBABILIDAD_MUTACION,
    tamano_torneo=TAMANO_TORNEO
)
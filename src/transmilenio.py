"""
Sistema de rutas TransMilenio basado en reglas logicas.
Encuentra la mejor ruta entre dos estaciones usando inferencia hacia adelante.
"""

import heapq

# =============================================================================
# BASE DE CONOCIMIENTO - Estaciones por troncal
# =============================================================================

estaciones = {
    # Troncal Caracas
    "usme": ("Caracas", "Usme"),
    "molinos": ("Caracas", "Molinos"),
    "consuelo": ("Caracas", "Consuelo"),
    "socorro": ("Caracas", "Socorro"),
    "olaya": ("Caracas", "Olaya"),
    "restrepo": ("Caracas", "Restrepo"),
    "fucha": ("Caracas", "Fucha"),
    "tercer_milenio": ("Caracas", "Tercer Milenio"),
    "av_jimenez": ("Caracas", "Av. Jimenez"),
    "calle_26": ("Caracas", "Calle 26"),
    "calle_45": ("Caracas", "Calle 45"),
    "marly": ("Caracas", "Marly"),
    "calle_63": ("Caracas", "Calle 63"),
    "flores": ("Caracas", "Flores"),
    "calle_76": ("Caracas", "Calle 76"),
    "heroes": ("Caracas", "Heroes"),
    # Autopista Norte
    "heroes_an": ("AutoNorte", "Heroes"),
    "calle_100": ("AutoNorte", "Calle 100"),
    "pepe_sierra": ("AutoNorte", "Pepe Sierra"),
    "calle_127": ("AutoNorte", "Calle 127"),
    "alcala": ("AutoNorte", "Alcala"),
    "toberins": ("AutoNorte", "Toberin"),
    "portal_norte": ("AutoNorte", "Portal Norte"),
    # Calle 80
    "portal_80": ("Calle80", "Portal 80"),
    "quirigua": ("Calle80", "Quirigua"),
    "av_cali_80": ("Calle80", "Av. Cali"),
    "ferias": ("Calle80", "Ferias"),
    "polo": ("Calle80", "Polo"),
    "heroes_80": ("Calle80", "Heroes"),
    # Americas
    "portal_americas": ("Americas", "Portal Americas"),
    "biblioteca_tintal": ("Americas", "Biblioteca Tintal"),
    "mandalay": ("Americas", "Mandalay"),
    "mundo_aventura": ("Americas", "Mundo Aventura"),
    "marsella": ("Americas", "Marsella"),
    "ricaurte": ("Americas", "Ricaurte"),
    # NQS
    "museo_nacional": ("NQS", "Museo Nacional"),
    "nqs_calle_30": ("NQS", "NQS Calle 30"),
    "general_santander": ("NQS", "General Santander"),
    "nqs_calle_75": ("NQS", "NQS Calle 75"),
}

# Conexiones directas: (estacion_a, estacion_b, tiempo_minutos)
conexiones = [
    # Caracas
    ("usme", "molinos", 3), ("molinos", "consuelo", 2),
    ("consuelo", "socorro", 3), ("socorro", "olaya", 2),
    ("olaya", "restrepo", 2), ("restrepo", "fucha", 3),
    ("fucha", "tercer_milenio", 4), ("tercer_milenio", "av_jimenez", 2),
    ("av_jimenez", "calle_26", 3), ("calle_26", "calle_45", 3),
    ("calle_45", "marly", 2), ("marly", "calle_63", 3),
    ("calle_63", "flores", 2), ("flores", "calle_76", 2),
    ("calle_76", "heroes", 3),
    # Autopista Norte
    ("heroes_an", "calle_100", 4), ("calle_100", "pepe_sierra", 3),
    ("pepe_sierra", "calle_127", 4), ("calle_127", "alcala", 5),
    ("alcala", "toberins", 3), ("toberins", "portal_norte", 5),
    # Calle 80
    ("portal_80", "quirigua", 3), ("quirigua", "av_cali_80", 4),
    ("av_cali_80", "ferias", 5), ("ferias", "polo", 3),
    ("polo", "heroes_80", 3),
    # Americas
    ("portal_americas", "biblioteca_tintal", 5),
    ("biblioteca_tintal", "mandalay", 4), ("mandalay", "mundo_aventura", 2),
    ("mundo_aventura", "marsella", 3), ("marsella", "ricaurte", 4),
    # NQS
    ("museo_nacional", "nqs_calle_30", 3), ("nqs_calle_30", "general_santander", 4),
    ("general_santander", "nqs_calle_75", 5),
]

# Transbordos entre troncales: (estacion_a, estacion_b, tiempo_caminata)
transbordos = [
    ("heroes", "heroes_an", 3),
    ("heroes", "heroes_80", 4),
    ("heroes_an", "heroes_80", 4),
    ("ricaurte", "tercer_milenio", 5),
    ("nqs_calle_75", "calle_76", 4),
    ("museo_nacional", "av_jimenez", 5),
]

# =============================================================================
# REGLAS LOGICAS - Sistema de inferencia hacia adelante
# =============================================================================

hechos = set()   # conjunto de hechos conocidos
reglas_aplicadas = []  # historial


def agregar_hecho(predicado, *args):
    hechos.add((predicado, args))


def buscar(predicado):
    return [args for (p, args) in hechos if p == predicado]


def cargar_hechos_iniciales():
    """Carga los hechos base en la memoria de trabajo."""
    for cod, (linea, nombre) in estaciones.items():
        agregar_hecho("estacion", cod, nombre, linea)

    for a, b, t in conexiones:
        agregar_hecho("conexion", a, b, t)
        agregar_hecho("conexion", b, a, t)

    for a, b, t in transbordos:
        agregar_hecho("transbordo", a, b, t)
        agregar_hecho("transbordo", b, a, t)


def aplicar_reglas(hora_pico=False):
    """
    Aplica las reglas logicas sobre los hechos (encadenamiento hacia adelante).

    Regla 1: SI conexion(A,B,T) ENTONCES ruta_directa(A,B,T)
    Regla 2: SI transbordo(A,B,T) ENTONCES ruta_transbordo(A,B,T+2)
    Regla 3: SI estacion(A,_,L) Y estacion(B,_,L) ENTONCES misma_linea(A,B)
    Regla 4: SI hora_pico ENTONCES factor_tiempo(1.5)
    """
    nuevos = 0

    # Regla 1: conexion directa genera ruta directa
    for (a, b, t) in buscar("conexion"):
        h = ("ruta_directa", (a, b, t))
        if h not in hechos:
            hechos.add(h)
            reglas_aplicadas.append(f"R1: conexion({a},{b}) -> ruta_directa({a},{b},{t})")
            nuevos += 1

    # Regla 2: transbordo genera ruta con penalizacion de +2 min espera
    for (a, b, t) in buscar("transbordo"):
        h = ("ruta_transbordo", (a, b, t + 2))
        if h not in hechos:
            hechos.add(h)
            reglas_aplicadas.append(f"R2: transbordo({a},{b}) -> ruta_transbordo({a},{b},{t+2})")
            nuevos += 1

    # Regla 3: estaciones en la misma linea son alcanzables sin transbordo
    por_linea = {}
    for (cod, nombre, linea) in buscar("estacion"):
        por_linea.setdefault(linea, []).append(cod)
    for linea, ests in por_linea.items():
        for i, a in enumerate(ests):
            for b in ests[i+1:]:
                h1 = ("misma_linea", (a, b, linea))
                h2 = ("misma_linea", (b, a, linea))
                if h1 not in hechos:
                    hechos.add(h1)
                    hechos.add(h2)
                    reglas_aplicadas.append(f"R3: misma_linea({a},{b},{linea})")
                    nuevos += 1

    # Regla 4: hora pico incrementa tiempos
    if hora_pico:
        h = ("factor_tiempo", (1.5,))
        if h not in hechos:
            hechos.add(h)
            reglas_aplicadas.append("R4: hora_pico -> factor_tiempo(1.5)")
            nuevos += 1

    return nuevos


# =============================================================================
# BUSQUEDA DE RUTA OPTIMA (Dijkstra)
# =============================================================================

def construir_grafo():
    """Construye grafo de adyacencia a partir de los hechos inferidos."""
    grafo = {}
    factor = 1.0
    for (f,) in buscar("factor_tiempo"):
        factor = f

    for (a, b, t) in buscar("ruta_directa"):
        tiempo = int(t * factor)
        grafo.setdefault(a, []).append((b, tiempo, "directo"))

    for (a, b, t) in buscar("ruta_transbordo"):
        tiempo = int(t * factor)
        grafo.setdefault(a, []).append((b, tiempo, "transbordo"))

    return grafo


def dijkstra(grafo, origen, destino):
    """Encuentra la ruta mas corta con Dijkstra."""
    dist = {origen: 0}
    previo = {origen: None}
    tipo_con = {}
    cola = [(0, origen)]
    visitados = set()

    while cola:
        d, nodo = heapq.heappop(cola)
        if nodo in visitados:
            continue
        visitados.add(nodo)
        if nodo == destino:
            break
        for vecino, tiempo, tipo in grafo.get(nodo, []):
            nd = d + tiempo
            if vecino not in dist or nd < dist[vecino]:
                dist[vecino] = nd
                previo[vecino] = nodo
                tipo_con[(nodo, vecino)] = tipo
                heapq.heappush(cola, (nd, vecino))

    if destino not in previo:
        return None

    # reconstruir ruta
    ruta = []
    n = destino
    while n is not None:
        ruta.append(n)
        n = previo[n]
    ruta.reverse()
    return ruta, dist[destino], tipo_con


def mostrar_ruta(ruta, tiempo_total, tipo_con):
    """Muestra la ruta encontrada paso a paso."""
    print("\n" + "=" * 55)
    print(f"  ORIGEN:  {estaciones[ruta[0]][1]} ({estaciones[ruta[0]][0]})")
    print(f"  DESTINO: {estaciones[ruta[-1]][1]} ({estaciones[ruta[-1]][0]})")
    print(f"  TIEMPO TOTAL: {tiempo_total} minutos")
    print(f"  ESTACIONES: {len(ruta)}")
    print("=" * 55)

    linea_actual = None
    for i in range(len(ruta) - 1):
        a, b = ruta[i], ruta[i+1]
        tipo = tipo_con.get((a, b), "directo")
        linea_a = estaciones[a][0]
        nombre_a = estaciones[a][1]
        nombre_b = estaciones[b][1]

        if tipo == "transbordo":
            linea_b = estaciones[b][0]
            print(f"\n  ** TRANSBORDO: cambiar a {linea_b} **\n")
            linea_actual = None
        else:
            if linea_a != linea_actual:
                linea_actual = linea_a
                print(f"\n  [ Troncal {linea_actual} ]")
            print(f"    {nombre_a:20s} -> {nombre_b}")

    print("\n" + "=" * 55)


# =============================================================================
# PROGRAMA PRINCIPAL
# =============================================================================

def listar_estaciones():
    por_linea = {}
    for cod, (linea, nombre) in estaciones.items():
        por_linea.setdefault(linea, []).append((cod, nombre))

    print("\n  ESTACIONES DISPONIBLES:")
    for linea in sorted(por_linea):
        print(f"\n  [ Troncal {linea} ]")
        for cod, nombre in sorted(por_linea[linea], key=lambda x: x[1]):
            print(f"    {cod:25s} - {nombre}")
    print()


def main():
    print("\n  SISTEMA DE RUTAS TRANSMILENIO")
    print("  Basado en reglas logicas\n")

    # Paso 1: cargar hechos
    cargar_hechos_iniciales()
    print(f"  Hechos iniciales: {len(hechos)}")

    # Paso 2: aplicar reglas (inferencia hacia adelante)
    nuevos = aplicar_reglas(hora_pico=False)
    print(f"  Hechos derivados por reglas: {nuevos}")
    print(f"  Total hechos: {len(hechos)}")

    while True:
        print("\n  1. Buscar ruta")
        print("  2. Buscar ruta (hora pico)")
        print("  3. Ver estaciones")
        print("  4. Ver reglas aplicadas")
        print("  5. Salir")

        try:
            op = input("\n  Opcion: ").strip()
        except (EOFError, KeyboardInterrupt):
            break

        if op == "5":
            print("  Adios!")
            break

        elif op == "3":
            listar_estaciones()

        elif op == "4":
            print(f"\n  Reglas aplicadas ({len(reglas_aplicadas)}):")
            for r in reglas_aplicadas[:15]:
                print(f"    {r}")
            if len(reglas_aplicadas) > 15:
                print(f"    ... y {len(reglas_aplicadas)-15} mas")
            print()

        elif op in ("1", "2"):
            hp = (op == "2")
            if hp:
                hechos.clear()
                reglas_aplicadas.clear()
                cargar_hechos_iniciales()
                aplicar_reglas(hora_pico=True)
                print("  (Simulando hora pico: tiempos x1.5)")

            grafo = construir_grafo()
            print()
            origen = input("  Estacion origen: ").strip().lower()
            destino = input("  Estacion destino: ").strip().lower()

            if origen not in estaciones:
                print(f"  '{origen}' no existe. Use opcion 3 para ver estaciones.")
                continue
            if destino not in estaciones:
                print(f"  '{destino}' no existe. Use opcion 3 para ver estaciones.")
                continue

            resultado = dijkstra(grafo, origen, destino)
            if resultado is None:
                print("  No se encontro ruta.")
            else:
                ruta, tiempo, tipos = resultado
                mostrar_ruta(ruta, tiempo, tipos)

            # restaurar si fue hora pico
            if hp:
                hechos.clear()
                reglas_aplicadas.clear()
                cargar_hechos_iniciales()
                aplicar_reglas(hora_pico=False)


if __name__ == "__main__":
    main()

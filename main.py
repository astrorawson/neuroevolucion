# main.py

import pygame
import sys
import math
import time

from configuracion import *
from pista import PistaKarting
from automovil import Automovil
from sensores import SensoresDistancia

from red_neuronal import RedNeuronal

from neuroevolucion import crear_siguiente_generacion


# --------------------------------
# INICIALIZAR PYGAME
# --------------------------------

pygame.init()

pantalla = pygame.display.set_mode(
    (ANCHO_VENTANA, ALTO_VENTANA)
)

pygame.display.set_caption(
    "Carreras con NeuroEvolucion"
)

reloj = pygame.time.Clock()

fuente = pygame.font.SysFont("Arial", 20)
fuente_pequena = pygame.font.SysFont("Arial", 15)


# --------------------------------
# CREAR PISTA
# --------------------------------

pista = PistaKarting()


# --------------------------------
# CREAR LOS 20 AUTOMOVILES
# --------------------------------


automoviles = []

for i in range(CANTIDAD_AUTOMOVILES):

    x, y, angulo = pista.posiciones_iniciales[i]

    auto = Automovil(
        i + 1,
        x,
        y,
        angulo,
        COLORES_AUTOS[i]
    )

    automoviles.append(auto)

print("Longitud del circuito:",
      pista.longitud_trazado)

print("Cantidad de automóviles:",
      len(automoviles))

print("\nPosiciones iniciales:")

for auto in automoviles:

    print(
        f"Auto {auto.id}: "
        f"x={auto.x:.1f}, "
        f"y={auto.y:.1f}, "
        f"ángulo={auto.angulo:.3f}"
    )

# Guardar las posiciones iniciales de los automóviles
posiciones_iniciales = [
    (auto.x, auto.y, auto.angulo)
    for auto in automoviles
]

# Contador de generaciones
generacion = 1

# --------------------------------
# CREAR LOS SENSORES
# --------------------------------

sensores_autos = []

for auto in automoviles:

    sensores = SensoresDistancia(
        auto,
        pista
    )

    sensores_autos.append(sensores)


    # Crear una red neuronal independiente para cada automóvil
    redes_autos = []

    for auto in automoviles:
        red = RedNeuronal()
        redes_autos.append(red)

# Estado del entrenamiento
entrenamiento_finalizado = False

# Información del automóvil que completó la vuelta
automovil_ganador = None

# Estadísticas
mejor_distancia_historica = 0.0
generacion_ganadora = None


# --------------------------------
# BUCLE PRINCIPAL
# --------------------------------

#tiempo_sensores = 0.0
#tiempo_red = 0.0
#tiempo_automovil = 0.0
#tiempo_dibujo = 0.0
#contador_fotogramas = 0

ejecutando = True

while ejecutando:

    # Calcular tiempo transcurrido
    dt = reloj.tick(FPS) / 1000.0

    # Evitar saltos grandes de simulación
    dt = min(dt, 0.05)

    # --------------------------------
    # PROCESAR EVENTOS
    # --------------------------------

    for evento in pygame.event.get():

        if evento.type == pygame.QUIT:

            ejecutando = False

    # --------------------------------
    # DIBUJAR PISTA
    # --------------------------------

    pista.dibujar(pantalla)

 
 
    # --------------------------------
    # ACTUALIZAR AUTOMOVILES Y SENSORES
    # --------------------------------

    if not entrenamiento_finalizado:

        for auto, sensores, red in zip(
            automoviles, sensores_autos, redes_autos
        ):

            if not auto.colisionado and not auto.vuelta_completada:

            #    inicio = time.perf_counter()
                lecturas = sensores.actualizar()
            #    tiempo_sensores += time.perf_counter() - inicio

            #    inicio = time.perf_counter()
                direccion, acelerador = red.predecir(lecturas)
            #    tiempo_red += time.perf_counter() - inicio

            #    inicio = time.perf_counter()
                auto.actualizar(dt, direccion, acelerador, pista)
            #    tiempo_automovil += time.perf_counter() - inicio

        #    inicio = time.perf_counter()
            sensores.dibujar(pantalla)
            auto.dibujar(pantalla)
        #    tiempo_dibujo += time.perf_counter() - inicio

    else:

        for auto, sensores in zip(automoviles, sensores_autos):

        #    inicio = time.perf_counter()
            sensores.dibujar(pantalla)
            auto.dibujar(pantalla)
        #    tiempo_dibujo += time.perf_counter() - inicio


    # Actualizar FPS en el título de la ventana
    fps = reloj.get_fps()

    pygame.display.set_caption(
        f"Carreras con NeuroEvolucion - FPS: {fps:.1f}"
    )

    # Comprobar si todos los automóviles colisionaron
    if (
        not entrenamiento_finalizado
        and all(
            auto.colisionado or auto.vuelta_completada
            for auto in automoviles
        )
    ):

        # Buscar el automóvil que recorrió la mayor distancia
        indice_mejor = max(
            range(len(automoviles)),
            key=lambda i: automoviles[i].distancia
        )

        mejor_distancia = automoviles[indice_mejor].distancia

        print()
        print("=" * 45)
        print(f"GENERACIÓN {generacion}")
        print(f"Mejor automóvil: {automoviles[indice_mejor].id}")
        print(f"Distancia recorrida: {mejor_distancia:.2f}")
        print(f"Equivale a: {(mejor_distancia*100/pista.longitud_trazado):.1f} % del total de la pista")
        print("=" * 45)

        # Crear la siguiente generación de redes neuronales
        redes_autos = crear_siguiente_generacion(
            redes_autos,
            indice_mejor
        )

        # Reiniciar todos los automóviles
        for i, auto in enumerate(automoviles):

            x_inicial, y_inicial, angulo_inicial = posiciones_iniciales[i]

            auto.x = x_inicial
            auto.y = y_inicial
            auto.angulo = angulo_inicial

            auto.velocidad = 0.0
            auto.distancia = 0.0
            auto.colisionado = False
            #auto.vuelta_completada = False
            auto.progreso_anterior = None
            auto.avance_trazado = 0.0

            # Reiniciar los sensores
            sensores_autos[i].actualizar()

        # Avanzar al número de generación siguiente
        generacion += 1

        posiciones_iniciales = pista.posiciones_iniciales.copy()

        print(f"Iniciando generación {generacion}...")

        # Comprobar si algún automóvil completó una vuelta
        if not entrenamiento_finalizado:
            for auto in automoviles:
                if auto.vuelta_completada:

                    entrenamiento_finalizado = True
                    automovil_ganador = auto
                    generacion_ganadora = generacion

                    mejor_distancia_historica = auto.distancia

                    print()
                    print("=" * 50)
                    print("¡ENTRENAMIENTO FINALIZADO!")
                    print(f"Generación ganadora: {generacion_ganadora}")
                    print(f"Automóvil ganador: {automovil_ganador.id}")
                    print(
                        f"Distancia recorrida: "
                        f"{automovil_ganador.distancia:.2f}"
                    )
                    print("El automóvil completó una vuelta sin colisionar.")
                    print("=" * 50)

                    break
 

    # --------------------------------
    # ESTADISTICAS
    # --------------------------------

    activos = sum(
        1 for auto in automoviles
        if not auto.colisionado
    )

    colisionados = (
        CANTIDAD_AUTOMOVILES - activos
    )

    mejor_distancia = max(
        auto.distancia for auto in automoviles
    )

    distancia_total = sum(
        auto.distancia for auto in automoviles
    )


    # Mostrar estadísticas
    estadisticas = [
        "CARRERAS CON NEUROEVOLUCION",
        f"Automoviles activos: {activos}",
        f"Automoviles colisionados: {colisionados}",
        f"Mejor distancia: {mejor_distancia:.1f} px",
        f"Distancia acumulada: {distancia_total:.1f} px"
    ]

    for i, texto in enumerate(estadisticas):

        imagen = fuente_pequena.render(
            texto,
            True,
            COLOR_TEXTO
        )

        pantalla.blit(
            imagen,
            (20, 20 + i * 23)
        )

    textogene = [
            "CONTADOR DE GENERACIONES",
            f"Generacion Numero {generacion} ",
            f"Distancia Recorrida: {mejor_distancia:.1f} px",
            f"Equivale a: {(mejor_distancia*100/pista.longitud_trazado):.1f} % del total de la pista"
        ]
    
    for i, texto in enumerate(textogene):

        imagen = fuente_pequena.render(
            texto,
            True,
            COLOR_TEXTO
        )

        pantalla.blit(
            imagen,
            ((ANCHO_VENTANA/2)+370, (ALTO_VENTANA/2) +250 + i * 23)
        )

    
    # --------------------------------
    # INFORMACION DE LOS SENSORES
    # --------------------------------

    auto_observado = automoviles[0]
    sensores_observados = sensores_autos[0]

    if entrenamiento_finalizado:

        fuente_grande = pygame.font.SysFont("Arial", 30, bold=True)
        fuente_normal = pygame.font.SysFont("Arial", 22)

        mensaje = fuente_grande.render(
            "¡VUELTA COMPLETADA!",
            True,
            (50, 255, 50)
        )

        detalle1 = fuente_normal.render(
            f"Generación: {generacion_ganadora}",
            True,
            COLOR_TEXTO
        )

        detalle2 = fuente_normal.render(
            f"Automóvil ganador: {automovil_ganador.id}",
            True,
            COLOR_TEXTO
        )

        pantalla.blit(mensaje, (ANCHO_VENTANA // 2 - 180, 220))
        pantalla.blit(detalle1, (ANCHO_VENTANA // 2 - 100, 260))
        pantalla.blit(detalle2, (ANCHO_VENTANA // 2 - 100, 290))

    # --------------------------------
    # ACTUALIZAR PANTALLA
    # --------------------------------

    pygame.display.flip()


# --------------------------------
# FINALIZAR
# --------------------------------

pygame.quit()
sys.exit()

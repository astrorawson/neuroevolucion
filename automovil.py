
# automovil.py

import pygame
import math
import numpy as np

from configuracion import *


class Automovil:

    def __init__(self, identificador, x, y, angulo, color):

        # Identificación
        self.id = identificador

        # Posición
        self.x = float(x)
        self.y = float(y)

        # Orientación en radianes
        self.angulo = float(angulo)
        self.progreso_anterior = None
        self.avance_trazado = 0.0

        # Movimiento
        self.velocidad = VELOCIDAD_INICIAL
        self.distancia = 0.0

        # Estado
        self.colisionado = False
        self.vuelta_completada = False
        self.color = color

        # Dimensiones
        self.largo = LARGO_AUTO
        self.ancho = ANCHO_AUTO

    # --------------------------------
    # CALCULAR LAS ESQUINAS DEL AUTO
    # --------------------------------

    def obtener_esquinas(self):

        adelante_x = math.cos(self.angulo)
        adelante_y = math.sin(self.angulo)

        lateral_x = -math.sin(self.angulo)
        lateral_y = math.cos(self.angulo)

        largo = self.largo / 2
        ancho = self.ancho / 2

        esquinas = []

        for signo_largo in [-1, 1]:

            for signo_ancho in [-1, 1]:

                px = (
                    self.x
                    + signo_largo * largo * adelante_x
                    + signo_ancho * ancho * lateral_x
                )

                py = (
                    self.y
                    + signo_largo * largo * adelante_y
                    + signo_ancho * ancho * lateral_y
                )

                esquinas.append((px, py))

        return esquinas

    # --------------------------------
    # DETECCION DE COLISION
    # --------------------------------

    def comprobar_colision(self, pista):

        esquinas = self.obtener_esquinas()

        for x, y in esquinas:

            if not pista.esta_dentro(x, y):

                return True

        return False

    # --------------------------------
    # CONTROL TEMPORAL DE PRUEBA
    # --------------------------------

    def piloto_prueba(self, pista):

        """
        Controlador geométrico temporal.

        Permite probar el movimiento antes
        de incorporar la red neuronal.
        """

        rx = pista.radio_central_x
        ry = pista.radio_central_y

        dx = self.x - CENTRO_X
        dy = self.y - CENTRO_Y

        # Parámetro angular de la elipse
        t = math.atan2(dy / ry, dx / rx)

        # Dirección tangente a la elipse
        angulo_objetivo = math.atan2(
            ry * math.cos(t),
            -rx * math.sin(t)
        )

        # Diferencia angular normalizada
        error = angulo_objetivo - self.angulo

        error = (
            (error + math.pi) % (2 * math.pi)
        ) - math.pi

        # Curvatura de la elipse
        denominador = (
            rx**2 * math.sin(t)**2
            + ry**2 * math.cos(t)**2
        )**1.5

        curvatura = (rx * ry) / denominador

        # Giro anticipado según la curvatura
        giro_base = math.atan(
            DISTANCIA_EJES * curvatura
        ) / ANGULO_MAXIMO_DIRECCION

        # Corrección proporcional del error
        direccion = giro_base + 1.8 * error

        direccion = float(
            np.clip(direccion, -1.0, 1.0)
        )

        # Acelerador
        acelerador = 0.75

        return direccion, acelerador

    # --------------------------------
    # ACTUALIZAR MOVIMIENTO
    # --------------------------------

    def actualizar(self, dt, direccion, acelerador, pista):

        # Un automóvil colisionado no se mueve
        if self.colisionado:

            return

        # Limitar las salidas de control
        direccion = float(
            np.clip(direccion, -1.0, 1.0)
        )

        acelerador = float(
            np.clip(acelerador, 0.0, 1.0)
        )

        # --------------------------------
        # VELOCIDAD
        # --------------------------------

        velocidad_objetivo = (
            acelerador * VELOCIDAD_MAXIMA
        )

        if velocidad_objetivo > self.velocidad:

            variacion = ACELERACION * dt

        else:

            variacion = FRENADO * dt

        diferencia = velocidad_objetivo - self.velocidad

        diferencia = np.clip(
            diferencia,
            -variacion,
            variacion
        )

        nueva_velocidad = self.velocidad + diferencia

        # --------------------------------
        # DIRECCION
        # --------------------------------

        velocidad_media = (
            self.velocidad + nueva_velocidad
        ) / 2

        velocidad_angular = (
            velocidad_media
            / DISTANCIA_EJES
            * math.tan(
                direccion * ANGULO_MAXIMO_DIRECCION
            )
        )

        nuevo_angulo = (
            self.angulo + velocidad_angular * dt
        )

        # --------------------------------
        # NUEVA POSICION
        # --------------------------------

        nueva_x = (
            self.x
            + velocidad_media * math.cos(nuevo_angulo) * dt
        )

        nueva_y = (
            self.y
            + velocidad_media * math.sin(nuevo_angulo) * dt
        )

        # Guardar temporalmente la posición anterior
        x_anterior = self.x
        y_anterior = self.y
        angulo_anterior = self.angulo

        # Probar la nueva posición
        self.x = nueva_x
        self.y = nueva_y
        self.angulo = nuevo_angulo

        # --------------------------------
        # COMPROBAR COLISION
        # --------------------------------

        if self.comprobar_colision(pista):

            # Restaurar última posición válida
            self.x = x_anterior
            self.y = y_anterior
            self.angulo = angulo_anterior

            # Detener definitivamente el vehículo
            self.velocidad = 0.0
            self.colisionado = True

            return

        # --------------------------------
        # ACTUALIZAR DISTANCIA
        # --------------------------------

        desplazamiento = math.sqrt(
            (self.x - x_anterior)**2
            +
            (self.y - y_anterior)**2
        )

        self.distancia += desplazamiento

        self.velocidad = nueva_velocidad


        # Medir la posición proyectada sobre el trazado central
        progreso_actual = pista.obtener_progreso_trazado(
            self.x,
            self.y
        )

        if self.progreso_anterior is not None:

            diferencia = (
                progreso_actual - self.progreso_anterior
            )

            # Corregir el salto al cruzar el comienzo del circuito
            mitad_vuelta = pista.longitud_trazado / 2

            if diferencia < -mitad_vuelta:
                diferencia += pista.longitud_trazado

            elif diferencia > mitad_vuelta:
                diferencia -= pista.longitud_trazado

            self.avance_trazado += diferencia

        # Guardar el progreso para el siguiente frame
        self.progreso_anterior = progreso_actual

        # Comprobar si completó una vuelta
        porcentaje_trazado=self.avance_trazado*100//pista.longitud_trazado
        if porcentaje_trazado > 95:
        #if self.avance_trazado >= pista.longitud_trazado:
            print("=======automovil.py=======>porcentaje: ", porcentaje_trazado)
            self.vuelta_completada = True
            self.velocidad = 0.0


    # --------------------------------
    # DIBUJAR AUTOMOVIL
    # --------------------------------

    def dibujar(self, pantalla):

        esquinas = self.obtener_esquinas()

        puntos = [
            (int(x), int(y))
            for x, y in esquinas
        ]

        # Dibujar carrocería
        pygame.draw.polygon(
            pantalla,
            self.color,
            puntos
        )

        # Dibujar contorno
        pygame.draw.polygon(
            pantalla,
            (20, 20, 20),
            puntos,
            2
        )

        # Dibujar parabrisas
        adelante_x = math.cos(self.angulo)
        adelante_y = math.sin(self.angulo)

        lateral_x = -math.sin(self.angulo)
        lateral_y = math.cos(self.angulo)

        centro_ventana_x = (
            self.x + adelante_x * 3
        )

        centro_ventana_y = (
            self.y + adelante_y * 3
        )

        largo_ventana = 7
        ancho_ventana = 9

        ventana = []

        for signo_largo, signo_ancho in [
            (-1, -1),
            (-1, 1),
            (1, 1),
            (1, -1)
        ]:

            px = (
                centro_ventana_x
                + signo_largo * largo_ventana / 2 * adelante_x
                + signo_ancho * ancho_ventana / 2 * lateral_x
            )

            py = (
                centro_ventana_y
                + signo_largo * largo_ventana / 2 * adelante_y
                + signo_ancho * ancho_ventana / 2 * lateral_y
            )

            ventana.append((int(px), int(py)))

        pygame.draw.polygon(
            pantalla,
            (25, 35, 45),
            ventana
        )

        # Identificación del automóvil
        fuente = pygame.font.SysFont("Arial", 10)

        texto = fuente.render(
            str(self.id),
            True,
            (255, 255, 255)
        )

        pantalla.blit(
            texto,
            (
                int(self.x - 4),
                int(self.y - 5)
            )
        )

        # Mostrar una cruz roja si colisionó
        if self.colisionado:

            pygame.draw.line(
                pantalla,
                (255, 0, 0),
                (int(self.x - 7), int(self.y - 7)),
                (int(self.x + 7), int(self.y + 7)),
                3
            )

            pygame.draw.line(
                pantalla,
                (255, 0, 0),
                (int(self.x - 7), int(self.y + 7)),
                (int(self.x + 7), int(self.y - 7)),
                3
            )



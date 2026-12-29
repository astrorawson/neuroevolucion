
# sensores.py

import pygame
import math
import numpy as np

from configuracion import *


class SensoresDistancia:

    def __init__(self, automovil, pista):

        # Referencias al automóvil y a la pista
        self.automovil = automovil
        self.pista = pista

        # Alcance máximo de los sensores
        self.alcance_maximo = 150.0

        # Precisión del muestreo en píxeles
        self.paso = 1.0

        # Cinco lecturas normalizadas
        self.lecturas = np.ones(5, dtype=float)

        # Distancias reales detectadas
        self.distancias = np.full(
            5,
            self.alcance_maximo,
            dtype=float
        )

        # Puntos de origen de los sensores
        self.origenes = []

        # Puntos finales de los rayos
        self.destinos = []

        # Ángulos relativos:
        # S1: lateral izquierdo
        # S2: lateral derecho
        # S3: frente izquierdo
        # S4: frente central
        # S5: frente derecho

        self.angulos_relativos = [
            -math.pi / 2,
             math.pi / 2,
            -math.pi / 4,
             0,
             math.pi / 4
        ]

        self.actualizar()

    # ---------------------------------------
    # CALCULAR LOS ORIGENES DE LOS SENSORES
    # ---------------------------------------

    def calcular_origenes(self):

        auto = self.automovil

        # Vector longitudinal
        adelante_x = math.cos(auto.angulo)
        adelante_y = math.sin(auto.angulo)

        # Vector transversal hacia la derecha
        derecha_x = -math.sin(auto.angulo)
        derecha_y = math.cos(auto.angulo)

        # Semidimensiones
        largo = auto.largo / 2
        ancho = auto.ancho / 2

        # Sensor lateral izquierdo
        izquierdo = (
            auto.x - derecha_x * ancho,
            auto.y - derecha_y * ancho
        )

        # Sensor lateral derecho
        derecho = (
            auto.x + derecha_x * ancho,
            auto.y + derecha_y * ancho
        )

        # Sensor delantero izquierdo
        frente_izquierdo = (
            auto.x
            + adelante_x * largo
            - derecha_x * ancho,

            auto.y
            + adelante_y * largo
            - derecha_y * ancho
        )

        # Sensor delantero central
        frente_central = (
            auto.x + adelante_x * largo,
            auto.y + adelante_y * largo
        )

        # Sensor delantero derecho
        frente_derecho = (
            auto.x
            + adelante_x * largo
            + derecha_x * ancho,

            auto.y
            + adelante_y * largo
            + derecha_y * ancho
        )

        return [
            izquierdo,
            derecho,
            frente_izquierdo,
            frente_central,
            frente_derecho
        ]

    # ---------------------------------------
    # DETECTAR DISTANCIA MEDIANTE RAY CASTING
    # ---------------------------------------


    def medir_rayo(self, origen, angulo):

        ox, oy = origen

        # Dirección unitaria del rayo
        dx = math.cos(angulo)
        dy = math.sin(angulo)

        mejor_distancia = self.alcance_maximo

        # Examinar los bordes exterior e interior
        poligonos = (
            self.pista.puntos_exteriores,
            self.pista.puntos_interiores
        )

        for poligono in poligonos:

            cantidad = len(poligono)

            for i in range(cantidad):

                x1, y1 = poligono[i]
                x2, y2 = poligono[(i + 1) % cantidad]

                # Vector del segmento
                ex = x2 - x1
                ey = y2 - y1

                # Vector desde el origen hasta el primer
                # extremo del segmento
                ax = x1 - ox
                ay = y1 - oy

                # Producto vectorial entre dirección y segmento
                denominador = dx * ey - dy * ex

                # Rayo y segmento paralelos
                if abs(denominador) < 1e-9:
                    continue

                # Distancia sobre el rayo
                t = (ax * ey - ay * ex) / denominador

                # Posición relativa sobre el segmento
                u = (ax * dy - ay * dx) / denominador

                # Comprobar si la intersección pertenece
                # al rayo y al segmento
                if t >= 0.0 and 0.0 <= u <= 1.0:

                    if t < mejor_distancia:
                        mejor_distancia = t

        return mejor_distancia

    # ---------------------------------------
    # ACTUALIZAR LOS CINCO SENSORES
    # ---------------------------------------

    def actualizar(self):

        auto = self.automovil

        # Calcular posiciones de origen
        self.origenes = self.calcular_origenes()

        self.destinos = []

        for i in range(5):

            origen = self.origenes[i]

            # Orientación absoluta del sensor
            angulo = (
                auto.angulo
                + self.angulos_relativos[i]
            )

            # Medir distancia
            distancia = self.medir_rayo(
                origen,
                angulo
            )

            # Limitar distancia
            distancia = min(
                distancia,
                self.alcance_maximo
            )

            self.distancias[i] = distancia

            # Normalizar entre 0 y 1
            self.lecturas[i] = (
                distancia / self.alcance_maximo
            )

            # Calcular punto final del rayo
            dx = math.cos(angulo)
            dy = math.sin(angulo)

            destino = (
                origen[0] + dx * distancia,
                origen[1] + dy * distancia
            )

            self.destinos.append(destino)

        return self.lecturas.copy()

    # ---------------------------------------
    # DIBUJAR LOS SENSORES
    # ---------------------------------------

    def dibujar(self, pantalla):

        colores = [
            (255, 100, 100),   # S1 izquierdo
            (100, 180, 255),   # S2 derecho
            (255, 220, 80),    # S3 frente izquierdo
            (100, 255, 100),   # S4 frente central
            (255, 150, 255)    # S5 frente derecho
        ]

        for i in range(5):

            origen = self.origenes[i]
            destino = self.destinos[i]

            inicio = (
                int(origen[0]),
                int(origen[1])
            )

            fin = (
                int(destino[0]),
                int(destino[1])
            )

            # Dibujar rayo
            pygame.draw.line(
                pantalla,
                colores[i],
                inicio,
                fin,
                2
            )

            # Dibujar punto de origen
            pygame.draw.circle(
                pantalla,
                colores[i],
                inicio,
                3
            )

            # Dibujar punto de detección
            pygame.draw.circle(
                pantalla,
                colores[i],
                fin,
                3
            )

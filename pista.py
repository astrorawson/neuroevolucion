
import math
import pygame

from configuracion import (
    ANCHO_VENTANA,
    ALTO_VENTANA,
    COLOR_FONDO,
    COLOR_PISTA,
    COLOR_BORDES,
    COLOR_LINEA,
    CENTRO_X,
    CENTRO_Y,
    RADIO_EXTERIOR_X,
    RADIO_EXTERIOR_Y,
    RADIO_INTERIOR_X,
    RADIO_INTERIOR_Y,
    TRAZADO_CENTRAL,
    ANCHO_PISTA
)


class Pista:

    def __init__(
        self,
        puntos_exteriores=None,
        puntos_interiores=None,
        cantidad_puntos=120
    ):

        # Parámetros de referencia de la pista ovalada.
        # Se conservan para mantener compatibilidad con main.py.
        self.radio_central_x = (
            RADIO_EXTERIOR_X + RADIO_INTERIOR_X
        ) / 2

        self.radio_central_y = (
            RADIO_EXTERIOR_Y + RADIO_INTERIOR_Y
        ) / 2

        self.inicio_x = CENTRO_X - self.radio_central_x
        self.inicio_y = CENTRO_Y
        self.angulo_inicial = 0.0

        # Si no se proporcionan polígonos,
        # generar una pista ovalada por defecto.
        if puntos_exteriores is None or puntos_interiores is None:

            self.puntos_exteriores = self.generar_elipse(
                RADIO_EXTERIOR_X,
                RADIO_EXTERIOR_Y,
                cantidad_puntos
            )

            self.puntos_interiores = self.generar_elipse(
                RADIO_INTERIOR_X,
                RADIO_INTERIOR_Y,
                cantidad_puntos
            )

        else:

            self.puntos_exteriores = puntos_exteriores
            self.puntos_interiores = puntos_interiores

        # Convertir las coordenadas a tuplas de floats.
        self.puntos_exteriores = [
            (float(x), float(y))
            for x, y in self.puntos_exteriores
        ]

        self.puntos_interiores = [
            (float(x), float(y))
            for x, y in self.puntos_interiores
        ]

        if len(self.puntos_exteriores) < 3:
            raise ValueError(
                "El polígono exterior necesita al menos 3 puntos."
            )

        if len(self.puntos_interiores) < 3:
            raise ValueError(
                "El polígono interior necesita al menos 3 puntos."
            )

        self.limites_exteriores = self.calcular_limites_poligono(
            self.puntos_exteriores
        )

        self.limites_interiores = self.calcular_limites_poligono(
            self.puntos_interiores
        )

    def generar_elipse(self, radio_x, radio_y, cantidad):

        puntos = []

        for i in range(cantidad):

            angulo = 2 * math.pi * i / cantidad

            x = CENTRO_X + radio_x * math.cos(angulo)
            y = CENTRO_Y + radio_y * math.sin(angulo)

            puntos.append((x, y))

        return puntos

    def punto_en_segmento(self, x, y, p1, p2):

        x1, y1 = p1
        x2, y2 = p2

        producto_cruzado = (
            (x - x1) * (y2 - y1)
            - (y - y1) * (x2 - x1)
        )

        if abs(producto_cruzado) > 1e-6:
            return False

        producto_escalar = (
            (x - x1) * (x2 - x1)
            + (y - y1) * (y2 - y1)
        )

        longitud_cuadrada = (
            (x2 - x1) ** 2 + (y2 - y1) ** 2
        )

        return (
            0 <= producto_escalar <= longitud_cuadrada
        )

    def punto_en_poligono(self, x, y, poligono):

        dentro = False

        cantidad = len(poligono)

        for i in range(cantidad):

            p1 = poligono[i]
            p2 = poligono[(i + 1) % cantidad]

            # Considerar los puntos sobre el borde
            # como pertenecientes al polígono.
            if self.punto_en_segmento(x, y, p1, p2):
                return True

            x1, y1 = p1
            x2, y2 = p2

            if (y1 > y) != (y2 > y):

                interseccion_x = (
                    x1 + (y - y1) * (x2 - x1) / (y2 - y1)
                )

                if x < interseccion_x:
                    dentro = not dentro

        return dentro

    def esta_dentro(self, x, y):

        dentro_exterior = self.punto_en_poligono(
            x,
            y,
            self.puntos_exteriores
        )

        dentro_interior = self.punto_en_poligono(
            x,
            y,
            self.puntos_interiores
        )

        # La superficie transitable está dentro del
        # polígono exterior y fuera del interior.
        return dentro_exterior and not dentro_interior

    def dibujar(self, pantalla):

        pantalla.fill(COLOR_FONDO)

        # Dibujar superficie exterior de la pista.
        exterior = [
            (round(x), round(y))
            for x, y in self.puntos_exteriores
        ]

        pygame.draw.polygon(
            pantalla,
            COLOR_PISTA,
            exterior
        )

        # Dibujar el espacio interior.
        interior = [
            (round(x), round(y))
            for x, y in self.puntos_interiores
        ]

        pygame.draw.polygon(
            pantalla,
            COLOR_FONDO,
            interior
        )

        # Dibujar los bordes.
        pygame.draw.polygon(
            pantalla,
            COLOR_BORDES,
            exterior,
            4
        )

        pygame.draw.polygon(
            pantalla,
            COLOR_BORDES,
            interior,
            4
        )

        
        # Dibujar la línea de largada
        if hasattr(self, "linea_largada"):

            p1, p2 = self.linea_largada

        else:

            p1 = self.puntos_exteriores[
                len(self.puntos_exteriores) // 2
            ]

            p2 = self.puntos_interiores[
                len(self.puntos_interiores) // 2
            ]

        pygame.draw.line(
            pantalla,
            COLOR_LINEA,
            (round(p1[0]), round(p1[1])-10),
            (round(p2[0]), round(p2[1])-10),
            4
        )


    def generar_bordes(self, trazado, ancho):

        borde_1 = []
        borde_2 = []

        cantidad = len(trazado)

        for i in range(cantidad):

            anterior = trazado[(i - 1) % cantidad]
            actual = trazado[i]
            siguiente = trazado[(i + 1) % cantidad]

            # Vector de dirección entre puntos vecinos
            dx = siguiente[0] - anterior[0]
            dy = siguiente[1] - anterior[1]

            longitud = math.hypot(dx, dy)

            if longitud == 0:
                raise ValueError("Hay puntos consecutivos coincidentes.")

            # Vector perpendicular normalizado
            nx = -dy / longitud
            ny = dx / longitud

            # Desplazamiento a ambos lados de la línea central
            desplazamiento = ancho / 2

            borde_1.append((
                actual[0] + nx * desplazamiento,
                actual[1] + ny * desplazamiento
            ))

            borde_2.append((
                actual[0] - nx * desplazamiento,
                actual[1] - ny * desplazamiento
            ))

        return borde_1, borde_2


    def suavizar_trazado(self, puntos, muestras_por_segmento=15):

        curva = []
        cantidad = len(puntos)

        for i in range(cantidad):

            p0 = puntos[(i - 1) % cantidad]
            p1 = puntos[i]
            p2 = puntos[(i + 1) % cantidad]
            p3 = puntos[(i + 2) % cantidad]

            for j in range(muestras_por_segmento):

                t = j / muestras_por_segmento
                t2 = t * t
                t3 = t2 * t

                x = 0.5 * (
                    2 * p1[0]
                    + (-p0[0] + p2[0]) * t
                    + (2*p0[0] - 5*p1[0] + 4*p2[0] - p3[0]) * t2
                    + (-p0[0] + 3*p1[0] - 3*p2[0] + p3[0]) * t3
                )

                y = 0.5 * (
                    2 * p1[1]
                    + (-p0[1] + p2[1]) * t
                    + (2*p0[1] - 5*p1[1] + 4*p2[1] - p3[1]) * t2
                    + (-p0[1] + 3*p1[1] - 3*p2[1] + p3[1]) * t3
                )

                curva.append((x, y))

        return curva


    def obtener_progreso_trazado(self, x, y):

        if not hasattr(self, "segmentos_progreso"):
            self.preparar_datos_progreso()

        mejor_distancia = float("inf")
        mejor_progreso = 0.0

        for segmento in self.segmentos_progreso:

            (
                x1, y1,
                dx, dy,
                inverso_longitud_cuadrada,
                longitud,
                progreso_acumulado
            ) = segmento

            # Proyección del automóvil sobre el segmento
            t = (
                (x - x1) * dx
                + (y - y1) * dy
            ) * inverso_longitud_cuadrada

            t = max(0.0, min(1.0, t))

            punto_x = x1 + t * dx
            punto_y = y1 + t * dy

            distancia_cuadrada = (
                (x - punto_x)**2
                + (y - punto_y)**2
            )

            if distancia_cuadrada < mejor_distancia:

                mejor_distancia = distancia_cuadrada

                mejor_progreso = (
                    progreso_acumulado + t * longitud
                )

        return mejor_progreso

    def calcular_longitud_trazado(self):

        puntos = self.trazado_central
        longitud_total = 0.0

        for i in range(len(puntos)):

            p1 = puntos[i]
            p2 = puntos[(i + 1) % len(puntos)]

            longitud_total += math.hypot(
                p2[0] - p1[0],
                p2[1] - p1[1]
            )

        return longitud_total

    def preparar_datos_progreso(self):

        self.segmentos_progreso = []

        progreso_acumulado = 0.0
        puntos = self.trazado_central
        cantidad = len(puntos)

        for i in range(cantidad):

            p1 = puntos[i]
            p2 = puntos[(i + 1) % cantidad]

            dx = p2[0] - p1[0]
            dy = p2[1] - p1[1]

            longitud_cuadrada = dx * dx + dy * dy

            if longitud_cuadrada == 0:
                continue

            longitud = math.sqrt(longitud_cuadrada)

            self.segmentos_progreso.append((
                p1[0],
                p1[1],
                dx,
                dy,
                1.0 / longitud_cuadrada,
                longitud,
                progreso_acumulado
            ))

            progreso_acumulado += longitud

        self.longitud_trazado = progreso_acumulado

    def calcular_limites_poligono(self, poligono):

        coordenadas_x = [p[0] for p in poligono]
        coordenadas_y = [p[1] for p in poligono]

        return (
            min(coordenadas_x),
            min(coordenadas_y),
            max(coordenadas_x),
            max(coordenadas_y)
        )

class PistaKarting(Pista):

    def __init__(self):

        # 1. Suavizar la línea central
        self.trazado_central = self.suavizar_trazado(
            TRAZADO_CENTRAL,
            muestras_por_segmento=15
        )

        # 2. Generar los dos bordes
        borde_1, borde_2 = self.generar_bordes(
            self.trazado_central,
            ANCHO_PISTA
        )

        self.longitud_trazado = self.calcular_longitud_trazado()

        # 3. Identificar cuál polígono es el exterior
        area_1 = abs(self.calcular_area(borde_1))
        area_2 = abs(self.calcular_area(borde_2))

        if area_1 > area_2:
            exterior = borde_1
            interior = borde_2
        else:
            exterior = borde_2
            interior = borde_1

        # 4. Inicializar la pista con ambos contornos
        super().__init__(
            puntos_exteriores=exterior,
            puntos_interiores=interior
        )

        self.limites_exteriores = self.calcular_limites_poligono(
            self.puntos_exteriores
        )

        self.limites_interiores = self.calcular_limites_poligono(
            self.puntos_interiores
        )
        # 5. Definir la línea de largada
        self.definir_linea_largada()

        # 6. Calcular las posiciones iniciales
        self.definir_posiciones_iniciales()

    def calcular_area(self, poligono):

        area = 0.0

        for i in range(len(poligono)):

            x1, y1 = poligono[i]
            x2, y2 = poligono[(i + 1) % len(poligono)]

            area += x1 * y2 - x2 * y1

        return area / 2

    def definir_linea_largada(self):

        # La recta inicial va desde el primer punto
        # hasta el segundo punto del trazado original.

        p1 = TRAZADO_CENTRAL[0]
        p2 = TRAZADO_CENTRAL[1]

        # Ubicar la largada al 78 % de esa recta
        t = 0.78

        dx = p2[0] - p1[0]
        dy = p2[1] - p1[1]

        x = p1[0] + t * dx
        y = p1[1] + t * dy

        longitud = math.hypot(dx, dy)

        # Vector perpendicular normalizado
        nx = -dy / longitud
        ny = dx / longitud

        mitad = ANCHO_PISTA / 2

        extremo_1 = (
            x - nx * mitad,
            y - ny * mitad
        )

        extremo_2 = (
            x + nx * mitad,
            y + ny * mitad
        )

        self.linea_largada = (
            extremo_1,
            extremo_2
        )

        self.punto_inicio = (x, y)

        # Orientación inicial: hacia la derecha
        self.angulo_inicial = math.atan2(dy, dx)

    def definir_posiciones_iniciales(self):

        self.posiciones_iniciales = []

        # Vector de avance de los automóviles
        dx = math.cos(self.angulo_inicial)
        dy = math.sin(self.angulo_inicial)

        # Vector perpendicular
        nx = -dy
        ny = dx

        # Dos columnas y diez filas
        cantidad_filas = 10
        separacion_filas = 40
        separacion_columnas = 30

        for fila in range(cantidad_filas):

            for columna in range(2):

                distancia = fila * separacion_filas

                desplazamiento_lateral = (
                    -separacion_columnas / 2
                    if columna == 0
                    else separacion_columnas / 2
                )

                x = (
                    self.punto_inicio[0]
                    - dx * distancia
                    + nx * desplazamiento_lateral
                )

                y = (
                    self.punto_inicio[1]
                    - dy * distancia
                    + ny * desplazamiento_lateral - 14
                )

                self.posiciones_iniciales.append(
                    (x, y, self.angulo_inicial)
                )

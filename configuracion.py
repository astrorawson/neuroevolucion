# configuracion.py

# Dimensiones de la ventana
ANCHO_VENTANA = 1200
ALTO_VENTANA = 800

# Velocidad de actualización gráfica
FPS = 60

# Colores RGB
COLOR_FONDO = (35, 105, 45)       # Verde
COLOR_PISTA = (65, 65, 65)        # Gris oscuro
COLOR_BORDES = (245, 245, 245)    # Blanco
COLOR_LINEA = (255, 255, 255)    # Blanco
COLOR_TEXTO = (255, 255, 255)    # Blanco

# Geometría de la pista ovalada
CENTRO_X = ANCHO_VENTANA // 2
CENTRO_Y = ALTO_VENTANA // 2

# Radios de la elipse exterior
RADIO_EXTERIOR_X = 520
RADIO_EXTERIOR_Y = 330

# Radios de la elipse interior
RADIO_INTERIOR_X = 360
RADIO_INTERIOR_Y = 170

# Ancho visual de los bordes
ANCHO_BORDE = 4

# --------------------------------
# AUTOMOVILES
# --------------------------------

CANTIDAD_AUTOMOVILES = 10

# Dimensiones del vehículo en píxeles
LARGO_AUTO = 28
ANCHO_AUTO = 14

# Parámetros de movimiento
VELOCIDAD_MAXIMA = 125.0

ACELERACION = 100.0
FRENADO = 180.0

# Distancia entre ejes
DISTANCIA_EJES = 20.0

# Ángulo máximo de giro de las ruedas
ANGULO_MAXIMO_DIRECCION = 0.52

# Separación entre automóviles en la grilla de largada
SEPARACION_AUTOS = 30.0

# Velocidad inicial
VELOCIDAD_INICIAL = 0.0

# Color de los automóviles
COLORES_AUTOS = [
    (255, 60, 60),
    (60, 160, 255),
    (255, 210, 40),
    (180, 80, 255),
    (40, 220, 140),
    (255, 130, 40),
    (255, 100, 180),
    (100, 230, 230),
    (220, 220, 220),
    (180, 180, 60),
    (255, 80, 100),
    (80, 120, 255),
    (160, 255, 80),
    (255, 180, 100),
    (180, 100, 200),
    (100, 200, 180),
    (220, 120, 60),
    (120, 160, 220),
    (200, 200, 100),
    (255, 150, 200)
]

# Parámetros de neuroevolución

TASA_MUTACION = 0.10
INTENSIDAD_MUTACION = 0.20

ELITISMO = True


# Configuración del circuito karting

ANCHO_PISTA = 80

TRAZADO_CENTRAL = [
    (350, 100),
    (850, 100),
    (1000, 200),
    (1000, 400),
    (900, 550),
    (900, 650),
    (800, 700),
    (700, 700),
    (600, 650),
    (600, 550),
    (500, 500),
    (400, 500),
    (300, 600),
    (200, 600),
    (150, 500),
    (150, 300) 
]

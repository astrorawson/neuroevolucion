
import numpy as np

from red_neuronal import RedNeuronal

from configuracion import (
    TASA_MUTACION,
    INTENSIDAD_MUTACION,
    ELITISMO
)


def mutar_pesos(pesos):

    pesos_mutados = []

    for peso in pesos:

        # Decidir qué pesos serán modificados
        mascara = (
            np.random.random(peso.shape) < TASA_MUTACION
        )

        # Generar pequeñas variaciones aleatorias
        ruido = np.random.normal(
            loc=0.0,
            scale=INTENSIDAD_MUTACION,
            size=peso.shape
        )

        # Modificar solamente los pesos seleccionados
        nuevo_peso = np.where(
            mascara,
            peso + ruido,
            peso
        )

        pesos_mutados.append(
            nuevo_peso.astype(peso.dtype)
        )

    return pesos_mutados


def crear_siguiente_generacion(redes, indice_mejor):

    nueva_generacion = []

    # Obtener los pesos de la mejor red
    mejores_pesos = redes[indice_mejor].obtener_pesos()

    # Crear una nueva población del mismo tamaño
    for i in range(len(redes)):

        nueva_red = RedNeuronal()

        # Copiar los pesos del mejor automóvil
        pesos = [
            peso.copy()
            for peso in mejores_pesos
        ]

        # La primera red se conserva sin mutaciones
        if not (ELITISMO and i == 0):
            pesos = mutar_pesos(pesos)

        nueva_red.establecer_pesos(pesos)

        nueva_generacion.append(nueva_red)

    return nueva_generacion

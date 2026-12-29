
import numpy as np
import tensorflow as tf


class RedNeuronal:

    def __init__(self):

        # Entrada: 5 sensores
        entradas = tf.keras.Input(shape=(5,))

        # Capas ocultas
        x = tf.keras.layers.Dense(
            8,
            activation="relu"
        )(entradas)

        x = tf.keras.layers.Dense(
            6,
            activation="relu"
        )(x)

        # Dos salidas independientes:
        # dirección: entre -1 y 1
        direccion = tf.keras.layers.Dense(
            1,
            activation="tanh",
            name="direccion"
        )(x)

        # aceleración: entre 0 y 1
        aceleracion = tf.keras.layers.Dense(
            1,
            activation="sigmoid",
            name="aceleracion"
        )(x)

        # Combinar ambas salidas
        salidas = tf.keras.layers.Concatenate()(
            [direccion, aceleracion]
        )

        self.modelo = tf.keras.Model(
            inputs=entradas,
            outputs=salidas
        )

    def predecir(self, lecturas):

        # Preparar las cinco entradas para Keras
        entrada = np.asarray(
            lecturas,
            dtype=np.float32
        ).reshape(1, 5)

        # Ejecutar la red sin entrenamiento
        salida = self.modelo(
            entrada,
            training=False
        ).numpy()[0]

        direccion = float(salida[0])
        aceleracion = float(salida[1])

        return direccion, aceleracion

    def obtener_pesos(self):

        # Devolver copias de los pesos actuales
        return [
            peso.copy()
            for peso in self.modelo.get_weights()
        ]

    def establecer_pesos(self, pesos):

        # Cargar una lista de pesos en la red
        self.modelo.set_weights(pesos)

    @staticmethod
    def predecir_lote(redes, lecturas_lote):

        cantidad = len(redes)

        if cantidad == 0:
            return np.empty((0, 2), dtype=np.float32)

        entradas = np.asarray(
            lecturas_lote,
            dtype=np.float32
        ).reshape(cantidad, 5)

        # Obtener los pesos de cada red
        pesos_redes = [
            red.obtener_pesos()
            for red in redes
        ]

        # Agrupar los pesos de las redes
        pesos = [
            np.stack([
                pesos_redes[i][j]
                for i in range(cantidad)
            ])
            for j in range(8)
        ]

        # Primera capa: 5 -> 8
        x = np.einsum(
            "ni,nij->nj",
            entradas,
            pesos[0]
        ) + pesos[1]

        x = np.maximum(x, 0.0)

        # Segunda capa: 8 -> 6
        x = np.einsum(
            "ni,nij->nj",
            x,
            pesos[2]
        ) + pesos[3]

        x = np.maximum(x, 0.0)

        # Salida dirección: tanh
        direccion = np.einsum(
            "ni,nij->nj",
            x,
            pesos[4]
        ) + pesos[5]

        direccion = np.tanh(direccion)

        # Salida aceleración: sigmoid
        aceleracion = np.einsum(
            "ni,nij->nj",
            x,
            pesos[6]
        ) + pesos[7]

        aceleracion = 1.0 / (
            1.0 + np.exp(-aceleracion)
        )

        # Combinar las dos salidas
        salidas = np.concatenate(
            [direccion, aceleracion],
            axis=1
        )

        return salidas.astype(np.float32)
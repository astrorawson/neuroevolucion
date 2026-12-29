# Neuroevolucion
Ejemplo de Neuroevolución: una técnica de inteligencia artificial que combina redes neuronales artificiales con algoritmos evolutivos para conseguir que un sistema aprenda a realizar una tarea sin necesidad de datos de entrenamiento previamente etiquetados. 
En este caso, se implementa un simulador en Python en el que 20 automóviles autónomos aprenden progresivamente a conducir por una pista cerrada, utilizando exclusivamente sus cinco sensores de distancia.


<img width="1491" height="997" alt="image" src="https://github.com/user-attachments/assets/5b001c5f-474c-4a3e-b651-2ef7882059e8" />


Componentes principales:
------------------------
El sistema tiene cinco componentes principales:
 - Simulador de pista: representa el circuito cerrado y sus límites.
 - Automóviles: representan los vehículos autónomos y sus características físicas.
 - Sensores: detectan la distancia entre cada vehículo y los bordes de la pista.
 - Redes neuronales: toman las lecturas de los sensores y deciden cómo conducir.
 - Algoritmo evolutivo: selecciona el mejor automóvil y genera una nueva población de vehículos.

El proceso es como se detalla a continuación:
 - Los 20 automóviles comienzan a conducir con sus redes neuronales.
 - Cuando todos colisionan, se identifica cuál recorrió la mayor distancia.
 - Se selecciona la red neuronal de ese automóvil como progenitora.
 - Se crean 20 redes nuevas copiando sus pesos.
 - Se aplican pequeñas mutaciones aleatorias a los pesos de las nuevas redes.
 - Se reinician los automóviles y se da inicio a una nueva  generación.
 - Este proceso deberá repetirse  hasta que algún automóvil complete una vuelta sin colisionar. 


Automóviles:
============

Cada automóvil tiene las siguientes propiedades:

Propiedad             Descripción
-------------------------------------------
Posición X            Coordenada horizontal
Posición Y            Coordenada vertical
Ángulo                Orientación del automóvil
Velocidad             Entre 0 y 1
Distancia recorrida   Distancia acumulada
Estado                Activo o colisionado
Red neuronal          Red individual del automóvil
Sensores              Cinco sensores de distancia

La representación gráfica será una vista superior (2D).

Los parámetros físicos más importantes de cada automóvil son:

Parámetro         Valor       Significado
------------------------------------------------------
Largo             28 px       Longitud del automóvil
Ancho             14 px       Ancho del automóvil
Velocidad máxima  125 px/s    Velocidad máxima
Aceleración       100 px/s²   Capacidad de acelerar
Frenado           180 px/s²   Capacidad de desacelerar
Ángulo máximo     0,52 rad    Aproximadamente 30°

La velocidad se expresa en píxeles por segundo. Esto es importante porque se utiliza el tiempo transcurrido entre actualizaciones para que el movimiento no dependa de los FPS de la computadora.


Sensores:
---------
Cada vehículo tiene cinco sensores que miden la distancia hasta el borde más próximo de la pista.
Los sensores están distribuidos de la siguiente manera:

Sensor      Ubicación            Dirección             
----------------------------------------------
S1          Lateral izquierdo    90° izquierda
S2          Lateral derecho      90° derecha
S3          Frente izquierdo     45° izquierda
S4          Frente central       0°
S5          Frente derecho       45° derecha

Los cinco sensores devuelven valores normalizados entre 0 y 1.
 - 0: el borde está inmediatamente delante del sensor.
 - 1: el borde está a una distancia igual o superior al alcance máximo del sensor.
 - Valores intermedios: representan distancias proporcionales.


Método para detectar los bordes:
--------------------------------
Uno de los métodos más sencillos de implementar es el de ray casting mediante muestreo incremental.

El procedimiento es como sigue:
 - Obtener la posición inicial del sensor. - Calcular la dirección del rayo.
 - Avanzar progresivamente a lo largo del rayo.
 - Comprobar si cada nueva posición continúa dentro de la pista.
 - Cuando el punto salga de la superficie transitable, registrar la distancia.
 - Normalizar el resultado.

Para evitar que el rayo comience dentro de la carrocería, su origen está situado en el borde correspondiente del automóvil.
La precisión depende del tamaño del incremento. Se utiliza inicialmente un incremento de un píxel.


Red neuronal:
-------------
La red neuronal de cada vehículo es una red feedforward con una capa de entrada, dos capas ocultas y una capa de salida
La capa de entrada consta de cinco neuronas, una para cada uno de los sensores
La primera capa oculta consta de ocho neuronas, completamente conectada con la capa de entrada y ReLU como función de activación
La segunda capa oculta consta de seis neuronas, completamente conectadas con la capa anterior y ReLU como función de activación
La capa de salida consta de dos neuronas, completamente conectadas con la capa anterior. Una de ellas devuelve la aceleración, y tiene Sigmoide como función de activación (porque los valores de aceleración varían entre 0=mínima y 1=máxima). La otra neurona de la capa de salida devuelve la dirección del automóvil y tiene tanh como función de activación (porque los valores de la dirección varían entre -1=giro máximo a la izquierda y 1, giro máximo a la derecha).


Requerimientos:
---------------
Para implementar este proyecto se necesita un entorno con Python 3.13 o superior, que contenga las siguientes librerías:
 - Pygame
 - Numpy
 - Tensorflow

    

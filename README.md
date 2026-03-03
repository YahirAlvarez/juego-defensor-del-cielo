Juego creado con Python 3.10 con Pygame y utilizando OpenGL, ademas de crear las naves espaciales y sonidos por medios de operaciones matematicas (en caso de no tener las imagenes o sonidos inicializados)

El juego trata de una nave espacial que lucha contra naves alienigenas, teniendo un sistema de puntuación por cada Oleada que supere, o jefe que derrote, conforme avanza de oleada
estas se ponen más dificiles de ganar, debido a que incrementa la dificulta conforme avance el jugador.

Se puede mover con las teclas: A (Izquierda) - W (Arriba) - D (Derecha) - S (Abajo), o con las flechas en las mismas direcciones.

Para jugarlo solo es necesario tener python con la version 3.10, ademas de instalar los recursos necesarios:
> pip install PyOpenGL PyOpenGL_accelerate pygame Pillow

¿Por que son necesarios?
PyOpenGL → Permite usar OpenGL.GL, GLU, GLUT
PyOpenGL_accelerate → Hace OpenGL más rápido
pygame → Sonidos y manejo del juego
Pillow → Cargar imágenes (from PIL import Image)

Y por ultimo para ejecutar el juego:
> python main.py

import sys
import random
import math
import time
import os
from OpenGL.GL import *
from OpenGL.GLU import *
from OpenGL.GLUT import *
import pygame
from PIL import Image

pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)

sonido_disparo = None
sonido_disparo_enemigo = None
sonido_explosion = None
sonido_dano = None
sonido_victoria = None
sonido_game_over = None
sonido_powerup = None
sonido_inicio = None

def cargar_sonidos():
    global sonido_disparo, sonido_disparo_enemigo, sonido_explosion
    global sonido_dano, sonido_victoria, sonido_game_over, sonido_powerup, sonido_inicio
    
    # Lista de sonidos a cargar
    sonidos_a_cargar = [
        ("disparo_jugador.wav", "sonido_disparo"),
        ("disparo_enemigo.wav", "sonido_disparo_enemigo"),
        ("explosion.wav", "sonido_explosion"),
        ("dano.wav", "sonido_dano"),
        ("victoria.wav", "sonido_victoria"),
        ("game_over.wav", "sonido_game_over"),
        ("powerup.wav", "sonido_powerup"),
        ("inicio.wav", "sonido_inicio")
    ]
    
    # Crear sonido silencioso por defecto
    sonido_silencioso = pygame.mixer.Sound(buffer=bytes([0]*1024))
    
    sonido_disparo = sonido_disparo_enemigo = sonido_explosion = sonido_silencioso
    sonido_dano = sonido_victoria = sonido_game_over = sonido_powerup = sonido_inicio = sonido_silencioso
    
    # Intentar cargar cada sonido
    for archivo_sonido, nombre_variable in sonidos_a_cargar:
        try:
            ruta_sonido = os.path.join("sonidos", archivo_sonido)
            if os.path.exists(ruta_sonido):
                sonido = pygame.mixer.Sound(ruta_sonido)
                
                if nombre_variable == "sonido_disparo":
                    sonido_disparo = sonido
                elif nombre_variable == "sonido_disparo_enemigo":
                    sonido_disparo_enemigo = sonido
                elif nombre_variable == "sonido_explosion":
                    sonido_explosion = sonido
                elif nombre_variable == "sonido_dano":
                    sonido_dano = sonido
                elif nombre_variable == "sonido_victoria":
                    sonido_victoria = sonido
                elif nombre_variable == "sonido_game_over":
                    sonido_game_over = sonido
                elif nombre_variable == "sonido_powerup":
                    sonido_powerup = sonido
                elif nombre_variable == "sonido_inicio":
                    sonido_inicio = sonido
                
                print(f"Sonido {archivo_sonido} cargado correctamente")
            else:
                print(f"Advertencia: No se encontró {ruta_sonido}")
        except Exception as e:
            print(f"Error cargando sonido {archivo_sonido}: {e}")

cargar_sonidos()

ANCHO, ALTO = 480, 640
FPS = 60
VELOCIDAD_JUGADOR = 5
VELOCIDAD_BALA = -8
VELOCIDAD_BALA_ENEMIGO = 4
VELOCIDAD_ENEMIGO_BASE = 1.5
TIEMPO_OLEADA = 2000
VIDAS = 3

BLANCO = (1.0, 1.0, 1.0)
NEGRO = (0.0, 0.0, 0.0)
ROJO = (0.78, 0.12, 0.12)
VERDE = (0.12, 0.78, 0.12)
AZUL = (0.24, 0.47, 1.0)
AMARILLO = (1.0, 0.84, 0.0)
GRIS = (0.39, 0.39, 0.39)
AZUL_OSCURO = (0.08, 0.08, 0.24)
MORADO = (0.71, 0.16, 0.78)
NARANJA = (1.0, 0.55, 0.0)
CIAN = (0.0, 0.78, 1.0)
ROSA = (1.0, 0.39, 0.59)

jugador_x = ANCHO // 2
jugador_y = ALTO - 80
jugador_invencible = False
tiempo_invencible = 0
puntuacion = 0
vidas = VIDAS
nivel = 1
numero_oleada = 1
boss_activo = False
juego_terminado = False
pausado = False
mostrar_inicio = True
mostrar_completado = False
tiempo_completado = 0

balas_jugador = []
balas_enemigas = []
enemigos = []
boss = None
estrellas = []
teclas_presionadas = {}
ultimo_frame_time = 0
ultimo_disparo = 0
ultimo_spawn = 0
esperando_oleada = False
tiempo_espera = 0

textura_jugador = None
textura_bala_jugador = None
textura_enemigo = None
textura_bala_enemigo = None
textura_boss_1 = None
textura_boss_2 = None

def cargar_textura(ruta_archivo):
    try:
        img = Image.open(ruta_archivo)
        img = img.transpose(Image.FLIP_TOP_BOTTOM)
        img_data = img.convert("RGBA").tobytes()
        
        textura_id = glGenTextures(1)
        glBindTexture(GL_TEXTURE_2D, textura_id)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_CLAMP_TO_EDGE)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_CLAMP_TO_EDGE)
        
        glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, img.width, img.height, 0,
                    GL_RGBA, GL_UNSIGNED_BYTE, img_data)
        
        return textura_id
    except Exception as e:
        print(f"Error cargando textura {ruta_archivo}: {e}")
        return None

def inicializar_texturas():
    global textura_jugador, textura_bala_jugador, textura_enemigo
    global textura_bala_enemigo, textura_boss_1, textura_boss_2
    
    archivos_texturas = [
        ("Nave Espacial.png", "jugador"),
        ("Laser Espacial.png", "bala_jugador"),
        ("Nave Alien.png", "enemigo"),
        ("Laser Alien.png", "bala_enemigo"),
        ("Jefe Alien.png", "boss_1"),
        ("Jefe Final Alien.png", "boss_2")
    ]
    
    texturas = {}
    for archivo, nombre in archivos_texturas:
        try:
            ruta_imagen = os.path.join("imagenes", archivo)
            textura_id = cargar_textura(ruta_imagen)
            texturas[nombre] = textura_id
            if textura_id:
                print(f"Textura {archivo} cargada correctamente")
            else:
                print(f"Error al cargar {archivo}")
        except Exception as e:
            print(f"Error al cargar {archivo}: {e}")
            texturas[nombre] = None
    
    textura_jugador = texturas.get("jugador")
    textura_bala_jugador = texturas.get("bala_jugador")
    textura_enemigo = texturas.get("enemigo")
    textura_bala_enemigo = texturas.get("bala_enemigo")
    textura_boss_1 = texturas.get("boss_1")
    textura_boss_2 = texturas.get("boss_2")

def dibujar_textura(x, y, ancho, alto, textura_id, color=None, rotacion=0):
    if textura_id is None:
        if color:
            dibujar_rect(x - ancho//2, y - alto//2, ancho, alto, color)
        return
    
    glEnable(GL_TEXTURE_2D)
    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
    
    glBindTexture(GL_TEXTURE_2D, textura_id)
    glBegin(GL_QUADS)
    
    if color:
        glColor3f(*color)
    else:
        glColor3f(1.0, 1.0, 1.0)
    
    if rotacion != 0:
        rad = math.radians(rotacion)
        cos_r = math.cos(rad)
        sin_r = math.sin(rad)
        
        puntos = [
            (-ancho//2, -alto//2),
            (ancho//2, -alto//2),
            (ancho//2, alto//2),
            (-ancho//2, alto//2)
        ]
        
        puntos_rotados = []
        for px, py in puntos:
            rx = x + px * cos_r - py * sin_r
            ry = y + px * sin_r + py * cos_r
            puntos_rotados.append((rx, ry))
        
        glTexCoord2f(0.0, 1.0)
        glVertex2f(*puntos_rotados[0])
        
        glTexCoord2f(1.0, 1.0)
        glVertex2f(*puntos_rotados[1])
        
        glTexCoord2f(1.0, 0.0)
        glVertex2f(*puntos_rotados[2])
        
        glTexCoord2f(0.0, 0.0)
        glVertex2f(*puntos_rotados[3])
    else:
        glTexCoord2f(0.0, 1.0)
        glVertex2f(x - ancho//2, y - alto//2)
        
        glTexCoord2f(1.0, 1.0)
        glVertex2f(x + ancho//2, y - alto//2)
        
        glTexCoord2f(1.0, 0.0)
        glVertex2f(x + ancho//2, y + alto//2)
        
        glTexCoord2f(0.0, 0.0)
        glVertex2f(x - ancho//2, y + alto//2)
    
    glEnd()
    glDisable(GL_TEXTURE_2D)
    glDisable(GL_BLEND)

def dibujar_rect(x, y, ancho, alto, color):
    glBegin(GL_QUADS)
    glColor3f(*color)
    glVertex2f(x, y)
    glVertex2f(x + ancho, y)
    glVertex2f(x + ancho, y + alto)
    glVertex2f(x, y + alto)
    glEnd()

def dibujar_circulo(x, y, radio, color):
    glBegin(GL_TRIANGLE_FAN)
    glColor3f(*color)
    glVertex2f(x, y)
    for i in range(33):
        angulo = 2 * math.pi * i / 32
        glVertex2f(x + math.cos(angulo) * radio, y + math.sin(angulo) * radio)
    glEnd()

def dibujar_polygon(puntos, color):
    glBegin(GL_POLYGON)
    glColor3f(*color)
    for punto in puntos:
        glVertex2f(*punto)
    glEnd()

def dibujar_jugador():
    x, y = jugador_x, jugador_y
    
    if textura_jugador:
        dibujar_textura(x, y, 60, 60, textura_jugador)
    else:
        puntos = [
            (x, y - 24),
            (x - 20, y + 20),
            (x - 8, y + 20),
            (x, y),
            (x + 8, y + 20),
            (x + 20, y + 20)
        ]
        dibujar_polygon(puntos, AZUL)
        dibujar_circulo(x, y - 8, 6, (0.39, 0.78, 1.0))
        dibujar_rect(x - 4, y + 16, 8, 8, (0.78, 0.39, 0.2))
    
    if jugador_invencible:
        tiempo = int(time.time() * 1000)
        if (tiempo // 200) % 2 == 0:
            glEnable(GL_BLEND)
            glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
            glColor4f(1.0, 1.0, 0.0, 0.3)
            dibujar_circulo(x, y, 35, (1.0, 1.0, 0.0))
            glDisable(GL_BLEND)

def dibujar_bala(bala):
    x, y = bala['x'], bala['y']
    
    if bala['tipo'] == 'jugador':
        if textura_bala_jugador:
            # Las balas del jugador apuntan hacia arriba (180 grados)
            dibujar_textura(x, y, 12, 40, textura_bala_jugador, rotacion=180)
        else:
            dibujar_rect(x - 3, y - 10, 6, 20, CIAN)
    else:
        if textura_bala_enemigo:
            # Las balas enemigas apuntan hacia abajo (0 grados)
            dibujar_textura(x, y, 16, 32, textura_bala_enemigo)
        else:
            dibujar_rect(x - 4, y - 8, 8, 16, ROJO)

def dibujar_enemigo(enemigo):
    x, y = enemigo['x'], enemigo['y']
    
    if textura_enemigo:
        escala = 1.2 if enemigo['tipo'] == 2 else 1.0
        dibujar_textura(x, y, int(50 * escala), int(40 * escala), textura_enemigo)
    else:
        if enemigo['tipo'] == 1:
            puntos = [
                (x, y + 16),
                (x - 20, y - 16),
                (x - 6.66, y - 16),
                (x, y),
                (x + 6.66, y - 16),
                (x + 20, y - 16)
            ]
            dibujar_polygon(puntos, ROJO)
            dibujar_circulo(x, y + 6, 4, BLANCO)
            dibujar_circulo(x, y + 6, 2, NEGRO)
        elif enemigo['tipo'] == 2:
            dibujar_rect(x - 26, y - 20, 52, 40, MORADO)
            dibujar_rect(x - 13, y - 40, 26, 80, (0.63, 0.12, 0.71))
            dibujar_circulo(x, y, 12, (0.78, 0.59, 1.0))
            dibujar_circulo(x - 13, y + 16, 6, NARANJA)
            dibujar_circulo(x + 13, y + 16, 6, NARANJA)

def dibujar_boss():
    if not boss:
        return
    
    x, y = boss['x'], boss['y']
    
    if nivel % 6 == 0:
        textura_boss = textura_boss_2
    else:
        textura_boss = textura_boss_1
    
    if textura_boss:
        dibujar_textura(x, y, 140, 80, textura_boss)
    else:
        dibujar_rect(x - 70, y - 40, 140, 80, (0.59, 0.0, 0.59))
        dibujar_circulo(x, y, 40, (0.78, 0.2, 0.78))
        for i in range(5):
            dibujar_rect(x - 50 + i * 25, y + 30, 4, 15, (0.39, 1.0, 1.0))
    
    # Barra de vida
    vida_porcentaje = boss['vida'] / boss['vida_maxima']
    dibujar_rect(x - 100, y - 60, 200, 10, (0.2, 0.2, 0.2))
    dibujar_rect(x - 100, y - 60, 200 * vida_porcentaje, 10, ROJO)

def crear_estrellas():
    estrellas_local = []
    for _ in range(100):
        x = random.randint(0, ANCHO)
        y = random.randint(0, ALTO)
        velocidad = random.uniform(0.5, 2.0)
        estrellas_local.append([x, y, velocidad])
    return estrellas_local

def actualizar_estrellas():
    for estrella in estrellas:
        estrella[1] += estrella[2]
        if estrella[1] > ALTO:
            estrella[1] = 0
            estrella[0] = random.randint(0, ANCHO)

def dibujar_estrellas():
    glPointSize(2)
    glBegin(GL_POINTS)
    for x, y, velocidad in estrellas:
        brillo = 0.5 + velocidad * 0.25
        glColor3f(brillo, brillo, brillo)
        glVertex2f(x, y)
    glEnd()

def crear_oleada_enemigos(cantidad):
    velocidad = VELOCIDAD_ENEMIGO_BASE + (nivel - 1) * 0.2
    max_por_fila = min(5, cantidad)
    
    for i in range(cantidad):
        fila = i // max_por_fila
        columna = i % max_por_fila
        x = 60 + columna * ((ANCHO - 120) // max(1, max_por_fila - 1))
        y = -80 - fila * 60
        
        tipo = 1
        if nivel >= 2 and random.random() < 0.2 + (nivel - 2) * 0.1:
            tipo = 2
            
        enemigos.append({
            'x': x, 'y': y,
            'tipo': tipo,
            'velocidad_x': random.choice([-0.8, -0.5, 0.5, 0.8]) * velocidad,
            'velocidad_y': velocidad * 0.5,
            'vida': 1 if tipo == 1 else 2,
            'valor': 100 if tipo == 1 else 200,
            'tiempo_disparo': time.time() * 1000 + random.randint(1500, 3000),
            'activo': True,
            'tiempo_spawn': time.time() * 1000
        })

def crear_boss():
    global boss
    boss = {
        'x': ANCHO // 2,
        'y': -120,
        'vida': 20 + nivel * 5,
        'vida_maxima': 20 + nivel * 5,
        'velocidad': 1.5,
        'direccion': 1,
        'valor': 1000,
        'activo': True,
        'tiempo_spawn': time.time() * 1000,
        'tiempo_disparo': time.time() * 1000 + 800,
        'tiempo_movimiento': time.time() * 1000
    }

def reiniciar_juego():
    global jugador_x, jugador_y, jugador_invencible, tiempo_invencible
    global puntuacion, vidas, nivel, numero_oleada, boss_activo, juego_terminado
    global mostrar_inicio, mostrar_completado, tiempo_completado
    global balas_jugador, balas_enemigas, enemigos, boss, esperando_oleada, tiempo_espera
    
    jugador_x = ANCHO // 2
    jugador_y = ALTO - 80
    jugador_invencible = False
    tiempo_invencible = 0
    puntuacion = 0
    vidas = VIDAS
    nivel = 1
    numero_oleada = 1
    boss_activo = False
    juego_terminado = False
    mostrar_inicio = False
    mostrar_completado = False
    tiempo_completado = 0
    
    balas_jugador.clear()
    balas_enemigas.clear()
    enemigos.clear()
    boss = None
    esperando_oleada = False
    tiempo_espera = 0
    
    crear_oleada_enemigos(5)
    jugador_invencible = True
    tiempo_invencible = time.time() * 1000 + 2000
    
    sonido_inicio.play()

def siguiente_nivel():
    global nivel, numero_oleada, boss_activo, mostrar_completado, enemigos, boss, balas_jugador, balas_enemigas
    
    nivel += 1
    numero_oleada = 1
    mostrar_completado = False
    
    balas_jugador.clear()
    balas_enemigas.clear()
    enemigos.clear()
    boss = None

    sonido_victoria.play()
    
    if nivel % 3 == 0:
        crear_boss()
        boss_activo = True
    else:
        crear_oleada_enemigos(5 + (nivel - 1) * 3)

def check_colision(x1, y1, w1, h1, x2, y2, w2, h2):
    return (x1 < x2 + w2 and x1 + w1 > x2 and
            y1 < y2 + h2 and y1 + h1 > y2)

def mostrar_texto(x, y, texto, color=BLANCO):
    glColor3f(*color)
    glRasterPos2f(x, y)
    for char in texto:
        glutBitmapCharacter(GLUT_BITMAP_HELVETICA_18, ord(char))

def mostrar_texto_grande(x, y, texto, color=BLANCO):
    glColor3f(*color)
    glRasterPos2f(x, y)
    for char in texto:
        glutBitmapCharacter(GLUT_BITMAP_TIMES_ROMAN_24, ord(char))

def dibujar_interfaz():
    glBegin(GL_QUADS)
    glColor4f(0.0, 0.0, 0.0, 0.7)
    glVertex2f(0, 0)
    glVertex2f(ANCHO, 0)
    glVertex2f(ANCHO, 90)
    glVertex2f(0, 90)
    glEnd()
    
    mostrar_texto(10, 25, f"PUNTOS: {puntuacion}", AMARILLO)
    mostrar_texto(10, 50, f"VIDAS: {vidas}", VERDE)
    mostrar_texto(10, 75, f"NIVEL: {nivel} - OLEADA: {numero_oleada}", AZUL)
    
    enemigos_activos = len([e for e in enemigos if e.get('activo', False)])
    if boss and boss.get('activo', False):
        enemigos_activos += 1
    
    texto = f"ENEMIGOS: {enemigos_activos}"
    mostrar_texto(ANCHO - 150, 25, texto, BLANCO)
    
    if boss and boss.get('activo', False):
        mostrar_texto(ANCHO // 2 - 40, 110, "JEFE FINAL", MORADO)

def dibujar_pantalla_inicio():
    mostrar_texto_grande(ANCHO//2 - 120, ALTO//2 - 100, "DEFENSOR DEL CIELO", CIAN)
    mostrar_texto(ANCHO//2 - 140, ALTO//2, "Presiona ESPACIO para empezar", AMARILLO)
    
    controles = [
        "CONTROLES:",
        "Flechas o AWSD - Movimiento",
        "ESPACIO - Disparar",
        "P - Pausa",
        "R - Reiniciar (al morir)",
        "ESC - Salir"
    ]
    
    for i, texto in enumerate(controles):
        mostrar_texto(ANCHO//2 - 100, ALTO//2 + 60 + i*30, texto, BLANCO)

def dibujar_pantalla_pausa():
    mostrar_texto_grande(ANCHO//2 - 50, ALTO//2 - 30, "PAUSA", AMARILLO)
    mostrar_texto(ANCHO//2 - 160, ALTO//2 + 20, "Presiona P o ESPACIO para continuar", BLANCO)

def dibujar_pantalla_nivel_completado():
    mostrar_texto_grande(ANCHO//2 - 150, ALTO//2 - 30, f"¡NIVEL {nivel} COMPLETADO!", VERDE)
    mostrar_texto(ANCHO//2 - 160, ALTO//2 + 20, "Prepárate para el siguiente nivel...", AMARILLO)

def dibujar_game_over():
    mostrar_texto_grande(ANCHO//2 - 100, ALTO//2 - 60, "¡FIN DEL JUEGO!", ROJO)
    mostrar_texto(ANCHO//2 - 120, ALTO//2 - 10, f"PUNTUACION FINAL: {puntuacion}", AMARILLO)
    mostrar_texto(ANCHO//2 - 190, ALTO//2 + 40, "Presiona R para reiniciar o ESC para salir", BLANCO)

def actualizar():
    global jugador_x, jugador_y, jugador_invencible, tiempo_invencible
    global puntuacion, vidas, juego_terminado, mostrar_completado, tiempo_completado
    global numero_oleada, boss_activo, esperando_oleada, tiempo_espera
    global ultimo_frame_time, ultimo_disparo, ultimo_spawn
    
    tiempo_actual = time.time() * 1000
    
    if tiempo_actual - ultimo_frame_time < 1000.0 / FPS:
        return
    ultimo_frame_time = tiempo_actual
    
    if mostrar_inicio or pausado:
        glutPostRedisplay()
        return
    
    if mostrar_completado:
        if tiempo_actual - tiempo_completado > 2000:
            mostrar_completado = False
            siguiente_nivel()
        glutPostRedisplay()
        return
    
    if juego_terminado:
        glutPostRedisplay()
        return
    
    if jugador_invencible and tiempo_actual > tiempo_invencible:
        jugador_invencible = False
    
    # Movimiento del jugador
    if teclas_presionadas.get('izquierda', False) or teclas_presionadas.get('a', False):
        jugador_x -= VELOCIDAD_JUGADOR
    if teclas_presionadas.get('derecha', False) or teclas_presionadas.get('d', False):
        jugador_x += VELOCIDAD_JUGADOR
    if teclas_presionadas.get('arriba', False) or teclas_presionadas.get('w', False):
        jugador_y -= VELOCIDAD_JUGADOR
    if teclas_presionadas.get('abajo', False) or teclas_presionadas.get('s', False):
        jugador_y += VELOCIDAD_JUGADOR
    
    jugador_x = max(30, min(ANCHO - 30, jugador_x))
    jugador_y = max(ALTO//2, min(ALTO - 30, jugador_y))
    
    # Disparo del jugador
    if teclas_presionadas.get(' ', False) and tiempo_actual - ultimo_disparo > 250:
        ultimo_disparo = tiempo_actual
        balas_jugador.append({
            'x': jugador_x,
            'y': jugador_y - 30,
            'tipo': 'jugador'
        })
        sonido_disparo.play()
    
    # Actualizar balas del jugador
    for bala in balas_jugador[:]:
        bala['y'] += VELOCIDAD_BALA
        if bala['y'] < -20:
            balas_jugador.remove(bala)
    
    # Actualizar balas enemigas
    for bala in balas_enemigas[:]:
        bala['y'] += VELOCIDAD_BALA_ENEMIGO
        if bala['y'] > ALTO + 20:
            balas_enemigas.remove(bala)
    
    # Actualizar enemigos
    for enemigo in enemigos[:]:
        if not enemigo.get('activo', True):
            enemigos.remove(enemigo)
            continue
        
        if tiempo_actual - enemigo['tiempo_spawn'] < 500:
            enemigo['y'] += 1
        else:
            enemigo['x'] += enemigo['velocidad_x']
            enemigo['y'] += enemigo['velocidad_y']
            
            t = tiempo_actual / 1000.0
            enemigo['x'] += math.sin(t * 2 + enemigo['y'] * 0.01) * 0.8
        
        if enemigo['x'] < 20:
            enemigo['x'] = 20
            enemigo['velocidad_x'] = abs(enemigo['velocidad_x'])
        if enemigo['x'] > ANCHO - 20:
            enemigo['x'] = ANCHO - 20
            enemigo['velocidad_x'] = -abs(enemigo['velocidad_x'])
        
        # Disparo enemigo
        if enemigo['y'] > 0 and tiempo_actual > enemigo['tiempo_disparo']:
            enemigo['tiempo_disparo'] = tiempo_actual + random.randint(2000, 4000)
            balas_enemigas.append({
                'x': enemigo['x'],
                'y': enemigo['y'] + 32,
                'tipo': 'enemigo'
            })
            sonido_disparo_enemigo.play()
        
        if enemigo['y'] > ALTO + 100:
            enemigo['activo'] = False
    
    # Actualizar jefe
    if boss and boss.get('activo', False):
        # Spawn
        if tiempo_actual - boss['tiempo_spawn'] < 1000:
            boss['y'] += 1
        else:
            if tiempo_actual > boss['tiempo_movimiento'] + 2000:
                boss['direccion'] *= -1
                boss['tiempo_movimiento'] = tiempo_actual
            
            boss['x'] += boss['velocidad'] * boss['direccion']
            
            t = tiempo_actual / 1000.0
            boss['y'] = 100 + math.sin(t) * 20
        
        if boss['x'] < 70:
            boss['x'] = 70
            boss['direccion'] = 1
        if boss['x'] > ANCHO - 70:
            boss['x'] = ANCHO - 70
            boss['direccion'] = -1
        
        # Disparo del jefe
        if tiempo_actual > boss['tiempo_disparo']:
            boss['tiempo_disparo'] = tiempo_actual + 600
            for dx in [-30, 0, 30]:
                balas_enemigas.append({
                    'x': boss['x'] + dx,
                    'y': boss['y'] + 40,
                    'tipo': 'enemigo'
                })
            sonido_disparo_enemigo.play()
    
    # Colisiones balas jugador con enemigos
    for bala in balas_jugador[:]:
        for enemigo in enemigos[:]:
            if not enemigo.get('activo', True):
                continue
            
            if check_colision(bala['x']-6, bala['y']-20, 12, 40,
                             enemigo['x']-25, enemigo['y']-20, 50, 40):
                balas_jugador.remove(bala)
                enemigo['vida'] -= 1
                if enemigo['vida'] <= 0:
                    puntuacion += enemigo['valor']
                    enemigo['activo'] = False
                    sonido_explosion.play()
                break
    
    # Colisiones balas jugador con jefe
    if boss and boss.get('activo', False):
        for bala in balas_jugador[:]:
            if check_colision(bala['x']-6, bala['y']-20, 12, 40,
                             boss['x']-70, boss['y']-40, 140, 80):
                balas_jugador.remove(bala)
                boss['vida'] -= 1
                if boss['vida'] <= 0:
                    puntuacion += boss['valor'] + 500
                    boss['activo'] = False
                    boss_activo = False
                    mostrar_completado = True
                    tiempo_completado = tiempo_actual
                    sonido_explosion.play()
                else:
                    sonido_dano.play()
                break
    
    # Colisiones balas enemigas con jugador
    if not jugador_invencible:
        for bala in balas_enemigas[:]:
            if check_colision(bala['x']-8, bala['y']-16, 16, 32,
                             jugador_x-30, jugador_y-30, 60, 60):
                balas_enemigas.remove(bala)
                if vidas > 0:
                    vidas -= 1
                    jugador_invencible = True
                    tiempo_invencible = tiempo_actual + 1500
                    sonido_dano.play()
                    if vidas <= 0:
                        juego_terminado = True
                        sonido_game_over.play()
                break
    
    # Colisiones enemigos con jugador
    if not jugador_invencible:
        for enemigo in enemigos:
            if not enemigo.get('activo', True):
                continue
            
            if check_colision(enemigo['x']-25, enemigo['y']-20, 50, 40,
                             jugador_x-30, jugador_y-30, 60, 60):
                if vidas > 0:
                    vidas -= 1
                    jugador_invencible = True
                    tiempo_invencible = tiempo_actual + 1500
                    sonido_dano.play()
                    if vidas <= 0:
                        juego_terminado = True
                        sonido_game_over.play()
                break
    
    # Lógica de oleadas
    enemigos_activos = len([e for e in enemigos if e.get('activo', False)])
    boss_act = boss and boss.get('activo', False)
    
    if not boss_activo:
        if enemigos_activos == 0 and not esperando_oleada:
            if numero_oleada >= 4:
                mostrar_completado = True
                tiempo_completado = tiempo_actual
            else:
                esperando_oleada = True
                tiempo_espera = tiempo_actual
        elif esperando_oleada and tiempo_actual - tiempo_espera > TIEMPO_OLEADA:
            numero_oleada += 1
            esperando_oleada = False
            crear_oleada_enemigos(3 + numero_oleada)
    else:
        if not boss_act and not mostrar_completado:
            mostrar_completado = True
            tiempo_completado = tiempo_actual
    
    actualizar_estrellas()
    glutPostRedisplay()

def dibujar():
    glClear(GL_COLOR_BUFFER_BIT)
    glClearColor(*AZUL_OSCURO, 1.0)
    
    dibujar_estrellas()
    
    if mostrar_inicio:
        dibujar_pantalla_inicio()
    elif pausado:
        dibujar_pantalla_pausa()
    elif mostrar_completado:
        dibujar_pantalla_nivel_completado()
    elif juego_terminado:
        dibujar_game_over()
    else:
        for enemigo in enemigos:
            if enemigo.get('activo', True):
                dibujar_enemigo(enemigo)
        
        if boss and boss.get('activo', False):
            dibujar_boss()
        
        for bala in balas_enemigas:
            dibujar_bala(bala)
        
        for bala in balas_jugador:
            dibujar_bala(bala)
        
        dibujar_jugador()
        
        dibujar_interfaz()
        
        if esperando_oleada:
            mostrar_texto(ANCHO//2 - 100, ALTO//2, "Próxima oleada en camino...", AMARILLO)
        
        if jugador_invencible and vidas > 0:
            mostrar_texto(ANCHO//2 - 50, ALTO - 100, "INVENCIBLE", AMARILLO)
    
    glutSwapBuffers()

def teclado_presionar(tecla, x, y):
    global mostrar_inicio, pausado
    
    tecla_char = tecla.decode('utf-8').lower()
    
    if tecla_char == '\x1b':
        sys.exit(0)
    elif tecla_char == 'p':
        if not mostrar_inicio:
            pausado = not pausado
    elif tecla_char == 'r' and juego_terminado:
        reiniciar_juego()
    elif tecla_char == ' ':
        if pausado:
            pausado = False
        elif mostrar_inicio:
            reiniciar_juego()
            mostrar_inicio = False
        else:
            teclas_presionadas[' '] = True
    
    if tecla_char in ['a', 'w', 's', 'd']:
        teclas_presionadas[tecla_char] = True

def teclado_soltar(tecla, x, y):
    tecla_char = tecla.decode('utf-8').lower()
    if tecla_char in teclas_presionadas:
        teclas_presionadas[tecla_char] = False

def teclado_especial_presionar(tecla, x, y):
    if tecla == GLUT_KEY_LEFT:
        teclas_presionadas['izquierda'] = True
    elif tecla == GLUT_KEY_RIGHT:
        teclas_presionadas['derecha'] = True
    elif tecla == GLUT_KEY_UP:
        teclas_presionadas['arriba'] = True
    elif tecla == GLUT_KEY_DOWN:
        teclas_presionadas['abajo'] = True

def teclado_especial_soltar(tecla, x, y):
    if tecla == GLUT_KEY_LEFT:
        teclas_presionadas['izquierda'] = False
    elif tecla == GLUT_KEY_RIGHT:
        teclas_presionadas['derecha'] = False
    elif tecla == GLUT_KEY_UP:
        teclas_presionadas['arriba'] = False
    elif tecla == GLUT_KEY_DOWN:
        teclas_presionadas['abajo'] = False

def iniciar_glut():
    glutInit(sys.argv)
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB)
    glutInitWindowSize(ANCHO, ALTO)
    glutCreateWindow(b"Defensor del Cielo")
    glOrtho(0, ANCHO, ALTO, 0, -1, 1)
    glutDisplayFunc(dibujar)
    glutIdleFunc(actualizar)
    glutKeyboardFunc(teclado_presionar)
    glutKeyboardUpFunc(teclado_soltar)
    glutSpecialFunc(teclado_especial_presionar)
    glutSpecialUpFunc(teclado_especial_soltar)

def main():
    global estrellas, ultimo_frame_time
    
    iniciar_glut()
    inicializar_texturas()
    
    estrellas = crear_estrellas()
    ultimo_frame_time = time.time() * 1000
    
    print("¡Juego listo! Presiona ESPACIO para comenzar.")
    
    glutMainLoop()

if __name__ == "__main__":
    main()
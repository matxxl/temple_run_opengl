#!/usr/bin/env python3

import OpenGL.GL as GL
import glfw
import numpy as np
import pyrr
from glutils import *
from ctypes import sizeof, c_float, c_void_p
from objet3d import Objet3D
from primitives import create_plan, create_cube, create_sphere
import random

class Game(object):
    """ fenêtre GLFW avec openGL """

    def __init__(self):
        self.objets = []
        self.obstacles = [] # Liste spécifique pour tester les collisions
        self.program_id = None
        self.game_over = False # État du jeu

        self.window = self.init_window()
        self.init_context()
        self.init_programs()
        self.init_data()

    def init_window(self):
        # initialisation de la librairie glfw et du context opengl associé
        glfw.init()
        glfw.window_hint(glfw.CONTEXT_VERSION_MAJOR, 3)
        glfw.window_hint(glfw.CONTEXT_VERSION_MINOR, 3)
        glfw.window_hint(glfw.OPENGL_FORWARD_COMPAT, GL.GL_TRUE)
        glfw.window_hint(glfw.OPENGL_PROFILE, glfw.OPENGL_CORE_PROFILE)
        # création et parametrage de la fenêtre
        glfw.window_hint(glfw.RESIZABLE, False)
        window = glfw.create_window(800, 800, 'Temple Run - OpenGL', None, None)
        # parametrage de la fonction de gestion des évènements
        glfw.set_key_callback(window, self.key_callback)
        return window

    def init_context(self):
        # activation du context OpenGL pour la fenêtre
        glfw.make_context_current(self.window)
        glfw.swap_interval(1)
        # affichage des informations sur la version d'OpenGL
        print("OpenGL version:", GL.glGetString(GL.GL_VERSION).decode('ascii'))
        print(f"GLSL version: {GL.glGetString(GL.GL_SHADING_LANGUAGE_VERSION).decode('ascii')}")

        # activation de la gestion de la profondeur
        GL.glEnable(GL.GL_DEPTH_TEST)

    def init_programs(self):
        self.program_id = create_program_from_file('phong.vert', 'phong.frag')
        # envoi des données de la camera intrinsèque, elle ne changeront jamais
        proj = pyrr.Matrix44.perspective_projection(50, 1, 0.5, 100) # Horizon étendu à 100
        send_uniform(self.program_id, "projection", proj)
        
    def init_data(self):
        plan = create_plan()
        cube = create_cube()

        texture_id1 = load_texture('unicorn.jpg') # Texture joueur
        texture_id2 = load_texture('squirel.jpg') # Texture décor/obstacles

        vao_cube = load_to_gpu(cube[0], cube[1])
        vao_plan = load_to_gpu(plan[0], plan[1])

        # 1. Création du Joueur
        self.joueur = Objet3D(
            translation=pyrr.Vector4([0, 0.5, 0, 0], dtype=np.float32),
            euler=pyrr.Vector3([0, 0, 0], dtype=np.float32),
            vao=vao_cube,
            ntriangles=cube[1].shape[0],
            program_id=self.program_id,
            texture_id=texture_id1)
        
        # Le joueur avance constamment en -Z
        self.joueur.vitesse = pyrr.Vector4([0, 0, -10.0, 0], dtype=np.float32) 
        self.objets.append(self.joueur)

        # 2. Création de la piste (Sol) - Réutilisation intelligente d'objets
        for i in range(50):
            sol = Objet3D(
                translation=pyrr.Vector4([0, 0, -i*5, 0], dtype=np.float32),
                euler=pyrr.Vector3([np.pi/2, 0, 0], dtype=np.float32),
                scaling=5.0, # Largeur et longueur de la plaque
                vao=vao_plan,
                ntriangles=plan[1].shape[0],
                program_id=self.program_id,
                texture_id=texture_id2)
            self.objets.append(sol)

        # 3. Création des obstacles
        for i in range(1, 20):
            # On place un obstacle tous les 12 mètres environ
            obs = Objet3D(
                translation=pyrr.Vector4([0, 0.5, -i * 12.0, 0], dtype=np.float32),
                euler=pyrr.Vector3([0, 0, 0], dtype=np.float32),
                vao=vao_cube,
                ntriangles=cube[1].shape[0],
                program_id=self.program_id,
                texture_id=texture_id2)
            self.obstacles.append(obs)
            self.objets.append(obs)

    def dynamic_keys(self, dt):
        if self.game_over:
            return

        # La Caméra suit le joueur
        up = pyrr.Vector4([0, 1, 0, 0], dtype=np.float32)
        
        # On place la caméra derrière (Z+4) et au-dessus (Y+2) du joueur
        cam_pos = self.joueur.translation + pyrr.Vector4([0, 2, 4, 0], dtype=np.float32)
        
        # La caméra regarde légèrement au-dessus du joueur pour voir la piste
        target = self.joueur.translation + pyrr.Vector4([0, 0.5, -2, 0], dtype=np.float32)
        
        view = pyrr.Matrix44.look_at(cam_pos[:3], target[:3], up[:3])
        send_uniform(self.program_id, "view", view)

    def physique(self, dt):
        if self.game_over:
            return

        # Gravité assez forte pour un saut dynamique
        gravity = pyrr.Vector4([0, -30.0, 0, 0], dtype=np.float32)
        self.joueur.vitesse[1] += gravity[1] * dt
        self.joueur.translation += self.joueur.vitesse * dt

        # Collision avec le sol (y = 0)
        sizeObject = 0.5  # Le centre du cube est à 0.5
        if self.joueur.translation[1] < sizeObject:
            self.joueur.translation[1] = sizeObject
            self.joueur.vitesse[1] = 0

        # Collision avec les obstacles (approximation par des sphères)
        for obs in self.obstacles:
            diff = self.joueur.translation - obs.translation
            distance = np.linalg.norm(diff[:3])
            
            # Si la distance entre les centres est < 1.0 (somme des rayons 0.5 + 0.5)
            if distance < 0.9: 
                self.game_over = True
                self.joueur.vitesse[2] = 0 # Le joueur s'arrête net
                print("GAME OVER ! Tu as heurté un obstacle.")

    def run(self):
        tframe = glfw.get_time()
        while not glfw.window_should_close(self.window):
            now = glfw.get_time()
            dt = now - tframe
            tframe = now

            GL.glClearColor(0.2, 0.3, 0.5, 1.0)
            GL.glClear(GL.GL_COLOR_BUFFER_BIT | GL.GL_DEPTH_BUFFER_BIT)

            self.dynamic_keys(dt)
            self.physique(dt)

            for obj in self.objets:
                obj.draw()

            glfw.swap_buffers(self.window)
            glfw.poll_events()
    
    def key_callback(self, win, key, scancode, action, mods):
        if key == glfw.KEY_ESCAPE and action == glfw.PRESS:
            glfw.set_window_should_close(win, glfw.TRUE)

        # Mécanique de saut
        if key == glfw.KEY_SPACE and action == glfw.PRESS:
            if self.game_over:
                return
            # On saute seulement si le joueur est au sol
            if self.joueur.vitesse[1] == 0:
                self.joueur.vitesse[1] = 12.0 # Impulsion vers le haut

def main():
    g = Game()
    g.run()
    glfw.terminate()

if __name__ == '__main__':
    main()
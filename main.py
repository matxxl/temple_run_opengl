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
    """ Fenêtre GLFW avec openGL """

    def __init__(self):
        # Machine d'état du jeu
        self.etat = 'MENU' # États possibles: 'MENU', 'JEU', 'FIN'
        self.score = 0
        self.vitesse_base = -15.0 # Vitesse de départ
        self.last_obs_z = 0.0

        self.sols = []
        self.obstacles = []
        self.program_id = None

        self.is_fullscreen = False  # On démarre en fenêtré maximisé
        # Dimensions de la fenêtre lorsqu'on la met en fenêtré (qu'on appuie sur F11)
        self.windowed_width = 1280
        self.windowed_height = 720
        self.windowed_pos = (100, 100)

        self.window = self.init_window()
        self.init_context()
        self.init_programs()
        self.init_data()

    def init_window(self):
        # Initialisation de la librairie glfw
        glfw.init()
        glfw.window_hint(glfw.CONTEXT_VERSION_MAJOR, 3)
        glfw.window_hint(glfw.CONTEXT_VERSION_MINOR, 3)
        glfw.window_hint(glfw.OPENGL_FORWARD_COMPAT, GL.GL_TRUE)
        glfw.window_hint(glfw.OPENGL_PROFILE, glfw.OPENGL_CORE_PROFILE)
        
        # Plein écran fenêtré (Maximisé avec la barre de titre visible)
        glfw.window_hint(glfw.MAXIMIZED, glfw.TRUE)
        monitor = glfw.get_primary_monitor()
        mode = glfw.get_video_mode(monitor)
        
        # fenêtre normale
        window = glfw.create_window(mode.size.width, mode.size.height, 'Temple Run - OpenGL', None, None)
        
        glfw.set_key_callback(window, self.key_callback)
        return window

    def init_context(self):
        glfw.make_context_current(self.window)
        glfw.swap_interval(1)
        GL.glEnable(GL.GL_DEPTH_TEST)

    def init_programs(self):
        self.program_id = create_program_from_file('phong.vert', 'phong.frag')
        # Horizon étendu pour voir les objets arriver de plus loin
        proj = pyrr.Matrix44.perspective_projection(50, 1.33, 0.5, 150) 
        send_uniform(self.program_id, "projection", proj)
        
    def init_data(self):
        plan = create_plan()
        cube = create_cube()

        texture_joueur = load_texture('unicorn.jpg') 
        texture_decor = load_texture('squirel.jpg') 

        self.vao_cube = load_to_gpu(cube[0], cube[1])
        self.vao_plan = load_to_gpu(plan[0], plan[1])
        
        # Variables utiles pour n triangles
        self.cube_triangles = cube[1].shape[0]
        self.plan_triangles = plan[1].shape[0]

        self.creer_joueur(texture_joueur)
        self.creer_terrain(texture_decor)

    def creer_joueur(self, texture):
        self.joueur = Objet3D(
            translation=pyrr.Vector4([0, 0.5, 0, 0], dtype=np.float32),
            euler=pyrr.Vector3([0, 0, 0], dtype=np.float32),
            vao=self.vao_cube,
            ntriangles=self.cube_triangles,
            program_id=self.program_id,
            texture_id=texture)
        self.joueur.vitesse = pyrr.Vector4([0, 0, self.vitesse_base, 0], dtype=np.float32) 

    def creer_terrain(self, texture):
        # Le Pool de sol (20 plaques suffisent si on les recycle en boucle)
        for i in range(20):
            sol = Objet3D(
                translation=pyrr.Vector4([0, 0, -i*10, 0], dtype=np.float32),
                euler=pyrr.Vector3([np.pi/2, 0, 0], dtype=np.float32),
                scaling=10.0, # Largeur de la piste = 10
                vao=self.vao_plan,
                ntriangles=self.plan_triangles,
                program_id=self.program_id,
                texture_id=texture)
            self.sols.append(sol)

        # Le Pool d'obstacles (10 obstacles gérés de manière dynamique)
        self.last_obs_z = -30.0 # Le premier arrive un peu plus tard
        for i in range(10):
            # Espacement aléatoire avec un min (15) pour pouvoir sauter entre deux
            espacement = random.uniform(15.0, 35.0)
            self.last_obs_z -= espacement
            
            obs = Objet3D(
                translation=pyrr.Vector4([0, 0.5, self.last_obs_z, 0], dtype=np.float32),
                euler=pyrr.Vector3([0, 0, 0], dtype=np.float32),
                vao=self.vao_cube,
                ntriangles=self.cube_triangles,
                program_id=self.program_id,
                texture_id=texture)
            
            # Écrase l'échelle par défaut pour faire un mur prenant toute la largeur (X=10)
            obs.scaling = pyrr.Matrix44.from_scale([10.0, 1.0, 1.0], dtype=np.float32)
            
            self.obstacles.append(obs)

    def reset_game(self):
        """ Réinitialise les variables pour une nouvelle partie """
        self.score = 0
        self.etat = 'JEU'
        self.joueur.translation = pyrr.Vector4([0, 0.5, 0, 0], dtype=np.float32)
        self.joueur.vitesse = pyrr.Vector4([0, 0, self.vitesse_base, 0], dtype=np.float32)
        
        self.last_obs_z = -30.0
        for obs in self.obstacles:
            espacement = random.uniform(15.0, 35.0)
            self.last_obs_z -= espacement
            obs.translation[2] = self.last_obs_z

    def update_terrain(self):
        """ Recyclage intelligent des objets qui passent derrière la caméra """
        if self.etat != 'JEU':
            return

        # Recyclage du sol
        for sol in self.sols:
            if sol.translation[2] > self.joueur.translation[2] + 15:
                # On le renvoie tout au bout de la file
                sol.translation[2] -= len(self.sols) * 10.0

        # Recyclage des obstacles
        for obs in self.obstacles:
            if obs.translation[2] > self.joueur.translation[2] + 5:
                espacement = random.uniform(15.0, 35.0)
                self.last_obs_z -= espacement
                obs.translation[2] = self.last_obs_z

    def dynamic_keys(self, dt):
        if self.etat != 'JEU':
            return

        # La Caméra suit le joueur
        up = pyrr.Vector4([0, 1, 0, 0], dtype=np.float32)
        cam_pos = self.joueur.translation + pyrr.Vector4([0, 3, 5, 0], dtype=np.float32)
        target = self.joueur.translation + pyrr.Vector4([0, 0.5, -4, 0], dtype=np.float32)
        view = pyrr.Matrix44.look_at(cam_pos[:3], target[:3], up[:3])
        send_uniform(self.program_id, "view", view)

    def physique(self, dt):
        if self.etat != 'JEU':
            return

        # Augmentation progressive de la difficulté (le joueur accélère)
        self.joueur.vitesse[2] -= 0.5 * dt 
        self.score += dt * abs(self.joueur.vitesse[2]) # Le score monte plus vite si tu vas vite !

        # Schéma d'Euler pour la Gravité
        gravity = pyrr.Vector4([0, -40.0, 0, 0], dtype=np.float32)
        self.joueur.vitesse[1] += gravity[1] * dt
        self.joueur.translation += self.joueur.vitesse * dt

        # Collision avec le sol
        if self.joueur.translation[1] < 0.5:
            self.joueur.translation[1] = 0.5
            self.joueur.vitesse[1] = 0

        # Collision AABB (Boîte Englobante) avec les obstacles (Le mur)
        for obs in self.obstacles:
            pz = self.joueur.translation[2]
            py = self.joueur.translation[1]
            oz = obs.translation[2]
            oy = obs.translation[1]
            
            # Vérification de chevauchement sur la profondeur (Z) et la hauteur (Y)
            # On utilise 0.85 au lieu de 1.0 (0.5 rayon + 0.5 rayon) pour être un peu permissif !
            if abs(pz - oz) < 0.85 and abs(py - oy) < 0.85:
                self.etat = 'FIN'
                print(f"\n{'='*30}")
                print(f"GAME OVER ! Tu as percuté l'écureuil ! ")
                print(f"SCORE FINAL : {int(self.score)} ")
                print("Appuie sur ESPACE pour rejouer ou ECHAP pour quitter.")
                print(f"{'='*30}\n")

    def run(self):
        print(f"\n{'='*30}")
        print("TEMPLE RUN - OPENGL")
        print("Appuie sur ESPACE pour commencer la course !")
        print(f"{'='*30}\n")

        tframe = glfw.get_time()
        while not glfw.window_should_close(self.window):
            now = glfw.get_time()
            dt = now - tframe
            tframe = now

            # Modification de la couleur d'ambiance selon l'état du jeu
            if self.etat == 'MENU':
                GL.glClearColor(0.2, 0.6, 0.8, 1.0) # Écran d'accueil Bleu clair
            elif self.etat == 'JEU':
                GL.glClearColor(0.05, 0.1, 0.2, 1.0) # En jeu : Sombre/Nuit
            elif self.etat == 'FIN':
                GL.glClearColor(0.8, 0.2, 0.2, 1.0) # Game Over : Rouge

            GL.glClear(GL.GL_COLOR_BUFFER_BIT | GL.GL_DEPTH_BUFFER_BIT)

            if self.etat == 'JEU':
                self.dynamic_keys(dt)
                self.physique(dt)
                self.update_terrain()

            # On affiche toujours les éléments pour faire un fond esthétique
            self.joueur.draw()
            for sol in self.sols:
                sol.draw()
            for obs in self.obstacles:
                obs.draw()

            if self.etat == 'JEU':
                glfw.set_window_title(self.window, f"Temple Run - OpenGL | SCORE: {int(self.score)}")
            elif self.etat == 'FIN':
                glfw.set_window_title(self.window, f"GAME OVER ! SCORE FINAL: {int(self.score)} - Appuyez sur ESPACE")
            else:
                glfw.set_window_title(self.window, "Temple Run - OpenGL | Menu Principal - Appuyez sur ESPACE")

            glfw.swap_buffers(self.window)
            glfw.poll_events()
    
    def key_callback(self, win, key, scancode, action, mods):
        # Touche Echap pour quitter à tout moment
        if key == glfw.KEY_ESCAPE and action == glfw.PRESS:
            glfw.set_window_should_close(win, glfw.TRUE)

        # Touche F11 pour passer de fenêtré à plein écran exclusif
        if key == glfw.KEY_F11 and action == glfw.PRESS:
            monitor = glfw.get_primary_monitor()
            mode = glfw.get_video_mode(monitor)

            if self.is_fullscreen:
                # Passer en mode fenêtré
                glfw.set_window_monitor(
                    win, None, 
                    self.windowed_pos[0], self.windowed_pos[1], 
                    self.windowed_width, self.windowed_height, 
                    glfw.DONT_CARE
                )
                self.is_fullscreen = False
            else:
                # Sauvegarder la position/taille fenêtrée actuelle avant de basculer
                self.windowed_pos = glfw.get_window_pos(win)
                self.windowed_width, self.windowed_height = glfw.get_window_size(win)
                # Passer en plein écran exclusif
                glfw.set_window_monitor(
                    win, monitor, 
                    0, 0, 
                    mode.size.width, mode.size.height, 
                    mode.refresh_rate
                )
                self.is_fullscreen = True
            
            # On ajuste le Viewport d'OpenGL à la nouvelle taille
            width, height = glfw.get_framebuffer_size(win)
            GL.glViewport(0, 0, width, height)

        # La touche "Espace" pour sauter
        if key == glfw.KEY_SPACE and action == glfw.PRESS:
            if self.etat == 'MENU':
                self.reset_game()
            elif self.etat == 'JEU':
                # Double saut interdit : il faut que la vitesse Y soit de 0
                if self.joueur.vitesse[1] == 0:
                    self.joueur.vitesse[1] = 15.0 # Impulsion du saut
            elif self.etat == 'FIN':
                self.reset_game()

def main():
    g = Game()
    g.run()
    glfw.terminate()

if __name__ == '__main__':
    main()
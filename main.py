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
        self.meilleur_score = 0   
        self.vitesse_base = -15.0 
        self.last_obs_z = 0.0

        self.sols = []
        self.obstacles = []
        self.fonds = [] 

        self.program_id = None
        self.ui_program_id = None # Programme pour l'interface 

        self.is_fullscreen = False  
        self.windowed_width = 1280
        self.windowed_height = 720
        self.windowed_pos = (100, 100)

        self.window = self.init_window()
        self.init_context()
        self.init_programs()
        self.init_data()

    def init_window(self):
        glfw.init()
        glfw.window_hint(glfw.CONTEXT_VERSION_MAJOR, 3)
        glfw.window_hint(glfw.CONTEXT_VERSION_MINOR, 3)
        glfw.window_hint(glfw.OPENGL_FORWARD_COMPAT, GL.GL_TRUE)
        glfw.window_hint(glfw.OPENGL_PROFILE, glfw.OPENGL_CORE_PROFILE)
        
        glfw.window_hint(glfw.MAXIMIZED, glfw.TRUE)
        monitor = glfw.get_primary_monitor()
        mode = glfw.get_video_mode(monitor)
        
        window = glfw.create_window(mode.size.width, mode.size.height, 'Temple Run - OpenGL', None, None)
        
        glfw.set_key_callback(window, self.key_callback)
        return window

    def init_context(self):
        glfw.make_context_current(self.window)
        glfw.swap_interval(1)
        GL.glEnable(GL.GL_DEPTH_TEST)
        
        # Active la transparence pour que les PNG des menus puissent être transparents par endroits 
        GL.glEnable(GL.GL_BLEND)
        GL.glBlendFunc(GL.GL_SRC_ALPHA, GL.GL_ONE_MINUS_SRC_ALPHA)

    def init_programs(self):
        # 1er programme graphique pour la 3D
        self.program_id = create_program_from_file('phong.vert', 'phong.frag')
        proj = pyrr.Matrix44.perspective_projection(50, 1.33, 0.5, 250) 
        send_uniform(self.program_id, "projection", proj)

        # 2ème programme graphique pour les Menus en 2D
        self.ui_program_id = create_program_from_file('ui.vert', 'ui.frag')
        
    def init_data(self):
        plan = create_plan()
        cube = create_cube()

        
        # chargement des images pour les textures du jeu
        tex_joueur   = load_texture('joueur.png') 
        tex_sol      = load_texture('sol.jpg')
        tex_mur      = load_texture('mur.jpg')
        tex_obstacle = load_texture('obstacle.png')
        tex_menu     = load_texture('menu.jpg')
        tex_fin      = load_texture('fin.png')

        self.vao_cube = load_to_gpu(cube[0], cube[1])
        self.vao_plan = load_to_gpu(plan[0], plan[1])
        
        self.cube_triangles = cube[1].shape[0]
        self.plan_triangles = plan[1].shape[0]

        # On distribue les bonnes textures aux bonnes fonctions
        self.creer_joueur(tex_joueur)
        self.creer_terrain(tex_sol, tex_obstacle)
        self.creer_fonds(tex_mur, tex_sol)
        self.creer_ui(tex_menu, tex_fin)

    def creer_joueur(self, texture):
        self.joueur = Objet3D(
            translation=pyrr.Vector4([0.0, 0.5, 0.0, 0.0], dtype=np.float32),
            euler=pyrr.Vector3([0.0, 0.0, 0.0], dtype=np.float32),
            vao=self.vao_cube,
            ntriangles=self.cube_triangles,
            program_id=self.program_id,
            texture_id=texture)
        self.joueur.vitesse = pyrr.Vector4([0.0, 0.0, self.vitesse_base, 0.0], dtype=np.float32) 

    def creer_terrain(self, texture_sol, texture_obs):
        for i in range(20):
            sol = Objet3D(
                translation=pyrr.Vector4([0.0, 0.0, -i*10.0, 0.0], dtype=np.float32),
                euler=pyrr.Vector3([np.pi/2, 0.0, 0.0], dtype=np.float32),
                scaling=10.0, 
                vao=self.vao_plan,
                ntriangles=self.plan_triangles,
                program_id=self.program_id,
                texture_id=texture_sol)
            self.sols.append(sol)

        self.last_obs_z = -30.0 
        for i in range(10):
            espacement = random.uniform(15.0, 35.0)
            self.last_obs_z -= espacement
            
            obs = Objet3D(
                translation=pyrr.Vector4([0.0, 0.5, self.last_obs_z, 0.0], dtype=np.float32),
                euler=pyrr.Vector3([0.0, 0.0, 0.0], dtype=np.float32),
                vao=self.vao_cube,
                ntriangles=self.cube_triangles,
                program_id=self.program_id,
                texture_id=texture_obs)
            
            obs.scaling = pyrr.Matrix44.from_scale([10.0, 1.0, 1.0], dtype=np.float32)
            self.obstacles.append(obs)

    def creer_fonds(self, texture_mur, texture_sol):
        self.taille_fond = 60.0 
        self.nb_fonds = 6       
        
        for i in range(self.nb_fonds):
            mur_gauche = Objet3D(
                translation=pyrr.Vector4([-25.0, 15.0, -i * self.taille_fond, 0.0], dtype=np.float32),
                euler=pyrr.Vector3([0.0, np.pi/2, 0.0], dtype=np.float32),
                vao=self.vao_plan,
                ntriangles=self.plan_triangles,
                program_id=self.program_id,
                texture_id=texture_mur)
            mur_gauche.scaling = pyrr.Matrix44.from_scale([self.taille_fond, 40.0, 1.0], dtype=np.float32)
            self.fonds.append(mur_gauche)

            mur_droit = Objet3D(
                translation=pyrr.Vector4([25.0, 15.0, -i * self.taille_fond, 0.0], dtype=np.float32),
                euler=pyrr.Vector3([0.0, -np.pi/2, 0.0], dtype=np.float32),
                vao=self.vao_plan,
                ntriangles=self.plan_triangles,
                program_id=self.program_id,
                texture_id=texture_mur)
            mur_droit.scaling = pyrr.Matrix44.from_scale([self.taille_fond, 40.0, 1.0], dtype=np.float32)
            self.fonds.append(mur_droit)
            
            plancher = Objet3D(
                translation=pyrr.Vector4([0.0, -15.0, -i * self.taille_fond, 0.0], dtype=np.float32),
                euler=pyrr.Vector3([np.pi/2, 0.0, 0.0], dtype=np.float32),
                vao=self.vao_plan,
                ntriangles=self.plan_triangles,
                program_id=self.program_id,
                texture_id=texture_sol)
            plancher.scaling = pyrr.Matrix44.from_scale([100.0, self.taille_fond, 1.0], dtype=np.float32)
            self.fonds.append(plancher)

    def creer_ui(self, texture_menu, texture_fin):
        """ NOUVEAU : Crée les plans d'interface attachés à l'écran entier """
        self.ecran_menu = Objet3D(
            translation=pyrr.Vector4([0.0, 0.0, 0.0, 0.0], dtype=np.float32),
            euler=pyrr.Vector3([0.0, 0.0, 0.0], dtype=np.float32),
            vao=self.vao_plan,
            ntriangles=self.plan_triangles,
            program_id=self.ui_program_id,  # On utilise le shader UI 
            texture_id=texture_menu)
            
        self.ecran_fin = Objet3D(
            translation=pyrr.Vector4([0.0, 0.0, 0.0, 0.0], dtype=np.float32),
            euler=pyrr.Vector3([0.0, 0.0, 0.0], dtype=np.float32),
            vao=self.vao_plan,
            ntriangles=self.plan_triangles,
            program_id=self.ui_program_id,  # On utilise le shader UI 
            texture_id=texture_fin)

    def reset_game(self):
        self.score = 0
        self.etat = 'JEU'
        self.joueur.translation = pyrr.Vector4([0.0, 0.5, 0.0, 0.0], dtype=np.float32)
        self.joueur.vitesse = pyrr.Vector4([0.0, 0.0, self.vitesse_base, 0.0], dtype=np.float32)
        
        for i, sol in enumerate(self.sols):
            sol.translation = pyrr.Vector4([0.0, 0.0, -i*10.0, 0.0], dtype=np.float32)
        
        self.last_obs_z = -30.0
        for obs in self.obstacles:
            espacement = random.uniform(15.0, 35.0)
            self.last_obs_z -= espacement
            obs.translation = pyrr.Vector4([0.0, 0.5, self.last_obs_z, 0.0], dtype=np.float32)

        for i in range(self.nb_fonds):
            self.fonds[i*3].translation     = pyrr.Vector4([-25.0, 15.0, -i * self.taille_fond, 0.0], dtype=np.float32) 
            self.fonds[i*3 + 1].translation = pyrr.Vector4([ 25.0, 15.0, -i * self.taille_fond, 0.0], dtype=np.float32) 
            self.fonds[i*3 + 2].translation = pyrr.Vector4([  0.0, -15.0, -i * self.taille_fond, 0.0], dtype=np.float32) 

    def update_terrain(self):
        if self.etat != 'JEU':
            return

        for sol in self.sols:
            if sol.translation[2] > self.joueur.translation[2] + 15.0:
                sol.translation[2] -= len(self.sols) * 10.0

        for obs in self.obstacles:
            if obs.translation[2] > self.joueur.translation[2] + 5.0:
                espacement = random.uniform(15.0, 35.0)
                self.last_obs_z -= espacement
                obs.translation[2] = self.last_obs_z

        for fond in self.fonds:
            if fond.translation[2] > self.joueur.translation[2] + self.taille_fond:
                fond.translation[2] -= self.nb_fonds * self.taille_fond

    def dynamic_keys(self, dt):
        if self.etat != 'JEU':
            return

        up = pyrr.Vector4([0.0, 1.0, 0.0, 0.0], dtype=np.float32)
        cam_pos = self.joueur.translation + pyrr.Vector4([0.0, 3.0, 5.0, 0.0], dtype=np.float32)
        target = self.joueur.translation + pyrr.Vector4([0.0, 0.5, -4.0, 0.0], dtype=np.float32)
        view = pyrr.Matrix44.look_at(cam_pos[:3], target[:3], up[:3])
        send_uniform(self.program_id, "view", view)

    def physique(self, dt):
        if self.etat != 'JEU':
            return

        self.joueur.vitesse[2] -= 0.5 * dt 
        self.score += dt * abs(self.joueur.vitesse[2]) 

        gravity = pyrr.Vector4([0.0, -40.0, 0.0, 0.0], dtype=np.float32)
        self.joueur.vitesse[1] += gravity[1] * dt
        self.joueur.translation += self.joueur.vitesse * dt

        if self.joueur.translation[1] < 0.5:
            self.joueur.translation[1] = 0.5
            self.joueur.vitesse[1] = 0.0

        for obs in self.obstacles:
            pz = self.joueur.translation[2]
            py = self.joueur.translation[1]
            oz = obs.translation[2]
            oy = obs.translation[1]
            
            if abs(pz - oz) < 0.85 and abs(py - oy) < 0.85:
                self.etat = 'FIN'
                if int(self.score) > self.meilleur_score:
                    self.meilleur_score = int(self.score)

    def run(self):
        tframe = glfw.get_time()
        while not glfw.window_should_close(self.window):
            now = glfw.get_time()
            dt = now - tframe
            tframe = now

            GL.glClearColor(0.2, 0.6, 0.8, 1.0) 
            if self.etat == 'JEU':
                GL.glClearColor(0.05, 0.1, 0.2, 1.0) 

            GL.glClear(GL.GL_COLOR_BUFFER_BIT | GL.GL_DEPTH_BUFFER_BIT)

            if self.etat == 'JEU':
                self.dynamic_keys(dt)
                self.physique(dt)
                self.update_terrain()

            #Affiche la scène 3D 
            self.joueur.draw()
            for sol in self.sols:
                sol.draw()
            for obs in self.obstacles:
                obs.draw()
            for fond in self.fonds:
                fond.draw()

            # Affichage du menu en 2D
            if self.etat == 'MENU':
                GL.glDisable(GL.GL_DEPTH_TEST)  # Désactive la profondeur pour écrire par-dessus la 3D
                self.ecran_menu.draw()          # Affiche l'image
                GL.glEnable(GL.GL_DEPTH_TEST)   # Réactive la profondeur
            elif self.etat == 'FIN':
                GL.glDisable(GL.GL_DEPTH_TEST)
                self.ecran_fin.draw()
                GL.glEnable(GL.GL_DEPTH_TEST)

            # Mise à jour du titre de la fenêtre avec le score et le meilleur score
            if self.etat == 'JEU':
                if self.meilleur_score == 0:
                    glfw.set_window_title(self.window, f"Temple Run - OpenGL | SCORE: {int(self.score)}")
                else:
                    glfw.set_window_title(self.window, f"Temple Run - OpenGL | SCORE: {int(self.score)} | MEILLEUR: {self.meilleur_score}")
            elif self.etat == 'FIN':
                glfw.set_window_title(self.window, f"GAME OVER ! SCORE FINAL: {int(self.score)} | MEILLEUR SCORE: {self.meilleur_score} - Appuyez sur ESPACE")
            else:
                glfw.set_window_title(self.window, "Temple Run - OpenGL | Menu Principal - Appuyez sur ESPACE")

            glfw.swap_buffers(self.window)
            glfw.poll_events()
    
    def key_callback(self, win, key, scancode, action, mods):
        if key == glfw.KEY_ESCAPE and action == glfw.PRESS:
            glfw.set_window_should_close(win, glfw.TRUE)

        if key == glfw.KEY_F11 and action == glfw.PRESS:
            monitor = glfw.get_primary_monitor()
            mode = glfw.get_video_mode(monitor)

            if self.is_fullscreen:
                glfw.set_window_monitor(
                    win, None, 
                    self.windowed_pos[0], self.windowed_pos[1], 
                    self.windowed_width, self.windowed_height, 
                    glfw.DONT_CARE
                )
                self.is_fullscreen = False
            else:
                self.windowed_pos = glfw.get_window_pos(win)
                self.windowed_width, self.windowed_height = glfw.get_window_size(win)
                glfw.set_window_monitor(
                    win, monitor, 
                    0, 0, 
                    mode.size.width, mode.size.height, 
                    mode.refresh_rate
                )
                self.is_fullscreen = True
            
            width, height = glfw.get_framebuffer_size(win)
            GL.glViewport(0, 0, width, height)

        if key == glfw.KEY_SPACE and action == glfw.PRESS:
            if self.etat == 'MENU':
                self.reset_game()
            elif self.etat == 'JEU':
                if self.joueur.vitesse[1] == 0:
                    self.joueur.vitesse[1] = 15.0 
            elif self.etat == 'FIN':
                self.reset_game()

def main():
    g = Game()
    g.run()
    glfw.terminate()

if __name__ == '__main__':
    main()
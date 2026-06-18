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
    """ Classe qui gère la logique et le moteur du jeu : elle inclut la création de la fenêtre (glfw), la gestion du contexte OpenGL,
     la physique, le chargement des textures..."""

    def __init__(self):
        # Machine d'état du jeu
        self.etat = 'MENU' # États possibles: 'MENU', 'JEU', 'FIN'
        self.score = 0
        self.meilleur_score = 0   
        self.vitesse_base = -15.0   #vitesse initiale du cube (joueur)
        self.last_obs_z = 0.0       #on stocke la position en z du dernier obstacle créé

        # Listes contenant les objets 3D du jeu (utile pour le rendu et les collisions)
        self.sols = []
        self.obstacles = []
        self.fonds = [] 

        self.program_id = None  #identifiant du phong
        self.ui_program_id = None # Programme pour l'interface 

        #gestion du plein-écran (touche f11)
        self.is_fullscreen = False  
        self.windowed_width = 1280
        self.windowed_height = 720
        self.windowed_pos = (100, 100)      #position d'origine de la fenêtre avant plein-écran

        #initialisation d'OpenGL
        self.window = self.init_window()
        self.init_context()
        self.init_programs()
        self.init_data()

    def init_window(self):
        """
        Fonction qui initialise la bibliothèque GLFW et crée la fenêtre d'affichage principale.
        """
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
        """Utilité : Active le contexte OpenGL sur la fenêtre actuelle et configure
        les fonctionnalités graphiques fondamentales."""
        glfw.make_context_current(self.window)
        glfw.swap_interval(1)
        GL.glEnable(GL.GL_DEPTH_TEST)
        
        # Active la transparence pour que les PNG des menus puissent être transparents par endroits 
        GL.glEnable(GL.GL_BLEND)
        GL.glBlendFunc(GL.GL_SRC_ALPHA, GL.GL_ONE_MINUS_SRC_ALPHA)

    def init_programs(self):
        """
        Cette fonction compile les fichiers de Shaders (Vertex et Fragment) et crée 
        le Shader Program exécuté sur la carte graphique.
        """
        # 1er programme graphique pour la 3D
        self.program_id = create_program_from_file('phong.vert', 'phong.frag')
        proj = pyrr.Matrix44.perspective_projection(50, 1.33, 0.5, 250) 
        send_uniform(self.program_id, "projection", proj)

        # 2ème programme graphique pour les Menus en 2D
        self.ui_program_id = create_program_from_file('ui.vert', 'ui.frag')
        
    def init_data(self):
        """
        Charge les textures (images JPG) depuis le disque, génère les formes 
        géométriques fondamentales et instancie les entités 3D (Joueur, Sol).
        """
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
    # Instanciation de l'entité Joueur (le cube) et définition de son vecteur vitesse
        self.joueur = Objet3D(
            translation=pyrr.Vector4([0.0, 0.5, 0.0, 0.0], dtype=np.float32),
            euler=pyrr.Vector3([0.0, 0.0, 0.0], dtype=np.float32),
            vao=self.vao_cube,
            ntriangles=self.cube_triangles,
            program_id=self.program_id,
            texture_id=texture)
        self.joueur.vitesse = pyrr.Vector4([0.0, 0.0, self.vitesse_base, 0.0], dtype=np.float32) 

    def creer_terrain(self, texture_sol, texture_obs):
        """
        Fonction qui prépare le terrain en alignant des tuiles de sol 
        et en semant les premiers obstacles de manière aléatoire.
        """

        # on génère une rangée de 20 segments de sol successifs le long de l'axe Z 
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

        # Placement algorithmique de 10 obstacles répartis de manière aléatoire
        self.last_obs_z = -30.0 
        for i in range(10):
            espacement = random.uniform(15.0, 35.0)     #on fait varier la distance entre chaque obstacle pour éviter la monotonie des parties
            self.last_obs_z -= espacement
            
            obs = Objet3D(
                translation=pyrr.Vector4([0.0, 0.5, self.last_obs_z, 0.0], dtype=np.float32),
                euler=pyrr.Vector3([0.0, 0.0, 0.0], dtype=np.float32),
                vao=self.vao_cube,
                ntriangles=self.cube_triangles,
                program_id=self.program_id,
                texture_id=texture_obs)
            
            #on élargit le cube pour qu'il barre complètement le passage
            obs.scaling = pyrr.Matrix44.from_scale([10.0, 1.0, 1.0], dtype=np.float32)
            self.obstacles.append(obs)

    def creer_fonds(self, texture_mur, texture_sol):
        """Création du sol sur lequel glisse le cube, et de murs pour simuler un paysage"""
        self.taille_fond = 60.0 
        self.nb_fonds = 6       
        
        for i in range(self.nb_fonds):
            # on construit un mur à gauche de la piste
            mur_gauche = Objet3D(
                translation=pyrr.Vector4([-25.0, 15.0, -i * self.taille_fond, 0.0], dtype=np.float32),
                euler=pyrr.Vector3([0.0, np.pi/2, 0.0], dtype=np.float32),
                vao=self.vao_plan,
                ntriangles=self.plan_triangles,
                program_id=self.program_id,
                texture_id=texture_mur)
            mur_gauche.scaling = pyrr.Matrix44.from_scale([self.taille_fond, 40.0, 1.0], dtype=np.float32)
            self.fonds.append(mur_gauche)

            # on construit un mur à droite de la piste
            mur_droit = Objet3D(
                translation=pyrr.Vector4([25.0, 15.0, -i * self.taille_fond, 0.0], dtype=np.float32),
                euler=pyrr.Vector3([0.0, -np.pi/2, 0.0], dtype=np.float32),
                vao=self.vao_plan,
                ntriangles=self.plan_triangles,
                program_id=self.program_id,
                texture_id=texture_mur)
            mur_droit.scaling = pyrr.Matrix44.from_scale([self.taille_fond, 40.0, 1.0], dtype=np.float32)
            self.fonds.append(mur_droit)
            
            # on construit un plancher géant en dessous du niveau de la piste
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
        """ On crée les plans d'interface attachés à l'écran entier (accueil et game over)"""

        #Création du menu (calque d'affichage)
        self.ecran_menu = Objet3D(
            translation=pyrr.Vector4([0.0, 0.0, 0.0, 0.0], dtype=np.float32),
            euler=pyrr.Vector3([0.0, 0.0, 0.0], dtype=np.float32),
            vao=self.vao_plan,
            ntriangles=self.plan_triangles,
            program_id=self.ui_program_id,  # On utilise le shader UI 
            texture_id=texture_menu)
        
        #Création de l'écran de fin de partie (calque d'affichage)
        self.ecran_fin = Objet3D(
            translation=pyrr.Vector4([0.0, 0.0, 0.0, 0.0], dtype=np.float32),
            euler=pyrr.Vector3([0.0, 0.0, 0.0], dtype=np.float32),
            vao=self.vao_plan,
            ntriangles=self.plan_triangles,
            program_id=self.ui_program_id,  # On utilise le shader UI 
            texture_id=texture_fin)

    def reset_game(self):
        """
        Fonction réalisant la réinitialisation de toutes les variables physiques et repositionne tous les éléments 
        (joueur, sols, obstacles, fonds) au point d'origine pour relancer une partie.
        """
        self.score = 0
        self.etat = 'JEU'

        # on repositionne le joueur et on lui rend sa vitesse initiale
        self.joueur.translation = pyrr.Vector4([0.0, 0.5, 0.0, 0.0], dtype=np.float32)
        self.joueur.vitesse = pyrr.Vector4([0.0, 0.0, self.vitesse_base, 0.0], dtype=np.float32)
        

        # réalignement de la file de tuiles de sol
        for i, sol in enumerate(self.sols):
            sol.translation = pyrr.Vector4([0.0, 0.0, -i*10.0, 0.0], dtype=np.float32)
        
        # redistribution des distances et positions de tous les obstacles
        self.last_obs_z = -30.0
        for obs in self.obstacles:
            espacement = random.uniform(15.0, 35.0)
            self.last_obs_z -= espacement
            obs.translation = pyrr.Vector4([0.0, 0.5, self.last_obs_z, 0.0], dtype=np.float32)

        # réalignement des modules du décor de fond de scène
        for i in range(self.nb_fonds):
            self.fonds[i*3].translation     = pyrr.Vector4([-25.0, 15.0, -i * self.taille_fond, 0.0], dtype=np.float32) 
            self.fonds[i*3 + 1].translation = pyrr.Vector4([ 25.0, 15.0, -i * self.taille_fond, 0.0], dtype=np.float32) 
            self.fonds[i*3 + 2].translation = pyrr.Vector4([  0.0, -15.0, -i * self.taille_fond, 0.0], dtype=np.float32) 

    def update_terrain(self):
        """
        Cette fonction gère la mécanique de défilement infini. Elle éléporte continuellement 
        les éléments dépassés loin devant le joueur pour donner l'illusion d'une course infinie.
        """
        if self.etat != 'JEU':
            return

        # Recyclage du sol : Si une tuile se retrouve derrière le joueur, elle est replacée au bout de la file
        for sol in self.sols:
            if sol.translation[2] > self.joueur.translation[2] + 15.0:
                sol.translation[2] -= len(self.sols) * 10.0

        # Recyclage des obstacles : Si un obstacle est franchi, il est projeté au loin avec une nouvelle distance aléatoire
        for obs in self.obstacles:
            if obs.translation[2] > self.joueur.translation[2] + 5.0:
                espacement = random.uniform(15.0, 35.0)
                self.last_obs_z -= espacement
                obs.translation[2] = self.last_obs_z

        # Recyclage des décors de fond
        for fond in self.fonds:
            if fond.translation[2] > self.joueur.translation[2] + self.taille_fond:
                fond.translation[2] -= self.nb_fonds * self.taille_fond

    def dynamic_keys(self, dt):
        """
        Calcule l'emplacement de la caméra (Matrice de Vue LookAt) pour qu'elle suive le joueur, 
        puis transmet cette matrice au shader 3D pour tout réorienter à chaque frame.
        """
        if self.etat != 'JEU':
            return

        up = pyrr.Vector4([0.0, 1.0, 0.0, 0.0], dtype=np.float32)
        cam_pos = self.joueur.translation + pyrr.Vector4([0.0, 3.0, 5.0, 0.0], dtype=np.float32)
        target = self.joueur.translation + pyrr.Vector4([0.0, 0.5, -4.0, 0.0], dtype=np.float32)
        view = pyrr.Matrix44.look_at(cam_pos[:3], target[:3], up[:3])
        send_uniform(self.program_id, "view", view)

    def physique(self, dt):
        """
        Fonction qui traite les forces de cinématique (gravité, accélération linéaire automatique), 
        incrémente le score continu et effectue les calculs d'intersections de collisions.
        """
        if self.etat != 'JEU':
            return

        self.joueur.vitesse[2] -= 0.5 * dt      # Accélération automatique continue pour rendre le jeu de plus en plus rapide et difficile

        self.score += dt * abs(self.joueur.vitesse[2])      # Calcul du score : Proportionnel au temps écoulé multiplié par la vitesse instantanée actuelle

        #Physique de la gravité du cube
        gravity = pyrr.Vector4([0.0, -40.0, 0.0, 0.0], dtype=np.float32)        # Accélération de -40 unités/s²
        self.joueur.vitesse[1] += gravity[1] * dt                               # Formule : V = V0 + a*t
        self.joueur.translation += self.joueur.vitesse * dt                     # Formule : P = P0 + V*t

        #Empêche le joueur de s'enfoncer sous la piste (Y=0.5 est le niveau zéro du sol)
        if self.joueur.translation[1] < 0.5:
            self.joueur.translation[1] = 0.5
            self.joueur.vitesse[1] = 0.0

        #Calcul des collisions
        for obs in self.obstacles:
            pz = self.joueur.translation[2]
            py = self.joueur.translation[1]
            oz = obs.translation[2]
            oy = obs.translation[1]
            
            # Si le joueur rentre dans la zone d'impact de l'obstacle sur les axes de profondeur et de hauteur
            if abs(pz - oz) < 0.85 and abs(py - oy) < 0.85:
                self.etat = 'FIN'       #Game Over

                # Mise à jour et sauvegarde du meilleur score de la session
                if int(self.score) > self.meilleur_score:
                    self.meilleur_score = int(self.score)

    def run(self):
        """Boucle de jeu principale"""
        tframe = glfw.get_time()    # Initialisation du chronomètre de frame

        while not glfw.window_should_close(self.window):
            #Calcul du temps
            now = glfw.get_time()
            dt = now - tframe
            tframe = now

            GL.glClearColor(0.2, 0.6, 0.8, 1.0) 
            if self.etat == 'JEU':
                GL.glClearColor(0.05, 0.1, 0.2, 1.0) 

            GL.glClear(GL.GL_COLOR_BUFFER_BIT | GL.GL_DEPTH_BUFFER_BIT)

            #processus logiques du jeu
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
        """Fonction qui réagit à chaque appui sur une touche pour réaliser une action (sauter, fermer le jeu, passer 
        en plein-écran...)"""
        # Fermeture immédiate du jeu à l'appuid de la touche Échap
        if key == glfw.KEY_ESCAPE and action == glfw.PRESS:
            glfw.set_window_should_close(win, glfw.TRUE)

        #Basculement plein-écran / fenêtré avec F11
        if key == glfw.KEY_F11 and action == glfw.PRESS:
            monitor = glfw.get_primary_monitor()
            mode = glfw.get_video_mode(monitor)

            if self.is_fullscreen:
                # Quitte le plein écran et redonne les dimensions et coordonnées d'origine à la fenêtre
                glfw.set_window_monitor(
                    win, None, 
                    self.windowed_pos[0], self.windowed_pos[1], 
                    self.windowed_width, self.windowed_height, 
                    glfw.DONT_CARE
                )
                self.is_fullscreen = False
            else:
                # Sauvegarde l'état fenêtré de l'application avant de forcer le plein écran matériel
                self.windowed_pos = glfw.get_window_pos(win)
                self.windowed_width, self.windowed_height = glfw.get_window_size(win)
                glfw.set_window_monitor(
                    win, monitor, 
                    0, 0, 
                    mode.size.width, mode.size.height, 
                    mode.refresh_rate
                )
                self.is_fullscreen = True
            
            # Recalcul de la taille de la grille de rendu (Viewport) pour l'adapter à la nouvelle résolution
            width, height = glfw.get_framebuffer_size(win)
            GL.glViewport(0, 0, width, height)

        #Exécution de la touche "Espace"
        if key == glfw.KEY_SPACE and action == glfw.PRESS:
            if self.etat == 'MENU':
                self.reset_game()   # Démarre la course
            elif self.etat == 'JEU':
                # Système anti-double saut : l'impulsion verticale n'est permise que si le joueur touche le sol (vitesse Y == 0)
                if self.joueur.vitesse[1] == 0:
                    self.joueur.vitesse[1] = 15.0   # Injection d'un vecteur de force verticale ascendante
            elif self.etat == 'FIN':
                self.reset_game()   # Relance une nouvelle partie après une défaite

def main():
    g = Game()
    g.run()
    glfw.terminate()

if __name__ == '__main__':
    main()
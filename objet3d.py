import pyrr
import numpy as np
from OpenGL import GL
from glutils import send_uniform

class Objet3D(object):
    """ Classe de base pour les objets 3D """

    def __init__(self, translation=None, euler=None, scaling=1.0, vao=None, program_id=None, texture_id=None, ntriangles=0):
        self.translation = translation if translation is not None else pyrr.Vector4([0, 0, 0, 0], dtype=np.float32)
        self.euler = euler if euler is not None else pyrr.Vector3([0, 0, 0], dtype=np.float32)
        self.rotation = pyrr.Matrix44.from_eulers(self.euler, dtype=np.float32)
        self.scaling = pyrr.Matrix44.from_scale(3*[scaling], dtype=np.float32)
        self.vao = vao
        self.program_id = program_id
        self.texture_id = texture_id
        self.ntriangles = ntriangles

    def draw(self):
        """ Dessine l'objet 3D """
        GL.glBindVertexArray(self.vao)
        translation = pyrr.Matrix44.from_translation(self.translation, dtype=np.float32)
        model = translation * self.rotation * self.scaling
        send_uniform(self.program_id, "model", model)
        GL.glBindTexture(GL.GL_TEXTURE_2D, self.texture_id)
        GL.glDrawElements(GL.GL_TRIANGLES, 3*self.ntriangles, GL.GL_UNSIGNED_INT, None)

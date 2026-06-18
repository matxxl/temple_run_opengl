import OpenGL.GL as GL
import os
from PIL import Image
from ctypes import sizeof, c_float, c_void_p
import pyrr

"""Fonction permettant le comptage de points"""
def draw_text_to_texture(text, width=256, height=64):
    """ Génère une texture OpenGL contenant le texte spécifié """
    from PIL import ImageDraw, ImageFont
    # Création d'une image vierge transparente au format RGBA (Red, Green, Blue, Alpha)
    im = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(im)
    
    # Utiliser une police par défaut (ou un fichier .ttf si vous en avez un)
    try:
        font = ImageFont.load_default()
    except IOError:
        font = None
        
    # Dessiner le texte en blanc avec une petite ombre noire
    draw.text((12, 12), text, fill=(0, 0, 0, 255), font=font)
    draw.text((10, 10), text, fill=(255, 255, 255, 255), font=font)
    
    # Retourner les octets pour OpenGL
    return im.width, im.height, im.tobytes()

def load_to_gpu(sommets, index):
    """ Charge les sommets dans la carte graphique """

    vao = GL.glGenVertexArrays(1)
    GL.glBindVertexArray(vao)

    vbo = GL.glGenBuffers(1)
    GL.glBindBuffer(GL.GL_ARRAY_BUFFER, vbo)
    GL.glBufferData(GL.GL_ARRAY_BUFFER, sommets, GL.GL_STATIC_DRAW)

    sizefloat = sizeof(c_float())

    GL.glEnableVertexAttribArray(0)
    GL.glVertexAttribPointer(0, 3, GL.GL_FLOAT, GL.GL_FALSE, 11*sizefloat, None)

    GL.glEnableVertexAttribArray(1)
    GL.glVertexAttribPointer(1, 3, GL.GL_FLOAT, GL.GL_TRUE, 11*sizefloat, c_void_p(3*sizefloat))

    GL.glEnableVertexAttribArray(2)
    GL.glVertexAttribPointer(2, 3, GL.GL_FLOAT, GL.GL_FALSE, 11*sizefloat, c_void_p(2*3*sizefloat))

    GL.glEnableVertexAttribArray(3)
    GL.glVertexAttribPointer(3, 2, GL.GL_FLOAT, GL.GL_FALSE, 11*sizefloat, c_void_p(9*sizefloat))

    vboi = GL.glGenBuffers(1)
    GL.glBindBuffer(GL.GL_ELEMENT_ARRAY_BUFFER,vboi)
    GL.glBufferData(GL.GL_ELEMENT_ARRAY_BUFFER,index,GL.GL_STATIC_DRAW)
    
    return vao

def send_uniform(program_id, name, value):
    """ Envoie une valeur à un uniform du programme """
    GL.glUseProgram(program_id)
    location = GL.glGetUniformLocation(program_id, name)
    if location == -1:
        print(f"Pas de variable uniforme : {name}")

    if isinstance(value, pyrr.Vector3):
        GL.glUniform3f(location, *value)
    elif isinstance(value, pyrr.Vector4):
        GL.glUniform4f(location, *value)
    elif isinstance(value, pyrr.Matrix33):
        GL.glUniformMatrix3fv(location, 1, GL.GL_FALSE, value.astype('float32'))
    elif isinstance(value, pyrr.Matrix44):
        GL.glUniformMatrix4fv(location, 1, GL.GL_FALSE, value.astype('float32'))
    else:
        print(f'Erreur : type de valeur non supportée pour {name} : {value}')


def load_texture(filename):
    if not os.path.exists(filename):
        print(f'{25*"-"}\nError reading file:\n{filename}\n{25*"-"}')
    im = Image.open(filename).transpose(Image.FLIP_TOP_BOTTOM).convert('RGBA')
    texture_id = GL.glGenTextures(1)
    # sélection de la texture courante `a partir de son identifiant
    GL.glBindTexture(GL.GL_TEXTURE_2D, texture_id)
    # paramétrisation de la texture
    GL.glTexParameteri(GL.GL_TEXTURE_2D, GL.GL_TEXTURE_WRAP_S, GL.GL_REPEAT)
    GL.glTexParameteri(GL.GL_TEXTURE_2D, GL.GL_TEXTURE_WRAP_T, GL.GL_REPEAT)
    GL.glTexParameteri(GL.GL_TEXTURE_2D, GL.GL_TEXTURE_MAG_FILTER, GL.GL_LINEAR)
    GL.glTexParameteri(GL.GL_TEXTURE_2D, GL.GL_TEXTURE_MIN_FILTER, GL.GL_LINEAR)
    GL.glTexImage2D(GL.GL_TEXTURE_2D, 0, GL.GL_RGBA, im.width, im.height, 0, GL.GL_RGBA, GL.GL_UNSIGNED_BYTE, im.tobytes())
    return texture_id

def compile_shader(shader_content, shader_type):
    # compilation d'un shader donné selon son type
    shader_id = GL.glCreateShader(shader_type)
    GL.glShaderSource(shader_id, shader_content)
    GL.glCompileShader(shader_id)
    success = GL.glGetShaderiv(shader_id, GL.GL_COMPILE_STATUS)
    if not success:
        log = GL.glGetShaderInfoLog(shader_id).decode('ascii')
        print(f'{25*"-"}\nError compiling shader: \n\
            {shader_content}\n{5*"-"}\n{log}\n{25*"-"}')
    return shader_id

def create_program(vertex_source, fragment_source):
    # création d'un programme GPU
    vs_id = compile_shader(vertex_source, GL.GL_VERTEX_SHADER)
    fs_id = compile_shader(fragment_source, GL.GL_FRAGMENT_SHADER)
    if vs_id and fs_id:
        program_id = GL.glCreateProgram()
        GL.glAttachShader(program_id, vs_id)
        GL.glAttachShader(program_id, fs_id)
        GL.glLinkProgram(program_id)
        success = GL.glGetProgramiv(program_id, GL.GL_LINK_STATUS)
        if not success:
            log = GL.glGetProgramInfoLog(program_id).decode('ascii')
            print(f'{25*"-"}\nError linking program:\n{log}\n{25*"-"}')
        GL.glDeleteShader(vs_id)
        GL.glDeleteShader(fs_id)
    return program_id

def create_program_from_file(vs_file, fs_file):
    # création d'un programme GPU `a partir de fichiers
    vs_content = open(vs_file, 'r').read() if os.path.exists(vs_file)\
        else print(f'{25*"-"}\nError reading file:\n{vs_file}\n{25*"-"}')
    fs_content = open(fs_file, 'r').read() if os.path.exists(fs_file)\
        else print(f'{25*"-"}\nError reading file:\n{fs_file}\n{25*"-"}')
    return create_program(vs_content, fs_content)
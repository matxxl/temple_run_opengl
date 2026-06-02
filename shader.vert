#version 330 core

// Variable d'entrée, ici la position
layout (location = 0) in vec3 position;

// Variable uniforme, reçue du programme python
uniform mat4 rotation;
uniform vec4 translation;
uniform mat4 projection;

// Variable interpolée
out vec3 coordonnee_3d;

//Un Vertex Shader minimaliste
void main (void)
{

  // Passage de la position à la variable interpolée
  // qui sera utilisée par le fragment shader
  coordonnee_3d = position;

  //Coordonnees du sommet
  gl_Position = rotation*vec4(position,1.0) + translation;
  gl_Position = projection * gl_Position;

}

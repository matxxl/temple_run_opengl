#version 330 core

layout (location = 0) in vec3 position;
layout (location = 1) in vec3 normale;
layout (location = 2) in vec3 couleur;
layout (location = 3) in vec2 tex;

uniform mat4 model;
uniform mat4 view;
uniform mat4 projection;

out vec3 coordonnee_3d;
out vec3 coordonnee_3d_locale;
out vec3 vnormale;
out vec3 vcouleur;
out vec2 vtex;

//Un Vertex Shader minimaliste
void main (void)
{
  coordonnee_3d = position;

  //Coordonnees du sommet
  vec4 p = model*vec4(position, 1.0);
  coordonnee_3d_locale = p.xyz;

  //Application de la matrice de vue
  p = view*p; 
  
  //Projection du sommet
  p = projection*p;

  //Gestion des normales
  vec4 n = model*vec4(normale, 0.0);
  vnormale = n.xyz;

  vcouleur = couleur;
  vtex = tex;

  //position dans l'espace ecran
  gl_Position = p;
}

#version 330 core

// Variable uniforme, reçue du programme python
uniform vec3 couleur;

// Variable interpolée
in vec3 coordonnee_3d;

// Variable de sortie (sera utilisé comme couleur)
out vec4 color;


//Un Fragment Shader minimaliste
void main (void)
{
  //Couleur du fragment
  color = vec4(coordonnee_3d,1.0);
}

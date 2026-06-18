#version 330 core

// Variable de sortie (sera utilisé comme couleur)
out vec4 color;

// Variable interpolée contenant les coordonnées de l'image
in vec2 vtex;

// Texture envoyée par le programme python
uniform sampler2D tex;

void main (void)
{
  // Applique simplement la texture sur l'écran 
  color = texture(tex, vtex);
}
#version 330 core

layout (location = 0) in vec3 position;
layout (location = 3) in vec2 tex;

// Même si on ne l'utilise pas pour la vue, l'Objet3D va envoyer la matrice model.
uniform mat4 model;

out vec2 vtex;

void main (void)
{
  // Le plan de base va de -0.5 à +0.5.
  // En le multipliant par 2.0, il va de -1.0 à +1.0, ce qui recouvre parfaitement tout l'écran !
  gl_Position = model * vec4(position.x * 2.0, position.y * 2.0, 0.0, 1.0);
  vtex = tex;
}
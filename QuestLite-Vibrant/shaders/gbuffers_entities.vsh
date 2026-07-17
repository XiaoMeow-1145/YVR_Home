#version 120

varying vec2 texCoord;
varying vec4 vertexColor;
varying vec3 normal;

void main() {
    texCoord = gl_MultiTexCoord0.st;
    vertexColor = gl_Color;
    normal = gl_NormalMatrix * gl_Normal;
    gl_Position = ftransform();
}

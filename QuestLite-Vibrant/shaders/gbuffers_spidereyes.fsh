#version 120

varying vec2 texCoord;
varying vec4 vertexColor;

uniform sampler2D texture;

void main() {
    vec4 col = texture2D(texture, texCoord) * vertexColor;
    if (col.a < 0.1) discard;
    col.rgb *= 1.5; // spider eyes glow
    gl_FragData[0] = col;
}

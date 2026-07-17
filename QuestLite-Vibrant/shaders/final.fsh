#version 120

varying vec2 texCoord;

uniform sampler2D colortex0;

void main() {
    vec3 color = texture2D(colortex0, texCoord).rgb;
    
    // Final safety clamp
    color = clamp(color, 0.0, 1.0);
    
    gl_FragColor = vec4(color, 1.0);
}

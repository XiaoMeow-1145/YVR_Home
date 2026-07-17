#version 120

varying vec2 texCoord;
varying vec4 vertexColor;
varying vec3 normal;

uniform sampler2D texture;
uniform float worldTime;

#include "/lib/common.glsl"

void main() {
    vec4 albedo = texture2D(texture, texCoord) * vertexColor;
    if (albedo.a < 0.1) discard;
    
    float dayNight = getDayNight();
    vec3 ambient = getAmbientLight(dayNight);
    vec3 dirLight = getDirLight(dayNight);
    
    float diff = max(dot(normalize(normal), vec3(0.0, 1.0, 0.0)), 0.0) * 0.3 + 0.7;
    vec3 color = albedo.rgb * (ambient + dirLight * diff * 0.5);
    
    // Slight entity glow boost
    color *= 1.1;
    color = min(color, 1.0);
    
    gl_FragData[0] = vec4(color, albedo.a);
}

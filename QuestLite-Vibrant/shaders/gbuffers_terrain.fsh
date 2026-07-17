#version 120

#include "/lib/fragment_common.glsl"
#include "/lib/common.glsl"

uniform vec3 cameraPosition;
uniform float saturation = 1.15;
uniform float vibrance = 0.25;

void main() {
    vec4 albedo = texture2D(texture, texCoord) * vertexColor;
    if (albedo.a < 0.1) discard;
    
    float dayNight = fragDayNight();
    
    // Basic diffuse lighting (no shadows!)
    vec3 n = normalize(normal);
    vec3 dirLight = getDirLight(dayNight);
    vec3 ambient = getAmbientLight(dayNight);
    
    // Simple Lambert
    float diff = max(dot(n, vec3(0.0, 1.0, 0.0)), 0.0) * 0.3 + 0.7;
    vec3 lighting = ambient + dirLight * diff * 0.5;
    
    vec3 color = albedo.rgb * lighting;
    
    // Vibrance & saturation
    color = boostVibrance(color, vibrance);
    float lum = dot(color, vec3(0.299, 0.587, 0.114));
    color = mix(vec3(lum), color, saturation);
    
    // Distance fog
    float dist = length(viewPos);
    color = applyFog(color, fogColor, dist, 0.008);
    
    gl_FragData[0] = vec4(color, albedo.a);
    gl_FragData[1] = vec4(normal * 0.5 + 0.5, 1.0);
}

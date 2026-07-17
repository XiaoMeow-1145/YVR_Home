#version 120

#include "/lib/fragment_common.glsl"
#include "/lib/common.glsl"

uniform float water_transparency = 0.7;
uniform float water_tint = 0.4;

void main() {
    vec4 albedo = texture2D(texture, texCoord) * vertexColor;
    if (albedo.a < 0.05) discard;
    
    float dayNight = fragDayNight();
    
    // Water tint
    vec3 waterColorDay = vec3(0.1, 0.4, 0.7);
    vec3 waterColorNight = vec3(0.05, 0.15, 0.35);
    vec3 waterCol = mix(waterColorNight, waterColorDay, dayNight);
    
    // Simple caustic fake via time
    float caustic = sin(frameTimeCounter * 2.0 + texCoord.x * 20.0) * sin(frameTimeCounter * 1.5 + texCoord.y * 20.0);
    caustic = caustic * 0.5 + 0.5;
    
    vec3 color = mix(albedo.rgb, waterCol, water_tint);
    color += caustic * 0.05 * dayNight;
    
    // Fog for water
    float dist = length(viewPos);
    color = applyFog(color, fogColor, dist, 0.005);
    
    gl_FragData[0] = vec4(color, albedo.a * water_transparency);
    gl_FragData[1] = vec4(normal * 0.5 + 0.5, 1.0);
}

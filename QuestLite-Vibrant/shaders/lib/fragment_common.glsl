// Shared fragment inputs

varying vec2 texCoord;
varying vec4 vertexColor;
varying vec3 normal;
varying vec3 viewPos;
varying float isWater;
varying float materialId;

uniform sampler2D texture;
uniform float worldTime;
uniform float rainStrength;
uniform vec3 skyColor;
uniform vec3 fogColor;
uniform float fogDensity;
uniform float frameTimeCounter;

// Helper to get day/night in fragment stage
float fragDayNight() {
    float time = fract(worldTime / 24000.0);
    float day = smoothstep(0.22, 0.28, time) * (1.0 - smoothstep(0.72, 0.78, time));
    return day;
}

// Simple fog application
vec3 applyFog(vec3 color, vec3 fogCol, float dist, float density) {
    float fogFactor = 1.0 - exp(-dist * density);
    fogFactor = clamp(fogFactor, 0.0, 0.85); // Never fully fog out for VR comfort
    return mix(color, fogCol, fogFactor);
}

// Ambient light estimation (no shadow sampling!)
vec3 getAmbientLight(float dayNight) {
    vec3 dayAmb = vec3(0.7, 0.75, 0.85);
    vec3 nightAmb = vec3(0.08, 0.10, 0.18);
    return mix(nightAmb, dayAmb, dayNight);
}

// Directional light (fake sun/moon)
vec3 getDirLight(float dayNight) {
    vec3 sunColor = vec3(1.0, 0.95, 0.85);
    vec3 moonColor = vec3(0.4, 0.5, 0.75);
    return mix(moonColor, sunColor, dayNight);
}

#version 120

varying vec2 texCoord;

uniform sampler2D colortex0;
uniform sampler2D colortex1;
uniform sampler2D depthtex0;

uniform float worldTime;
uniform float rainStrength;
uniform vec3 skyColor;
uniform vec3 fogColor;
uniform float frameTimeCounter;
uniform float viewWidth;
uniform float viewHeight;

#include "/lib/common.glsl"

const float SKY_BRIGHTNESS = 1.0;
const float FOG_DENSITY = 0.008;

void main() {
    vec3 color = texture2D(colortex0, texCoord).rgb;
    float depth = texture2D(depthtex0, texCoord).r;
    
    float dayNight = fragDayNight();
    
    // Sky enhancement (only on sky pixels)
    if (depth >= 1.0) {
        vec3 skyCol = mix(getSkyColorNight(), getSkyColorDay(), dayNight);
        // Horizon gradient
        float horizon = abs(texCoord.y - 0.5) * 2.0;
        skyCol = mix(getHorizonColor(dayNight), skyCol, smoothstep(0.0, 0.4, horizon));
        
        // Simple stars at night
        if (dayNight < 0.3) {
            float star = fract(sin(dot(texCoord, vec2(12.9898, 78.233))) * 43758.5453);
            star = step(0.998, star) * (1.0 - dayNight * 3.0);
            skyCol += vec3(star);
        }
        
        color = skyCol * SKY_BRIGHTNESS;
    }
    
    // Subtle vignette for VR immersion (very light)
    vec2 uv = texCoord * 2.0 - 1.0;
    float vignette = 1.0 - dot(uv, uv) * 0.15;
    color *= max(vignette, 0.85);
    
    // ACES tone mapping
    color = acesToneMap(color);
    
    // Gamma correction
    color = pow(color, vec3(0.95));
    
    gl_FragData[0] = vec4(color, 1.0);
}

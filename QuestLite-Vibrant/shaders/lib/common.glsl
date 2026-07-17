// QuestLite Vibrant - Common Library
// Ultra lightweight helpers for mobile VR

const float PI = 3.14159265359;

// Time of day in 0-1 range (0=noon, 0.25=sunset, 0.5=midnight, 0.75=sunrise)
float getTimeOfDay() {
    return fract(worldTime / 24000.0);
}

// Day/night mix factor (0=night, 1=day)
float getDayNight() {
    float time = getTimeOfDay();
    float day = smoothstep(0.22, 0.28, time) * (1.0 - smoothstep(0.72, 0.78, time));
    float dusk = smoothstep(0.20, 0.25, time) * (1.0 - smoothstep(0.25, 0.30, time));
    float dawn = smoothstep(0.70, 0.75, time) * (1.0 - smoothstep(0.75, 0.80, time));
    return clamp(day + dusk * 0.5 + dawn * 0.5, 0.0, 1.0);
}

// Ultra-simplified ACES tone mapping (3 ALU ops)
vec3 acesToneMap(vec3 x) {
    x *= 0.8;
    float a = 2.51;
    float b = 0.03;
    float c = 2.43;
    float d = 0.59;
    float e = 0.14;
    return clamp((x * (a * x + b)) / (x * (c * x + d) + e), 0.0, 1.0);
}

// Fast approximate pow for gamma
vec3 fastPow(vec3 c, float p) {
    return c / (1.0 - p * (c - 1.0));
}

// Vibrance boost (simpler than saturation, preserves skin tones)
vec3 boostVibrance(vec3 color, float vibrance) {
    float lum = dot(color, vec3(0.299, 0.587, 0.114));
    float mx = max(color.r, max(color.g, color.b));
    float sat = mx - lum;
    float boost = vibrance * (1.0 - sat) * 2.0;
    return mix(color, vec3(mx), -boost);
}

// Sky colors (simplified)
vec3 getSkyColorDay()   { return vec3(0.45, 0.72, 1.0); }
vec3 getSkyColorSunset(){ return vec3(1.0, 0.55, 0.25); }
vec3 getSkyColorNight() { return vec3(0.02, 0.04, 0.08); }
vec3 getSkyColorDawn()  { return vec3(0.6, 0.35, 0.5); }

// Horizon glow
vec3 getHorizonColor(float dayNight) {
    vec3 day = vec3(0.7, 0.85, 1.0);
    vec3 sunset = vec3(1.0, 0.4, 0.15);
    vec3 night = vec3(0.05, 0.08, 0.15);
    vec3 dawn = vec3(0.8, 0.5, 0.4);
    
    vec3 c = mix(night, day, dayNight);
    float sunsetFactor = smoothstep(0.0, 0.3, abs(dayNight - 0.5)) * (1.0 - abs(dayNight - 0.5) * 2.0);
    c = mix(c, sunset, sunsetFactor * 2.0);
    return c;
}

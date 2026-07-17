// Shared vertex attributes and varyings

varying vec2 texCoord;
varying vec4 vertexColor;
varying vec3 normal;
varying vec3 viewPos;
varying float isWater;
varying float materialId;

attribute vec3 mc_Entity;

void setupVertexCommon(vec4 position) {
    texCoord = gl_MultiTexCoord0.st;
    vertexColor = gl_Color;
    normal = gl_NormalMatrix * gl_Normal;
    viewPos = (gl_ModelViewMatrix * position).xyz;
    
    // Entity ID based material detection
    float entity = mc_Entity.x;
    isWater = float(entity == 10008.0 || entity == 10009.0); // water / flowing water
    materialId = entity;
    
    gl_Position = ftransform();
}

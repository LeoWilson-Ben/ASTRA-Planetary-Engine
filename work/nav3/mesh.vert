#version 450
in vec3 pos,norm,albedo,properties;
uniform mat4 matrix;
uniform vec3 offset;
uniform mat3 model;
out vec3 point,localNormal,col,metal,raw;
void main(){
 point=model*pos+offset;localNormal=model*norm;col=albedo;metal=properties;raw=pos;
 gl_Position=matrix*vec4(point,1);
}

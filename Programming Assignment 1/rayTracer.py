#!/usr/bin/env python3
# -*- coding: utf-8 -*
# sample_python aims to allow seamless integration with lua.
# see examples below

import os
import sys
import pdb  # use pdb.set_trace() for debugging
import code # or use code.interact(local=dict(globals(), **locals()))  for debugging.
import xml.etree.ElementTree as ET
import numpy as np
import math
from PIL import Image 
class Color:
    def __init__(self, R, G, B):
        self.color=np.array([R,G,B]).astype(np.float64)

    # Gamma corrects this color.
    # @param gamma the gamma value to use (2.2 is generally used).
    def gammaCorrect(self, gamma):
        inverseGamma = 1.0 / gamma
        self.color=np.power(self.color, inverseGamma)

    def toUINT8(self):
        return (np.clip(self.color, 0,1)*255).astype(np.uint8)

class Ray:
    def __init__(self, origin, dir):
        self.origin = origin
        self.dir = dir / np.sqrt(np.dot(dir, dir))
    
    def intersect(self, surfaces):
        blocked = False
        t = math.inf
        p = np.array([0,0,0])
        surface_intersect = Surface(Shader([0, 0, 0]))
        for surface in surfaces:
            blocked_s, t_s = surface.intersect(self)
            blocked = blocked_s | blocked
            if (t_s<t):
                t = t_s
                surface_intersect = surface
                p = self.origin + t*self.dir

        return (blocked, surface_intersect, p, t)

    def shadeColor(self, surfaces, lights):
        color = np.array([0, 0, 0]).astype(np.float64)
        blocked, surface, p, t = self.intersect(surfaces)
        if(blocked == True):
            global cnt
            cnt = cnt+1
            for light in lights:
                surfaces_temp = surfaces.copy()
                surfaces_temp.remove(surface)
                lightRay = Ray(light.position, p - light.position)
                blocked_l, surface_l, p_l, t_l = lightRay.intersect(surfaces_temp)
                blocked_s, surface_s, p_s, t_s = lightRay.intersect([surface])
                if(t_s<t_l):
                    l = light.position - p
                    n = surface.normal(p)
                    i = light.intensity
                    v = self.origin - p
                    l = l / np.sqrt(np.dot(l, l))
                    n = n / np.sqrt(np.dot(n, n))
                    v = v / np.sqrt(np.dot(v, v))
                    color += surface.shader.reflect(n, l, i, v)
        return color


class Light:
    def __init__(self, lightPosition, intensity):
        self.position = lightPosition
        self.intensity = intensity


class Shader:
    def __init__(self, diffuseColor_c):
        self.diffuseColor = diffuseColor_c

class LambShade(Shader):
    def __init__(self, diffuseColor_c):
        super().__init__(diffuseColor_c)
    
    def reflect(self, n, l, i, v):
        ldR = self.diffuseColor[0] * i[0] * max(0, np.dot(n, l))
        ldG = self.diffuseColor[1] * i[1] * max(0, np.dot(n, l))
        ldB = self.diffuseColor[2] * i[2] * max(0, np.dot(n, l))
        ld = np.array([ldR, ldG, ldB]).astype(np.float64)
        return ld

class PhongShade(Shader):
    def __init__(self, diffuseColor_c, specularColor_c, exponent):
        super().__init__(diffuseColor_c)
        self.specularColor = specularColor_c
        self.exponent = exponent

    def reflect(self, n, l, i, v):
        ldR = self.diffuseColor[0] * i[0] * max(0, np.dot(n, l))
        ldG = self.diffuseColor[1] * i[1] * max(0, np.dot(n, l))
        ldB = self.diffuseColor[2] * i[2] * max(0, np.dot(n, l))
        ld = np.array([ldR, ldG, ldB]).astype(np.float64)
        h = (v+l) / np.sqrt((v+l).dot(v+l))
        spR = self.specularColor[0] * i[0] * (max(0, np.dot(n, h))**self.exponent)
        spG = self.specularColor[1] * i[1] * (max(0, np.dot(n, h))**self.exponent)
        spB = self.specularColor[2] * i[2] * (max(0, np.dot(n, h))**self.exponent)
        sp = np.array([spR, spG, spB]).astype(np.float64)
        return ld+sp


class Surface:
    def __init__(self, shader):
        self.shader = shader


class Sphere(Surface):
    def __init__(self, shader, center, radius):
        super().__init__(shader)
        self.center = center
        self.radius = radius
                
    def intersect(self, ray):
        d = ray.dir
        q = ray.origin - self.center
        t = np.roots([np.dot(d, d), 2*np.dot(q, d), np.dot(q,q)-self.radius**2])
        if(str(type(t[0])) != "<class 'numpy.float64'>"):
            return (False, math.inf)
        else:
            return (True, min(t))

    def normal(self, p):
        normal = p-self.center
        normal = normal / np.sqrt(np.dot(normal, normal))
        return normal


class Box(Surface):
    def __init__(self, shader, minPt, maxPt):
        super().__init__(shader)
        self.minPt = minPt
        self.maxPt = maxPt

    def intersect(self, ray):
        txmax_t = (self.maxPt[0] - ray.origin[0])/ray.dir[0]
        txmin_t = (self.minPt[0] - ray.origin[0])/ray.dir[0]
        tymax_t = (self.maxPt[1] - ray.origin[1])/ray.dir[1]
        tymin_t = (self.minPt[1] - ray.origin[1])/ray.dir[1]
        tzmax_t = (self.maxPt[2] - ray.origin[2])/ray.dir[2]
        tzmin_t = (self.minPt[2] - ray.origin[2])/ray.dir[2]

        if (txmax_t > txmin_t):
            txmax = txmax_t
            txmin = txmin_t
        else:
            txmax = txmin_t
            txmin = txmax_t
        if (tymax_t > tymin_t):
            tymax = tymax_t
            tymin = tymin_t
        else:
            tymax = tymin_t
            tymin = tymax_t
        if (tzmax_t > tzmin_t):
            tzmax = tzmax_t
            tzmin = tzmin_t
        else:
            tzmax = tzmin_t
            tzmin = tzmax_t
        tmax = min([txmax, tymax, tzmax])
        tmin = max([txmin, tymin, tzmin])

        if(tmax<tmin):
            return (False, math.inf)
        else:
            return (True, tmin)


    def normal(self, p):
        normalValues = []
        normalValues.append(([-1, 0, 0], abs(p[0]-self.minPt[0])))
        normalValues.append(([1, 0, 0], abs(p[0]-self.maxPt[0])))
        normalValues.append(([0, -1, 0], abs(p[1]-self.minPt[1])))
        normalValues.append(([0, 1, 0], abs(p[1]-self.maxPt[1])))
        normalValues.append(([0, 0, -1], abs(p[2]-self.minPt[2])))
        normalValues.append(([0, 0, 1], abs(p[2]-self.maxPt[2])))

        sortedValues = sorted(normalValues, key = lambda distance : distance[1])
        #print(sortedValues)
        return sortedValues[0][0]


def calcPixelPos(i, j, nx, ny, tr, bl, tl, br):
    u = (br - bl)*(i+0.5)/nx
    v = (tl - bl)*(j+0.5)/ny
    s = bl + u + v              #position of desired point
    return s


def image_position(viewPoint, viewDir, projDistance, viewProjNormal, viewWidth, viewHeight, viewUp):
    point_middle = viewPoint + projDistance*(viewDir / np.sqrt(viewDir.dot(viewDir)))
    dir_lr = np.cross(viewProjNormal, viewUp)
    dir_lr = dir_lr / np.sqrt(dir_lr.dot(dir_lr))
    dir_tb = np.cross(viewProjNormal, dir_lr)
    dir_tb = dir_tb / np.sqrt(dir_tb.dot(dir_tb))

    tr = point_middle - (viewWidth/2)*dir_lr + (viewHeight/2)*dir_tb
    bl = point_middle + (viewWidth/2)*dir_lr - (viewHeight/2)*dir_tb
    tl = point_middle + (viewWidth/2)*dir_lr + (viewHeight/2)*dir_tb
    br = point_middle - (viewWidth/2)*dir_lr - (viewHeight/2)*dir_tb

    return (tr, bl, tl, br)



def main():
    tree = ET.parse(sys.argv[1])
    root = tree.getroot()

    # set default values
    viewDir=np.array([0,0,-1]).astype(np.float64)
    viewUp=np.array([0,1,0]).astype(np.float64)
    viewProjNormal=-1*viewDir  # you can safely assume this. (no examples will use shifted perspective camera)
    viewWidth=1.0
    viewHeight=1.0
    projDistance=1.0
    intensity=np.array([1,1,1]).astype(np.float64)  # how bright the light is.

    lightPosition = np.array([0, 0, 0]).astype(np.float64)

    print(np.cross(viewDir, viewUp))

    shaders = dict()
    surfaces = []
    lights = []

    imgSize=np.array(root.findtext('image').split()).astype(np.int32)

    for c in root.findall('camera'):
        if(c.findtext('viewPoint') != None):
            viewPoint=np.array(c.findtext('viewPoint').split()).astype(np.float64)
        print('viewpoint', viewPoint)

        if(c.findtext('viewDir') != None):
            viewDir=np.array(c.findtext('viewDir').split()).astype(np.float64)
        print('view direction', viewDir)

        if(c.findtext('projNormal') != None):
            viewProjNormal=np.array(c.findtext('projNormal').split()).astype(np.float64)
        print('projNormal', viewProjNormal)

        if(c.findtext('viewUp') != None):
            viewUp=np.array(c.findtext('viewUp').split()).astype(np.float64)
        print('viewUp', viewUp)

        if(c.findtext('projDistance') != None):
            projDistance=np.array(c.findtext('projDistance')).astype(np.float64)
        print('projDistance', projDistance)

        if(c.findtext('viewWidth') != None):
            viewWidth=np.array(c.findtext('viewWidth')).astype(np.float64)
        print('viewWidth', viewWidth)

        if(c.findtext('viewHeight') != None):
            viewHeight=np.array(c.findtext('viewHeight')).astype(np.float64)
        print('viewHeight', viewHeight)

    for c in root.findall('shader'):
        if(c.get('type') == "Lambertian"):
            diffuseColor_c=np.array(c.findtext('diffuseColor').split()).astype(np.float64)
            name = c.get('name')
            shaders[name] = (LambShade(diffuseColor_c))
        else:
            diffuseColor_c=np.array(c.findtext('diffuseColor').split()).astype(np.float64)
            specularColor_c=np.array(c.findtext('specularColor').split()).astype(np.float64)
            name = c.get('name')
            exponent = np.array(c.findtext('exponent')).astype(np.float64)
            shaders[name] = PhongShade(diffuseColor_c, specularColor_c, exponent)


    for c in root.findall('surface'):
        #print(c.get(type))
        if(c.get('type') == "Sphere"):
            center = np.array(c.findtext('center').split()).astype(np.float64)
            radius = np.array(c.findtext('radius')).astype(np.float64)
            shader_c = shaders[c.find('shader').get('ref')]
            surfaces.append(Sphere(shader_c, center, radius))
        else:
            minPt = np.array(c.findtext('minPt').split()).astype(np.float64)
            maxPt = np.array(c.findtext('maxPt').split()).astype(np.float64)
            shader_c = shaders[c.find('shader').get('ref')]
            surfaces.append(Box(shader_c, minPt, maxPt))


    for c in root.findall('light'):
        lightPosition = np.array(c.findtext('position').split()).astype(np.float64)
        intensity = np.array(c.findtext('intensity').split()).astype(np.float64)
        lights.append(Light(lightPosition, intensity))


    #code.interact(local=dict(globals(), **locals()))  


    tr, bl, tl, br = image_position(viewPoint, viewDir, projDistance, viewProjNormal, viewWidth, viewHeight, viewUp)

    # Create an empty image
    channels=3
    img = np.zeros((imgSize[1], imgSize[0], channels), dtype=np.uint8)
    img[:,:]=0
    
    # replace the code block below!
    for i in np.arange(imgSize[1]): 
        for j in np.arange(imgSize[0]):
            s = calcPixelPos(j, i, imgSize[0], imgSize[1], tr, bl, tl, br)
            viewingRay = Ray(viewPoint, s - viewPoint)
            pixelRGB = viewingRay.shadeColor(surfaces, lights)
            pixel = Color(pixelRGB[0], pixelRGB[1], pixelRGB[2])
            pixel.gammaCorrect(2.2)
            img[i][j] = pixel.toUINT8()

    print(cnt)
    rawimg = Image.fromarray(img, 'RGB')
    #rawimg.save('out.png')
    rawimg.save(sys.argv[1]+'.png')
    
cnt = 0
if __name__=="__main__":
    main()

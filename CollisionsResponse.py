from Objects import *

class Collisions:

    @staticmethod
    def verify(obj, obj2):
        if Collisions.AABB_Intersection(obj, obj2):
            Collisions.IntersectPolygons(obj, obj2)

        elif isinstance(obj2, MassPoint) and isinstance(obj, MassPoint) or isinstance(obj2, MassPoint) and isinstance(obj, Circle) or isinstance(obj2, Circle) and isinstance(obj, MassPoint):
            Collisions.IntersectMassPoints(obj, obj2)

    @staticmethod
    def AABB_Intersection(obj, obj2):
        if isinstance(obj2, RegularRigidBody) and isinstance(obj, RegularRigidBody):
            return obj.getAABB().east > obj2.getAABB().west and obj.getAABB().north < obj2.getAABB().south and obj.getAABB().west < obj2.getAABB().east and obj.getAABB().south > obj2.getAABB().north
        else:
            return False

    @staticmethod
    def IntersectMassPoints(obj, obj2):
        dist = obj2.pos - obj.pos
        distL = dist.length()
        if distL <= obj.r + obj2.r:
            normal = dist.normalize()
            penetration = distL - (obj.r + obj2.r)
            obj.pos += penetration * normal
            p = 2 * (obj.vel @ normal - obj2.vel @ normal) / (obj.mass + obj2.mass)
            obj.vel = obj.vel - p * obj.mass * normal
            obj2.vel = obj2.vel + p * obj2.mass * normal

    @staticmethod
    def IntersectPolygons(objA, objB):
        normal = VectorZero()
        depth = float('inf')
        verticesA = objA.points
        verticesB = objB.points

        for i in range(len(verticesA)):
            va = verticesA[i]
            vb = verticesA[(i+1) % len(verticesA)]

            edge = vb - va
            axis = vec2(-edge.y, edge.x).normalize()

            minA, maxA = Collisions.ProjectVertices(verticesA, axis)
            minB, maxB = Collisions.ProjectVertices(verticesB, axis)

            if minA >= maxB or minB >= maxA:
                return False

            axisDepth = min(maxB-minA, maxA-minB)

            if axisDepth < depth:
                depth = axisDepth
                normal = axis

        for i in range(len(verticesB)):
            va = verticesB[i]
            vb = verticesB[(i+1) % len(verticesB)]

            edge = vb - va
            axis = vec2(-edge.y, edge.x).normalize()

            minA, maxA = Collisions.ProjectVertices(verticesA, axis)
            minB, maxB = Collisions.ProjectVertices(verticesB, axis)

            if minA >= maxB or minB >= maxA:
                return False

            axisDepth = min(maxB - minA, maxA - minB)

            if axisDepth < depth:
                depth = axisDepth
                normal = axis

        if issubclass(type(objA), Polygon):
            centerA = Collisions.FindArithmeticMean(verticesA)
        else:
            centerA = objA.pos
        if issubclass(type(objB), Polygon):
            centerB = Collisions.FindArithmeticMean(verticesB)
        else:
            centerB = objB.pos
        direction = centerB - centerA
        if direction @ normal < 0:
            normal = -normal

        Collisions.ResolveCollision(objA, objB, normal, depth)

        return True

    @staticmethod
    def ResolveCollision(objA, objB, normal, depth):
        relativeVel = objB.vel - objA.vel

        if relativeVel @ normal > 0:
            return

        j = -2 * (relativeVel @ normal)
        j /= objA.inv_mass + objB.inv_mass
        impulse = j * normal

        if not objA.movable:
            if isinstance(objA, Container):
                objB.move(-normal * depth)
                objB.vel -= impulse * objB.inv_mass
            else:
                objB.move(normal * depth)
                objB.vel += impulse * objB.inv_mass

        elif not objB.movable:
            if isinstance(objB, Container):
                objA.move(normal * depth)
                objA.vel += impulse * objA.inv_mass
            else:
                objA.move(-normal * depth)
                objA.vel -= impulse * objA.inv_mass

        elif objA.movable and objB.movable:
            objB.move(normal * depth/2)
            objA.move(-normal * depth/2)
            objA.vel -= impulse * objA.inv_mass
            objB.vel += impulse * objB.inv_mass

    @staticmethod
    def ProjectVertices(vertices, axis):
        min = float('inf')
        max = -float('inf')

        for i in range(len(vertices)):
            v = vertices[i]
            proj = v @ axis

            if proj < min:
                min = proj
            if proj > max:
                max = proj

        return min, max

    @staticmethod
    def FindArithmeticMean(vertices):
        sum = VectorZero()
        for v in vertices:
            sum += v
        return sum/len(vertices)

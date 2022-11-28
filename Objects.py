from Utils.Render import *

WIN_WIDTH, WIN_HEIGHT = 1280, 720 #Mass-point debug box sizes
objects = []
class MassPoint:
    def __init__(self, x, y, mass=0.1, radius=15, movable=True, vel=VectorZero()):
        self.pos = vec2(x, y)
        self.r = radius
        self.mass = mass
        self.old_pos = self.pos
        self.force = VectorZero()
        self.vel = vel
        self.selected = False
        self.acc = VectorZero()
        self.movable = movable
        self.old_pos = self.pos

    def set_acc(self, acc):
        self.acc = acc

    def accelerate(self, acc):
        self.vel += acc

    def set_vel(self, vel):
        self.vel = vel

    def set_pos(self, pos):
        self.pos = pos

    def apply_force(self, force):
        self.acc += force/self.mass

    def walls_collision(self):
        if self.pos.x + self.r >= WIN_WIDTH - 20:
            penetration = WIN_WIDTH - 20 - (self.pos.x + self.r)
            self.pos.x += penetration
            self.vel.x = -abs(self.vel.x)

        elif self.pos.x - self.r <= 0 + 20:
            penetration = self.pos.x - self.r - 20
            self.pos.x -= penetration
            self.vel.x = abs(self.vel.x)

    def floor_collision(self):
        if self.pos.y + self.r >= WIN_HEIGHT - 20:
            penetration = WIN_HEIGHT - 20 - (self.pos.y + self.r)
            self.pos.y += penetration
            self.vel.y = -abs(self.vel.y)
            self.set_acc(VectorZero())

    def move(self, vel):
        self.pos += vel


    def rungeKutta4(self, dt):
        k1 = self.acc
        k2 = self.acc + k1 * (dt / 2.0)
        k3 = self.acc + k2 * (dt / 2.0)
        k4 = self.acc + k3 * dt

        total_acceleration = (k1 + 2 * k2 + 2 * k3 + k4) / 6.0
        self.accelerate(total_acceleration * dt)

        self.move(1000 * self.vel * dt)

    def Euler(self, dt):
        self.accelerate(self.acc * dt)
        self.move(1000 * self.vel * dt)

    def update(self, dt):
        if self.movable:
            self.Euler(dt)
            self.floor_collision()
            self.walls_collision()
            self.acc = vec2(0.0, 98.1)

    def draw(self, pg, screen):
        pg.draw.circle(screen, (255, 0, 0), self.pos.get(), self.r)

class Spring:
    def __init__(self, objA, objB, length, k=600, kd=3):
        self.objA = objA
        self.objB = objB
        self.k = k
        self.l = length
        self.kd = kd

    def force_produced(self):
        dist = self.objB.pos.distance_to(self.objA.pos)
        return self.k * (dist - self.l)

    def dumping_force(self):
        AtoB = self.objB.pos - self.objA.pos
        AtoB = AtoB.normalize()
        velDiff = self.objB.vel - self.objA.vel
        dot = AtoB @ velDiff
        Fd = dot * self.kd
        return Fd

    def apply_force(self):
        force = self.force_produced() + self.dumping_force()
        if self.objA.movable:
            AtoB = self.objB.pos - self.objA.pos
            AtoB = AtoB.normalize()
            self.objA.apply_force(force * AtoB)

        if self.objB.movable:
            BtoA = self.objA.pos - self.objB.pos
            BtoA = BtoA.normalize()
            self.objB.apply_force(force * BtoA)

    def fastdraw(self, pg, screen):
        pg.draw.line(screen, "white", self.objA.pos.get(), self.objB.pos.get())

    def draw(self, pg, screen):
        Nstep = 9

        width = 3
        step = self.objB.pos.distance_to(self.objA.pos) / Nstep
        AtoB = self.objB.pos - self.objA.pos
        AtoB = AtoB.normalize()
        normal = -vec2(-AtoB.y, AtoB.x)
        vec = AtoB * step + width * normal + self.objA.pos
        pg.draw.line(screen, "white", self.objA.pos.get(), vec.get())

        for i in range(Nstep - 2):
            i_vec = vec
            normal = -normal
            vec += AtoB * step + 2 * width * normal
            vec += normal
            pg.draw.line(screen, "white", i_vec.get(), vec.get())

        pg.draw.line(screen, "white", vec.get(), self.objB.pos.get())


class Cloth:
    def __init__(self, x, y, width, height, k, kd, widthN=10, heightN=10, mass=10, point_mass_radius=10, fast_draw=True, invisible_mass=False):
        self.x, self.y = x, y
        self.fast_draw, self.invisible_mass = fast_draw, invisible_mass
        self.width, self.height = width, height

        self.massPoints = [[MassPoint(x + i * width / widthN, y, mass=mass / (widthN * heightN), movable=False, radius=point_mass_radius) for i in range(widthN)]]
        for j in range(1, heightN):
            self.massPoints.append([MassPoint(x + i * width / widthN, y + j * height / heightN, mass=mass / (widthN * heightN), radius=point_mass_radius) for i in range(widthN)])

        self.springs = []
        for i in range(1, heightN):
            self.springs.append(
                [Spring(self.massPoints[i][j], self.massPoints[i][j + 1], width / widthN, k=k, kd=kd) for j in
                 range(widthN - 1)])
        for i in range(heightN - 1):
            self.springs.append(
                [Spring(self.massPoints[i][j], self.massPoints[i + 1][j], height / heightN, k=k, kd=kd) for j in
                 range(widthN)])

    def set_acc(self, acc):
        for group in self.massPoints:
            for massPoint in group:
                massPoint.set_acc(acc)

    def update(self, dt):
        for group in self.springs:
            for spring in group:
                spring.apply_force()

        for group in self.massPoints:
            for point in group:
                point.update(dt)

    def draw(self, pg, screen):
        if self.fast_draw:
            pg.draw.line(screen, "white", (self.x, self.y), self.massPoints[0][-1].pos.get())
            for group in self.springs:
                for spring in group:
                    spring.fastdraw(pg, screen)  # Better performance draw
        else:
            for group in self.springs:
                for spring in group:
                    spring.draw(pg, screen)  # Better draw(low fps)

        if not self.invisible_mass:
            for group in self.massPoints:
                for point in group:
                    point.draw(pg, screen)


class SoftBody:
    def __init__(self, x, y, width, height, k, kd, widthN=10, heightN=10, mass=10, point_mass_radius=1, fast_draw=True, invisible_mass=True):
        self.massPoints = []
        self.fast_draw, self.invisible_mass = fast_draw, invisible_mass

        for j in range(heightN):
            self.massPoints.append([MassPoint(x + i*width/widthN+1, y + j*height/heightN, mass=mass/(widthN*heightN), radius=point_mass_radius) for i in range(widthN)])

        self.springs = []
        for i in range(heightN):
            self.springs.append([Spring(self.massPoints[i][j], self.massPoints[i][j+1], width/widthN, k=k, kd=kd) for j in range(widthN-1)])
        for i in range(heightN-1):
            self.springs.append([Spring(self.massPoints[i][j], self.massPoints[i+1][j], height/heightN, k=k, kd=kd) for j in range(widthN)])
        for i in range(heightN-1):
            self.springs.append([Spring(self.massPoints[i][j], self.massPoints[i+1][j+1], height/heightN, k=k, kd=kd) for j in range(widthN-1)])
        for i in range(heightN-1, 0, -1):
            self.springs.append([Spring(self.massPoints[i][j], self.massPoints[i-1][j+1], height/heightN, k=k, kd=kd) for j in range(widthN-1)])


    def set_acc(self, acc):
        for group in self.massPoints:
            for massPoint in group:
                massPoint.set_acc(acc)

    def update(self, dt):
        for group in self.springs:
            for spring in group:
                spring.apply_force()

        for group in self.massPoints:
            for point in group:
                for point2 in group:
                    if point2 != point:
                        dist = point2.pos - point.pos
                        distL = dist.length()
                        if distL <= point.r + point2.r:
                            normal = dist.normalize()
                            penetration = distL - (point.r + point2.r)
                            point.pos += penetration * normal
                            p = 2*(point.vel @ normal - point2.vel @ normal)/(point.mass + point2.mass)
                            point.vel = point.vel - p*point.mass*normal
                            point2.vel = point2.vel + p*point2.mass*normal

        for group in self.massPoints:
            for point in group:
                point.update(dt)

    def draw(self, pg, screen):
        if self.fast_draw:
            for group in self.springs:
                for spring in group:
                    spring.fastdraw(pg, screen) #Better performance draw
        else:
            for group in self.springs:
                for spring in group:
                    spring.draw(pg, screen) #Better draw(low fps)

        if not self.invisible_mass:
            for group in self.massPoints:
                for point in group:
                    point.draw(pg, screen)


class Circle(MassPoint):
    def __init__(self, x, y, mass=1.0, radius=15, movable=True, vel=VectorZero()):
        super().__init__(x, y, mass, radius, movable, vel)

class AABB:
    def __init__(self, north, south, east, west):
        self.west = west
        self.east = east
        self.north = north
        self.south = south

class RegularRigidBody(RegularPolygon):
    def __init__(self, x, y, side, sidesNum, mass=10, rotation=0, movable=True, start_vel=VectorZero(), color="white", thickness=0, show_center=False):
        self.mass = mass
        self.inv_mass = 1/mass
        self.force = VectorZero()
        self.vel = start_vel
        self.selected = False
        self.acc = VectorZero()
        self.movable = movable
        super().__init__([x, y], side, sidesNum, rotation, color, thickness, show_center)

    def set_acc(self, acc):
        self.acc = acc

    def accelerate(self, acc):
        self.vel += acc

    def set_vel(self, vel):
        self.vel = vel

    def set_pos(self, pos):
        self.pos = pos

    def addForce(self, force):
        self.force = force

    def apply_forces(self):
        self.acc += self.force / self.mass

    def move(self, vel):
        if self.movable:
            self.pos += vel

    def getAABB(self):
        north = self.points[0].y
        south = self.points[0].y
        east = self.points[0].x
        west = self.points[0].x
        for point in self.points:
            if point.y < north: north = point.y
            if point.y > south: south = point.y
            if point.x > east: east = point.x
            if point.x < west: west = point.x

        return AABB(north, south, east, west)


    def update(self, dt):
        if self.movable:
            self.apply_forces()
            self.accelerate(self.acc * dt)
            self.pos += self.vel
            self.force = VectorZero()

class Container(RegularRigidBody):
    def __init__(self, x, y, side, mass=10, rotation=0, color="white", thickness=2, show_center=True):
        super().__init__(x, y, side, 4, mass, rotation, False, VectorZero(), color, thickness, show_center)

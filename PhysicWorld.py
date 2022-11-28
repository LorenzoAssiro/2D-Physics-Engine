from CollisionsResponse import *

class World:
    def __init__(self):
        self.objects = []
        self.gravity = -9.81

    def get_objects(self):
        return self.objects

    def GetObjectByIndex(self, index):
        return self.objects[index]

    def add(self, object):
        self.objects.append(object)

    def apply_gravity(self):
        for obj in self.objects:
            obj.set_acc(vec2(0, self.gravity * -10))

    def CheckCollisions(self):
        for i in range(len(self.objects)):
            for j in range(i+1, len(self.objects)):
                if self.objects[j] is not self.objects[i]:
                    Collisions.verify(self.objects[i], self.objects[j])


    def update(self, dt):
        self.apply_gravity()

        for obj in self.objects:
            obj.update(dt)

        self.CheckCollisions()

    def draw(self, pg, screen):
        for obj in self.objects:
            obj.draw(pg, screen)

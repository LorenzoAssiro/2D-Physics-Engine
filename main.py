import sys
from PhysicWorld import * # NOQA
sys.path.append('Utils')
from random import randrange as rr
import pygame as pg # NOQA
from Objects import * # NOQA

class App:
    def __init__(self, WIDTH=1280, HEIGHT=720, FPS=60, unlockFPS = True):
        self.res = self.width, self.height = (WIDTH, HEIGHT)
        self.screen = pg.display.set_mode(self.res)
        self.unlockFPS = unlockFPS
        self.clock = pg.time.Clock()
        self.fps = FPS
        self.delta_time = 0
        self.world = World()
        # self.world.add(Cloth(x=140, y=50, width=1000, height=500, k=0.05, kd=0.08, widthN=30, heightN=15, mass=0.2, point_mass_radius=2, invisible_mass=True))
        # self.world.add(SoftBody(x=640, y=-900, width=300, height=300, k=10, kd=2, widthN=6, heightN=6, mass=.5, point_mass_radius=8, invisible_mass=False))
        self.world.add(RegularRigidBody(x=640, y=1360, side=1400, sidesNum=4, thickness=2, movable=False, color="red"))
        self.world.add(RegularRigidBody(x=1950, y=700, side=1400, sidesNum=4, thickness=2, movable=False, color="red"))
        self.world.add(RegularRigidBody(x=-650, y=700, side=1400, sidesNum=4, thickness=2, movable=False, color="red"))
        for i in range(100):
            self.world.add(RegularRigidBody(x=rr(100, 1180), y=rr(100, 420), side=rr(20, 40), sidesNum=rr(3, 8), color="yellow", thickness=2, rotation=rr(0, 360), mass=rr(1, 2)))

    def update(self):
        substeps = 1
        sub_dt = self.delta_time/substeps
        for i in range(substeps):
            self.world.update(sub_dt)

    def draw(self):
        self.screen.fill((15, 15, 15))

        self.world.draw(pg, self.screen)

        pg.display.flip()

    def run(self):
        while True:
            self.get_time()
            self.check_events()

            self.update()
            self.draw()

            if not self.unlockFPS:
                self.delta_time = self.clock.tick(self.fps) * 0.0001
            else:
                self.delta_time = self.clock.tick() * 0.0001
            pg.display.set_caption(f'FPS: {round(self.clock.get_fps(), 2)}')

    @staticmethod
    def check_events():
        for event in pg.event.get():
            if event.type == pg.QUIT or (event.type == pg.KEYDOWN and event.key == pg.K_ESCAPE):
                pg.quit()
                sys.exit()

    def get_time(self):
        self.time = pg.time.get_ticks() * 0.00001

if __name__ == '__main__':
    app = App()
    app.run()

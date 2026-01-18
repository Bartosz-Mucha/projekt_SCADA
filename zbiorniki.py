import pygame
import sys

WIDTH, HEIGHT = 1100, 700
FPS = 60

BLACK = (18,18,18)
WHITE = (230,230,230)
GRAY = (150,150,170)
BLUE = (30,144,255)
RED = (220,60,60)

PIPE_OFF = (90,100,110)
PIPE_ON = BLUE

BUTTON = (70,90,120)
VALVE_OPEN = (60,200,60)
VALVE_CLOSED = (200,60,60)

EMPTY_EPS = 1.0

class Tank:
    def __init__(self,x,y,idx):
        self.x,self.y = x,y
        self.idx = idx
        self.name = f"Zbiornik {idx}"

        self.h_top,self.h_mid,self.h_bot = 26,72,26
        self.w_top,self.w_mid,self.w_bot = 108,72,18
        self.h = self.h_top+self.h_mid+self.h_bot

        self.level = 0.0

        self.btn_fill = pygame.Rect(x,y-92,54,18)
        self.btn_empty = pygame.Rect(x+58,y-92,54,18)

        self.liquid = pygame.Surface((self.w_top+20,self.h),pygame.SRCALPHA)
        self._shape()

    def _shape(self):
        cx = self.w_top//2+10
        pygame.draw.polygon(self.liquid,BLUE,[
            (cx-self.w_top//2,0),(cx+self.w_top//2,0),
            (cx+self.w_mid//2,self.h_top),
            (cx+self.w_mid//2,self.h_top+self.h_mid),
            (cx+self.w_bot//2,self.h),
            (cx-self.w_bot//2,self.h),
            (cx-self.w_mid//2,self.h_top+self.h_mid),
            (cx-self.w_mid//2,self.h_top)
        ])

    def free_space(self):
        return self.h - self.level

    def pressure(self):
        return 0 if self.level <= EMPTY_EPS else self.level / self.h

    def add(self,a):
        self.level += min(a,self.free_space())

    def remove(self,a):
        self.level = max(0,self.level-a)

    def top(self):
        return (self.x+self.w_top//2,self.y)

    def bottom(self):
        return (self.x+self.w_top//2,self.y+self.h)

    def click(self,pos):
        if self.btn_fill.collidepoint(pos):
            self.level = self.h
        if self.btn_empty.collidepoint(pos):
            self.level = 0

    def draw(self,s,f):

        if self.level>EMPTY_EPS:
            w = self.liquid.copy()
            w.fill((0,0,0,0),
                   (0,0,w.get_width(),self.h-int(self.level)),
                   pygame.BLEND_RGBA_MULT)
            s.blit(w,(self.x-10,self.y))

        cx = self.x+self.w_top//2
        pygame.draw.polygon(s,GRAY,[
            (cx-self.w_top//2,self.y),(cx+self.w_top//2,self.y),
            (cx+self.w_mid//2,self.y+self.h_top),
            (cx+self.w_mid//2,self.y+self.h_top+self.h_mid),
            (cx+self.w_bot//2,self.y+self.h),
            (cx-self.w_bot//2,self.y+self.h),
            (cx-self.w_mid//2,self.y+self.h_top+self.h_mid),
            (cx-self.w_mid//2,self.y+self.h_top)
        ],2)

        pygame.draw.rect(s,BUTTON,self.btn_fill,0,4)
        pygame.draw.rect(s,BUTTON,self.btn_empty,0,4)
        s.blit(f.render("FILL",True,WHITE),(self.btn_fill.x+17,self.btn_fill.y+2))
        s.blit(f.render("EMPTY",True,WHITE),(self.btn_empty.x+8,self.btn_empty.y+2))

        percent = int(self.level/self.h*100)
        is_full = percent >= 100

        def draw_level(x,y):
            if is_full:
                s.blit(f.render("FULL",True,RED),(x,y))
            else:
                s.blit(f.render(f"Poziom: {percent}%",True,WHITE),(x,y))

        if self.idx in (1,2,3):
            s.blit(f.render(self.name,True,WHITE),(self.x+30,self.y-71))
            draw_level(self.x+30,self.y-55)

        elif self.idx in (4,6):
            s.blit(f.render(self.name,True,WHITE),(self.x-70,self.y+20))
            draw_level(self.x-70,self.y+36)

        elif self.idx in (5,7):
            s.blit(f.render(self.name,True,WHITE),(self.x+120,self.y+20))
            draw_level(self.x+120,self.y+36)


class Valve:
    def __init__(self,x,y,idx):
        self.x,self.y = x,y
        self.idx = idx
        self.name = f"Zawór {idx}"

        self.slider = pygame.Rect(x-36,y,72,18)
        self.knob = pygame.Rect(self.slider.left,y+2,6,14)

        self.flow = 0.0
        self.drag = False

    def update(self,pos):
        x = max(self.slider.left,min(pos[0],self.slider.right-self.knob.width))
        self.knob.x = x
        self.flow = (x-self.slider.left)/(self.slider.width-self.knob.width)

    def draw(self,s,f):
        pygame.draw.rect(
            s, VALVE_OPEN if self.flow>0 else VALVE_CLOSED,
            self.slider,0,4
        )
        pygame.draw.rect(s,WHITE,self.knob,0,3)
        s.blit(f.render(self.name,True,WHITE),(self.x-22,self.y+2))

class Sim:
    def __init__(self):
        pygame.init()
        self.s = pygame.display.set_mode((WIDTH,HEIGHT))
        pygame.display.set_caption("Symulacja systemu typu SCADA")
        self.c = pygame.time.Clock()
        self.f = pygame.font.SysFont("Arial",12)

        self.rate = 1.2

        self.tanks = [
            Tank(496,110,1),
            Tank(221,300,2), Tank(771,300,3),
            Tank(83,520,4), Tank(358,520,5),
            Tank(633,520,6), Tank(908,520,7)
        ]

        self.valves = [
            Valve(551,90,1),
            Valve(370,255,2), Valve(730,255,3),
            Valve(140,480,4), Valve(415,480,5),
            Valve(690,480,6), Valve(965,480,7),
            Valve(140,660,8), Valve(415,660,9),
            Valve(690,660,10), Valve(965,660,11)
        ]

    def pipe(self,a,b,active):
        col = PIPE_ON if active else PIPE_OFF
        pygame.draw.line(self.s,col,a,(a[0],b[1]),4)
        pygame.draw.line(self.s,col,(a[0],b[1]),b,4)

    def update(self):
        self.tanks[0].add(self.valves[0].flow*self.rate)

        links = [(0,1,1),(0,2,2),(1,3,3),(1,4,4),(2,5,5),(2,6,6)]
        for s,d,v in links:
            src,dst,valve = self.tanks[s],self.tanks[d],self.valves[v]
            if src.level<=EMPTY_EPS: continue
            flow = valve.flow*self.rate*src.pressure()
            f = min(flow,dst.free_space())
            src.remove(f)
            dst.add(f)

        for i,t in enumerate(range(3,7)):
            tank = self.tanks[t]
            valve = self.valves[7+i]
            if tank.level>EMPTY_EPS:
                tank.remove(valve.flow*self.rate*tank.pressure())

    def draw_branch(self,src,left,right,valve_l,valve_r):
        top = src.bottom()
        CYPEK_LEN = 28
        node = (top[0], top[1] + CYPEK_LEN)

        left_on  = src.level>EMPTY_EPS and valve_l.flow>0
        right_on = src.level>EMPTY_EPS and valve_r.flow>0
        cypek_on = left_on or right_on

        self.pipe(top,node,cypek_on)

        left_h  = (left.top()[0], node[1])
        right_h = (right.top()[0], node[1])

        self.pipe(node,left_h,left_on)
        self.pipe(node,right_h,right_on)
        self.pipe(left_h,left.top(),left_on)
        self.pipe(right_h,right.top(),right_on)

    def draw_bottom_drain(self,tank,valve):
        b = tank.bottom()
        mid = (b[0], b[1] + 20)
        out = (b[0], b[1] + 60)
        active = tank.level>EMPTY_EPS and valve.flow>0

        self.pipe(b,mid,active)
        self.pipe(mid,out,active)

    def draw(self):
        self.s.fill(BLACK)

        v = self.valves[0]
        t = self.tanks[0]

        top_source = (v.x, v.y - 25)          
        bottom_valve = (v.x, v.y)             

        active = t.level < t.h and v.flow > 0

        self.pipe(top_source, bottom_valve, active)

        self.draw_branch(self.tanks[0],self.tanks[1],self.tanks[2],
                         self.valves[1],self.valves[2])
        self.draw_branch(self.tanks[1],self.tanks[3],self.tanks[4],
                         self.valves[3],self.valves[4])
        self.draw_branch(self.tanks[2],self.tanks[5],self.tanks[6],
                         self.valves[5],self.valves[6])

        self.draw_bottom_drain(self.tanks[3],self.valves[7])
        self.draw_bottom_drain(self.tanks[4],self.valves[8])
        self.draw_bottom_drain(self.tanks[5],self.valves[9])
        self.draw_bottom_drain(self.tanks[6],self.valves[10])

        for v in self.valves: v.draw(self.s,self.f)
        for t in self.tanks: t.draw(self.s,self.f)

        pygame.display.flip()

    def run(self):
        while True:
            for e in pygame.event.get():
                if e.type==pygame.QUIT:
                    pygame.quit(); sys.exit()
                if e.type==pygame.MOUSEBUTTONDOWN:
                    for t in self.tanks: t.click(e.pos)
                    for v in self.valves:
                        if v.slider.collidepoint(e.pos):
                            v.drag=True; v.update(e.pos)
                if e.type==pygame.MOUSEBUTTONUP:
                    for v in self.valves: v.drag=False

            for v in self.valves:
                if v.drag:
                    v.update(pygame.mouse.get_pos())

            self.update()
            self.draw()
            self.c.tick(FPS)


if __name__ == "__main__":
    Sim().run()

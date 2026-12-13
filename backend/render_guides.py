"""Ilustraciones originales de Kiretra. Ejecutar con Python desde el repositorio."""
from math import cos, sin, radians
from pathlib import Path

from PIL import Image, ImageDraw

from guide_motion import WIDTH, HEIGHT, frames

DEST = Path(__file__).resolve().parents[1] / "frontend" / "public" / "guias"
S = 3
INK, DARK, HAIR = "#103c39", "#112e36", "#1b333c"
SKIN, SHADE, LIGHT = "#e79b70", "#bd694d", "#f6b783"
SHIRT, FOLD, SEAM = "#14775f", "#0a564b", "#279679"
LIME, WHITE = "#ccff72", "#ffffff"


def xy(p):
    return tuple(round(i*S) for i in p)


def ellipse(cx, cy, a, b, color):
    draw.ellipse([xy((cx-a, cy-b)),xy((cx+a, cy+b))], fill=color)


def shape(color, *points):
    draw.polygon([xy(p) for p in points], fill=color)


def line(color, width, *points):
    draw.line([xy(p) for p in points], fill=color, width=round(width*S), joint="curve")


def curve(color, width, p, q, r):
    line(color, width, *[tuple((1-t)**2*x+2*t*(1-t)*y+t*t*z for x,y,z in zip(p,q,r))
                         for t in (i/32 for i in range(33))])


def face(x, profile):
    # Cabeza, cuello y rasgos en dos proyecciones.
    shape(SHADE,(x-17,93),(x+17,96),(x+18,132),(x+37,145),(x,173),(x-38,140),(x-18,128))
    shape(SKIN,(x-16,104),(x+15,121),(x+17,137),(x+29,145),(x,160),(x-22,137))
    ellipse(x-3,71,35,40,HAIR)
    ellipse(x,80,31,39,SKIN)
    if profile:
        shape(SKIN,(x-4,76),(x+30,71),(x+29,83),(x+37,96),(x+30,98),
              (x+28,111),(x+23,119),(x+12,120),(x-10,105))
        shape(HAIR,(x-30,100),(x-10,94),(x+2,75),(x+4,61),(x+27,64),(x+30,72),
              (x+34,50),(x+22,38),(x-7,32),(x-37,61))
        ellipse(x+18,46,22,13,HAIR)
        ellipse(x-6,87,7,10,SKIN)
        curve(SHADE,2,(x-9,86),(x-5,80),(x-4,91))
        curve(INK,2.6,(x+15,78),(x+20,75),(x+26,78))
        ellipse(x+22,84,2,2.5,INK)
        line(SHADE,1.8,(x+20,105),(x+28,104))
    else:
        for d in (-1,1):
            ellipse(x+d*30,86,5,9,SKIN)
            curve(INK,2.4,(x+8*d,78),(x+15*d,74),(x+22*d,78))
            ellipse(x+15*d,84,2,2.6,INK)
        shape(HAIR,(x-31,85),(x-26,69),(x-19,55),(x+4,61),(x+23,57),(x+30,82),
              (x+33,59),(x+20,39),(x-21,38),(x-32,58))
        ellipse(x+7,45,28,14,HAIR)
        line(SHADE,1.6,(x,84),(x-3,95),(x+3,96))
        curve("#914b3a",1.8,(x-8,103),(x,108),(x+8,103))
    curve("#36535b",2,(x-28,57),(x-15,36),(x+9,41))


def torso(side):
    x=207 if side else 361
    face(x,side)
    if side:
        shape(DARK,(149,480),(151,385),(166,345),(253,345),(263,397),(261,480))
        shape("#204451",(157,480),(156,392),(180,365),(198,385),(177,480))
        shape(SHIRT,(156,167),(169,144),(188,125),(225,139),(245,161),(263,208),
              (261,235),(252,264),(258,350),(250,370),(155,365),(159,307),(148,220))
        shape(FOLD,(156,167),(169,155),(197,178),(185,265),(194,318),(241,357),
              (194,347),(233,369),(155,365),(159,307),(148,220))
        shape(SEAM,(211,156),(238,170),(258,211),(235,204),(220,246))
        line(FOLD,5,(185,127),(211,142),(231,145))
        curve(FOLD,3,(251,298),(244,324),(218,329))
        curve(INK,4,(155,361),(188,370),(253,364))
    else:
        shape(DARK,(277,480),(283,379),(299,341),(422,341),(439,385),(445,480))
        shape("#204451",(286,480),(289,382),(330,378),(314,480))
        shape("#0d242d",(361,480),(352,411),(375,399),(380,480))
        arm((428,158),-3,0,False)
        shape(SHIRT,(287,156),(306,142),(336,130),(361,147),(385,130),(416,141),
              (437,155),(424,233),(416,304),(429,361),(361,371),(292,361),(302,301))
        shape(FOLD,(287,156),(304,150),(315,228),(332,271),(318,261),(317,317),
              (355,338),(317,331),(355,369),(292,361),(302,301))
        shape(FOLD,(427,186),(417,222),(394,261),(407,253),(403,331),(420,317),(416,302))
        shape(SEAM,(310,163),(332,141),(353,158),(407,166),(343,168),(319,194))
        curve(INK,6,(335,132),(357,162),(387,131))
        curve(FOLD,3,(331,268),(365,282),(403,260))
        curve(INK,5,(292,361),(364,375),(429,361))
        line(WHITE,3,(393,184),(393,196))
        line(LIME,3,(402,184),(394,190),(402,196))


def arm(origin, upper, lower, active=True):
    def transform(base, angle):
        s,c=sin(radians(angle)),cos(radians(angle))
        return lambda x,y:(base[0]+x*c+y*s,base[1]-x*s+y*c)
    u=transform(origin,upper)
    elbow=u(0,121)
    f=transform(elbow,lower)
    def part(color, fn, *coords):
        shape(color, *[fn(*p) for p in coords])
    part(SKIN,u,(-21,33),(22,33),(20,79),(15,124),(-15,124),(-21,76))
    part(SHADE,u,(-21,42),(-9,47),(-10,91),(-5,124),(-15,124),(-21,76))
    ellipse(*origin,25,25,SHIRT if active else FOLD)
    part(SHIRT if active else FOLD,u,(-25,0),(25,0),(27,58),(-25,62))
    part(FOLD,u,(-25,0),(-12,17),(-8,60),(-25,62))
    line(INK,4,u(-25,60),u(27,56))
    line(SEAM,2,u(-24,53),u(26,49))
    ellipse(*elbow,16,16,SKIN)
    part(SKIN,f,(-16,0),(16,0),(18,28),(10,101),(10,113),(-10,113),(-17,46))
    part(SHADE,f,(-16,0),(-8,18),(-3,85),(-4,110),(-10,111),(-17,46))
    part(LIGHT,f,(10,8),(17,27),(11,72),(9,43))
    # Mano relajada, con los dedos orientados a lo largo del antebrazo.
    part(SKIN,f,(-10,108),(10,108),(14,126),(10,149),(6,154),(-5,151),(-13,129))
    part(SHADE,f,(-10,110),(-3,134),(1,152),(-5,151),(-13,129))
    for d in (1,6):
        line(SHADE,1,f(d,138),f(d+1,150))
    line(SHADE,3,f(8,117),f(16,131),f(16,137))
    line(LIGHT,4,f(9,116),f(16,131))


def render(points, angle):
    global draw
    im=Image.new("RGB",(WIDTH*S,HEIGHT*S),"#e9f5ef")
    draw=ImageDraw.Draw(im)
    side="muneca_D" in points
    ellipse(239,239,210,210,"#daf0e5")
    for x in range(16,WIDTH,20):
        for y in range(16,HEIGHT,20):
            ellipse(x,y,0.85,0.85,"#b6d9c9")
    torso(side)
    arm((199,158),0,angle) if side else arm((294,158),-angle,-angle)
    a,b,c=[(v.x,v.y) for v in points.values()]
    sign=1 if side else -1
    def polar(deg,r):
        return b[0]+sign*r*sin(radians(deg)),b[1]+r*cos(radians(deg))
    for i in range(10,115,9):
        line(INK,1.8,polar(0,i),polar(0,i+4))
    if angle>2:
        arc=[polar(angle*i/50,55) for i in range(51)]
        line(INK,5,*arc)
        line(LIME,2.5,*arc)
    line(INK,6,a,b,c)
    line(LIME,2.5,a,b,c)
    for pos in (a,b,c):
        for radius,color in [(9,WHITE),(7,INK),(3.6,LIME)]:
            ellipse(*pos,radius,radius,color)
    return im.resize((WIDTH,HEIGHT),Image.Resampling.LANCZOS)


def build(code):
    samples=list(frames(code))
    images=[render(p,r.angle) for p,r,_ in samples[:31]]
    palette=images[15].quantize(colors=224)
    indexed=[img.quantize(palette=palette,dither=Image.Dither.NONE) for img in images]
    seq=indexed+indexed[-2:0:-1]
    path=DEST/(code+".gif")
    seq[0].save(path,save_all=True,append_images=seq[1:],loop=0,disposal=1,
                optimize=False,duration=[delay for _,_,delay in samples])
    with Image.open(path) as gif:
        assert gif.n_frames==len(samples)
        print(code,gif.n_frames,path.stat().st_size)


if __name__=="__main__":
    DEST.mkdir(parents=True,exist_ok=True)
    for movement in ("flexion_codo","abduccion_hombro"):
        build(movement)

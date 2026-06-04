import pygame
from pygame.locals import *
from OpenGL.GL import *
from OpenGL.GLU import *
import math
import random

# ─────────────────────────────────────────────
#  GEOMETRIE DE BAZĂ
# ─────────────────────────────────────────────

def draw_cube_unit():
    """Generează un cub unitar cu normale corecte."""
    faces = [
        ((0, 0, 1),  (-1,-1, 1), ( 1,-1, 1), ( 1, 1, 1), (-1, 1, 1)),
        ((0, 0,-1),  ( 1,-1,-1), (-1,-1,-1), (-1, 1,-1), ( 1, 1,-1)),
        ((-1, 0, 0), (-1,-1,-1), (-1,-1, 1), (-1, 1, 1), (-1, 1,-1)),
        (( 1, 0, 0), ( 1,-1, 1), ( 1,-1,-1), ( 1, 1,-1), ( 1, 1, 1)),
        (( 0, 1, 0), (-1, 1, 1), ( 1, 1, 1), ( 1, 1,-1), (-1, 1,-1)),
        (( 0,-1, 0), (-1,-1,-1), ( 1,-1,-1), ( 1,-1, 1), (-1,-1, 1)),
    ]
    glBegin(GL_QUADS)
    for normal, v1, v2, v3, v4 in faces:
        glNormal3fv(normal)
        glVertex3fv(v1)
        glVertex3fv(v2)
        glVertex3fv(v3)
        glVertex3fv(v4)
    glEnd()


def draw_solid_cylinder(radius_bottom, radius_top, height, slices):
    """Cilindru complet închis (cu capace sus și jos)."""
    quad = gluNewQuadric()
    gluQuadricNormals(quad, GLU_SMOOTH)
    glPushMatrix()
    glRotatef(-90, 1, 0, 0)
    gluCylinder(quad, radius_bottom, radius_top, height, slices, 16)
    glPushMatrix()
    glRotatef(180, 1, 0, 0)
    gluDisk(quad, 0.0, radius_bottom, slices, 1)
    glPopMatrix()
    glPushMatrix()
    glTranslatef(0, 0, height)
    gluDisk(quad, 0.0, radius_top, slices, 1)
    glPopMatrix()
    glPopMatrix()
    gluDeleteQuadric(quad)


def draw_cone_beam(radius_bottom, radius_top, height, slices):
    """Corpul razei de lumină (con deschis)."""
    quad = gluNewQuadric()
    gluQuadricNormals(quad, GLU_SMOOTH)
    glPushMatrix()
    glRotatef(-90, 1, 0, 0)
    gluCylinder(quad, radius_bottom, radius_top, height, slices, 1)
    glPopMatrix()
    gluDeleteQuadric(quad)


def draw_triangle_mesh(v1, v2, v3, normal):
    """Triunghi simplu cu normală specificată."""
    glBegin(GL_TRIANGLES)
    glNormal3fv(normal)
    glVertex3fv(v1)
    glVertex3fv(v2)
    glVertex3fv(v3)
    glEnd()


def set_material(color, shininess=30.0):
    """Material Phong pentru obiecte."""
    r, g, b = color
    glMaterialfv(GL_FRONT_AND_BACK, GL_DIFFUSE,  [r, g, b, 1.0])
    glMaterialfv(GL_FRONT_AND_BACK, GL_AMBIENT,  [r*0.35, g*0.35, b*0.35, 1.0])
    glMaterialfv(GL_FRONT_AND_BACK, GL_SPECULAR, [0.4, 0.4, 0.4, 1.0])
    glMaterialf (GL_FRONT_AND_BACK, GL_SHININESS, shininess)


# ─────────────────────────────────────────────
#  BARCA
# ─────────────────────────────────────────────

def draw_boat_geometry():
    """Geometria brută a bărcii (fără materiale)."""
    # Fuzelajul
    glPushMatrix()
    glScalef(1.2, 0.3, 0.5)
    draw_cube_unit()
    glPopMatrix()

    # Proana (con piramidal)
    glPushMatrix()
    glTranslatef(1.2, 0, 0)
    glScalef(0.4, 0.3, 0.5)
    glRotatef(90, 0, 1, 0)
    draw_solid_cylinder(0.5, 0.0, 1.0, 4)
    glPopMatrix()

    # Catargul
    glPushMatrix()
    glTranslatef(0, 0.3, 0)
    draw_solid_cylinder(0.04, 0.02, 2.0, 8)
    glPopMatrix()

    # Vela
    draw_triangle_mesh(
        [0.0, 0.5, 0.0],
        [0.8, 0.5, 0.0],
        [0.0, 2.1, 0.0],
        [0.0, 0.0, 1.0]
    )


def draw_boat():
    """Barca colorată cu materiale Phong."""
    glPushMatrix()
    set_material([0.4, 0.25, 0.15])
    glPushMatrix()
    glScalef(1.2, 0.3, 0.5)
    draw_cube_unit()
    glPopMatrix()

    glPushMatrix()
    glTranslatef(1.2, 0, 0)
    glScalef(0.4, 0.3, 0.5)
    glRotatef(90, 0, 1, 0)
    draw_solid_cylinder(0.5, 0.0, 1.0, 4)
    glPopMatrix()

    set_material([0.2, 0.15, 0.1])
    glPushMatrix()
    glTranslatef(0, 0.3, 0)
    draw_solid_cylinder(0.04, 0.02, 2.0, 8)
    glPopMatrix()

    set_material([0.9, 0.9, 0.9], shininess=10.0)
    draw_triangle_mesh(
        [0.0, 0.5, 0.0],
        [0.8, 0.5, 0.0],
        [0.0, 2.1, 0.0],
        [0.0, 0.0, 1.0]
    )
    glPopMatrix()


# ─────────────────────────────────────────────
#  UMBRA BĂRCII  (proiecție planară corectată)
# ─────────────────────────────────────────────

def render_boat_shadow(lx, ly, lz, bx, bz, b_rot, shadow_y):
    """
    Proiectează umbra bărcii pe planul shadow_y.
    Matricea de proiecție planară corectată (column-major OpenGL):
        P = (dot - lp) * I  +  outer(lp, n)
    unde n = (0,1,0) și dot = dot(l, n) = ly - shadow_y.
    """
    d = ly - shadow_y           # distanța pe Y de la sursă la plan

    # Matricea column-major (16 floats, col0..col3)
    m = [
        d,    0.0,  0.0,  0.0,   # col 0
       -lx,   0.0, -lz,  0.0,   # col 1  (normala e Y, deci col 1)
        0.0,  0.0,  d,    0.0,   # col 2
        lx*shadow_y, 0.0, lz*shadow_y, ly  # col 3
    ]

    glDisable(GL_LIGHTING)
    glDisable(GL_DEPTH_TEST)            # umbra nu se „ascunde" sub apă

    glPushMatrix()
    glMultMatrixf(m)

    glTranslatef(bx, 0, bz)
    glRotatef(b_rot, 0, 1, 0)

    glColor4f(0.02, 0.05, 0.1, 0.55)
    draw_boat_geometry()

    glPopMatrix()
    glEnable(GL_DEPTH_TEST)
    glEnable(GL_LIGHTING)


# ─────────────────────────────────────────────
#  STELE
# ─────────────────────────────────────────────

def generate_stars(n=300):
    stars = []
    for _ in range(n):
        az  = random.uniform(0, 2*math.pi)
        el  = random.uniform(0.05, math.pi/2)
        r   = 80.0
        x   = r * math.cos(el) * math.sin(az)
        y   = r * math.sin(el)
        z   = r * math.cos(el) * math.cos(az)
        bri = random.uniform(0.5, 1.0)
        stars.append((x, y, z, bri))
    return stars


def draw_stars(stars, time):
    glDisable(GL_LIGHTING)
    glDisable(GL_DEPTH_TEST)
    glPointSize(2.0)
    glBegin(GL_POINTS)
    for (x, y, z, bri) in stars:
        twinkle = bri * (0.7 + 0.3 * math.sin(time * 2.0 + x))
        glColor3f(twinkle, twinkle, twinkle * 0.9)
        glVertex3f(x, y, z)
    glEnd()
    glEnable(GL_DEPTH_TEST)
    glEnable(GL_LIGHTING)


# ─────────────────────────────────────────────
#  HUD  (text 2D pe ecran)
# ─────────────────────────────────────────────

def draw_hud(screen_w, screen_h, font, auto_rotate, boat_x, boat_z):
    """Afișează controalele și starea pe ecran cu pygame (overlay 2D)."""
    lines = [
        "CONTROALE:",
        "  Mouse stânga + drag  — rotire cameră",
        "  Scroll               — zoom",
        "  Săgeți ←/→           — rotire manuală far",
        "  SPACE                — auto-rotire far: " + ("ON" if auto_rotate else "OFF"),
        "  W/A/S/D              — mișcare barcă",
        "  Q / E                — rotire barcă",
        f"  Barcă: ({boat_x:.1f}, {boat_z:.1f})",
    ]
    surf = pygame.display.get_surface()
    y_off = 10
    for line in lines:
        txt = font.render(line, True, (200, 220, 255))
        surf.blit(txt, (10, y_off))
        y_off += 18


# ─────────────────────────────────────────────
#  MAIN
# ─────────────────────────────────────────────

def main():
    pygame.init()
    display = (1000, 700)
    screen = pygame.display.set_mode(display, DOUBLEBUF | OPENGL)
    pygame.display.set_caption("Farul Cinematic v8 — Umbră Corectată + Funcționalități Noi")
    font = pygame.font.SysFont("monospace", 14)

    # ── Proiecție ──
    glMatrixMode(GL_PROJECTION)
    gluPerspective(45, display[0]/display[1], 0.1, 200.0)
    glMatrixMode(GL_MODELVIEW)

    glEnable(GL_DEPTH_TEST)
    glEnable(GL_LIGHTING)
    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
    glEnable(GL_NORMALIZE)

    # LIGHT0 — ambientală nocturnă
    glEnable(GL_LIGHT0)
    glLightfv(GL_LIGHT0, GL_AMBIENT,  [0.08, 0.08, 0.18, 1.0])
    glLightfv(GL_LIGHT0, GL_DIFFUSE,  [0.25, 0.25, 0.40, 1.0])
    glLightfv(GL_LIGHT0, GL_POSITION, [10.0, 30.0, 20.0, 1.0])

    # LIGHT1 — spotlight far
    glEnable(GL_LIGHT1)
    glLightfv(GL_LIGHT1, GL_DIFFUSE,  [1.0, 1.0, 0.8, 1.0])
    glLightfv(GL_LIGHT1, GL_SPECULAR, [1.0, 1.0, 1.0, 1.0])
    glLightf (GL_LIGHT1, GL_SPOT_CUTOFF,   18.0)
    glLightf (GL_LIGHT1, GL_SPOT_EXPONENT,  8.0)
    glLightf (GL_LIGHT1, GL_CONSTANT_ATTENUATION,  1.0)
    glLightf (GL_LIGHT1, GL_LINEAR_ATTENUATION,    0.01)
    glLightf (GL_LIGHT1, GL_QUADRATIC_ATTENUATION, 0.002)

    # ── State ──
    rot_x, rot_y   = 22.0, -45.0
    mouse_down      = False
    camera_z        = -24.0
    lighthouse_angle = 0.0
    auto_rotate      = True

    boat_x, boat_z   = 8.0,  8.0
    boat_y_base      = -2.8
    boat_rot         = -35.0
    BOAT_SPEED       = 0.06
    BOT_ROT_SPEED    = 1.2

    stars = generate_stars(350)
    clock = pygame.time.Clock()
    time  = 0.0

    SHADOW_Y = -3.0 + 0.05   # puțin deasupra suprafeței apei

    while True:
        dt = clock.tick(60) / 1000.0
        time += dt

        # ── Events ──
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); return
            elif event.type == MOUSEBUTTONDOWN:
                if event.button == 1:  mouse_down = True
                if event.button == 4:  camera_z += 1.5
                if event.button == 5:  camera_z -= 1.5
            elif event.type == MOUSEBUTTONUP:
                if event.button == 1:  mouse_down = False
            elif event.type == MOUSEMOTION:
                if mouse_down:
                    dx, dy = event.rel
                    rot_y += dx * 0.4
                    rot_x += dy * 0.4
            elif event.type == KEYDOWN:
                if event.key == K_SPACE:
                    auto_rotate = not auto_rotate

        camera_z = max(-70.0, min(-8.0, camera_z))

        keys = pygame.key.get_pressed()
        # Rotire manuală far
        if not auto_rotate:
            if keys[K_LEFT]:  lighthouse_angle += 0.035
            if keys[K_RIGHT]: lighthouse_angle -= 0.035
        # Auto-rotire far
        if auto_rotate:
            lighthouse_angle += 0.4 * dt

        # Mișcare barcă (direcție relativă la orientarea ei)
        fwd_x = math.sin(math.radians(boat_rot))
        fwd_z = math.cos(math.radians(boat_rot))
        if keys[K_w]:
            boat_x += fwd_x * BOAT_SPEED
            boat_z += fwd_z * BOAT_SPEED
        if keys[K_s]:
            boat_x -= fwd_x * BOAT_SPEED
            boat_z -= fwd_z * BOAT_SPEED
        if keys[K_a]:
            boat_x -= fwd_z * BOAT_SPEED
            boat_z += fwd_x * BOAT_SPEED
        if keys[K_d]:
            boat_x += fwd_z * BOAT_SPEED
            boat_z -= fwd_x * BOAT_SPEED
        if keys[K_q]: boat_rot += BOT_ROT_SPEED
        if keys[K_e]: boat_rot -= BOT_ROT_SPEED

        # Valuri: legănat ușor al bărcii
        wave_roll  = 3.0 * math.sin(time * 1.2)
        wave_pitch = 2.0 * math.sin(time * 0.9 + 1.0)
        wave_bob   = 0.08 * math.sin(time * 1.5)
        boat_y     = boat_y_base + wave_bob

        # ── Calcul direcție lumină ──
        light_target_x = math.sin(lighthouse_angle)
        light_target_z = math.cos(lighthouse_angle)
        beam_start_y   = 4.1
        pitch_y        = -0.32

        light_pos = [0.0, beam_start_y, 0.0, 1.0]

        # ══ RENDER ══
        glClearColor(0.01, 0.02, 0.05, 1.0)
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        glLoadIdentity()

        glTranslatef(0, -2.0, camera_z)
        glRotatef(rot_x, 1, 0, 0)
        glRotatef(rot_y, 0, 1, 0)

        # Setăm lumina ÎNAINTE de a desena orice
        glLightfv(GL_LIGHT1, GL_POSITION,      light_pos)
        glLightfv(GL_LIGHT1, GL_SPOT_DIRECTION,
                  [light_target_x, pitch_y, light_target_z])

        # 1. Stele
        draw_stars(stars, time)

        # 2. Ocean
        set_material([0.05, 0.16, 0.32], shininess=80.0)
        glPushMatrix()
        glTranslatef(0, -3.0, 0)
        glScalef(65.0, 0.05, 65.0)
        draw_cube_unit()
        glPopMatrix()

        # 3. Umbra bărcii (corectată)
        render_boat_shadow(
            light_pos[0], light_pos[1], light_pos[2],
            boat_x, boat_z, boat_rot,
            SHADOW_Y
        )

        # 4. Conul volumetric de lumină
        glDisable(GL_LIGHTING)
        glDepthMask(GL_FALSE)
        glPushMatrix()
        glTranslatef(0.0, beam_start_y, 0.0)
        angle_deg = math.degrees(math.atan2(light_target_x, light_target_z))
        glRotatef(angle_deg, 0, 1, 0)
        pitch_deg = math.degrees(
            math.atan2(-pitch_y, math.sqrt(light_target_x**2 + light_target_z**2))
        )
        glRotatef(pitch_deg, 1, 0, 0)
        glColor4f(1.0, 1.0, 0.65, 0.20)
        draw_cone_beam(0.15, 4.8, 24.0, 24)
        glPopMatrix()
        glDepthMask(GL_TRUE)
        glEnable(GL_LIGHTING)

        # 5. Barca (cu legănat)
        glPushMatrix()
        glTranslatef(boat_x, boat_y, boat_z)
        glRotatef(boat_rot,   0, 1, 0)
        glRotatef(wave_roll,  0, 0, 1)   # ruliu
        glRotatef(wave_pitch, 1, 0, 0)   # tangaj
        draw_boat()
        glPopMatrix()

        # 6. Stânca
        set_material([0.22, 0.2, 0.18])
        glPushMatrix()
        glTranslatef(0, -3.0, 0)
        draw_solid_cylinder(3.2, 2.4, 1.8, 8)
        glPopMatrix()

        # 7. Corpul farului
        set_material([0.85, 0.85, 0.85])
        glPushMatrix()
        glTranslatef(0, -1.2, 0)
        draw_solid_cylinder(1.1, 0.7, 4.8, 16)
        glPopMatrix()

        # 8. Dungile roșii
        set_material([0.75, 0.1, 0.1])
        glPushMatrix()
        glTranslatef(0, 0.2, 0)
        draw_solid_cylinder(0.96, 0.88, 0.8, 16)
        glTranslatef(0, 1.8, 0)
        draw_solid_cylinder(0.84, 0.76, 0.8, 16)
        glPopMatrix()

        # 9. Ușa mică
        set_material([0.1, 0.1, 0.1])
        glPushMatrix()
        glTranslatef(0, -1.2, 1.05)
        glScalef(0.2, 0.4, 0.05)
        draw_cube_unit()
        glPopMatrix()

        # 10. Balconul + camera lanternei
        set_material([0.12, 0.12, 0.12])
        glPushMatrix()
        glTranslatef(0, 3.6, 0)
        draw_solid_cylinder(0.9, 0.9, 0.15, 16)
        glTranslatef(0, 0.15, 0)
        for i in range(4):
            glPushMatrix()
            glRotatef(i * 90, 0, 1, 0)
            glTranslatef(0.5, 0, 0)
            draw_solid_cylinder(0.05, 0.05, 0.7, 6)
            glPopMatrix()
        glPopMatrix()

        # 11. Sfera luminoasă (pulsantă)
        glDisable(GL_LIGHTING)
        pulse = 0.85 + 0.15 * math.sin(time * 6.0)
        glColor3f(1.0 * pulse, 1.0 * pulse, 0.7 * pulse)
        glPushMatrix()
        glTranslatef(0, 4.1, 0)
        quad = gluNewQuadric()
        gluSphere(quad, 0.18, 12, 12)
        gluDeleteQuadric(quad)
        glPopMatrix()
        glEnable(GL_LIGHTING)

        # 12. Acoperișul conic roșu
        set_material([0.75, 0.1, 0.1])
        glPushMatrix()
        glTranslatef(0, 4.45, 0)
        draw_solid_cylinder(0.65, 0.0, 0.7, 16)
        glPopMatrix()

        # ── HUD 2D (necesită switch temporar la 2D) ──
        glDisable(GL_DEPTH_TEST)
        glDisable(GL_LIGHTING)
        glMatrixMode(GL_PROJECTION)
        glPushMatrix()
        glLoadIdentity()
        glOrtho(0, display[0], display[1], 0, -1, 1)
        glMatrixMode(GL_MODELVIEW)
        glPushMatrix()
        glLoadIdentity()

        draw_hud(display[0], display[1], font, auto_rotate, boat_x, boat_z)

        glMatrixMode(GL_PROJECTION)
        glPopMatrix()
        glMatrixMode(GL_MODELVIEW)
        glPopMatrix()
        glEnable(GL_DEPTH_TEST)
        glEnable(GL_LIGHTING)

        pygame.display.flip()

if __name__ == "__main__":
    main()

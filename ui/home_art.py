"""Vector artwork for the home page. Logical coordinates keep the stickers aligned."""
import math

import flet as ft
import flet.canvas as cv


def cube_diagram(size, *, focus=None):
    """Project three 3×3 faces. Focus marks the actual UFR or UF sticker."""
    unit = size / 100
    shapes = []
    ink = ft.Colors.ON_SURFACE if focus else "#18342F"
    paper = ft.Colors.SURFACE_CONTAINER_LOWEST
    primary = ft.Colors.PRIMARY
    tint = ft.Colors.PRIMARY_CONTAINER
    faces = [
        ((50, 3), (43, 21), (-43, 21)),
        ((7, 24), (43, 21), (0, 49)),
        ((50, 45), (43, -21), (0, 49)),
    ]

    def tile(origin, u, v, left, top, width, radius, color):
        def point(x, y):
            return ((origin[0] + x*u[0] + y*v[0])*unit,
                    (origin[1] + x*u[1] + y*v[1])*unit)
        right, bottom = left+width, top+width
        path = [cv.Path.MoveTo(*point(left+radius, top))]
        for x, y, dx, dy in [(right, top, 1, 0), (right, bottom, 0, 1),
                             (left, bottom, -1, 0), (left, top, 0, -1)]:
            path.append(cv.Path.LineTo(*point(x-radius*dx, y-radius*dy)))
            path.append(cv.Path.QuadraticTo(*point(x, y), *point(x-radius*dy, y+radius*dx)))
        path.append(cv.Path.Close())
        shapes.append(cv.Path(path, paint=ft.Paint(color=color)))

    for index, (origin, u, v) in enumerate(faces):
        tile(origin, u, v, -.015, -.015, 1.03, .065, ink)
        for row in range(3):
            for col in range(3):
                if focus:
                    color = (paper, tint, ft.Colors.SECONDARY_CONTAINER)[index]
                    targets = ((2, 2), (0, 2), (0, 0)) if focus == 'corner' else ((2, 1), (0, 1), None)
                    if targets[index] == (row, col):
                        color = primary
                else:
                    # An edge-only three-cycle on the upper layer.
                    color = ('#FCF9EB', '#36BCA3', '#FF8667')[index]
                    if index == 1 and (row, col) == (0, 1):
                        color = '#FF8667'
                    if index == 2 and (row, col) == (0, 1):
                        color = '#FFB54D'
                tile(origin, u, v, col/3+.017, row/3+.017, .299, .046, color)
    return cv.Canvas(shapes, width=size, height=size)


def sample_art():
    """Connect the two sample letters to the cube with fine dashed strokes."""
    shapes = []
    for left, end_x, end_y in [(True, 39, 67), (False, 263, 115)]:
        start = (125, 51) if left else (174, 45)
        def point(t):
            return start[0]+(end_x-start[0])*t, start[1]+(end_y-start[1])*t-35*math.sin(math.pi*t)
        for i in range(12):
            shapes.append(cv.Line(*point(i/12), *point((i+.5)/12),
                paint=ft.Paint(color=ft.Colors.PRIMARY, stroke_width=1.6, stroke_cap=ft.StrokeCap.ROUND)))
    def letter(text, x, y, angle):
        return ft.Container(ft.Text(text, weight=ft.FontWeight.W_700, size=23,
                            color=ft.Colors.ON_PRIMARY_CONTAINER), width=43, height=48,
                            left=x, top=y, alignment=ft.Alignment.CENTER,
                            bgcolor=ft.Colors.SURFACE_CONTAINER_LOWEST, border_radius=8,
                            border=ft.Border(**{side: ft.BorderSide(1.6, ft.Colors.ON_PRIMARY_CONTAINER)
                                                for side in ("left", "top", "right", "bottom")}), rotate=angle)
    return ft.Stack([
        cv.Canvas(shapes, width=300, height=172),
        ft.Container(cube_diagram(165), left=68, top=5),
        letter('C', 13, 53, -.16), letter('B', 241, 95, .15),
    ], width=300, height=172)


def home_icon(name):
    if name in ('trainer', 'edge_trainer'):
        return cube_diagram(44, focus='corner' if name == 'trainer' else 'edge')
    if name == 'schemes':
        return cv.Canvas([
            cv.Rect(2+14*x, 2+14*y, 11.6, 11.6, border_radius=2.5,
                    paint=ft.Paint(color=(ft.Colors.PRIMARY if x+y in (1, 3)
                                          else ft.Colors.TERTIARY if x == y == 1
                                          else ft.Colors.OUTLINE)))
            for x in range(3) for y in range(3)
        ], width=44, height=44)
    if name == 'pairs':
        return ft.Stack([
            ft.Container(ft.Text(letter, size=16, weight=ft.FontWeight.W_700, color=fg),
                         alignment=ft.Alignment.CENTER, bgcolor=bg, border_radius=5,
                         width=23, height=30, rotate=angle, top=y, left=x)
            for letter, x, y, angle, bg, fg in [
                ('A', 1, 4, -.12, ft.Colors.PRIMARY, ft.Colors.ON_PRIMARY),
                ('B', 20, 10, .12, ft.Colors.TERTIARY, ft.Colors.SURFACE_CONTAINER_LOWEST)]
        ], width=44, height=44)
    from ui.feature_icons import feature_icon
    return feature_icon(name, size=40)

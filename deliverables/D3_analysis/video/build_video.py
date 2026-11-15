import subprocess, sys, json
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1920, 1080, 30
SURF, INK, SEC, MUTED, GRID, CARD = (252, 252, 251), (11, 11, 11), (82, 81, 78), (138, 137, 131), (227, 226, 221), (244, 243, 239)
BLUE, ORANGE, WHITE = (42, 120, 214), (235, 104, 52), (255, 255, 255)
FIG = "/mnt/user-data/uploads/Capstone project/deliverables/D3_analysis/figures/"
MX = 120  # side margin


def F(weight, size):
    return ImageFont.truetype(f"/usr/share/fonts/opentype/inter/Inter-{weight}.otf", size)


def wrap(d, text, font, max_w):
    lines, cur = [], ""
    for word in text.split():
        t = (cur + " " + word).strip()
        if d.textlength(t, font=font) <= max_w:
            cur = t
        else:
            lines.append(cur); cur = word
    if cur:
        lines.append(cur)
    return lines


def text(d, x, y, s, font, fill=INK, max_w=1680, lh=1.3, anchor="la"):
    """Wrapped text; returns the y below the last line."""
    step = int(font.size * lh)
    for line in wrap(d, s, font, max_w):
        d.text((x, y), line, font=font, fill=fill, anchor=anchor)
        y += step
    return y


def bullet(d, x, y, s, max_w, num=None, size=40, gap=26):
    f = F("Regular", size)
    if num is None:
        r = max(7, size // 6)
        d.ellipse((x, y + size * 0.6 - r, x + 2 * r, y + size * 0.6 + r), fill=BLUE)
        tx = x + 2 * r + 30
    else:
        r = int(size * 0.75)
        oy = int(size * 0.6) - r
        d.ellipse((x, y + oy, x + 2 * r, y + oy + 2 * r), fill=BLUE)
        d.text((x + r, y + oy + r), str(num), font=F("SemiBold", int(size * 0.8)), fill=WHITE, anchor="mm")
        tx = x + 2 * r + 28
    return text(d, tx, y, s, f, INK, max_w - (tx - x)) + gap


def stat(d, x, y, big, label, w, color=INK, size=104):
    d.text((x, y), big, font=F("SemiBold", size), fill=color)
    return text(d, x, y + int(size * 1.18), label, F("Regular", 34 if size < 150 else 40), SEC, w)


def card(d, box, radius=18, fill=CARD, outline=None):
    d.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=2 if outline else 0)


def paste(img, path, box, pad=18, crop=None):
    """Picture fitted inside a white card."""
    d = ImageDraw.Draw(img)
    card(d, box, fill=WHITE, outline=GRID)
    p = Image.open(path).convert("RGB")
    from PIL import ImageChops
    bb = ImageChops.difference(p, Image.new("RGB", p.size, WHITE)).point(lambda v: 255 if v > 12 else 0).getbbox()
    if bb:
        p = p.crop((max(0, bb[0] - 12), max(0, bb[1] - 12), min(p.width, bb[2] + 12), min(p.height, bb[3] + 12)))
    if crop:
        w, h = p.size
        p = p.crop((int(crop[0] * w), int(crop[1] * h), int(crop[2] * w), int(crop[3] * h)))
    bw, bh = box[2] - box[0] - 2 * pad, box[3] - box[1] - 2 * pad
    k = min(bw / p.width, bh / p.height)
    p = p.resize((int(p.width * k), int(p.height * k)), Image.LANCZOS)
    img.paste(p, (box[0] + pad + (bw - p.width) // 2, box[1] + pad + (bh - p.height) // 2))


def note(d, s, y=968):
    text(d, MX, y, s, F("Regular", 28), SEC, 1680)


# ------------------------------------------------------------------ charts drawn by hand
FLIGHTS = [("30 de enero", 92.791, 97.046), ("26 de abril", 92.030, 98.535), ("30 de abril", 85.348, 95.388), ("21 de abril", 81.804, 94.591)]


def chart_calibration(img, box):
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = box
    lx = x0 + 300  # start of the scale
    gx = x1 - 250  # column of the gain
    X = lambda v: lx + (v - 75) / 25 * (gx - 110 - lx)
    # legend (two series: always present)
    d.ellipse((x0, y0 + 6, x0 + 26, y0 + 32), fill=MUTED); d.text((x0 + 40, y0 + 2), "Vuelo real", font=F("Regular", 30), fill=SEC)
    d.ellipse((x0 + 260, y0 + 6, x0 + 286, y0 + 32), fill=BLUE); d.text((x0 + 300, y0 + 2), "Con la regla de armado, misma mezcla de cajas", font=F("Regular", 30), fill=SEC)
    top, bottom = y0 + 80, y1 - 60
    for t in range(75, 101, 5):
        d.line((X(t), top, X(t), bottom), fill=SEC if t == 100 else GRID, width=3 if t == 100 else 2)
        d.text((X(t), bottom + 14), f"{t}%", font=F("Regular", 28), fill=SEC, anchor="ma")
    d.text((X(100), top - 14), "Meta", font=F("Regular", 28), fill=SEC, anchor="mb")
    d.text((gx, top - 14), "Diferencia", font=F("Regular", 28), fill=SEC, anchor="lb")
    step = (bottom - top) / len(FLIGHTS)
    for i, (label, real, heur) in enumerate(FLIGHTS):
        y = top + step * (i + 0.55)
        d.text((x0, y), label, font=F("Medium", 34), fill=INK, anchor="lm")
        d.line((X(real), y, X(heur), y), fill=MUTED, width=6)
        d.ellipse((X(real) - 15, y - 15, X(real) + 15, y + 15), fill=MUTED, outline=SURF, width=3)
        d.ellipse((X(heur) - 18, y - 18, X(heur) + 18, y + 18), fill=BLUE, outline=SURF, width=3)
        d.text((X(real), y - 30), f"{real:.1f}%", font=F("Regular", 30), fill=SEC, anchor="mb")
        d.text((X(heur), y - 30), f"{heur:.1f}%", font=F("SemiBold", 32), fill=INK, anchor="mb")
        d.text((gx, y), f"+{heur - real:.1f} puntos", font=F("SemiBold", 34), fill=INK, anchor="lm")


BARS = [("Solo flor", [("flor", 98.19)]), ("5% de arándano", [("excl", 89.84), ("mixto", 96.62)]), ("10% de arándano", [("excl", 83.10), ("mixto", 95.10)])]
COL = {"flor": MUTED, "excl": ORANGE, "mixto": BLUE}


def chart_scenarios(img, box):
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = box
    items = [("flor", "Solo flor"), ("excl", "Exclusivo: cada pallet lleva un solo producto"), ("mixto", "Mixto: arándano al centro, flor alrededor")]
    x = x0
    for key, label in items:
        d.rounded_rectangle((x, y0 + 4, x + 28, y0 + 32), radius=6, fill=COL[key])
        d.text((x + 42, y0 + 2), label, font=F("Regular", 30), fill=SEC)
        x += 42 + d.textlength(label, font=F("Regular", 30)) + 50
    top, base, left = y0 + 110, y1 - 70, x0 + 90
    Y = lambda v: base - v / 100 * (base - top)
    for t in (0, 25, 50, 75, 100):
        d.line((left, Y(t), x1, Y(t)), fill=SEC if t == 0 else GRID, width=2)
        d.text((left - 14, Y(t)), f"{t}%", font=F("Regular", 28), fill=SEC, anchor="rm")
    band, bw, gap = (x1 - left) / len(BARS), 150, 6
    for g, (label, bars) in enumerate(BARS):
        cx = left + band * (g + 0.5)
        total = len(bars) * bw + (len(bars) - 1) * gap
        for k, (key, v) in enumerate(bars):
            bx = cx - total / 2 + k * (bw + gap)
            d.rounded_rectangle((bx, Y(v), bx + bw, base + 12), radius=10, fill=COL[key])
            d.rectangle((bx, base, bx + bw, base + 14), fill=SURF)  # square end on the baseline
            d.text((bx + bw / 2, Y(v) - 12), f"{v:.1f}%", font=F("SemiBold", 34), fill=INK, anchor="mb")
        d.line((left, base, x1, base), fill=SEC, width=2)
        d.text((cx, base + 20), label, font=F("Medium", 32), fill=INK, anchor="ma")


# ------------------------------------------------------------------ scenes
SCENES = []


def scene(kicker, title, builds, durs, title_size=62):
    SCENES.append(dict(kicker=kicker, title=title, builds=builds, durs=durs, title_size=title_size))


def base_frame(sc, idx, n):
    img = Image.new("RGB", (W, H), SURF)
    d = ImageDraw.Draw(img)
    if sc["kicker"]:
        d.text((MX, 84), sc["kicker"].upper(), font=F("SemiBold", 26), fill=BLUE)
    y = text(d, MX, 132, sc["title"], F("SemiBold", sc["title_size"]), INK, 1680, 1.18) if sc["title"] else 132
    sc["y"] = y + 40
    d.rectangle((0, H - 10, W, H), fill=GRID)
    d.rectangle((0, H - 10, int(W * (idx + 1) / n), H), fill=BLUE)
    d.text((MX, H - 54), "Resultados preliminares · Proyecto capstone MIT GCLOG", font=F("Regular", 22), fill=MUTED)
    d.text((W - MX, H - 54), f"{idx + 1} / {n}", font=F("Regular", 22), fill=MUTED, anchor="ra")
    return img


# 1 ----------------------------------------------------------------
def s1(img, sc):
    d = ImageDraw.Draw(img)
    d.rectangle((MX, 330, MX + 120, 338), fill=BLUE)
    y = text(d, MX, 380, "Paletizado de carga aérea", F("SemiBold", 88), INK, 1680, 1.15)
    y = text(d, MX, y, "Bogotá a Miami", F("SemiBold", 88), INK, 1680, 1.15)
    y = text(d, MX, y + 24, "Primeros resultados de una regla para armar los pallets", F("Regular", 44), SEC, 1500)
    text(d, MX, 860, "Equipo: P. Albo, A. Cano y M. Gianni  ·  Noviembre de 2026", F("Regular", 30), SEC)
scene("", "", [s1], [9])

# 2 ----------------------------------------------------------------
def s2a(img, sc):
    d = ImageDraw.Draw(img)
    sc["y2"] = text(d, MX, sc["y"], "En un vuelo chárter el avión se paga a un costo fijo. Cada caja de más que entra baja el costo por caja.", F("Regular", 40), SEC, 1500) + 50
def s2b(img, sc):
    d = ImageDraw.Draw(img)
    d.text((MX, sc["y2"]), "Qué hicimos", font=F("SemiBold", 34), fill=INK)
    for i, s in enumerate(["Una regla simple para armar cada pallet", "Una prueba con cuatro vuelos reales de 2026", "Escenarios con arándano en el mismo vuelo"]):
        box = (MX + i * 570, sc["y2"] + 70, MX + i * 570 + 540, sc["y2"] + 330)
        card(d, box)
        d.text((box[0] + 36, box[1] + 30), str(i + 1), font=F("SemiBold", 64), fill=BLUE)
        text(d, box[0] + 36, box[1] + 124, s, F("Medium", 38), INK, 470)
scene("La pregunta", "¿Cuánto más producto cabe en el mismo avión?", [s2a, s2b], [8, 12])

# 3 ----------------------------------------------------------------
B3 = ["Entre 36 y 40 poscosechas envían uno o dos camiones por día al aeropuerto.",
      "Las cajas llegan mezcladas, sin orden por tamaño y sin espacio para ordenarlas.",
      "El handler arma los pallets a medida que recibe la carga, según su experiencia.",
      "La mayoría de los despachos vuela en Boeing 767."]
def mk3(i):
    def f(img, sc):
        d = ImageDraw.Draw(img)
        sc["yb"] = bullet(d, MX, sc.get("yb", sc["y"] + 30), B3[i], 1640, size=48, gap=44)
        if i == len(B3) - 1:
            note(d, "Fuente: reunión con planeación y empaque, octubre de 2026. Si algo no es así, por favor corríjannos.")
    return f
scene("La operación de hoy", "Lo que entendimos de su operación", [mk3(i) for i in range(4)], [6, 6, 6, 7])

# 4 ----------------------------------------------------------------
def s4a(img, sc):
    paste(img, FIG + "fig_cross_section.png", (1010, sc["y"] - 10, 1800, 990))
    d = ImageDraw.Draw(img)
    sc["yb"] = bullet(d, MX, sc["y"] + 20, "El fuselaje es curvo: cerca de la pared del avión se puede apilar menos alto.", 840, size=44, gap=40)
def s4b(img, sc):
    d = ImageDraw.Draw(img)
    y = bullet(d, MX, sc["yb"], "Su archivo de capacidad del 767 describe ese espacio en cuatro escalones.", 840, size=44, gap=40)
    bullet(d, MX, y, "Trabajamos con las 22 posiciones de la cubierta principal, las que tienen esa forma definida.", 840, size=44, gap=40)
scene("El espacio disponible", "El espacio de un pallet no es una caja rectangular", [s4a, s4b], [9, 12])

# 5 ----------------------------------------------------------------
B5 = ["Ordenar las cajas de la más grande a la más chica.", "Apilar cajas iguales en columnas, hasta donde el contorno lo permite.",
      "Completar arriba con cajas más chicas.", "Centrar la carga sobre la base del pallet."]
def mk5(i):
    def f(img, sc):
        if i == 0:
            paste(img, FIG + "fig_contour_flowers_only_3d_es.png", (1060, sc["y"] - 10, 1800, 930))
        d = ImageDraw.Draw(img)
        sc["yb"] = bullet(d, MX, sc.get("yb", sc["y"] + 24), B5[i], 880, num=i + 1, size=44, gap=46)
        if i == len(B5) - 1:
            note(d, "La regla arma las 22 posiciones de un avión en menos de un segundo.")
    return f
scene("La propuesta", "Una regla de armado en cuatro pasos", [mk5(i) for i in range(4)], [7, 7, 6, 7])

# 6 ----------------------------------------------------------------
def s6a(img, sc):
    paste(img, FIG + "fig_contour_flowers_only_top_es.png", (1060, sc["y"] - 10, 1800, 900))
    d = ImageDraw.Draw(img)
    sc["y2"] = stat(d, MX, sc["y"], "117 + 6", "cajas full y cajas media en un pallet", 800)
    text(d, 1060, 915, "Vista desde arriba: cajas por columna", F("Regular", 26), SEC, 740)
def s6b(img, sc):
    d = ImageDraw.Draw(img)
    y = stat(d, MX, sc["y2"] + 36, "93%", "del volumen disponible en la posición", 380, size=88)
    stat(d, MX + 440, sc["y2"] + 36, "2,100 kg", "facturables, contra la meta de 2,082 kg de su archivo de capacidad", 440, size=88)
    note(d, "Con las medidas de caja que supusimos: las reales todavía no las tenemos.")
scene("La propuesta", "Un pallet armado con la regla", [s6a, s6b], [8, 10])

# 7 ----------------------------------------------------------------
def s7a(img, sc):
    d = ImageDraw.Draw(img)
    y = bullet(d, MX, sc["y"] + 20, "Tomamos cuatro vuelos de enero a abril de 2026: dos de temporada alta y dos más vacíos.", 1640, size=46, gap=36)
    sc["yb"] = bullet(d, MX, y, "Le dimos a la regla la misma carga que voló cada uno.", 1640, size=46, gap=36)
def s7b(img, sc):
    d = ImageDraw.Draw(img)
    for i, (q, s) in enumerate([("¿Cabe lo que voló?", "La regla recibe solo las cajas reales y tiene que cargarlas todas."),
                                ("¿Cuánto más cabía?", "La regla recibe además cajas extra de la misma mezcla, que son opcionales.")]):
        box = (MX + i * 860, sc["yb"] + 30, MX + i * 860 + 820, sc["yb"] + 370)
        card(d, box)
        d.text((box[0] + 44, box[1] + 44), q, font=F("SemiBold", 56), fill=INK)
        text(d, box[0] + 44, box[1] + 144, s, F("Regular", 38), SEC, 730)
scene("La prueba", "Probamos la regla contra vuelos que de verdad salieron", [s7a, s7b], [9, 11])

# 8 ----------------------------------------------------------------
def s8a(img, sc):
    d = ImageDraw.Draw(img)
    stat(d, MX, sc["y"] + 90, "100%", "de las cajas reales cargadas, en los cuatro vuelos", 600, size=190)
def s8b(img, sc):
    d = ImageDraw.Draw(img)
    stat(d, MX + 760, sc["y"] + 90, "19 a 21", "de las 22 posiciones usadas, sin llegar al límite de peso", 800, size=190)
    note(d, "Un pallet completo de la regla lleva entre 99% y 102% de la meta por posición de su archivo de capacidad.", 900)
scene("Resultado 1", "Lo que voló, cabe", [s8a, s8b], [7, 10])

# 9 ----------------------------------------------------------------
def s9a(img, sc):
    d = ImageDraw.Draw(img)
    y = text(d, MX, sc["y"] - 16, "Carga del avión como porcentaje de su meta de peso facturable, con la misma mezcla de cajas de cada vuelo", F("Regular", 32), SEC)
    chart_calibration(img, (MX, y + 26, 1800, 900))
def s9b(img, sc):
    note(ImageDraw.Draw(img), "En los cuatro vuelos, lo que frenó a la regla fue el espacio y no el peso.", 925)
scene("Resultado 2", "Cabían entre 4 y 13 puntos más de carga facturable", [s9a, s9b], [16, 10])

# 10 ---------------------------------------------------------------
B10 = ["Las medidas de las cajas son supuestas, y apilan sin dejar huecos.",
       "La regla siempre tiene a mano la caja que conviene. En el aeropuerto se arma con lo que llega.",
       "No sabemos qué avión voló cada vuelo: asumimos un 767."]
def mk10(i):
    def f(img, sc):
        d = ImageDraw.Draw(img)
        sc["yb"] = bullet(d, MX, sc.get("yb", sc["y"] + 40), B10[i], 1640, size=52, gap=56)
    return f
scene("Cómo leerlo", "Ese número es un techo, no una promesa", [mk10(i) for i in range(3)], [7, 8, 7])

# 11 ---------------------------------------------------------------
def s11a(img, sc):
    d = ImageDraw.Draw(img)
    sc["y2"] = text(d, MX, sc["y"] - 10, "Hasta 5% de la carga del vuelo, según lo que nos indicaron. Comparamos dos formas de armarlo.", F("Regular", 38), SEC, 1680) + 26
def s11b(img, sc):
    d = ImageDraw.Draw(img)
    for i, (path, name, s) in enumerate([("fig_contour_exclusive_3d_es.png", "Exclusivo", "Pallets que llevan solo arándano"),
                                         ("fig_contour_mixed_3d_es.png", "Mixto", "Tarimas de arándano al centro y flor alrededor")]):
        x = MX + i * 860
        paste(img, FIG + path, (x, sc["y2"], x + 820, sc["y2"] + 430))
        d.text((x, sc["y2"] + 446), name, font=F("SemiBold", 40), fill=INK)
        d.text((x + d.textlength(name + "  ", font=F("SemiBold", 40)), sc["y2"] + 452), s, font=F("Regular", 32), fill=SEC)
scene("Arándano", "¿Y si en el mismo vuelo viaja arándano?", [s11a, s11b], [7, 11])

# 12 ---------------------------------------------------------------
def s12a(img, sc):
    d = ImageDraw.Draw(img)
    y = text(d, MX, sc["y"] - 16, "Carga de la cubierta principal como porcentaje de su meta de peso facturable", F("Regular", 32), SEC)
    chart_scenarios(img, (MX, y + 26, 1800, 900))
def s12b(img, sc):
    note(ImageDraw.Draw(img), "Con 5% de arándano, el modo mixto lleva 177.5 cajas full equivalentes de flor más que el exclusivo.", 925)
scene("Resultado 3", "Con arándano, mezclar rinde más que separar", [s12a, s12b], [16, 10])

# 13 ---------------------------------------------------------------
B13 = ["En el 767, con estas cajas, el peso y el espacio se acaban casi juntos.",
       "Cada kilo de arándano reemplaza un kilo de flor, y la flor factura más por cada kilo real.",
       "Un pallet que lleva solo arándano viaja con cerca de tres cuartos de su volumen vacío."]
def mk13(i):
    def f(img, sc):
        d = ImageDraw.Draw(img)
        sc["yb"] = bullet(d, MX, sc.get("yb", sc["y"] + 40), B13[i], 1640, size=52, gap=56)
    return f
scene("Arándano", "Por qué pasa", [mk13(i) for i in range(3)], [7, 8, 7])

# 14 ---------------------------------------------------------------
B14 = ["Hay espacio aprovechable si el pallet se arma con un orden.",
       "Si vuela arándano, conviene que comparta pallet con la flor: dos tarimas por pallet.",
       "En el 767 queda poco peso libre para sumar arándano sin bajar flor."]
def mk14(i):
    def f(img, sc):
        d = ImageDraw.Draw(img)
        sc["yb"] = bullet(d, MX, sc.get("yb", sc["y"] + 40), B14[i], 1640, num=i + 1, size=52, gap=64)
    return f
scene("En resumen", "Qué significa para Elite", [mk14(i) for i in range(3)], [8, 9, 9])

# 15 ---------------------------------------------------------------
B15 = ["Las medidas reales de las cajas. Quince referencias cubren 86% de la producción.",
       "Qué avión voló cada vuelo de la muestra.",
       "El peso máximo de carga con que planifican el 767.",
       "La base de la tarima de arándano.",
       "Hacia qué lado se angosta el contorno de la posición."]
def mk15(i):
    def f(img, sc):
        d = ImageDraw.Draw(img)
        sc["yb"] = bullet(d, MX, sc.get("yb", sc["y"] + 30), B15[i], 1640, size=46, gap=40)
    return f
scene("Para seguir", "Lo que necesitamos de ustedes", [mk15(i) for i in range(5)], [6, 5, 5, 5, 6])

# 16 ---------------------------------------------------------------
B16 = ["Recalcular todo con las medidas reales de las cajas.", "Etapa 2: decidir la posición de cada pallet dentro del avión.",
       "Entregar una herramienta de apoyo para planificar la carga."]
def s16a(img, sc):
    d = ImageDraw.Draw(img)
    y = sc["y"] + 30
    for s in B16:
        y = bullet(d, MX, y, s, 1640, size=48, gap=44)
    sc["yb"] = y
def s16b(img, sc):
    d = ImageDraw.Draw(img)
    d.text((MX, sc["yb"] + 60), "Gracias.", font=F("SemiBold", 84), fill=INK)
scene("Para seguir", "Próximos pasos", [s16a, s16b], [10, 6])


def render_scenes():
    out = []
    n = len(SCENES)
    for idx, sc in enumerate(SCENES):
        img = base_frame(sc, idx, n)
        frames = []
        for b in sc["builds"]:
            img = img.copy()
            b(img, sc)
            frames.append(img)
        out.append((frames, sc["durs"]))
    return out


if __name__ == "__main__":
    scenes = render_scenes()
    total = sum(sum(d) for _, d in scenes)
    print("scenes", len(scenes), "seconds", total)
    if len(sys.argv) > 1 and sys.argv[1] == "preview":
        for i, (frames, _) in enumerate(scenes):
            frames[-1].save(f"/home/claude/video/prev_{i + 1:02d}.png")
        sys.exit()
    out = sys.argv[1] if len(sys.argv) > 1 else "/mnt/user-data/outputs/video.mp4"
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=44100", "-shortest",
           "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "64k", "-movflags", "+faststart", out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    prev, count, marks, t = None, 0, [], 0.0
    for si, (frames, durs) in enumerate(scenes):
        marks.append((si + 1, round(t, 1)))
        for bi, (img, dur) in enumerate(zip(frames, durs)):
            fade = int(FPS * (0.45 if bi == 0 else 0.25)) if prev is not None else 0
            for k in range(1, fade + 1):
                p.stdin.write(Image.blend(prev, img, k / (fade + 1)).tobytes())
            raw = img.tobytes()
            hold = int(dur * FPS) - fade
            for _ in range(hold):
                p.stdin.write(raw)
            count += fade + hold
            t += dur
            prev = img
    p.stdin.close()
    p.wait()
    json.dump(marks, open("/home/claude/video/marks.json", "w"))
    print("frames", count, "seconds", count / FPS, "->", out, "rc", p.returncode)

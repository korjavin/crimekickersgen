"""Loose props for Seven. Origins at ground contact, front -Y."""

from math import sin, tau

from four_kitchen import V, box, egg, group, key


def chip(amber=True):
    def package():
        metal = "#ffbf5d" if amber else "#94a1ba"
        box(0, 0, 0.011, 0.132, 0.132, 0.018, "#88441e" if amber else "#353b51", 0.0006)
        for s in (-1, 1):
            for j in range(-4, 5):
                box(0.014 * j, s * 0.071, 0.005, 0.006, 0.018, 0.010, metal, 0)
                box(s * 0.071, 0.014 * j, 0.005, 0.018, 0.006, 0.010, metal, 0)
        box(0, 0, 0.0205, 0.106, 0.106, 0.001, metal, 0)
        box(0, 0, 0.0215, 0.093, 0.093, 0.001, "*#ff9619" if amber else "#637387", 0)
        if amber:
            box(0, 0, 0.0221, 0.047, 0.047, 0.0002, "*#ffed93", 0)
            for s in (-1, 1):
                for i in range(-2, 3):
                    box(
                        0.009 * i,
                        0.033 * s,
                        0.0221,
                        0.002,
                        0.018,
                        0.0002,
                        "*#ffdc65",
                        0,
                    )
                    box(
                        0.033 * s,
                        0.009 * i,
                        0.0221,
                        0.018,
                        0.002,
                        0.0002,
                        "*#ffdc65",
                        0,
                    )
        egg((-0.057, -0.057, 0.020), (0.004, 0.004, 0.001), "*#fff3bb", 0)

    return group("memory" if amber else "blank", package)


def spider(size=0.055):
    def build():
        egg((0, 0.086, 0.173), (0.148, 0.191, 0.137), "#1a1725", 0)
        egg((0, -0.116, 0.153), (0.108, 0.113, 0.09), "#363242", 0)
        for s in (-1, 1):
            egg((s * 0.047, -0.21, 0.17), (0.024, 0.023, 0.024), "*#ff4c31", 0)
            for j, y in enumerate((-0.38, -0.137, 0.137, 0.38)):

                def leg(s=s, j=j, y=y):
                    a, b, c = (
                        V((0, 0, 0)),
                        V((s * 0.233, 0.41 * y, 0.108)),
                        V((s * (0.30 if j in (0, 3) else 0.42), 0.63 * y, -0.153)),
                    )
                    for p, q, r in [(a, b, 0.027), (b, c, 0.021)]:
                        v = q - p
                        o = egg((0, 0, 0), (r, r, v.length * 0.53), "#211f2d", 0)
                        o.location = (p + q) * 0.5
                        o.rotation_euler = v.to_track_quat("Z", "Y").to_euler()
                    egg(b, (0.038,) * 3, "#ab864f", 0)

                foot = group("leg", leg, (s * 0.08, 0.37 * y, 0.153))
                foot["step"] = s * (-1) ** j

    root = group("micro-spider", build)
    root.scale = (size,) * 3
    return root


def crawl(obj, f, phase):
    for leg in obj.children:
        if "step" in leg:
            wave = leg["step"] * sin(tau * phase)
            side = 1 if leg.location.x > 0 else -1
            key(
                leg,
                f,
                rotation_euler=(
                    0,
                    -side * 0.19 * max(0, wave),
                    side * 0.27 * leg["step"] * sin(tau * (phase + 0.25)),
                ),
            )

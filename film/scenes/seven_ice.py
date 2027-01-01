"""The same block of river-blue ice travels with both boots across the cut."""

from math import cos, sin, tau

from four_kitchen import V, group, key, kit, mat, phoboman


def prism(rings):
    """Separate cel colours on the cut faces keep the silhouette clear against snow."""
    colour = ("*#5cabdb", "*#8dddf4", "*#baf3ff", "*#f0ffff", "*#70c6ee")
    obj = kit.mesh("ice.facet", kit.rings(rings), mat(colour[0]), False)
    for c in colour[1:]:
        obj.data.materials.append(mat(c))
    count = len(rings[0])
    for i, face in enumerate(obj.data.polygons):
        band, side = divmod(i, count)
        face.material_index = (
            (1, 4, 0, 1, 4, 1, 0, 2)[side % 8]
            if not band
            else (3 if band >= len(rings) - 2 else (1, 4, 2, 1, 0, 1, 2, 4)[side % 8])
        )


def block():
    # A single broad base beneath both boots, with separate growing crystals above.
    prism(
        [
            [
                (x * w, y * d - 0.017, z)
                for x, y in (
                    (-0.8, -1),
                    (0.8, -1),
                    (1, -0.65),
                    (1, 0.67),
                    (0.74, 1),
                    (-0.74, 1),
                    (-1, 0.67),
                    (-1, -0.65),
                )
            ]
            for w, d, z in (
                (0.332, 0.215, 0.002),
                (0.35, 0.225, 0.045),
                (0.323, 0.206, 0.168),
                (0.276, 0.155, 0.205),
            )
        ]
    )
    for x, y, height, lean, radius in (
        (-0.27, -0.04, 0.328, -0.09, 0.073),
        (-0.18, -0.108, 0.37, -0.038, 0.093),
        (-0.096, -0.10, 0.287, -0.02, 0.073),
        (0.008, -0.102, 0.33, 0.027, 0.087),
        (0.134, -0.092, 0.268, 0.013, 0.081),
        (0.21, -0.101, 0.378, 0.044, 0.081),
        (0.285, 0.012, 0.264, 0.104, 0.065),
        (0.176, 0.092, 0.305, 0.046, 0.098),
        (-0.155, 0.079, 0.316, -0.061, 0.109),
    ):
        prism(
            [
                [
                    (
                        x + lean * t + cos(a * tau / 6) * radius * size,
                        y + sin(a * tau / 6) * radius * size,
                        0.108 + t * (height - 0.108),
                    )
                    for a in range(6)
                ]
                for t, size in ((0, 1), (0.72, 0.71), (1, 0.05))
            ]
        )


def lock(pho, f, M, W, frozen):
    if not hasattr(pho, "boot_ice"):
        pho.boot_ice = group("ice.lock", block)
    feet = sum((M["foot." + side].translation for side in ("R", "L")), V((0, 0, 0))) / 2
    # Stay on the street until the scout lifts the rigid pair of feet together.
    anchor = V((feet.x, feet.y - 0.038, max(0, feet.z - phoboman.Z(1040) - 0.015)))
    key(
        pho.boot_ice,
        f,
        location=W @ anchor,
        rotation_euler=W.to_quaternion().to_euler(),
        scale=(0.001 + frozen, 0.001 + frozen, 0.001 + frozen**1.5),
    )

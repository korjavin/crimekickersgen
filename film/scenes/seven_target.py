"""Replacement chip's target display, mapped onto the original curved scanner."""

import base64
import subprocess
from pathlib import Path

import bpy

import kit


def install(r, out):
    folder = Path(out)
    face = folder.parent / "again/f_0038.png"
    data = subprocess.check_output(
        [
            "magick",
            str(face),
            "-crop",
            "1060x850+470+0",
            "+repage",
            "-resize",
            "280x220",
            "png:-",
        ]
    )
    photo = base64.b64encode(data).decode()
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="2700" height="180">
    <rect width="2700" height="180" fill="#b10720"/>
    <rect y="10" width="2700" height="160" fill="#330918"/>
    <image x="950" y="12" width="200" height="156" xlink:href="data:image/png;base64,{photo}"/>
    <path d="M985 18h-40v40 M1115 18h40v40 M985 162h-40v-40 M1115 162h40v-40" fill="none" stroke="#fff4e6" stroke-width="8"/>
    <text x="1195" y="70" font-family="Helvetica" font-weight="bold" font-size="54" letter-spacing="9" fill="#ff4652">SEARCHING</text>
    <text x="1190" y="144" font-family="Helvetica" font-weight="bold" font-size="79" fill="#fff3dc">PHO-BOMAN</text>
    <path d="M800 40l55 50-55 50 M860 40l55 50-55 50 M1900 40l-55 50 55 50 M1840 40l-55 50 55 50" fill="none" stroke="#ff3841" stroke-width="16"/>
    </svg>"""
    path = folder / "target.png"
    subprocess.run(["rsvg-convert", "-o", str(path)], input=svg.encode(), check=True)
    obj = r.scan
    uv = obj.data.uv_layers.new(name="target")
    for loop in obj.data.loops:
        i, j = divmod(loop.vertex_index, 5)
        uv.data[loop.index].uv = (i / 128, 1 - j / 4)
    mat = kit.flat("pursuit", (1, 0, 0), True)
    nodes = mat.node_tree.nodes
    pic = nodes.new("ShaderNodeTexImage")
    pic.image = bpy.data.images.load(str(path))
    mat.node_tree.links.new(pic.outputs[0], nodes.get("Emission").inputs[0])
    obj.data.materials[0] = mat

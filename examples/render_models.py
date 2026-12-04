"""Render tecnico de STLs em milimetros, numa instancia Blender background nova.

blender --background --factory-startup --disable-autoexec --python-exit-code 1
        --python render_models.py -- --output <pasta-nova> <arquivos.stl...>
"""
import argparse
import json
import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True)
    parser.add_argument('models', nargs='+')
    args = parser.parse_args(sys.argv[sys.argv.index('--') + 1:])
    output = Path(args.output)
    if not output.is_absolute():
        raise ValueError('Saida deve ser uma pasta absoluta nova.')
    inputs = [Path(p).resolve(strict=True) for p in args.models]
    output.mkdir(parents=True, exist_ok=False)
    # Seguro somente nesta instancia background com --factory-startup.
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    scene = bpy.context.scene
    scene.unit_settings.system = 'METRIC'
    scene.unit_settings.scale_length = .001
    models = []
    colors = [(.035, .48, .50, 1), (.97, .46, .12, 1), (.27, .35, .49, 1)]
    for i, source in enumerate(inputs):
        bpy.ops.wm.stl_import(filepath=str(source), global_scale=1)
        obj = bpy.context.object
        obj.name = source.stem
        material = bpy.data.materials.new('Technical_' + str(i))
        material.diffuse_color = colors[i % len(colors)]
        material.use_nodes = True
        material.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value = colors[i % len(colors)]
        obj.data.materials.append(material)
        models.append(obj)
    corners = [obj.matrix_world @ Vector(corner) for obj in models for corner in obj.bound_box]
    low = Vector(tuple(min(p[i] for p in corners) for i in range(3)))
    high = Vector(tuple(max(p[i] for p in corners) for i in range(3)))
    center = (low + high) / 2
    size = max(high - low)
    if size <= 0 or not math.isfinite(size):
        raise ValueError('Envelope de geometria invalido.')
    bpy.ops.object.camera_add(location=center + Vector((1.1, -1.5, 1.2)) * size)
    camera = bpy.context.object
    camera.rotation_euler = (center-camera.location).to_track_quat('-Z', 'Y').to_euler()
    camera.data.type = 'ORTHO'
    camera.data.ortho_scale = size * 1.65
    camera.data.clip_end = size * 20
    scene.camera = camera
    for location, energy, radius in [((1, -1, 2), 900, 2), ((-1, .5, 1), 550, 1.5)]:
        bpy.ops.object.light_add(type='AREA', location=center + Vector(location)*size)
        light = bpy.context.object
        light.data.energy = energy * size**2 / 10
        light.data.shape = 'DISK'
        light.data.size = size * radius
        light.rotation_euler = (center-light.location).to_track_quat('-Z', 'Y').to_euler()
    scene.world.color = (.22, .22, .22)
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = 32
    scene.render.resolution_x = 1400
    scene.render.resolution_y = 1000
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'
    scene.render.filepath = str(output / 'technical.png')
    scene.render.film_transparent = False
    measurements = {'blender': bpy.app.version_string, 'stl_assumed_unit': 'mm',
                    'envelope_mm': list(high-low), 'inputs': [p.name for p in inputs],
                    'objects': [{'name': o.name, 'dimensions_mm': list(o.dimensions)} for o in models],
                    'limitation': 'Render e envelope; nao testa vedacao, resistencia ou interferencia.'}
    (output / 'dimensions.json').write_text(json.dumps(measurements, indent=2), encoding='utf-8')
    bpy.ops.wm.save_as_mainfile(filepath=str(output / 'technical.blend'), check_existing=True)
    bpy.ops.render.render(write_still=True)


if __name__ == '__main__':
    main()

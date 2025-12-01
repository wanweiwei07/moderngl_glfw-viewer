if __name__ == '__main__':
    import trimesh as trm
    import mglfw.world as wd
    import mglfw.model as mdl
    import mglfw.geometry as geo
    import mglfw.scene as scn
    import mglfw.constant as const

    mesh = trm.load_mesh("bunnysim.stl")
    model = mdl.Model(geo.Geometry(verts=mesh.vertices,
                                   faces=mesh.faces,
                                   rgbs=const.BasicColor.GREEN))
    scene = scn.Scene()
    scene.add(model)
    base = wd.World()
    base.set_scene(scene)
    base.run()

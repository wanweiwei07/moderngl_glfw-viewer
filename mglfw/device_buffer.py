import numpy as np
import moderngl as mgl


class DeviceBuffer:
    def __init__(self, ctx, shader, geometry):
        self._ctx = ctx
        self._shader = shader
        self.geom = geometry
        self.vao = 0
        self.vbo = 0
        self.count = 0
        if self.geom.faces is None:
            self.mode = mgl.POINTS
        else:
            self.mode = mgl.TRIANGLES
        self._build()

    def draw(self):
        self.vao.render(mode=self.mode)

    # def update_vertices(self, verts):
    #     gl.glBindBuffer(gl.GL_ARRAY_BUFFER, self.vbo)
    #     gl.glBufferSubData(gl.GL_ARRAY_BUFFER, 0, verts.nbytes, verts)

    def _build(self):
        o_verts = self.geom.verts
        if self.geom.faces is None:
            verts = o_verts
        else:
            verts = o_verts[self.geom.faces].reshape(-1, 3)
        self.count = len(verts)
        # normals (flat shading: use face normals)
        if self.geom.faces is None:
            normals = np.zeros_like(verts)
        else:
            if self.geom.face_normals is not None:
                normals = np.repeat(self.geom.face_normals, 3, axis=0)
            else:
                raise Exception('No face normals')
        # color
        if self.geom.rgbs.ndim == 1:
            rgbs = np.tile(self.geom.rgbs, (self.count, 1))
        else:
            if self.geom.faces is None:
                rgbs = self.geom.rgbs
            else:
                rgbs = self.geom.rgbs[self.geom.faces].reshape(-1, 3)
        array = np.hstack([verts, normals, rgbs]).astype(np.float32)
        # create VBO
        self.vbo = self._ctx.buffer(array.tobytes())
        print(self._shader.program)
        self.vao = self._ctx.vertex_array(self._shader.program,
                                          [(self.vbo, '3f 3f 3f', 'a_pos', 'a_normal', 'a_color')])

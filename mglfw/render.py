import moderngl as mgl
import mglfw.device_buffer as db
import mglfw.shader as sd


class Render:
    def __init__(self, gl_version, camera, bg_color):
        self._ctx = self._create_gl_context(gl_version, bg_color)
        self.camera = camera
        self._shader = sd.Shader(self._ctx, sd.x_vert, sd.x_frag)
        self._shader.use()

    def set_shader(self, shader):
        self._shader = shader
        self._shader.use()

    def set_viewport(self, viewport):
        self._ctx.viewport = viewport
        self.camera.update_proj(viewport[2]-viewport[0], viewport[3]-viewport[1])

    def draw_model(self, model):
        self._set_uniforms(model)
        if model.geometry_buffer is None:
            model.geometry_buffer = db.DeviceBuffer(self._ctx, self._shader, model.geometry)
        model.geometry_buffer.draw()

    def show(self, scene):
        for model in scene:
            self.draw_model(model)

    def _create_gl_context(self, gl_version, bg_color):
        ctx = mgl.create_context(require=gl_version[0] * 100 + gl_version[1] * 10)
        ctx.clear(*bg_color)
        ctx.enable(mgl.DEPTH_TEST)
        ctx.depth_func = '<' # GL_LESS
        ctx.enable(mgl.CULL_FACE)
        ctx.front_face = 'ccw'  # GL_CCW
        ctx.cull_face = 'back'  # GL_BACK
        ctx.enable(mgl.BLEND)
        ctx.blend_func = (mgl.SRC_ALPHA, mgl.ONE_MINUS_SRC_ALPHA)
        ctx.program_point_size = True
        return ctx

    def _set_uniforms(self, model):
        mvp_mat = self.camera.vp_mat @ model.wd_tfmat
        self._shader.program['u_mvp'] = mvp_mat.T.flatten()
        self._shader.program['u_model'] = model.wd_tfmat.T.flatten()
        self._shader.program['u_point_size'] = 1.0
        self._shader.program['u_view_pos'] = self.camera.pos
        self._shader.program['u_alpha'] = model.geometry.alpha

    @property
    def ctx(self):
        return self._ctx
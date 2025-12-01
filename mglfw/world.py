import time
import glfw
from wrs import render as rd
from wrs import camera as cam
from wrs import robot_math as rm
import wrs.render as wrd

class World:
    def __init__(self,
                 cam_pos=(.1, .1, .1),
                 cam_lookat_pos=(0, 0, 0),
                 width=1920,
                 height=1080,
                 bg_color=(1.0, 1.0, 1.0, 1.0),
                 title="WRS World"):
        self._gl_version = (3, 3)
        self._bg_color = bg_color
        self._width = width
        self._height = height
        self._glfw_setup(gl_version=self._gl_version)
        self._window = self._window_setup()
        self._buffer_width, self._buffer_height = glfw.get_framebuffer_size(self._window)
        glfw.make_context_current(self._window)
        self.camera = cam.Camera(pos=cam_pos, look_at=cam_lookat_pos, aspect=width / height)
        self.render = wrd.Render(self._gl_version, self.camera, self._bg_color)
        self.scene = None
        self._scheduled = []
        self.schedule_interval(self.camera.rotate_around_lookat, interval=1 / 30.0)

    def set_scene(self, scene):
        self.scene = scene

    def on_draw(self):
        if self.scene is not None:
            self.render.show(self.scene)

    def schedule_interval(self, function, interval=1 / 30.0):
        next_time = time.time() + interval
        self._scheduled.append([function, interval, next_time])

    def run(self):
        while not glfw.window_should_close(self._window):
            glfw.poll_events()
            # Clear screen (color + depth)
            self.render.ctx.clear(*self._bg_color)
            self._update_scheduled()
            # User-defined draw function
            self.on_draw()
            # Swap buffers (present frame)
            glfw.swap_buffers(self._window)
        glfw.terminate()

    def _update_scheduled(self):
        now = time.time()
        for item in self._scheduled:
            func, interval, next_time = item
            if now >= next_time:
                func()  # call user function
                item[2] = now + interval

    def _on_key(self, window, key, scancode, action, mods):
        pass

    def _on_mouse_motion(self, window, xpos, ypos):
        pass

    def _on_mouse_button(self, window, button, action, mods):
        pass

    def _on_mouse_scroll(self, window, xoffset, yoffset):
        pass

    def _on_resize(self, window, width, height):
        self._width = width
        self._height = height
        self._buffer_width, self._buffer_height = glfw.get_framebuffer_size(window)
        self.render.set_viewport((0, 0, self._buffer_width, self._buffer_height))

    def _on_error(self, error, description):
        print("GLFW Error ({}): {}".format(error, description))

    def _glfw_setup(self, gl_version=(4, 6), resizable=True, visible=True, samples=4):
        if not glfw.init():
            raise ValueError("Failed to initialize glfw")
        glfw.window_hint(glfw.CONTEXT_CREATION_API, glfw.NATIVE_CONTEXT_API)
        glfw.window_hint(glfw.CLIENT_API, glfw.OPENGL_API)
        glfw.window_hint(glfw.CONTEXT_VERSION_MAJOR, gl_version[0])
        glfw.window_hint(glfw.CONTEXT_VERSION_MINOR, gl_version[1])
        glfw.window_hint(glfw.OPENGL_PROFILE, glfw.OPENGL_CORE_PROFILE)
        glfw.window_hint(glfw.OPENGL_FORWARD_COMPAT, True)
        glfw.window_hint(glfw.RESIZABLE, resizable)
        glfw.window_hint(glfw.VISIBLE, visible)
        glfw.window_hint(glfw.DOUBLEBUFFER, True)
        glfw.window_hint(glfw.DEPTH_BITS, 24)
        glfw.window_hint(glfw.STENCIL_BITS, 8)
        glfw.window_hint(glfw.SAMPLES, samples)
        glfw.window_hint(glfw.SCALE_TO_MONITOR, glfw.TRUE)

    def _window_setup(self):
        window = glfw.create_window(self._width,
                                    self._height,
                                    "WRS World",
                                    None,
                                    None)
        if not window:
            glfw.terminate()
            raise ValueError("Failed to create glfw window")
        glfw.set_key_callback(window, self._on_key)
        glfw.set_cursor_pos_callback(window, self._on_mouse_motion)
        glfw.set_mouse_button_callback(window, self._on_mouse_button)
        glfw.set_scroll_callback(window, self._on_mouse_scroll)
        glfw.set_window_size_callback(window, self._on_resize)
        glfw.set_error_callback(self._on_error)
        return window

    @property
    def size(self):
        return self._width, self._height

    @size.setter
    def size(self, size):
        self._width, self._height = size
        glfw.set_window_size(self._window, self._width, self._height)

    @property
    def position(self):
        return glfw.get_window_pos(self._window)

    @position.setter
    def position(self, pos):
        glfw.set_window_pos(self._window, pos[0], pos[1])


if __name__ == '__main__':
    import numpy as np
    import trimesh as trm
    import wrs.model as mdl
    import wrs.geometry as geo
    import wrs.scene as scn
    import wrs.constant as const

    mesh = trm.load_mesh("bunnysim.stl")
    model = mdl.Model(geo.Geometry(verts=mesh.vertices,
                                   faces=mesh.faces,
                                   rgbs=const.BasicColor.GREEN))
    scene = scn.Scene()
    scene.add(model)
    base = World()
    base.set_scene(scene)
    base.run()
"""Frameless startup card shown before the editor window exists.

A title bar would look like a broken dialog. This is a borderless window on its
own thread so the gold particles keep moving while the main thread imports.
"""

import math
import random
import threading
import time


class StartupSplash:
    def __init__(self):
        self._thread = None
        self._thread_id = 0
        self._hwnd = None
        self._ready = threading.Event()
        self._closed = threading.Event()
        self.error = None

    def show(self):
        if self._thread is not None:
            return
        self._thread = threading.Thread(target=self._run, name="aspenlive-splash", daemon=True)
        self._thread.start()
        self._ready.wait(2.0)

    def close(self):
        self._closed.set()
        thread = self._thread
        if thread is None:
            return
        if self._thread_id:
            import ctypes
            ctypes.windll.user32.PostThreadMessageW(self._thread_id, 0x0012, 0, 0)
        thread.join(2.0)
        self._thread = None

    def _run(self):
        import ctypes
        from ctypes import wintypes
        user32 = ctypes.WinDLL("user32", use_last_error=True)
        kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
        gdi32 = ctypes.WinDLL("gdi32", use_last_error=True)
        try:
            dwmapi = ctypes.WinDLL("dwmapi", use_last_error=True)
        except OSError:
            dwmapi = None
        try:
            gdiplus = ctypes.WinDLL("gdiplus", use_last_error=True)
        except OSError:
            gdiplus = None

        self._thread_id = kernel32.GetCurrentThreadId()
        try:
            self._run_window(user32, kernel32, gdi32, dwmapi, gdiplus)
        except Exception:
            import traceback
            self.error = traceback.format_exc()
        finally:
            self._ready.set()

    def _run_window(self, user32, kernel32, gdi32, dwmapi, gdiplus):
        import ctypes
        from ctypes import wintypes
        WNDPROC = ctypes.WINFUNCTYPE(
            ctypes.c_ssize_t, wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM)

        class WNDCLASSW(ctypes.Structure):
            _fields_ = [
                ("style", ctypes.c_uint),
                ("lpfnWndProc", WNDPROC),
                ("cbClsExtra", ctypes.c_int),
                ("cbWndExtra", ctypes.c_int),
                ("hInstance", wintypes.HINSTANCE),
                ("hIcon", wintypes.HICON),
                ("hCursor", wintypes.HANDLE),
                ("hbrBackground", wintypes.HBRUSH),
                ("lpszMenuName", wintypes.LPCWSTR),
                ("lpszClassName", wintypes.LPCWSTR),
            ]

        class PAINTSTRUCT(ctypes.Structure):
            _fields_ = [
                ("hdc", wintypes.HDC),
                ("fErase", wintypes.BOOL),
                ("rcLeft", ctypes.c_long),
                ("rcTop", ctypes.c_long),
                ("rcRight", ctypes.c_long),
                ("rcBottom", ctypes.c_long),
                ("fRestore", wintypes.BOOL),
                ("fIncUpdate", wintypes.BOOL),
                ("rgbReserved", ctypes.c_byte * 32),
            ]

        class RECTF(ctypes.Structure):
            _fields_ = [("x", ctypes.c_float), ("y", ctypes.c_float),
                        ("w", ctypes.c_float), ("h", ctypes.c_float)]

        user32.DefWindowProcW.argtypes = [wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]
        user32.DefWindowProcW.restype = ctypes.c_ssize_t
        user32.BeginPaint.argtypes = [wintypes.HWND, ctypes.POINTER(PAINTSTRUCT)]
        user32.BeginPaint.restype = wintypes.HDC
        user32.EndPaint.argtypes = [wintypes.HWND, ctypes.POINTER(PAINTSTRUCT)]
        user32.InvalidateRect.argtypes = [wintypes.HWND, ctypes.c_void_p, wintypes.BOOL]
        user32.RegisterClassW.argtypes = [ctypes.POINTER(WNDCLASSW)]
        user32.RegisterClassW.restype = ctypes.c_ushort
        user32.LoadCursorW.argtypes = [wintypes.HINSTANCE, ctypes.c_void_p]
        user32.LoadCursorW.restype = wintypes.HANDLE
        user32.SetWindowRgn.argtypes = [wintypes.HWND, wintypes.HANDLE, wintypes.BOOL]
        user32.SetTimer.argtypes = [wintypes.HWND, ctypes.c_size_t, wintypes.UINT, ctypes.c_void_p]
        user32.SetTimer.restype = ctypes.c_size_t
        user32.ShowWindow.argtypes = [wintypes.HWND, ctypes.c_int]
        user32.UpdateWindow.argtypes = [wintypes.HWND]
        user32.PostQuitMessage.argtypes = [ctypes.c_int]
        user32.TranslateMessage.argtypes = [ctypes.POINTER(wintypes.MSG)]
        user32.DispatchMessageW.argtypes = [ctypes.POINTER(wintypes.MSG)]
        user32.DispatchMessageW.restype = ctypes.c_ssize_t
        kernel32.GetModuleHandleW.argtypes = [wintypes.LPCWSTR]
        kernel32.GetModuleHandleW.restype = wintypes.HINSTANCE
        kernel32.GetCurrentThreadId.restype = wintypes.DWORD
        gdi32.CreateSolidBrush.argtypes = [wintypes.DWORD]
        gdi32.CreateSolidBrush.restype = wintypes.HBRUSH
        gdi32.CreateRoundRectRgn.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int]
        gdi32.CreateRoundRectRgn.restype = wintypes.HANDLE
        gdi32.DeleteObject.argtypes = [wintypes.HGDIOBJ]
        gdi32.DeleteObject.restype = wintypes.BOOL
        gdi32.CreateCompatibleDC.argtypes = [wintypes.HDC]
        gdi32.CreateCompatibleDC.restype = wintypes.HDC
        gdi32.CreateCompatibleBitmap.argtypes = [wintypes.HDC, ctypes.c_int, ctypes.c_int]
        gdi32.CreateCompatibleBitmap.restype = wintypes.HBITMAP
        gdi32.SelectObject.argtypes = [wintypes.HDC, wintypes.HGDIOBJ]
        gdi32.SelectObject.restype = wintypes.HGDIOBJ
        gdi32.BitBlt.argtypes = [
            wintypes.HDC, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int,
            wintypes.HDC, ctypes.c_int, ctypes.c_int, wintypes.DWORD,
        ]
        gdi32.DeleteDC.argtypes = [wintypes.HDC]
        user32.GetClientRect.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.RECT)]
        user32.CreateWindowExW.argtypes = [
            wintypes.DWORD, wintypes.LPCWSTR, wintypes.LPCWSTR, wintypes.DWORD,
            ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int,
            wintypes.HWND, wintypes.HMENU, wintypes.HINSTANCE, wintypes.LPVOID,
        ]
        user32.CreateWindowExW.restype = wintypes.HWND
        user32.GetMessageW.argtypes = [ctypes.POINTER(wintypes.MSG), wintypes.HWND, wintypes.UINT, wintypes.UINT]
        user32.GetMessageW.restype = ctypes.c_int

        painter = _CardPainter(gdiplus, gdi32) if gdiplus else None
        started = time.perf_counter()

        def wndproc(hwnd, msg, wparam, lparam):
            if msg == 0x0014:  # WM_ERASEBKGND
                return 1
            if msg == 0x0113:  # WM_TIMER
                user32.InvalidateRect(hwnd, None, False)
                return 0
            if msg == 0x000F:  # WM_PAINT
                # Paint off-screen and copy once. Drawing straight to the
                # window made the card flash on every particle tick.
                paint = PAINTSTRUCT()
                hdc = user32.BeginPaint(hwnd, ctypes.byref(paint))
                bounds = wintypes.RECT()
                user32.GetClientRect(hwnd, ctypes.byref(bounds))
                bw = max(1, bounds.right - bounds.left)
                bh = max(1, bounds.bottom - bounds.top)
                mem = gdi32.CreateCompatibleDC(hdc)
                bitmap = gdi32.CreateCompatibleBitmap(hdc, bw, bh)
                previous = gdi32.SelectObject(mem, bitmap)
                if painter is not None and mem:
                    painter.paint(mem, time.perf_counter() - started)
                gdi32.BitBlt(hdc, 0, 0, bw, bh, mem, 0, 0, 0x00CC0020)
                gdi32.SelectObject(mem, previous)
                gdi32.DeleteObject(bitmap)
                gdi32.DeleteDC(mem)
                user32.EndPaint(hwnd, ctypes.byref(paint))
                return 0
            if msg == 0x0002:  # WM_DESTROY
                user32.PostQuitMessage(0)
                return 0
            return user32.DefWindowProcW(hwnd, msg, wparam, lparam)

        callback = WNDPROC(wndproc)
        self._callback = callback
        instance = kernel32.GetModuleHandleW(None)
        cls = WNDCLASSW()
        cls.style = 0x0003
        cls.lpfnWndProc = callback
        cls.hInstance = instance
        cls.hCursor = user32.LoadCursorW(None, 32512)
        cls.hbrBackground = None
        cls.lpszClassName = "AspenLiveStartup"
        user32.RegisterClassW(ctypes.byref(cls))

        dpi = 96
        get_dpi = getattr(user32, "GetDpiForSystem", None)
        if get_dpi:
            get_dpi.restype = ctypes.c_uint
            dpi = get_dpi() or 96
        scale = max(1.0, dpi / 96.0)
        width, height = int(820 * scale), int(440 * scale)
        x = max(0, (user32.GetSystemMetrics(0) - width) // 2)
        y = max(0, (user32.GetSystemMetrics(1) - height) // 2)
        hwnd = user32.CreateWindowExW(
            0x00000008 | 0x00000080,  # topmost, no taskbar button
            "AspenLiveStartup",
            "AspenLive",
            0x80000000,  # popup, hidden until the first frame is ready
            x, y, width, height,
            None, None, instance, None,
        )
        self._hwnd = hwnd
        if not hwnd:
            self._ready.set()
            return
        radius = int(22 * scale)
        region = gdi32.CreateRoundRectRgn(0, 0, width + 1, height + 1, radius, radius)
        user32.SetWindowRgn(hwnd, region, True)
        if dwmapi is not None:
            preference = ctypes.c_int(2)  # DWMWCP_ROUND
            dwmapi.DwmSetWindowAttribute.argtypes = [wintypes.HWND, wintypes.DWORD, ctypes.c_void_p, wintypes.DWORD]
            dwmapi.DwmSetWindowAttribute(hwnd, 33, ctypes.byref(preference), ctypes.sizeof(preference))
        if painter is not None:
            painter.prepare(width, height, scale)
        user32.SetTimer(hwnd, 1, 40, None)
        user32.ShowWindow(hwnd, 5)
        user32.UpdateWindow(hwnd)
        self._ready.set()
        if self._closed.is_set():
            user32.PostQuitMessage(0)

        msg = wintypes.MSG()
        while user32.GetMessageW(ctypes.byref(msg), None, 0, 0) > 0:
            user32.TranslateMessage(ctypes.byref(msg))
            user32.DispatchMessageW(ctypes.byref(msg))
        if painter is not None:
            painter.close()


class _CardPainter:
    def __init__(self, gdiplus, gdi32):
        self.gdiplus = gdiplus
        self.gdi32 = gdi32
        self.token = ctypes_token()
        self.image = None
        self.image_w = 1
        self.image_h = 1
        self.width = 820
        self.height = 440
        self.scale = 1.0
        self.fonts = []
        self.ready = False
        rng = random.Random(2008)
        self.particles = [
            (rng.random(), rng.random(), rng.uniform(9.0, 22.0),
             rng.uniform(-6.0, 6.0), rng.uniform(0, math.tau), i % 6)
            for i in range(32)
        ]
        self._bind()
        self._startup()

    def _bind(self):
        import ctypes
        from ctypes import wintypes
        g = self.gdiplus
        void_p = ctypes.c_void_p
        status = ctypes.c_int

        def bind(name, restype, argtypes):
            fn = getattr(g, name)
            fn.restype = restype
            fn.argtypes = argtypes
            return fn

        self.startup = bind("GdiplusStartup", status, [ctypes.POINTER(ctypes.c_size_t), ctypes.c_void_p, ctypes.c_void_p])
        self.shutdown = bind("GdiplusShutdown", None, [ctypes.c_size_t])
        self.from_hdc = bind("GdipCreateFromHDC", status, [wintypes.HDC, ctypes.POINTER(void_p)])
        self.delete_graphics = bind("GdipDeleteGraphics", status, [void_p])
        self.smooth = bind("GdipSetSmoothingMode", status, [void_p, ctypes.c_int])
        self.text_hint = bind("GdipSetTextRenderingHint", status, [void_p, ctypes.c_int])
        self.interp = bind("GdipSetInterpolationMode", status, [void_p, ctypes.c_int])
        self.load_image = bind("GdipLoadImageFromFile", status, [ctypes.c_wchar_p, ctypes.POINTER(void_p)])
        self.image_width = bind("GdipGetImageWidth", status, [void_p, ctypes.POINTER(ctypes.c_uint)])
        self.image_height = bind("GdipGetImageHeight", status, [void_p, ctypes.POINTER(ctypes.c_uint)])
        self.draw_image = bind("GdipDrawImageRectI", status, [void_p, void_p, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int])
        self.dispose_image = bind("GdipDisposeImage", status, [void_p])
        self.solid = bind("GdipCreateSolidFill", status, [ctypes.c_uint, ctypes.POINTER(void_p)])
        self.line_brush = bind(
            "GdipCreateLineBrushFromRect", status,
            [ctypes.c_void_p, ctypes.c_uint, ctypes.c_uint, ctypes.c_int, ctypes.c_int, ctypes.POINTER(void_p)])
        self.fill_rect = bind("GdipFillRectangle", status, [void_p, void_p, ctypes.c_float, ctypes.c_float, ctypes.c_float, ctypes.c_float])
        self.fill_ellipse = bind("GdipFillEllipse", status, [void_p, void_p, ctypes.c_float, ctypes.c_float, ctypes.c_float, ctypes.c_float])
        self.delete_brush = bind("GdipDeleteBrush", status, [void_p])
        self.create_path = bind("GdipCreatePath", status, [ctypes.c_int, ctypes.POINTER(void_p)])
        self.add_ellipse = bind("GdipAddPathEllipse", status, [void_p, ctypes.c_float, ctypes.c_float, ctypes.c_float, ctypes.c_float])
        self.delete_path = bind("GdipDeletePath", status, [void_p])
        self.path_gradient = bind("GdipCreatePathGradientFromPath", status, [void_p, ctypes.POINTER(void_p)])
        self.center_color = bind("GdipSetPathGradientCenterColor", status, [void_p, ctypes.c_uint])
        self.surround_color = bind("GdipSetPathGradientSurroundColorsWithCount", status, [void_p, ctypes.POINTER(ctypes.c_uint), ctypes.POINTER(ctypes.c_int)])
        self.fill_path = bind("GdipFillPath", status, [void_p, void_p, void_p])
        self.pen = bind("GdipCreatePen1", status, [ctypes.c_uint, ctypes.c_float, ctypes.c_int, ctypes.POINTER(void_p)])
        self.draw_line = bind("GdipDrawLine", status, [void_p, void_p, ctypes.c_float, ctypes.c_float, ctypes.c_float, ctypes.c_float])
        self.delete_pen = bind("GdipDeletePen", status, [void_p])
        self.font_family = bind("GdipCreateFontFamilyFromName", status, [ctypes.c_wchar_p, void_p, ctypes.POINTER(void_p)])
        self.font = bind("GdipCreateFont", status, [void_p, ctypes.c_float, ctypes.c_int, ctypes.c_int, ctypes.POINTER(void_p)])
        self.draw_string = bind(
            "GdipDrawString", status,
            [void_p, ctypes.c_wchar_p, ctypes.c_int, void_p, ctypes.c_void_p, void_p, void_p])
        self.delete_font = bind("GdipDeleteFont", status, [void_p])
        self.delete_family = bind("GdipDeleteFontFamily", status, [void_p])

    def _startup(self):
        import ctypes
        class Input(ctypes.Structure):
            _fields_ = [
                ("GdiplusVersion", ctypes.c_uint32),
                ("DebugEventCallback", ctypes.c_void_p),
                ("SuppressBackgroundThread", ctypes.c_int),
                ("SuppressExternalCodecs", ctypes.c_int),
            ]
        token = ctypes.c_size_t()
        startup = Input(1, None, 0, 0)
        if self.startup(ctypes.byref(token), ctypes.byref(startup), None) == 0:
            self.token = token.value
            self.ready = True

    def prepare(self, width, height, scale):
        import ctypes
        import os
        from classes import info
        self.width = width
        self.height = height
        self.scale = scale
        if not self.ready:
            return
        path = os.path.join(info.IMAGES_PATH, "aspenlive-logo.png")
        image = ctypes.c_void_p()
        if self.load_image(path, ctypes.byref(image)) == 0 and image.value:
            self.image = image.value
            w, h = ctypes.c_uint(), ctypes.c_uint()
            self.image_width(self.image, ctypes.byref(w))
            self.image_height(self.image, ctypes.byref(h))
            self.image_w = max(1, w.value)
            self.image_h = max(1, h.value)
        family = ctypes.c_void_p()
        if self.font_family("Segoe UI", None, ctypes.byref(family)) != 0 or not family.value:
            return
        self.family = family.value
        for size, style in ((13, 0), (40, 0), (18, 0), (15, 0), (14, 0)):
            font = ctypes.c_void_p()
            if self.font(self.family, float(size * scale), style, 2, ctypes.byref(font)) == 0:
                self.fonts.append(font.value)

    def paint(self, hdc, elapsed):
        import ctypes
        if not self.ready:
            return
        graphics = ctypes.c_void_p()
        if self.from_hdc(hdc, ctypes.byref(graphics)) != 0 or not graphics.value:
            return
        g = graphics.value
        self.smooth(g, 4)
        self.text_hint(g, 3)
        self.interp(g, 7)
        w, h, s = self.width, self.height, self.scale
        self._fill(g, _rect(0, 0, w, h), 0xFF1A1C1E, 0xFF121314)
        # Soft washes, the same palette as the About screen. A solid ellipse reads as a blob.
        self._soft_glow(g, 0.22 * w, 0.34 * h, 0.42 * w, 0xC4A15A, 78)
        self._soft_glow(g, 0.86 * w, 0.16 * h, 0.36 * w, 0x6A655C, 50)
        self._soft_glow(g, 0.62 * w, 0.92 * h, 0.30 * w, 0xE7E2D6, 28)
        self._particles(g, elapsed)
        logo_h = int(118 * s)
        logo_w = int(logo_h * self.image_w / self.image_h)
        logo_x = int(56 * s)
        logo_y = int(78 * s)
        if self.image:
            self.draw_image(g, self.image, logo_x, logo_y, logo_w, logo_h)
        rule_x = logo_x + logo_w + int(36 * s)
        self._line(g, rule_x, int(86 * s), rule_x, int(86 * s) + logo_h - int(8 * s), 0x66C4A15A)
        text_x = rule_x + int(28 * s)
        self._text(g, 0, "AspenLive version", text_x, int(92 * s), int(280 * s), int(22 * s), 0xFFC4A15A)
        from classes import info
        self._text(g, 1, info.VERSION, text_x, int(114 * s), int(280 * s), int(52 * s), 0xFFF4F1EA)
        foot = int(h - 132 * s)
        self._text(g, 2, "Made by The Biggest Studios", int(56 * s), foot, int(520 * s), int(26 * s), 0xFFF4F1EA)
        self._text(g, 3, "Based on the OpenShot platform", int(56 * s), foot + int(28 * s), int(520 * s), int(24 * s), 0xFFB7B1A4)
        self._text(g, 4, "Initializing…", int(56 * s), foot + int(64 * s), int(320 * s), int(22 * s), 0xFFE0C27A)
        self.delete_graphics(g)

    def _fill(self, g, rect, color_a, color_b):
        import ctypes
        brush = ctypes.c_void_p()
        if self.line_brush(ctypes.byref(rect), color_a, color_b, 2, 0, ctypes.byref(brush)) == 0:
            self.fill_rect(g, brush.value, 0, 0, float(self.width), float(self.height))
            self.delete_brush(brush.value)

    def _soft_glow(self, g, cx, cy, radius, rgb, peak):
        import ctypes
        path = ctypes.c_void_p()
        brush = ctypes.c_void_p()
        if self.create_path(0, ctypes.byref(path)) != 0 or not path.value:
            return
        self.add_ellipse(path.value, float(cx - radius), float(cy - radius), float(radius * 2), float(radius * 2))
        if self.path_gradient(path.value, ctypes.byref(brush)) == 0 and brush.value:
            self.center_color(brush.value, (int(peak) << 24) | rgb)
            surround = ctypes.c_uint(rgb & 0x00FFFFFF)
            count = ctypes.c_int(1)
            self.surround_color(brush.value, ctypes.byref(surround), ctypes.byref(count))
            self.fill_path(g, brush.value, path.value)
            self.delete_brush(brush.value)
        self.delete_path(path.value)

    def _glow(self, g, x, y, w, h, argb):
        import ctypes
        brush = ctypes.c_void_p()
        if self.solid(argb, ctypes.byref(brush)) == 0:
            self.fill_ellipse(g, brush.value, float(x), float(y), float(w), float(h))
            self.delete_brush(brush.value)

    def _line(self, g, x1, y1, x2, y2, argb):
        import ctypes
        pen = ctypes.c_void_p()
        if self.pen(argb, max(1.0, self.scale), 2, ctypes.byref(pen)) == 0:
            self.draw_line(g, pen.value, float(x1), float(y1), float(x2), float(y2))
            self.delete_pen(pen.value)

    def _text(self, g, index, text, x, y, w, h, argb):
        import ctypes
        if index >= len(self.fonts):
            return
        brush = ctypes.c_void_p()
        if self.solid(argb, ctypes.byref(brush)) != 0:
            return
        rect = _rect(x, y, w, h)
        self.draw_string(g, text, -1, self.fonts[index], ctypes.byref(rect), None, brush.value)
        self.delete_brush(brush.value)

    def _particles(self, g, elapsed):
        import ctypes
        colors = (0xFFFFFFFF, 0xFFE7E2D6, 0xFFC4A15A, 0xFFFFFFFF, 0xFFE7E2D6, 0xFFC4A15A)
        radii = (3, 4, 5, 2, 3, 4)
        w, h = self.width, self.height
        for u, v, speed, drift, phase, sprite in self.particles:
            x = (u * w + drift * elapsed + 12 * math.sin(elapsed * 0.55 + phase)) % w
            y = (v * h - speed * elapsed) % h
            edge = min(1.0, x / 18, (w - x) / 18, y / 18, (h - y) / 18)
            opacity = (0.42 + 0.16 * math.sin(elapsed * 0.22 + phase)) * edge
            opacity *= 1.0 - 0.45 * (y / h) ** 2
            alpha = max(0, min(255, int(opacity * 255)))
            if alpha < 8:
                continue
            color = (colors[sprite] & 0x00FFFFFF) | (alpha << 24)
            radius = radii[sprite] * self.scale
            brush = ctypes.c_void_p()
            if self.solid(color, ctypes.byref(brush)) == 0:
                self.fill_ellipse(g, brush.value, float(x - radius), float(y - radius), float(radius * 2), float(radius * 2))
                self.delete_brush(brush.value)

    def close(self):
        if self.image:
            self.dispose_image(self.image)
            self.image = None
        for font in self.fonts:
            self.delete_font(font)
        self.fonts = []
        if getattr(self, "family", None):
            self.delete_family(self.family)
            self.family = None
        if self.token:
            self.shutdown(self.token)
            self.token = 0


def ctypes_token():
    return 0


def _rect(x, y, w, h):
    import ctypes
    class RECTF(ctypes.Structure):
        _fields_ = [("x", ctypes.c_float), ("y", ctypes.c_float),
                    ("w", ctypes.c_float), ("h", ctypes.c_float)]
    return RECTF(float(x), float(y), float(w), float(h))

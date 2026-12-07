#!/usr/bin/env python3
"""Builds a minimal, self-contained Capacitor-7 android/ project for a bundled web app.

Usage:
  make_android.py --out DIR --www DIR --app-id ID --name-fa NAME --name-en NAME \
      --version-name 1.0.0 --version-code 1 --theme "#be185d" [--splash-color "#9f1239"] [--icon icon.png]

Everything is assembled offline from `capacitor-template/` (Capacitor CLI 7 android
template) and `capacitor-android-7.6.11.tgz` (the official `@capacitor/android` module),
so `npx cap add android` and its network access are never needed.
"""
import pathlib
import shutil
import struct
import sys
import zlib

HERE = pathlib.Path(__file__).resolve().parent
TPL = HERE / 'capacitor-template'
CAP_DIR = HERE / 'capacitor-android' / 'capacitor'   # unpacked @capacitor/android 7.6.11
DENSITIES = {
    'mdpi': 1.0,
    'hdpi': 1.5,
    'xhdpi': 2.0,
    'xxhdpi': 3.0,
    'xxxhdpi': 4.0,
}


# ----------------------------------------------------------------------------- PNG helpers
def png_write(path: pathlib.Path, width: int, height: int, rgb: tuple[int, int, int]) -> None:
    """Solid-colour PNG (tiny, no external deps)."""
    raw = b''.join(b'\x00' + bytes(rgb) * width for _ in range(height))

    def chunk(tag: bytes, data: bytes) -> bytes:
        return (
            struct.pack('>I', len(data))
            + tag
            + data
            + struct.pack('>I', zlib.crc32(tag + data) & 0xFFFFFFFF)
        )

    png = b'\x89PNG\r\n\x1a\n'
    png += chunk(b'IHDR', struct.pack('>IIBBBBB', width, height, 8, 2, 0, 0, 0))
    png += chunk(b'IDAT', zlib.compress(raw, 9))
    png += chunk(b'IEND', b'')
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(png)


def png_read(src: pathlib.Path) -> tuple[int, int, list[bytes]]:
    """Minimal PNG decoder for 8-bit RGB/RGBA (RGB filters undone)."""
    data = src.read_bytes()
    if not data.startswith(b'\x89PNG\r\n\x1a\n'):
        raise ValueError(f'not a png: {src}')
    pos, w, h, bitdepth, colortype, idat = 8, 0, 0, 8, 2, b''
    while pos < len(data):
        (length,) = struct.unpack('>I', data[pos:pos + 4])
        tag = data[pos + 4:pos + 8]
        payload = data[pos + 8:pos + 8 + length]
        pos += 12 + length
        if tag == b'IHDR':
            w, h, bitdepth, colortype = struct.unpack('>IIBB', payload[:10])
        elif tag == b'IDAT':
            idat += payload
        elif tag == b'IEND':
            break
    if bitdepth != 8 or colortype not in (2, 6):
        raise ValueError(f'unsupported png ({bitdepth=} {colortype=})')
    channels = 3 if colortype == 2 else 4
    raw = zlib.decompress(idat)
    stride = w * channels
    rows: list[bytes] = []
    prev = bytearray(stride)
    p_ = 0
    for _ in range(h):
        ftype = raw[p_]
        p_ += 1
        line = bytearray(raw[p_:p_ + stride])
        p_ += stride
        if ftype == 1:
            for i in range(channels, stride):
                line[i] = (line[i] + line[i - channels]) & 0xFF
        elif ftype == 2:
            for i in range(stride):
                line[i] = (line[i] + prev[i]) & 0xFF
        elif ftype == 3:
            for i in range(stride):
                left = line[i - channels] if i >= channels else 0
                line[i] = (line[i] + ((left + prev[i]) >> 1)) & 0xFF
        elif ftype == 4:
            for i in range(stride):
                a = line[i - channels] if i >= channels else 0
                b = prev[i]
                c = prev[i - channels] if i >= channels else 0
                pa, pb, pc = abs(b - c), abs(a - c), abs(a + b - 2 * c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                line[i] = (line[i] + pr) & 0xFF
        elif ftype != 0:
            raise ValueError(f'bad filter {ftype}')
        rows.append(bytes(line))
        prev = line
    return w, h, rows  # packed RGB(A) per row


def rounded_icon(src: pathlib.Path, dst: pathlib.Path, size: int, radius_ratio: float = 0.22) -> None:
    """Area-averaged downscale to `size`, RGBA output with rounded corners."""
    w, h, rows = png_read(src)
    ch = 3 if len(rows[0]) == w * 3 else 4
    radius = size * radius_ratio
    out_rows = []
    for y in range(size):
        y0, y1 = y * h / size, (y + 1) * h / size
        line = bytearray()
        for x in range(size):
            x0, x1 = x * w / size, (x + 1) * w / size
            # area average over the source box
            sx0, sx1 = int(x0), max(int(x0) + 1, min(w, int(round(x1))))
            sy0, sy1 = int(y0), max(int(y0) + 1, min(h, int(round(y1))))
            r = g = b = n = 0
            for sy in range(sy0, sy1):
                row = rows[sy]
                base = sy * 0
                for sx in range(sx0, sx1):
                    i = sx * ch
                    r += row[i]
                    g += row[i + 1]
                    b += row[i + 2]
                    n += 1
            r, g, b = r // max(n, 1), g // max(n, 1), b // max(n, 1)
            # rounded-corner alpha (anti-aliased budget: hard edge is fine at these sizes)
            inside = True
            cx = min(max(x + 0.5, radius), size - radius)
            cy = min(max(y + 0.5, radius), size - radius)
            if (x + 0.5 - cx) ** 2 + (y + 0.5 - cy) ** 2 > radius * radius:
                inside = False
            line += bytes((r, g, b, 255 if inside else 0))
        out_rows.append(bytes(line))

    def chunk(tag: bytes, payload: bytes) -> bytes:
        return struct.pack('>I', len(payload)) + tag + payload + struct.pack(
            '>I', zlib.crc32(tag + payload) & 0xFFFFFFFF)

    png = b'\x89PNG\r\n\x1a\n'
    png += chunk(b'IHDR', struct.pack('>IIBBBBB', size, size, 8, 6, 0, 0, 0))
    png += chunk(b'IDAT', zlib.compress(b''.join(b'\x00' + r for r in out_rows), 9))
    png += chunk(b'IEND', b'')
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_bytes(png)


def splash_image(icon: pathlib.Path | None, dst: pathlib.Path, w: int, h: int,
                 bg: tuple[int, int, int]) -> None:
    """Solid background with the app icon centred (max 28% of the short side)."""
    icon_rgb_rows = None
    if icon is not None:
        iw, ih, rows = png_read(icon)
        ich = 3 if len(rows[0]) == iw * 3 else 4
        icon_rgb_rows = (iw, ih, rows, ich)
    size = int(min(w, h) * 0.34)
    x0 = (w - size) // 2
    y0 = (h - size) // 2
    out = []
    for y in range(h):
        line = bytearray()
        for x in range(w):
            r, g, b = bg
            if icon_rgb_rows and x0 <= x < x0 + size and y0 <= y < y0 + size:
                iw, ih, rows, ich = icon_rgb_rows
                sx = min(iw - 1, (x - x0) * iw // size)
                sy = min(ih - 1, (y - y0) * ih // size)
                i = sx * ich
                px = rows[sy]
                a = px[i + 3] if ich == 4 else 255
                r = (px[i] * a + r * (255 - a)) // 255
                g = (px[i + 1] * a + g * (255 - a)) // 255
                b = (px[i + 2] * a + b * (255 - a)) // 255
            line += bytes((r, g, b))
        out.append(bytes(line))

    def chunk(tag: bytes, payload: bytes) -> bytes:
        return struct.pack('>I', len(payload)) + tag + payload + struct.pack(
            '>I', zlib.crc32(tag + payload) & 0xFFFFFFFF)

    png = b'\x89PNG\r\n\x1a\n'
    png += chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0))
    png += chunk(b'IDAT', zlib.compress(b''.join(b'\x00' + r for r in out), 9))
    png += chunk(b'IEND', b'')
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_bytes(png)


def hex_rgb(value: str) -> tuple[int, int, int]:
    v = value.lstrip('#')
    if len(v) == 3:
        v = ''.join(c * 2 for c in v)
    return tuple(int(v[i:i + 2], 16) for i in (0, 2, 4))


# ----------------------------------------------------------------------------- main
def main() -> None:
    argv = sys.argv[1:]

    def arg(flag: str, default: str | None = None) -> str:
        if flag in argv:
            return argv[argv.index(flag) + 1]
        if default is None:
            raise SystemExit(f'missing {flag}')
        return default

    out = pathlib.Path(arg('--out'))
    www = pathlib.Path(arg('--www'))
    app_id = arg('--app-id')
    name_fa = arg('--name-fa')
    name_en = arg('--name-en')
    ver_name = arg('--version-name', '1.0.0')
    ver_code = arg('--version-code', '1')
    theme = arg('--theme', '#be185d')
    splash_color = arg('--splash-color', theme)
    icon = pathlib.Path(arg('--icon')) if '--icon' in argv else None

    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    for item in TPL.iterdir():
        tgt = out / item.name
        if item.is_dir():
            shutil.copytree(item, tgt)
        else:
            shutil.copy2(item, tgt)

    # ---------------------------------------------------------------- web bundle
    # Capacitor serves `webDir` as the assets folder in assets/public (Bridge.DEFAULT_WEB_ASSET_DIR).
    (out / 'www').mkdir()
    assets_public = out / 'app/src/main/assets/public'
    assets_public.mkdir(parents=True, exist_ok=True)
    for f in www.rglob('*'):
        if f.is_file():
            rel = f.relative_to(www)
            (out / 'www' / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(f, out / 'www' / rel)
            (assets_public / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(f, assets_public / rel)

    # ---------------------------------------------------------------- capacitor modules
    (out / 'capacitor.settings.gradle').write_text(
        "// DO NOT EDIT THIS FILE! IT IS GENERATED\n"
        "include ':capacitor-android'\n"
        "project(':capacitor-android').projectDir = new File('./capacitor-android/capacitor')\n",
        encoding='utf-8')
    # NOTE: the template's app/build.gradle does `apply from: 'capacitor.build.gradle'`
    # so this file must live inside app/ (not only at the project root).
    (out / 'app' / 'capacitor.build.gradle').write_text(
        "// DO NOT EDIT THIS FILE! IT IS GENERATED\n\n"
        "android {\n  compileOptions {\n      sourceCompatibility JavaVersion.VERSION_21\n"
        "      targetCompatibility JavaVersion.VERSION_21\n  }\n}\n\n"
        "apply from: \"../capacitor-cordova-android-plugins/cordova.variables_template\"\n\n"
        "dependencies {\n}\n", encoding='utf-8')
    (out / 'settings.gradle').write_text(
        "include ':app'\n"
        "include ':capacitor-cordova-android-plugins'\n"
        "project(':capacitor-cordova-android-plugins').projectDir = new File('./capacitor-cordova-android-plugins/')\n"
        "include ':capacitor-android'\n"
        "project(':capacitor-android').projectDir = new File('./capacitor-android/capacitor')\n",
        encoding='utf-8')

    cap = out / 'capacitor-android'
    shutil.copytree(CAP_DIR, cap)

    cp = out / 'capacitor-cordova-android-plugins'
    (cp / 'src/main/java').mkdir(parents=True)
    (cp / 'src/main/res').mkdir(parents=True)
    (cp / 'src/main/AndroidManifest.xml').write_text(
        '<manifest xmlns:android="http://schemas.android.com/apk/res/android"></manifest>\n', encoding='utf-8')
    (cp / 'build.gradle').write_text("""ext {
    androidxAppCompatVersion = project.hasProperty('androidxAppCompatVersion') ? rootProject.ext.androidxAppCompatVersion : '1.7.0'
    cordovaAndroidVersion = project.hasProperty('cordovaAndroidVersion') ? rootProject.ext.cordovaAndroidVersion : '10.1.1'
}

buildscript {
    repositories {
        google()
        mavenCentral()
    }
    dependencies {
        classpath 'com.android.tools.build:gradle:8.7.2'
    }
}

apply plugin: 'com.android.library'

android {
    namespace "capacitor.cordova.android.plugins"
    compileSdk project.hasProperty('compileSdkVersion') ? rootProject.ext.compileSdkVersion : 35
    defaultConfig {
        minSdkVersion project.hasProperty('minSdkVersion') ? rootProject.ext.minSdkVersion : 23
        targetSdkVersion project.hasProperty('targetSdkVersion') ? rootProject.ext.targetSdkVersion : 35
        versionCode 1
        versionName "1.0"
    }
    lintOptions { abortOnError false }
    compileOptions {
        sourceCompatibility JavaVersion.VERSION_21
        targetCompatibility JavaVersion.VERSION_21
    }
}

repositories {
    google()
    mavenCentral()
    flatDir{ dirs 'src/main/libs', 'libs' }
}

dependencies {
    implementation fileTree(dir: 'src/main/libs', include: ['*.jar'])
    implementation "androidx.appcompat:appcompat:$androidxAppCompatVersion"
    implementation "org.apache.cordova:framework:$cordovaAndroidVersion"
}
""", encoding='utf-8')
    (cp / 'cordova.variables_template').write_text("""ext {
  cdvMinSdkVersion = project.hasProperty('minSdkVersion') ? rootProject.ext.minSdkVersion : 23
  cdvPluginPostBuildExtras = []
  cordovaConfig = [:]
}
""", encoding='utf-8')

    # minSdk 24 / target 34 (same baseline as the original piano APK) + Android 15 edge-to-edge opt-out
    vg = out / 'variables.gradle'
    v = vg.read_text(encoding='utf-8')
    v = v.replace('minSdkVersion = 23', 'minSdkVersion = 24')
    v = v.replace('compileSdkVersion = 35', 'compileSdkVersion = 35')
    vg.write_text(v, encoding='utf-8')

    # ---------------------------------------------------------------- app module
    bg = out / 'app/build.gradle'
    s = bg.read_text(encoding='utf-8')
    s = s.replace('namespace "com.getcapacitor.myapp"', f'namespace "{app_id}"')
    s = s.replace('applicationId "com.getcapacitor.app"', f'applicationId "{app_id}"')
    s = s.replace('versionCode 1', f'versionCode {ver_code}')
    s = s.replace('versionName "1.0"', f'versionName "{ver_name}"')
    bg.write_text(s, encoding='utf-8')

    for old_pkg in (out / 'app/src/main/java/com/getcapacitor').iterdir():
        if old_pkg.is_dir():
            shutil.rmtree(old_pkg)
    pkg = out / ('app/src/main/java/' + app_id.replace('.', '/'))
    pkg.mkdir(parents=True)
    (pkg / 'MainActivity.java').write_text(
        f'package {app_id};\n\n'
        'import android.os.Bundle;\n'
        'import android.webkit.WebSettings;\n'
        'import android.webkit.WebView;\n\n'
        'import com.getcapacitor.BridgeActivity;\n\n'
        'public class MainActivity extends BridgeActivity {\n'
        '    @Override\n'
        '    public void onCreate(Bundle savedInstanceState) {\n'
        '        super.onCreate(savedInstanceState);\n'
        '        WebView webView = getBridge().getWebView();\n'
        '        if (webView != null) {\n'
        '            WebSettings settings = webView.getSettings();\n'
        '            // اپ کاملاً آفلاین است: هر بار از بستهٔ داخلی assets/www بارگذاری می‌شود.\n'
        '            settings.setCacheMode(WebSettings.LOAD_DEFAULT);\n'
        '            settings.setTextZoom(100);\n'
        '        }\n'
        '    }\n'
        '}\n', encoding='utf-8')

    # strings + colours + splash
    res = out / 'app/src/main/res'
    (res / 'values/strings.xml').write_text(f"""<?xml version='1.0' encoding='utf-8'?>
<resources>
    <string name="app_name">{name_fa}</string>
    <string name="title_activity_main">{name_fa}</string>
    <string name="package_name">{app_id}</string>
    <string name="custom_url_scheme">{app_id}</string>
</resources>
""", encoding='utf-8')
    # theme values: honest edge-to-edge handling (content below status bar, above nav bar)
    (res / 'values-v35').mkdir(exist_ok=True, parents=True)
    (res / 'values-v35/styles.xml').write_text("""<?xml version="1.0" encoding="utf-8"?>
<resources>
    <style name="AppTheme.NoActionBarLaunch" parent="Theme.SplashScreen">
        <item name="android:background">@drawable/splash</item>
        <item name="android:windowOptOutEdgeToEdgeEnforcement">true</item>
    </style>
</resources>
""", encoding='utf-8')

    (res / 'values/colors.xml').write_text(f"""<?xml version="1.0" encoding="utf-8"?>
<resources>
    <color name="colorPrimary">{theme}</color>
    <color name="colorPrimaryDark">{theme}</color>
    <color name="colorAccent">{theme}</color>
</resources>
""", encoding='utf-8')
    splash_rgb = hex_rgb(splash_color)
    splash_sizes = {'mdpi': (320, 480), 'hdpi': (480, 720), 'xhdpi': (640, 960),
                    'xxhdpi': (960, 1440), 'xxxhdpi': (1280, 1920)}
    for d, (sw, sh) in splash_sizes.items():
        splash_image(icon, res / f'drawable-{d}/splash.png', sw, sh, splash_rgb)
    for d, (sw, sh) in splash_sizes.items():
        splash_image(icon, res / f'drawable-land-{d}/splash.png', sh, sw, splash_rgb)
    for d, (sw, sh) in splash_sizes.items():
        splash_image(icon, res / f'drawable-port-{d}/splash.png', sw, sh, splash_rgb)
    splash_image(icon, res / 'drawable/splash.png', 480, 720, splash_rgb)

    icon_rgb = hex_rgb(theme)
    # Legacy (pre-26) adaptive icons are removed: a full-bleed rounded icon is used on
    # every Android version, so the launcher never masks a double-background icon.
    for d in ('mipmap-anydpi-v26',):
        if (res / d).exists():
            shutil.rmtree(res / d)
    fg = res / 'drawable-v24/ic_launcher_foreground.xml'
    if fg.exists():
        fg.unlink()
    for d, scale in DENSITIES.items():
        size = int(48 * scale)
        for name in ('ic_launcher.png', 'ic_launcher_round.png'):
            dst = res / f'mipmap-{d}/{name}'
            if icon is not None:
                rounded_icon(icon, dst, size, radius_ratio=0.5 if name.endswith('_round.png') else 0.22)
            else:
                png_write(dst, size, size, icon_rgb)
        stale = res / f'mipmap-{d}/ic_launcher_foreground.png'
        if stale.exists():
            stale.unlink()

    # manifest: drop INTERNET (fully offline), keep orientation handling
    man = out / 'app/src/main/AndroidManifest.xml'
    m = man.read_text(encoding='utf-8')
    m = m.replace('    <uses-permission android:name="android.permission.INTERNET" />\n', '')
    if 'hardwareAccelerated' not in m:
        m = m.replace('android:allowBackup="true"', 'android:allowBackup="true"\n        android:hardwareAccelerated="true"')
    man.write_text(m, encoding='utf-8')

    # optional per-app touches (registered via --post DIR containing .patch files)
    post = pathlib.Path(arg('--post')) if '--post' in argv else None
    if post is not None and post.is_dir():
        for patch in sorted(post.glob('*.py')):
            ns = {'root': out, 'res': res, 'www': out / 'www'}
            exec(compile(patch.read_text(encoding='utf-8'), str(patch), 'exec'), ns)

    # capacitor config inside assets
    (out / 'app/src/main/assets').mkdir(exist_ok=True, parents=True)
    (out / 'app/src/main/assets/capacitor.config.json').write_text(f'''{{
  "appId": "{app_id}",
  "appName": "{name_en}",
  "webDir": "www",
  "backgroundColor": "{theme}",
  "loggingBehavior": "debug",
  "android": {{"backgroundColor": "{theme}", "allowMixedContent": false}}
}}
''', encoding='utf-8')

    for p in (out / 'app/src/test/java', out / 'app/src/androidTest/java'):
        if p.exists():
            shutil.rmtree(p)

    print('android project built at', out)


if __name__ == '__main__':
    main()

# PyInstaller build recipe. Run through packaging/build.py on each target OS:
# PyInstaller cannot cross-build, so Windows builds on Windows and macOS on macOS.
import re
import sys
from pathlib import Path

ROOT = Path(SPECPATH).parent
NAME = "Encryptra"
VERSION = re.search(r'"(.+)"', (ROOT / "encryptra" / "__init__.py").read_text()).group(1)
BUNDLE_ID = "org.startbench.encryptra"

a = Analysis(
    [str(ROOT / "run.py")],
    pathex=[str(ROOT)],
    datas=[(str(ROOT / "encryptra" / "resources"), "encryptra/resources")],
    # Qt modules the app never uses; keeps the download smaller. (QtNetwork is used: single running copy.)
    excludes=["tkinter", "PySide6.QtQml", "PySide6.QtQuick", "PySide6.QtSql",
              "PySide6.QtTest", "PySide6.QtOpenGL", "PySide6.QtDBus", "PySide6.QtConcurrent"],
    # python-docx finds its templates at docx/parts/../templates, so docx/parts must exist on disk.
    module_collection_mode={"docx": "pyz+py"},
)
# Image decoders Safe Photos never uses. Fewer decoders means less code that reads untrusted files:
# the ICNS and SVG decoders in Qt 6.8.3 have known crash bugs (CVE-2025-5683, CVE-2025-10728).
UNUSED_IMAGE_DECODERS = re.compile(r"imageformats[/\\](lib)?q(icns|svg|tga|wbmp|pdf|macjp2|gif|ico)\.", re.I)
a.binaries = [b for b in a.binaries if not UNUSED_IMAGE_DECODERS.search(b[0])]
pyz = PYZ(a.pure)

version_info = None
if sys.platform == "win32":
    from PyInstaller.utils.win32 import versioninfo as vi
    nums = tuple(int(n) for n in VERSION.split(".")) + (0,)
    version_info = vi.VSVersionInfo(
        ffi=vi.FixedFileInfo(filevers=nums, prodvers=nums),
        kids=[vi.StringFileInfo([vi.StringTable("040904B0", [
            vi.StringStruct("CompanyName", "Startbench Innovation Hub"),
            vi.StringStruct("FileDescription", NAME),
            vi.StringStruct("FileVersion", VERSION),
            vi.StringStruct("ProductName", NAME),
            vi.StringStruct("ProductVersion", VERSION),
            vi.StringStruct("OriginalFilename", f"{NAME}.exe"),
        ])]), vi.VarFileInfo([vi.VarStruct("Translation", [1033, 1200])])],
    )

exe = EXE(
    pyz, a.scripts, [],
    exclude_binaries=True,
    name=NAME,
    console=False,                       # no black console window
    icon=str(ROOT / "packaging" / ("icon.icns" if sys.platform == "darwin" else "icon.ico")),
    version=version_info,
    upx=False,                           # UPX breaks macOS signing and triggers antivirus false alarms
)
coll = COLLECT(exe, a.binaries, a.datas, name=NAME, upx=False)

if sys.platform == "darwin":
    app = BUNDLE(
        coll,
        name=f"{NAME}.app",
        icon=str(ROOT / "packaging" / "icon.icns"),
        bundle_identifier=BUNDLE_ID,
        version=VERSION,
        info_plist={
            "CFBundleShortVersionString": VERSION,
            "CFBundleVersion": VERSION,
            "LSMinimumSystemVersion": "12.0",       # Qt 6.8 minimum
            "NSHighResolutionCapable": True,
            "NSRequiresAquaSystemAppearance": False,  # follow light/dark mode
            "LSApplicationCategoryType": "public.app-category.productivity",
            "NSHumanReadableCopyright": "© 2026 Israel Isiaka. Free for everyone, including non-profit organisations, under the GNU GPL v3.",
            # Double-clicking a .encryptra file opens it in the app.
            "UTExportedTypeDeclarations": [{
                "UTTypeIdentifier": f"{BUNDLE_ID}.encrypted",
                "UTTypeDescription": "Encryptra encrypted file",
                "UTTypeConformsTo": ["public.data"],
                "UTTypeTagSpecification": {"public.filename-extension": ["encryptra"]},
            }],
            "CFBundleDocumentTypes": [{
                "CFBundleTypeName": "Encryptra encrypted file",
                "CFBundleTypeRole": "Editor",
                "LSHandlerRank": "Owner",
                "LSItemContentTypes": [f"{BUNDLE_ID}.encrypted"],
            }],
        },
    )

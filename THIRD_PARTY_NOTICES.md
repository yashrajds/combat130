# Third-party notices

The desktop interface depends on PySide6 / Qt for Python 6.12.1. This build elects the LGPL-3.0-only option. The installer includes the LGPL 3.0 text and a third-party notice/source guide in its `licenses` folder. The Qt and PySide shared libraries are separate files in the installed application directory so users can replace compatible LGPL libraries. The complete transitive component inventory and legal review still need maintainer review before a stable release. See the [PySide6 project page](https://pypi.org/project/PySide6/) and [Qt for Python licensing terms](https://doc.qt.io/qtforpython-6/licenses.html).

PyInstaller 6.22.3 is used by the Windows build workflow. Its GPL license and bootloader exception text are included in the installer `licenses` folder. See the [PyInstaller project page](https://pypi.org/project/pyinstaller/).

Inno Setup 7.1.1 is used to create this installer. Its compiler license governs use of the build tool and is separate from the installer payload. The compiler reported non-commercial use when this alpha was built; commercial use of the compiler requires separate review. See [Inno Setup's licensing information](https://jrsoftware.org/inno-setup/purchase).

The alpha installer is unsigned and provided for evaluation. Dependencies are pinned for this build and must be reviewed and updated through pull requests. The stable release gate still requires a complete component inventory, license review, clean VM install tests, and code signing.

# Third-party notices

The desktop interface depends on PySide6 / Qt for Python. The PySide6 distribution offers LGPL-3.0-only, GPL-2.0-only, or GPL-3.0-only licensing choices. Before distributing frozen binaries, maintainers must complete a license compatibility review, include the applicable notices and license texts, preserve library replacement/relinking rights where required, and verify the exact shipped Qt modules and transitive licenses. See the [PySide6 project page](https://pypi.org/project/PySide6/) and Qt for Python licensing terms.

PyInstaller is used by the Windows build workflow and is licensed under GPL with a special exception for applications it packages. Its license and any bundled bootloader notices must be included in release materials. See the [PyInstaller project page](https://pypi.org/project/pyinstaller/).

Inno Setup is used to create Windows installers. Review its current license and commercial licensing request before operating the build pipeline; do not assume that the installer source being public waives obligations for a commercial product. See [Inno Setup's licensing information](https://jrsoftware.org/inno-setup/purchase).

No prebuilt installer should be published until this review is complete. Dependencies are pinned for the initial build workflow but must still be reviewed and updated through pull requests.

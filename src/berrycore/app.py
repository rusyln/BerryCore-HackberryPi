import argparse, json, platform, shutil, sys
from . import __version__

def diagnostics():
    try: import PyQt5; qt='available'
    except ImportError: qt='missing (install python3-pyqt5 or PyQt5)'
    try: import psutil; ps='available'
    except ImportError: ps='missing (install python3-psutil)'
    print(f'BerryCore {__version__} diagnostics\nPython: {sys.version.split()[0]}\nArchitecture: {platform.machine()}\nQt: {qt}\npsutil: {ps}')
    for cmd in ('iw','ip','lsblk','lsusb','vcgencmd','fastfetch'):
        print(f'{cmd}: {shutil.which(cmd) or "not installed"}')
    for path,name in (('/proc/device-tree/model','device tree'),('/sys/class/thermal','thermal sensors'),('/sys/class/power_supply','battery interfaces')):
        import os; print(f'{name}: {"available" if os.path.exists(path) else "not detected"}')

def main(argv=None):
    parser=argparse.ArgumentParser(prog='berrycore',description='Hackberry Pi Hardware Monitoring HUD')
    group=parser.add_mutually_exclusive_group(); group.add_argument('--fullscreen',action='store_true'); group.add_argument('--windowed',action='store_true')
    parser.add_argument('--demo',action='store_true'); parser.add_argument('--version',action='version',version=f'BerryCore {__version__}'); parser.add_argument('--diagnostics',action='store_true')
    args=parser.parse_args(argv)
    if args.diagnostics: diagnostics(); return 0
    try: from PyQt5.QtWidgets import QApplication
    except ImportError:
        print('BerryCore needs PyQt5. Install your distribution package (for example: sudo apt install python3-pyqt5 python3-psutil).',file=sys.stderr); return 2
    from .ui.main_window import MainWindow
    app=QApplication(sys.argv[:1]); app.setApplicationName('BerryCore')
    # In the absence of a device-specific marker, use a regular desktop window.
    fullscreen=args.fullscreen
    window=MainWindow(demo=args.demo,fullscreen=fullscreen); window.show()
    return app.exec_()

if __name__=='__main__': raise SystemExit(main())

"""Rebuild every executable analysis artifact using the current Python interpreter."""
from pathlib import Path
import argparse,subprocess,sys
HERE=Path(__file__).resolve().parent

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--skip-animation',action='store_true');ap.add_argument('--report',action='store_true');args=ap.parse_args()
    scripts=['analyse.py','symbolic_derivation.py','build_cad.py']
    if not args.skip_animation:scripts.append('animate.py')
    if args.report:scripts.append('build_report.py')
    for name in scripts:
        print(f'Running {name}',flush=True);subprocess.run([sys.executable,str(HERE/name)],check=True)
    print('Build completed. See 04_Results/data for validation logs.')
if __name__=='__main__':main()

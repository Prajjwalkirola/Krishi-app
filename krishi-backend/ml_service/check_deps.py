import sys
import subprocess

def check_dependencies():
    required = [
        'fastapi', 'uvicorn', 'numpy', 'pandas', 
        'scikit-learn', 'tensorflow', 'opencv-python-headless'
    ]
    missing = []
    
    for pkg in required:
        try:
            __import__(pkg.replace('-', '_'))
        except ImportError:
            missing.append(pkg)
    
    if missing:
        print(f"Missing dependencies: {', '.join(missing)}")
        print("Installing...")
        subprocess.check_call([sys.executable, '-m', 'pip', 'install'] + missing)
    else:
        print("All dependencies installed!")

if __name__ == '__main__':
    check_dependencies()

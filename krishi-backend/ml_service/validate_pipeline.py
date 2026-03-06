import sys
import os
import importlib.util


def check_module(module_name):
    """Check if a Python module can be imported."""
    spec = importlib.util.find_spec(module_name)
    return spec is not None


def validate_pipeline():
    """Validate all pipeline components."""
    print('=' * 60)
    print('KRISHI ML PIPELINE VALIDATION')
    print('=' * 60)

    errors = []
    warnings = []

    # Check Python version
    print('\n[1] Checking Python version...')
    if sys.version_info >= (3, 8):
        print(f"[OK] Python {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}")
    else:
        errors.append('Python 3.8+ required')

    # Check required packages
    print('\n[2] Checking required packages...')
    required_packages = {
        'fastapi': 'fastapi',
        'uvicorn': 'uvicorn',
        'tensorflow': 'tensorflow',
        'numpy': 'numpy',
        'pandas': 'pandas',
        'scikit-learn': 'sklearn',
        'opencv-python': 'cv2',
        'pillow': 'PIL',
        'pydantic': 'pydantic',
        'python-dotenv': 'dotenv',
        'requests': 'requests',
    }

    for package, import_name in required_packages.items():
        if check_module(import_name):
            print(f'[OK] {package}')
        else:
            errors.append(f'Missing package: {package}')

    # Check directory structure
    print('\n[3] Checking directory structure...')
    required_dirs = [
        'pipelines', 'routes', 'services', 'schemas',
        'core', 'utils', 'models', 'config'
    ]

    for dir_name in required_dirs:
        if os.path.exists(dir_name):
            print(f'[OK] {dir_name}/')
        else:
            warnings.append(f'Missing directory: {dir_name}/')

    # Check pipeline files
    print('\n[4] Checking pipeline files...')
    pipeline_files = [
        'pipelines/__init__.py',
        'pipelines/disease_pipeline.py',
        'pipelines/soil_pipeline.py',
        'pipelines/weather_pipeline.py',
        'pipelines/yield_pipeline.py',
        'pipelines/orchestrator.py'
    ]

    for file_path in pipeline_files:
        if os.path.exists(file_path):
            print(f'[OK] {file_path}')
        else:
            errors.append(f'Missing file: {file_path}')

    # Check schema files
    print('\n[5] Checking schema files...')
    schema_files = [
        'schemas/disease_schema.py',
        'schemas/soil_schema.py',
        'schemas/weather_schema.py',
        'schemas/yield_schema.py'
    ]

    for file_path in schema_files:
        if os.path.exists(file_path):
            print(f'[OK] {file_path}')
        else:
            errors.append(f'Missing file: {file_path}')

    # Check core files
    print('\n[6] Checking core files...')
    core_files = [
        'core/neural_engine.py',
        'core/config.py',
        'core/logger.py'
    ]

    for file_path in core_files:
        if os.path.exists(file_path):
            print(f'[OK] {file_path}')
        else:
            errors.append(f'Missing file: {file_path}')

    # Check environment file
    print('\n[7] Checking environment configuration...')
    if os.path.exists('.env'):
        print('[OK] .env file exists')
        with open('.env', 'r', encoding='utf-8', errors='ignore') as f:
            env_content = f.read()
            required_vars = ['DATA_GOV_API_KEY', 'OPENROUTER_API_KEY', 'DATABASE_URL']
            for var in required_vars:
                if var in env_content:
                    print(f'[OK] {var} configured')
                else:
                    warnings.append(f'Missing env var: {var}')
    else:
        errors.append('Missing .env file')

    # Check app.py
    print('\n[8] Checking main application...')
    if os.path.exists('app.py'):
        print('[OK] app.py exists')
    else:
        errors.append('Missing app.py')

    # Summary
    print('\n' + '=' * 60)
    print('VALIDATION SUMMARY')
    print('=' * 60)

    if not errors and not warnings:
        print('\n[OK] ALL CHECKS PASSED - Pipeline is ready!')
        return 0

    if warnings:
        print(f'\n[WARN] WARNINGS ({len(warnings)}):')
        for warning in warnings:
            print(f'  - {warning}')

    if errors:
        print(f'\n[ERROR] ERRORS ({len(errors)}):')
        for error in errors:
            print(f'  - {error}')
        print('\nPipeline validation FAILED. Fix errors before running.')
        return 1

    print('\nPipeline validation completed with warnings.')
    return 0


if __name__ == '__main__':
    sys.exit(validate_pipeline())

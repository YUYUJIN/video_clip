import os
import importlib

EXTEND_DIR = os.path.dirname(__file__)


def get_available_options():
    """extend_option/ 하위 모듈 폴더들을 스캔해서 목록 반환."""
    options = []
    for name in sorted(os.listdir(EXTEND_DIR)):
        module_dir = os.path.join(EXTEND_DIR, name)
        if os.path.isdir(module_dir) and os.path.exists(os.path.join(module_dir, "__init__.py")):
            options.append(name)
    return options


def load_option(name):
    """이름으로 extend_option 모듈을 로드해서 반환."""
    return importlib.import_module(f"extend_option.{name}")


def run_option(name, recording_folder):
    """모듈의 process()를 호출하고, 결과를 recording_folder/{name}/ 에 저장."""
    if name == "none":
        return None
    module = load_option(name)
    output_dir = os.path.join(recording_folder, name)
    os.makedirs(output_dir, exist_ok=True)
    return module.process(recording_folder, output_dir)

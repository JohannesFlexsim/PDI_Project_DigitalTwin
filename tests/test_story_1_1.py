"""
Tests for Story 1.1 — Setup do Ambiente e Estrutura de Módulos
Verifica AC1, AC2, AC3
"""

import os
import importlib
import sys


PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC_DIR = os.path.join(PROJECT_ROOT, "src")


# ─── AC2: Estrutura de arquivos ────────────────────────────────────────────────

def test_requirements_txt_exists():
    """AC1/AC2: requirements.txt deve existir."""
    assert os.path.isfile(os.path.join(PROJECT_ROOT, "requirements.txt"))


def test_requirements_contains_ultralytics():
    """AC1: requirements.txt deve conter ultralytics."""
    req_path = os.path.join(PROJECT_ROOT, "requirements.txt")
    content = open(req_path).read()
    assert "ultralytics" in content


def test_requirements_contains_opencv():
    """AC1: requirements.txt deve conter opencv-python."""
    req_path = os.path.join(PROJECT_ROOT, "requirements.txt")
    content = open(req_path).read()
    assert "opencv-python" in content


def test_requirements_contains_numpy():
    """AC1: requirements.txt deve conter numpy."""
    req_path = os.path.join(PROJECT_ROOT, "requirements.txt")
    content = open(req_path).read()
    assert "numpy" in content


def test_main_py_exists():
    """AC2: src/main.py deve existir."""
    assert os.path.isfile(os.path.join(SRC_DIR, "main.py"))


def test_capture_py_exists():
    """AC2: src/capture.py deve existir."""
    assert os.path.isfile(os.path.join(SRC_DIR, "capture.py"))


def test_detector_py_exists():
    """AC2: src/detector.py deve existir."""
    assert os.path.isfile(os.path.join(SRC_DIR, "detector.py"))


def test_tcp_client_py_exists():
    """AC2: src/tcp_client.py deve existir."""
    assert os.path.isfile(os.path.join(SRC_DIR, "tcp_client.py"))


# ─── AC3: Variáveis de configuração em main.py ────────────────────────────────

def _load_main_module():
    if SRC_DIR not in sys.path:
        sys.path.insert(0, SRC_DIR)
    if "main" in sys.modules:
        del sys.modules["main"]
    return importlib.import_module("main")


def test_config_camera_index():
    """AC3: main.py deve ter CAMERA_INDEX."""
    main = _load_main_module()
    assert hasattr(main, "CAMERA_INDEX")


def test_config_frame_skip():
    """AC3: main.py deve ter FRAME_SKIP."""
    main = _load_main_module()
    assert hasattr(main, "FRAME_SKIP")


def test_config_confidence_threshold():
    """AC3: main.py deve ter CONFIDENCE_THRESHOLD."""
    main = _load_main_module()
    assert hasattr(main, "CONFIDENCE_THRESHOLD")


def test_config_flexsim_host():
    """AC3: main.py deve ter FLEXSIM_HOST."""
    main = _load_main_module()
    assert hasattr(main, "FLEXSIM_HOST")


def test_config_flexsim_port():
    """AC3: main.py deve ter FLEXSIM_PORT."""
    main = _load_main_module()
    assert hasattr(main, "FLEXSIM_PORT")


def test_config_reconnect_attempts():
    """AC3: main.py deve ter RECONNECT_ATTEMPTS."""
    main = _load_main_module()
    assert hasattr(main, "RECONNECT_ATTEMPTS")


def test_config_reconnect_delay():
    """AC3: main.py deve ter RECONNECT_DELAY."""
    main = _load_main_module()
    assert hasattr(main, "RECONNECT_DELAY")


def test_config_values_are_valid():
    """AC3: valores de configuração devem ser do tipo correto."""
    main = _load_main_module()
    assert isinstance(main.CAMERA_INDEX, int)
    assert isinstance(main.FRAME_SKIP, int) and main.FRAME_SKIP > 0
    assert 0.0 < main.CONFIDENCE_THRESHOLD <= 1.0
    assert isinstance(main.FLEXSIM_HOST, str) and len(main.FLEXSIM_HOST) > 0
    assert isinstance(main.FLEXSIM_PORT, int) and main.FLEXSIM_PORT > 0
    assert isinstance(main.RECONNECT_ATTEMPTS, int) and main.RECONNECT_ATTEMPTS > 0
    assert main.RECONNECT_DELAY > 0

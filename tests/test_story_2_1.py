"""
Tests for Story 2.1 — Captura de Frames via Webcam
Cobre AC1, AC2, AC3 usando mocks de cv2.VideoCapture
"""

import sys
import os
import numpy as np
from unittest.mock import MagicMock, patch, PropertyMock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from capture import Capture


def _make_mock_cap(is_opened: bool = True, read_success: bool = True):
    """Cria um mock de cv2.VideoCapture."""
    mock_cap = MagicMock()
    mock_cap.isOpened.return_value = is_opened
    fake_frame = np.zeros((480, 640, 3), dtype=np.uint8)
    mock_cap.read.return_value = (read_success, fake_frame if read_success else None)
    return mock_cap


# ─── AC1: Câmera disponível — start() retorna True ────────────────────────────

def test_start_returns_true_when_camera_available():
    """AC1: start() deve retornar True quando câmera abre com sucesso."""
    with patch("capture.cv2.VideoCapture", return_value=_make_mock_cap(is_opened=True)):
        cap = Capture(camera_index=0, frame_skip=3)
        assert cap.start() is True


def test_start_opens_correct_camera_index():
    """AC1: start() deve abrir a câmera no índice correto."""
    with patch("capture.cv2.VideoCapture") as mock_vc:
        mock_vc.return_value = _make_mock_cap(is_opened=True)
        cap = Capture(camera_index=2, frame_skip=3)
        cap.start()
        mock_vc.assert_called_once_with(2)


def test_read_frame_returns_ndarray_after_start():
    """AC1: read_frame() deve retornar ndarray válido após start() bem-sucedido."""
    with patch("capture.cv2.VideoCapture", return_value=_make_mock_cap()):
        cap = Capture(camera_index=0, frame_skip=1)
        cap.start()
        frame = cap.read_frame()
        assert isinstance(frame, np.ndarray)


# ─── AC2: Frame skip — só retorna frame a cada N frames ───────────────────────

def test_frame_skip_returns_none_for_skipped_frames():
    """AC2: read_frame() deve retornar None para frames que não atingem o skip."""
    with patch("capture.cv2.VideoCapture", return_value=_make_mock_cap()):
        cap = Capture(camera_index=0, frame_skip=3)
        cap.start()

        # Frame 1 → count=1, 1%3 != 0 → None
        result1 = cap.read_frame()
        assert result1 is None

        # Frame 2 → count=2, 2%3 != 0 → None
        result2 = cap.read_frame()
        assert result2 is None


def test_frame_skip_returns_frame_at_skip_boundary():
    """AC2: read_frame() deve retornar frame quando frame_count % frame_skip == 0."""
    with patch("capture.cv2.VideoCapture", return_value=_make_mock_cap()):
        cap = Capture(camera_index=0, frame_skip=3)
        cap.start()

        cap.read_frame()  # frame 1 → None
        cap.read_frame()  # frame 2 → None
        result3 = cap.read_frame()  # frame 3 → deve retornar frame

        assert isinstance(result3, np.ndarray)


def test_frame_skip_pattern_over_multiple_cycles():
    """AC2: Padrão de skip deve se repetir em múltiplos ciclos."""
    with patch("capture.cv2.VideoCapture", return_value=_make_mock_cap()):
        cap = Capture(camera_index=0, frame_skip=3)
        cap.start()

        results = [cap.read_frame() for _ in range(9)]
        frames_returned = [r for r in results if r is not None]
        frames_skipped = [r for r in results if r is None]

        assert len(frames_returned) == 3   # frames 3, 6, 9
        assert len(frames_skipped) == 6    # frames 1,2, 4,5, 7,8


def test_frame_count_increments_for_all_frames():
    """AC2: frame_count deve incrementar para todos os frames, incluindo os pulados."""
    with patch("capture.cv2.VideoCapture", return_value=_make_mock_cap()):
        cap = Capture(camera_index=0, frame_skip=3)
        cap.start()

        for _ in range(5):
            cap.read_frame()

        assert cap.frame_count == 5


# ─── AC3: Câmera indisponível ─────────────────────────────────────────────────

def test_start_returns_false_when_camera_unavailable(capsys):
    """AC3: start() deve retornar False quando câmera não está disponível."""
    with patch("capture.cv2.VideoCapture", return_value=_make_mock_cap(is_opened=False)):
        cap = Capture(camera_index=0, frame_skip=3)
        result = cap.start()
        assert result is False


def test_start_logs_error_when_camera_unavailable(capsys):
    """AC3: start() deve logar mensagem de erro clara quando câmera indisponível."""
    with patch("capture.cv2.VideoCapture", return_value=_make_mock_cap(is_opened=False)):
        cap = Capture(camera_index=0, frame_skip=3)
        cap.start()
        captured = capsys.readouterr()
        assert "ERRO" in captured.out
        assert "0" in captured.out  # índice da câmera na mensagem


def test_read_frame_returns_none_without_start():
    """AC3: read_frame() deve retornar None se start() não foi chamado."""
    cap = Capture(camera_index=0, frame_skip=3)
    assert cap.read_frame() is None


def test_release_closes_camera():
    """Garantia: release() deve chamar release() no VideoCapture."""
    mock_cap = _make_mock_cap()
    with patch("capture.cv2.VideoCapture", return_value=mock_cap):
        cap = Capture(camera_index=0, frame_skip=3)
        cap.start()
        cap.release()
        mock_cap.release.assert_called_once()


def test_read_frame_returns_none_on_read_failure():
    """Robustez: read_frame() deve retornar None se cap.read() falha."""
    with patch("capture.cv2.VideoCapture", return_value=_make_mock_cap(read_success=False)):
        cap = Capture(camera_index=0, frame_skip=1)
        cap.start()
        assert cap.read_frame() is None

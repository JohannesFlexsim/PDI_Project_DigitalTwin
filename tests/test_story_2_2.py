"""
Tests for Story 2.2 — Detecção de Objetos com YOLOv8
Cobre AC1, AC2, AC3 usando mocks de ultralytics.YOLO
"""

import sys
import os
import numpy as np
from unittest.mock import MagicMock, patch

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from detector import Detector


def _make_fake_frame() -> np.ndarray:
    return np.zeros((480, 640, 3), dtype=np.uint8)


def _make_mock_box(confidence: float, class_id: int) -> MagicMock:
    box = MagicMock()
    box.conf = [confidence]
    box.cls = [class_id]
    return box


def _make_mock_result(boxes_data: list, names: dict) -> MagicMock:
    """Cria um mock de result do YOLO com boxes e names."""
    result = MagicMock()
    result.names = names
    result.boxes = [_make_mock_box(conf, cls_id) for conf, cls_id in boxes_data]
    return result


def _make_mock_yolo(results: list) -> MagicMock:
    mock_yolo = MagicMock()
    mock_yolo.return_value = results  # YOLO(model_name) retorna instância
    mock_instance = mock_yolo.return_value
    mock_instance.predict.return_value = results
    return mock_yolo, mock_instance


# ─── AC1: Retorna DetectionResult com campos corretos ─────────────────────────

def test_detect_returns_list():
    """AC1: detect() deve retornar uma lista."""
    det = Detector(confidence_threshold=0.5)
    names = {0: "produto_A"}
    mock_result = _make_mock_result([(0.9, 0)], names)

    mock_model = MagicMock()
    mock_model.predict.return_value = [mock_result]
    det._model = mock_model

    result = det.detect(_make_fake_frame())
    assert isinstance(result, list)


def test_detect_result_has_object_field():
    """AC1: cada item deve ter campo 'object'."""
    det = Detector(confidence_threshold=0.5)
    names = {0: "produto_A"}
    mock_result = _make_mock_result([(0.9, 0)], names)
    det._model = MagicMock()
    det._model.predict.return_value = [mock_result]

    result = det.detect(_make_fake_frame())
    assert "object" in result[0]
    assert result[0]["object"] == "produto_A"


def test_detect_result_has_confidence_field():
    """AC1: cada item deve ter campo 'confidence'."""
    det = Detector(confidence_threshold=0.5)
    names = {0: "produto_A"}
    mock_result = _make_mock_result([(0.9, 0)], names)
    det._model = MagicMock()
    det._model.predict.return_value = [mock_result]

    result = det.detect(_make_fake_frame())
    assert "confidence" in result[0]
    assert abs(result[0]["confidence"] - 0.9) < 0.01


def test_detect_result_has_timestamp_field():
    """AC1: cada item deve ter campo 'timestamp' do tipo float."""
    det = Detector(confidence_threshold=0.5)
    names = {0: "produto_A"}
    mock_result = _make_mock_result([(0.9, 0)], names)
    det._model = MagicMock()
    det._model.predict.return_value = [mock_result]

    result = det.detect(_make_fake_frame())
    assert "timestamp" in result[0]
    assert isinstance(result[0]["timestamp"], float)


# ─── AC2: Filtro de confiança ─────────────────────────────────────────────────

def test_detect_filters_low_confidence():
    """AC2: detecções abaixo do threshold não devem ser incluídas."""
    det = Detector(confidence_threshold=0.5)
    names = {0: "produto_A"}
    # confiança 0.3 < 0.5 → deve ser filtrada
    mock_result = _make_mock_result([(0.3, 0)], names)
    det._model = MagicMock()
    det._model.predict.return_value = [mock_result]

    result = det.detect(_make_fake_frame())
    assert result == []


def test_detect_includes_detection_at_threshold():
    """AC2: detecção exatamente no threshold deve ser incluída."""
    det = Detector(confidence_threshold=0.5)
    names = {0: "produto_A"}
    mock_result = _make_mock_result([(0.5, 0)], names)
    det._model = MagicMock()
    det._model.predict.return_value = [mock_result]

    result = det.detect(_make_fake_frame())
    assert len(result) == 1


def test_detect_filters_mixed_confidences():
    """AC2: deve retornar apenas detecções acima do threshold numa lista mista."""
    det = Detector(confidence_threshold=0.5)
    names = {0: "produto_A", 1: "produto_B", 2: "produto_C"}
    # 0.8 passa, 0.3 não passa, 0.6 passa
    mock_result = _make_mock_result([(0.8, 0), (0.3, 1), (0.6, 2)], names)
    det._model = MagicMock()
    det._model.predict.return_value = [mock_result]

    result = det.detect(_make_fake_frame())
    assert len(result) == 2
    objects = [r["object"] for r in result]
    assert "produto_A" in objects
    assert "produto_C" in objects
    assert "produto_B" not in objects


# ─── AC3: Nenhuma detecção — lista vazia sem erros ────────────────────────────

def test_detect_returns_empty_list_when_no_detections():
    """AC3: deve retornar lista vazia sem erros quando não há detecções."""
    det = Detector(confidence_threshold=0.5)
    mock_result = _make_mock_result([], {})
    det._model = MagicMock()
    det._model.predict.return_value = [mock_result]

    result = det.detect(_make_fake_frame())
    assert result == []


def test_detect_returns_empty_list_when_model_not_loaded():
    """AC3: deve retornar lista vazia sem erros se modelo não foi carregado."""
    det = Detector(confidence_threshold=0.5)
    result = det.detect(_make_fake_frame())
    assert result == []


def test_detect_does_not_raise_on_empty_results():
    """AC3: detect() não deve levantar exceção em nenhum cenário."""
    det = Detector(confidence_threshold=0.5)
    det._model = MagicMock()
    det._model.predict.return_value = []

    try:
        result = det.detect(_make_fake_frame())
        assert result == []
    except Exception as e:
        assert False, f"detect() levantou exceção inesperada: {e}"


# ─── load_model ───────────────────────────────────────────────────────────────

def test_load_model_sets_internal_model():
    """load_model() deve definir _model internamente."""
    det = Detector()
    with patch("detector.YOLO", MagicMock(return_value=MagicMock())):
        det.load_model("yolov8n.pt")
        assert det._model is not None

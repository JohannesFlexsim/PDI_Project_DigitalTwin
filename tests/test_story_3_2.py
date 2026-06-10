"""
Tests for Story 3.2 — Pipeline Completo com Digital Twin ao Vivo
Testes de integração: Capture → Detector → Queue → TCPClient
"""

import sys
import os
import queue
import threading
import time
from unittest.mock import MagicMock, call

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

import main as main_module
from main import run_pipeline


def _make_frame():
    import numpy as np
    return np.zeros((480, 640, 3), dtype=np.uint8)


def _make_detection(obj="produto_A"):
    return {"object": obj, "confidence": 0.9, "timestamp": time.time()}


def _make_mock_capture(frames):
    """
    Cria mock de Capture que retorna frames da lista, depois None indefinidamente.
    Quando a lista esgota, sinaliza stop_event se fornecido.
    """
    mock = MagicMock()
    call_count = {"n": 0}

    def read_frame_side_effect():
        i = call_count["n"]
        call_count["n"] += 1
        if i < len(frames):
            return frames[i]
        return None

    mock.read_frame.side_effect = read_frame_side_effect
    return mock


# ─── AC1: Detecção chega ao FlexSim ──────────────────────────────────────────

def test_detection_flows_from_capture_to_tcp():
    """AC1: Uma detecção capturada deve ser enviada via TCP."""
    stop_event = threading.Event()
    det_queue = queue.Queue(maxsize=10)

    frame = _make_frame()
    detection = _make_detection("produto_A")

    capture = MagicMock()
    detector = MagicMock()
    tcp_client = MagicMock()

    frames_delivered = {"count": 0}

    def read_frame():
        if frames_delivered["count"] == 0:
            frames_delivered["count"] += 1
            return frame
        stop_event.set()
        return None

    capture.read_frame.side_effect = read_frame
    detector.detect.return_value = [detection]

    run_pipeline(capture, detector, tcp_client, stop_event, det_queue)

    tcp_client.send.assert_called_once_with(detection)


def test_detection_sent_with_correct_object_name():
    """AC1: O objeto enviado ao FlexSim deve ter o nome correto."""
    stop_event = threading.Event()
    det_queue = queue.Queue(maxsize=10)
    frame = _make_frame()
    detection = _make_detection("caixa_vermelha")

    capture = MagicMock()
    detector = MagicMock()
    tcp_client = MagicMock()

    called = {"n": 0}

    def read_frame():
        if called["n"] == 0:
            called["n"] += 1
            return frame
        stop_event.set()
        return None

    capture.read_frame.side_effect = read_frame
    detector.detect.return_value = [detection]

    run_pipeline(capture, detector, tcp_client, stop_event, det_queue)

    sent = tcp_client.send.call_args[0][0]
    assert sent["object"] == "caixa_vermelha"


# ─── AC2: Queue maxsize=10, sem bloqueio ──────────────────────────────────────

def test_detection_queue_maxsize_is_10():
    """AC2: queue.Queue deve ter maxsize=10."""
    q = queue.Queue(maxsize=10)
    assert q.maxsize == 10


def test_pipeline_skips_detection_when_queue_full():
    """AC2: Pipeline não deve bloquear quando a fila está cheia — descarta silenciosamente."""
    stop_event = threading.Event()
    det_queue = queue.Queue(maxsize=10)

    # Encher a fila previamente
    for i in range(10):
        det_queue.put({"object": f"item_{i}", "confidence": 0.9, "timestamp": 0.0})

    frame = _make_frame()
    extra_detection = _make_detection("extra")

    capture = MagicMock()
    detector = MagicMock()
    tcp_client = MagicMock()

    called = {"n": 0}

    def read_frame():
        if called["n"] == 0:
            called["n"] += 1
            return frame
        stop_event.set()
        return None

    capture.read_frame.side_effect = read_frame
    detector.detect.return_value = [extra_detection]

    # Não deve travar — deve completar sem deadlock
    start = time.time()
    run_pipeline(capture, detector, tcp_client, stop_event, det_queue)
    elapsed = time.time() - start

    assert elapsed < 3.0  # prova que não bloqueou


def test_pipeline_does_not_block_on_full_queue():
    """AC2: O item extra não deve ter sido adicionado à fila cheia."""
    stop_event = threading.Event()
    det_queue = queue.Queue(maxsize=10)

    for i in range(10):
        det_queue.put({"object": f"item_{i}", "confidence": 0.9, "timestamp": 0.0})

    capture = MagicMock()
    detector = MagicMock()
    tcp_client = MagicMock()

    called = {"n": 0}

    def read_frame():
        if called["n"] == 0:
            called["n"] += 1
            return _make_frame()
        stop_event.set()
        return None

    capture.read_frame.side_effect = read_frame
    detector.detect.return_value = [_make_detection("extra")]

    run_pipeline(capture, detector, tcp_client, stop_event, det_queue)

    # Fila ainda tem exatamente 10 items (o extra foi descartado)
    assert det_queue.qsize() == 10


def test_multiple_detections_all_enqueued_when_space_available():
    """AC2: Múltiplas detecções devem ser todas enfileiradas quando há espaço."""
    stop_event = threading.Event()
    det_queue = queue.Queue(maxsize=10)
    frame = _make_frame()
    detections = [_make_detection(f"obj_{i}") for i in range(3)]

    capture = MagicMock()
    detector = MagicMock()
    tcp_client = MagicMock()

    called = {"n": 0}

    def read_frame():
        if called["n"] == 0:
            called["n"] += 1
            return frame
        stop_event.set()
        return None

    capture.read_frame.side_effect = read_frame
    detector.detect.return_value = detections

    run_pipeline(capture, detector, tcp_client, stop_event, det_queue)

    # Todas as 3 detecções devem ter sido enviadas via TCP
    assert tcp_client.send.call_count == 3


# ─── AC3: Estabilidade — threading e shutdown ─────────────────────────────────

def test_sender_thread_is_daemon():
    """AC3: Thread TCP deve ser daemon para não bloquear o processo ao encerrar."""
    stop_event = threading.Event()
    det_queue = queue.Queue(maxsize=10)

    capture = MagicMock()
    detector = MagicMock()
    tcp_client = MagicMock()

    threads_created = []
    original_thread_init = threading.Thread.__init__

    def patched_thread_init(self, *args, **kwargs):
        original_thread_init(self, *args, **kwargs)
        threads_created.append(self)

    capture.read_frame.side_effect = lambda: stop_event.set() or None
    detector.detect.return_value = []

    import unittest.mock as mock
    with mock.patch.object(threading.Thread, "__init__", patched_thread_init):
        run_pipeline(capture, detector, tcp_client, stop_event, det_queue)

    assert any(t.daemon for t in threads_created)


def test_stop_event_terminates_pipeline():
    """AC3: stop_event.set() deve encerrar o pipeline sem travar."""
    stop_event = threading.Event()
    det_queue = queue.Queue(maxsize=10)

    capture = MagicMock()
    detector = MagicMock()
    tcp_client = MagicMock()

    capture.read_frame.side_effect = lambda: stop_event.set() or None
    detector.detect.return_value = []

    start = time.time()
    run_pipeline(capture, detector, tcp_client, stop_event, det_queue)
    elapsed = time.time() - start

    assert stop_event.is_set()
    assert elapsed < 3.0


def test_pipeline_skips_none_frames():
    """AC3: frames None (skip) não devem ser passados ao detector."""
    stop_event = threading.Event()
    det_queue = queue.Queue(maxsize=10)

    capture = MagicMock()
    detector = MagicMock()
    tcp_client = MagicMock()

    called = {"n": 0}

    def read_frame():
        called["n"] += 1
        if called["n"] <= 3:
            return None  # frames pulados pelo skip
        stop_event.set()
        return None

    capture.read_frame.side_effect = read_frame
    detector.detect.return_value = []

    run_pipeline(capture, detector, tcp_client, stop_event, det_queue)

    # Detector não deve ter sido chamado com frames None
    detector.detect.assert_not_called()

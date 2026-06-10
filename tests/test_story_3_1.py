"""
Tests for Story 3.1 — Cliente TCP que Conecta ao FlexSim
Cobre AC1, AC2, AC3 com mocks de socket
"""

import sys
import os
import time
from unittest.mock import MagicMock, patch, call

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from tcp_client import TCPClient


def _make_detection(obj: str = "produto_A", timestamp: float = 1710600000.123) -> dict:
    return {"object": obj, "confidence": 0.9, "timestamp": timestamp}


# ─── AC1: Conexão bem-sucedida ────────────────────────────────────────────────

def test_connect_returns_true_on_success():
    """AC1: connect() deve retornar True quando FlexSim aceita conexão."""
    with patch("tcp_client.socket.socket") as mock_sock_cls:
        mock_sock = MagicMock()
        mock_sock_cls.return_value = mock_sock
        client = TCPClient(host="localhost", port=5005)
        assert client.connect() is True


def test_connect_calls_correct_host_and_port():
    """AC1: connect() deve chamar socket.connect com host e porta corretos."""
    with patch("tcp_client.socket.socket") as mock_sock_cls:
        mock_sock = MagicMock()
        mock_sock_cls.return_value = mock_sock
        client = TCPClient(host="localhost", port=5005)
        client.connect()
        mock_sock.connect.assert_called_once_with(("localhost", 5005))


def test_connect_stores_socket_on_success():
    """AC1: connect() deve armazenar o socket internamente após conexão."""
    with patch("tcp_client.socket.socket") as mock_sock_cls:
        mock_sock = MagicMock()
        mock_sock_cls.return_value = mock_sock
        client = TCPClient()
        client.connect()
        assert client._sock is mock_sock


# ─── AC2: Formato da mensagem ─────────────────────────────────────────────────

def test_send_message_format():
    """AC2: send() deve enviar exatamente DETECTED:objeto,timestamp\\n."""
    with patch("tcp_client.socket.socket") as mock_sock_cls:
        mock_sock = MagicMock()
        mock_sock_cls.return_value = mock_sock
        client = TCPClient()
        client.connect()

        det = _make_detection("produto_A", 1710600000.123)
        client.send(det)

        expected = "DETECTED:produto_A,1710600000.123\n".encode("utf-8")
        mock_sock.sendall.assert_called_once_with(expected)


def test_send_message_ends_with_newline():
    """AC2: mensagem enviada deve terminar com \\n."""
    with patch("tcp_client.socket.socket") as mock_sock_cls:
        mock_sock = MagicMock()
        mock_sock_cls.return_value = mock_sock
        client = TCPClient()
        client.connect()

        client.send(_make_detection())
        sent_bytes = mock_sock.sendall.call_args[0][0]
        assert sent_bytes.endswith(b"\n")


def test_send_message_starts_with_detected():
    """AC2: mensagem enviada deve começar com DETECTED:."""
    with patch("tcp_client.socket.socket") as mock_sock_cls:
        mock_sock = MagicMock()
        mock_sock_cls.return_value = mock_sock
        client = TCPClient()
        client.connect()

        client.send(_make_detection("caixa", 1234567890.0))
        sent_bytes = mock_sock.sendall.call_args[0][0]
        assert sent_bytes.startswith(b"DETECTED:caixa,")


def test_send_returns_true_on_success():
    """AC2: send() deve retornar True quando envio bem-sucedido."""
    with patch("tcp_client.socket.socket") as mock_sock_cls:
        mock_sock_cls.return_value = MagicMock()
        client = TCPClient()
        client.connect()
        assert client.send(_make_detection()) is True


# ─── AC3: Reconexão automática ────────────────────────────────────────────────

def test_connect_retries_on_failure(capsys):
    """AC3: connect() deve tentar RECONNECT_ATTEMPTS vezes quando falha."""
    with patch("tcp_client.socket.socket") as mock_sock_cls:
        with patch("tcp_client.time.sleep"):
            mock_sock = MagicMock()
            mock_sock.connect.side_effect = OSError("recusado")
            mock_sock_cls.return_value = mock_sock

            client = TCPClient(reconnect_attempts=3, reconnect_delay=2)
            result = client.connect()

            assert result is False
            assert mock_sock.connect.call_count == 3


def test_connect_logs_each_failed_attempt(capsys):
    """AC3: connect() deve logar cada tentativa falha."""
    with patch("tcp_client.socket.socket") as mock_sock_cls:
        with patch("tcp_client.time.sleep"):
            mock_sock = MagicMock()
            mock_sock.connect.side_effect = OSError("recusado")
            mock_sock_cls.return_value = mock_sock

            client = TCPClient(reconnect_attempts=3, reconnect_delay=2)
            client.connect()

            output = capsys.readouterr().out
            assert "1/3" in output
            assert "2/3" in output
            assert "3/3" in output


def test_connect_sleeps_between_attempts():
    """AC3: connect() deve aguardar RECONNECT_DELAY entre tentativas."""
    with patch("tcp_client.socket.socket") as mock_sock_cls:
        with patch("tcp_client.time.sleep") as mock_sleep:
            mock_sock = MagicMock()
            mock_sock.connect.side_effect = OSError("recusado")
            mock_sock_cls.return_value = mock_sock

            client = TCPClient(reconnect_attempts=3, reconnect_delay=2)
            client.connect()

            # Deve dormir entre tentativas 1→2 e 2→3, mas não após a última
            assert mock_sleep.call_count == 2
            mock_sleep.assert_called_with(2)


def test_send_reconnects_if_socket_lost():
    """AC3: send() deve reconectar automaticamente se _sock for None."""
    with patch("tcp_client.socket.socket") as mock_sock_cls:
        mock_sock = MagicMock()
        mock_sock_cls.return_value = mock_sock

        client = TCPClient()
        client._sock = None  # simula conexão perdida

        result = client.send(_make_detection())

        assert result is True
        mock_sock.connect.assert_called_once()
        mock_sock.sendall.assert_called_once()


# ─── close() ─────────────────────────────────────────────────────────────────

def test_close_calls_socket_close():
    """close() deve chamar socket.close()."""
    with patch("tcp_client.socket.socket") as mock_sock_cls:
        mock_sock = MagicMock()
        mock_sock_cls.return_value = mock_sock

        client = TCPClient()
        client.connect()
        client.close()

        mock_sock.close.assert_called_once()
        assert client._sock is None

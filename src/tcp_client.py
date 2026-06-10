"""
TCPClient — Comunicação TCP com o FlexSim
"""

import socket
import time
from typing import Dict, Optional


class TCPClient:
    """
    Conecta ao servidor FlexSim e envia detecções via TCP.

    Formato da mensagem: DETECTED:nome_objeto,timestamp\\n
    """

    def __init__(
        self,
        host: str = "localhost",
        port: int = 5005,
        reconnect_attempts: int = 3,
        reconnect_delay: float = 2.0,
    ):
        self.host = host
        self.port = port
        self.reconnect_attempts = reconnect_attempts
        self.reconnect_delay = reconnect_delay
        self._sock: Optional[socket.socket] = None

    def connect(self) -> bool:
        """
        Tenta conectar ao servidor FlexSim.
        Retenta até reconnect_attempts vezes com intervalo reconnect_delay.

        Returns:
            True se conectou com sucesso, False após esgotar tentativas.
        """
        for attempt in range(1, self.reconnect_attempts + 1):
            try:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.connect((self.host, self.port))
                self._sock = sock
                print(f"[OK] Conectado ao FlexSim em {self.host}:{self.port}")
                return True
            except OSError as e:
                print(f"[AVISO] Tentativa {attempt}/{self.reconnect_attempts} falhou: {e}")
                if attempt < self.reconnect_attempts:
                    time.sleep(self.reconnect_delay)

        print(f"[ERRO] Não foi possível conectar ao FlexSim após {self.reconnect_attempts} tentativas.")
        return False

    def send(self, detection: Dict) -> bool:
        """
        Envia uma detecção ao FlexSim.

        Formato: DETECTED:nome_objeto,timestamp\\n

        Se a conexão estiver perdida, tenta reconectar antes de enviar.

        Returns:
            True se enviado com sucesso, False caso contrário.
        """
        if self._sock is None:
            print("[AVISO] Sem conexão. Tentando reconectar...")
            if not self.connect():
                return False

        message = f"DETECTED:{detection['object']},{detection['timestamp']}\n"
        try:
            self._sock.sendall(message.encode("utf-8"))
            return True
        except OSError as e:
            print(f"[ERRO] Falha ao enviar — conexão perdida: {e}")
            self._sock = None
            return False

    def close(self):
        """Encerra a conexão TCP."""
        if self._sock is not None:
            self._sock.close()
            self._sock = None

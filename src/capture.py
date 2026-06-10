"""
Capture — Módulo de captura de frames via webcam
"""

import cv2
from typing import Optional
import numpy as np


class Capture:
    """
    Captura frames da webcam com suporte a frame skip configurável.

    O frame skip é gerenciado internamente: read_frame() retorna o frame
    apenas quando frame_count % frame_skip == 0, e None nos demais casos.
    """

    def __init__(self, camera_index: int = 0, frame_skip: int = 3):
        self.camera_index = camera_index
        self.frame_skip = frame_skip
        self._cap: Optional[cv2.VideoCapture] = None
        self._frame_count: int = 0

    def start(self) -> bool:
        """
        Abre a câmera. Loga erro e retorna False se não disponível.

        Returns:
            True se a câmera abriu com sucesso, False caso contrário.
        """
        self._cap = cv2.VideoCapture(self.camera_index)
        if not self._cap.isOpened():
            print(f"[ERRO] Câmera {self.camera_index} não disponível. Verifique se a webcam está conectada.")
            self._cap = None
            return False
        print(f"[OK] Câmera {self.camera_index} iniciada.")
        return True

    def read_frame(self) -> Optional[np.ndarray]:
        """
        Lê o próximo frame da câmera aplicando frame skip.

        Retorna o frame apenas quando frame_count % frame_skip == 0.
        Retorna None para frames ignorados ou em caso de falha de leitura.

        Returns:
            np.ndarray com o frame se deve ser processado, None caso contrário.
        """
        if self._cap is None:
            return None

        ret, frame = self._cap.read()
        if not ret:
            return None

        self._frame_count += 1
        if self._frame_count % self.frame_skip != 0:
            return None

        return frame

    def release(self):
        """Libera os recursos da câmera."""
        if self._cap is not None:
            self._cap.release()
            self._cap = None
            print("[INFO] Câmera liberada.")

    @property
    def frame_count(self) -> int:
        """Número total de frames lidos (incluindo os ignorados pelo skip)."""
        return self._frame_count

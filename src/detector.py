"""
Detector — Detecção de objetos com YOLOv8
"""

import time
from typing import List, Dict
import numpy as np

try:
    from ultralytics import YOLO
except ImportError:
    YOLO = None


class Detector:
    """
    Executa inferência YOLOv8 e retorna detecções filtradas por confiança.

    Uso:
        detector = Detector(confidence_threshold=0.5)
        detector.load_model("yolov8n.pt")
        results = detector.detect(frame)
    """

    def __init__(self, confidence_threshold: float = 0.5):
        self.confidence_threshold = confidence_threshold
        self._model = None

    def load_model(self, model_name: str = "yolov8n.pt"):
        """
        Carrega o modelo YOLO. Deve ser chamado uma vez antes de detect().

        Args:
            model_name: Nome ou caminho do modelo (ex: 'yolov8n.pt').
        """
        if YOLO is None:
            raise ImportError("ultralytics não instalado. Execute: pip install ultralytics")
        self._model = YOLO(model_name)
        print(f"[OK] Modelo '{model_name}' carregado.")

    def detect(self, frame: np.ndarray) -> List[Dict]:
        """
        Executa inferência no frame e retorna detecções acima do threshold.

        Args:
            frame: Frame capturado pela webcam (np.ndarray BGR).

        Returns:
            Lista de dicts: [{"object": str, "confidence": float, "timestamp": float}, ...]
            Retorna lista vazia se nenhuma detecção passar o filtro ou modelo não carregado.
        """
        if self._model is None:
            return []

        results = self._model.predict(frame, verbose=False)
        detections = []

        for result in results:
            for box in result.boxes:
                confidence = float(box.conf[0])
                if confidence < self.confidence_threshold:
                    continue
                class_id = int(box.cls[0])
                object_name = result.names[class_id]
                detections.append({
                    "object": object_name,
                    "confidence": confidence,
                    "timestamp": time.time(),
                })

        return detections

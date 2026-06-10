"""
PDI Digital Twin — Entrypoint Principal
Executa: python src/main.py
"""

import queue
import threading

# ─── Configurações Centralizadas ───────────────────────────────────────────────
CAMERA_INDEX = 0            # Índice da webcam (0 = câmera padrão do laptop)
FRAME_SKIP = 3              # Inferência a cada N frames (reduz carga de CPU)
CONFIDENCE_THRESHOLD = 0.5  # Confiança mínima para aceitar uma detecção
FLEXSIM_HOST = "localhost"  # Host do servidor FlexSim
FLEXSIM_PORT = 5005         # Porta TCP do servidor FlexSim
RECONNECT_ATTEMPTS = 3      # Tentativas de reconexão TCP antes de desistir
RECONNECT_DELAY = 2         # Segundos entre tentativas de reconexão
# ───────────────────────────────────────────────────────────────────────────────


def run_pipeline(capture, detector, tcp_client, stop_event, detection_queue):
    """
    Loop principal do pipeline. Extraído para facilitar testes.

    Thread principal: lê frames → detecta → enfileira
    Thread TCP (daemon): lê fila → envia ao FlexSim
    """
    def tcp_sender():
        while not stop_event.is_set():
            try:
                result = detection_queue.get(timeout=0.5)
                tcp_client.send(result)
            except queue.Empty:
                continue

    sender_thread = threading.Thread(target=tcp_sender, daemon=True)
    sender_thread.start()

    print("[OK] Sistema iniciado. Pressione Ctrl+C para encerrar.")

    while not stop_event.is_set():
        frame = capture.read_frame()
        if frame is None:
            continue

        detections = detector.detect(frame)
        for det in detections:
            if not detection_queue.full():
                detection_queue.put(det)

    sender_thread.join(timeout=2)


def main():
    from capture import Capture
    from detector import Detector
    from tcp_client import TCPClient

    stop_event = threading.Event()
    detection_queue = queue.Queue(maxsize=10)

    capture = Capture(camera_index=CAMERA_INDEX, frame_skip=FRAME_SKIP)
    detector = Detector(confidence_threshold=CONFIDENCE_THRESHOLD)
    tcp_client = TCPClient(
        host=FLEXSIM_HOST,
        port=FLEXSIM_PORT,
        reconnect_attempts=RECONNECT_ATTEMPTS,
        reconnect_delay=RECONNECT_DELAY,
    )

    try:
        if not capture.start():
            print("[ERRO] Não foi possível iniciar a câmera. Encerrando.")
            return

        detector.load_model()

        if not tcp_client.connect():
            print("[ERRO] Não foi possível conectar ao FlexSim. Encerrando.")
            capture.release()
            return

        run_pipeline(capture, detector, tcp_client, stop_event, detection_queue)

    except KeyboardInterrupt:
        print("\n[INFO] Encerrando...")
    finally:
        stop_event.set()
        capture.release()
        tcp_client.close()
        print("[OK] Sistema encerrado.")


if __name__ == "__main__":
    main()

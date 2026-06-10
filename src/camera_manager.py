"""
Camera Manager - Gerencia captura e processamento de câmera
Fase 1: Acesso e captura básica da câmera
"""

import cv2
import time
from datetime import datetime
from typing import Optional, Tuple
import numpy as np


class CameraManager:
    """
    Gerencia o acesso e captura de frames da câmera
    """
    
    def __init__(self, device_id: int = 0, width: int = 640, height: int = 480, fps: int = 30):
        """
        Inicializa o gerenciador de câmera
        
        Args:
            device_id: ID da câmera (0 = câmera padrão)
            width: Largura do frame em pixels
            height: Altura do frame em pixels
            fps: Frames por segundo desejado
        """
        self.device_id = device_id
        self.width = width
        self.height = height
        self.fps = fps
        self.camera = None
        self.is_running = False
        self.frame_count = 0
        self.start_time = None
        
    def start(self) -> bool:
        """
        Inicia a câmera
        
        Returns:
            bool: True se iniciou com sucesso, False caso contrário
        """
        try:
            print(f"[INFO] Iniciando câmera (device {self.device_id})...")
            
            # Abrir câmera
            self.camera = cv2.VideoCapture(self.device_id)
            
            if not self.camera.isOpened():
                print(f"[ERRO] Não foi possível abrir a câmera {self.device_id}")
                return False
            
            # Configurar resolução
            self.camera.set(cv2.CAP_PROP_FRAME_WIDTH, self.width)
            self.camera.set(cv2.CAP_PROP_FRAME_HEIGHT, self.height)
            self.camera.set(cv2.CAP_PROP_FPS, self.fps)
            
            # Verificar configurações aplicadas
            actual_width = int(self.camera.get(cv2.CAP_PROP_FRAME_WIDTH))
            actual_height = int(self.camera.get(cv2.CAP_PROP_FRAME_HEIGHT))
            actual_fps = int(self.camera.get(cv2.CAP_PROP_FPS))
            
            print(f"[OK] Câmera iniciada!")
            print(f"    Resolução: {actual_width}x{actual_height}")
            print(f"    FPS: {actual_fps}")
            
            self.is_running = True
            self.start_time = time.time()
            self.frame_count = 0
            
            return True
            
        except Exception as e:
            print(f"[ERRO] Erro ao iniciar câmera: {e}")
            return False
    
    def capture_frame(self) -> Tuple[bool, Optional[np.ndarray]]:
        """
        Captura um frame da câmera
        
        Returns:
            Tuple[bool, Optional[np.ndarray]]: (sucesso, frame)
        """
        if not self.is_running or self.camera is None:
            print("[AVISO] Câmera não está iniciada")
            return False, None
        
        try:
            ret, frame = self.camera.read()
            
            if ret:
                self.frame_count += 1
                return True, frame
            else:
                print("[ERRO] Falha ao capturar frame")
                return False, None
                
        except Exception as e:
            print(f"[ERRO] Erro ao capturar frame: {e}")
            return False, None
    
    def get_frame_with_info(self) -> Tuple[bool, Optional[np.ndarray]]:
        """
        Captura frame e adiciona informações visuais
        
        Returns:
            Tuple[bool, Optional[np.ndarray]]: (sucesso, frame com info)
        """
        ret, frame = self.capture_frame()
        
        if not ret or frame is None:
            return False, None
        
        # Criar cópia para não modificar o original
        display_frame = frame.copy()
        
        # Adicionar informações no frame
        info_y = 30
        line_height = 30
        
        # Timestamp
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        cv2.putText(display_frame, f"Time: {timestamp}", 
                   (10, info_y), cv2.FONT_HERSHEY_SIMPLEX, 
                   0.6, (0, 255, 0), 2)
        
        # Contador de frames
        info_y += line_height
        cv2.putText(display_frame, f"Frame: {self.frame_count}", 
                   (10, info_y), cv2.FONT_HERSHEY_SIMPLEX, 
                   0.6, (0, 255, 0), 2)
        
        # FPS real
        if self.start_time:
            elapsed = time.time() - self.start_time
            current_fps = self.frame_count / elapsed if elapsed > 0 else 0
            info_y += line_height
            cv2.putText(display_frame, f"FPS: {current_fps:.1f}", 
                       (10, info_y), cv2.FONT_HERSHEY_SIMPLEX, 
                       0.6, (0, 255, 0), 2)
        
        # Resolução
        height, width = frame.shape[:2]
        info_y += line_height
        cv2.putText(display_frame, f"Resolucao: {width}x{height}", 
                   (10, info_y), cv2.FONT_HERSHEY_SIMPLEX, 
                   0.6, (0, 255, 0), 2)
        
        return True, display_frame
    
    def save_frame(self, frame: np.ndarray, filepath: str) -> bool:
        """
        Salva um frame em arquivo
        
        Args:
            frame: Frame a ser salvo
            filepath: Caminho do arquivo
            
        Returns:
            bool: True se salvou com sucesso
        """
        try:
            cv2.imwrite(filepath, frame)
            print(f"[OK] Frame salvo em: {filepath}")
            return True
        except Exception as e:
            print(f"[ERRO] Erro ao salvar frame: {e}")
            return False
    
    def get_camera_info(self) -> dict:
        """
        Retorna informações sobre a câmera
        
        Returns:
            dict: Informações da câmera
        """
        if not self.is_running or self.camera is None:
            return {}
        
        info = {
            'device_id': self.device_id,
            'width': int(self.camera.get(cv2.CAP_PROP_FRAME_WIDTH)),
            'height': int(self.camera.get(cv2.CAP_PROP_FRAME_HEIGHT)),
            'fps': int(self.camera.get(cv2.CAP_PROP_FPS)),
            'frame_count': self.frame_count,
            'is_running': self.is_running
        }
        
        if self.start_time:
            elapsed = time.time() - self.start_time
            info['elapsed_time'] = elapsed
            info['actual_fps'] = self.frame_count / elapsed if elapsed > 0 else 0
        
        return info
    
    def release(self):
        """
        Libera recursos da câmera
        """
        if self.camera is not None:
            print("[INFO] Liberando câmera...")
            self.camera.release()
            self.camera = None
            self.is_running = False
            print("[OK] Câmera liberada")
    
    def __del__(self):
        """
        Destrutor - garante que recursos sejam liberados
        """
        self.release()
    
    @staticmethod
    def list_available_cameras(max_test: int = 5) -> list:
        """
        Lista câmeras disponíveis no sistema
        
        Args:
            max_test: Número máximo de IDs para testar
            
        Returns:
            list: Lista de IDs de câmeras disponíveis
        """
        available = []
        print(f"[INFO] Testando câmeras disponíveis (0-{max_test-1})...")
        
        for i in range(max_test):
            cap = cv2.VideoCapture(i)
            if cap.isOpened():
                ret, _ = cap.read()
                if ret:
                    available.append(i)
                    print(f"  ✓ Câmera {i}: Disponível")
                else:
                    print(f"  ✗ Câmera {i}: Abriu mas não captura")
                cap.release()
            else:
                print(f"  ✗ Câmera {i}: Não disponível")
        
        return available
    
    @staticmethod
    def test_camera(device_id: int = 0, duration: int = 5) -> bool:
        """
        Testa uma câmera por alguns segundos
        
        Args:
            device_id: ID da câmera a testar
            duration: Duração do teste em segundos
            
        Returns:
            bool: True se o teste passou
        """
        print(f"\n[TESTE] Testando câmera {device_id} por {duration} segundos...")
        
        manager = CameraManager(device_id)
        
        if not manager.start():
            return False
        
        print("[TESTE] Pressione 'q' para encerrar o teste antes")
        
        start_time = time.time()
        frames_captured = 0
        
        try:
            while time.time() - start_time < duration:
                ret, frame = manager.get_frame_with_info()
                
                if not ret:
                    print("[TESTE] Falha na captura")
                    break
                
                frames_captured += 1
                
                # Mostrar frame
                cv2.imshow(f'Teste Camera {device_id}', frame)
                
                # Aguardar tecla (1ms)
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    print("[TESTE] Teste interrompido pelo usuário")
                    break
            
            elapsed = time.time() - start_time
            avg_fps = frames_captured / elapsed if elapsed > 0 else 0
            
            print(f"\n[RESULTADO]")
            print(f"  Frames capturados: {frames_captured}")
            print(f"  Tempo decorrido: {elapsed:.2f}s")
            print(f"  FPS médio: {avg_fps:.1f}")
            print(f"  Status: {'PASSOU ✓' if frames_captured > 0 else 'FALHOU ✗'}")
            
            return frames_captured > 0
            
        except Exception as e:
            print(f"[ERRO] Erro durante teste: {e}")
            return False
            
        finally:
            manager.release()
            cv2.destroyAllWindows()
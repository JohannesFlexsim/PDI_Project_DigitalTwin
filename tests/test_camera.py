"""
Testes para o módulo de câmera
Fase 1: Testes básicos de captura
"""

import sys
import os
import cv2
import time
from datetime import datetime

# Adicionar o diretório src ao path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.camera_manager import CameraManager


def test_1_list_cameras():
    """
    Teste 1: Listar câmeras disponíveis
    """
    print("\n" + "="*60)
    print("TESTE 1: Listar Câmeras Disponíveis")
    print("="*60)
    
    available = CameraManager.list_available_cameras(max_test=3)
    
    if available:
        print(f"\n✓ Câmeras encontradas: {available}")
        return True
    else:
        print("\n✗ Nenhuma câmera encontrada")
        return False


def test_2_start_stop():
    """
    Teste 2: Iniciar e parar câmera
    """
    print("\n" + "="*60)
    print("TESTE 2: Iniciar e Parar Câmera")
    print("="*60)
    
    manager = CameraManager(device_id=0)
    
    # Testar início
    if manager.start():
        print("✓ Câmera iniciada com sucesso")
        
        # Obter informações
        info = manager.get_camera_info()
        print(f"\nInformações da câmera:")
        for key, value in info.items():
            print(f"  {key}: {value}")
        
        # Testar parada
        manager.release()
        print("\n✓ Câmera liberada com sucesso")
        return True
    else:
        print("✗ Falha ao iniciar câmera")
        return False


def test_3_capture_single_frame():
    """
    Teste 3: Capturar um único frame
    """
    print("\n" + "="*60)
    print("TESTE 3: Capturar Frame Único")
    print("="*60)
    
    manager = CameraManager(device_id=0)
    
    if not manager.start():
        print("✗ Falha ao iniciar câmera")
        return False
    
    try:
        # Capturar frame
        ret, frame = manager.capture_frame()
        
        if ret and frame is not None:
            height, width, channels = frame.shape
            print(f"✓ Frame capturado com sucesso")
            print(f"  Dimensões: {width}x{height}")
            print(f"  Canais: {channels}")
            print(f"  Tipo: {frame.dtype}")
            
            # Salvar frame
            filename = f"test_frame_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg"
            if manager.save_frame(frame, filename):
                print(f"✓ Frame salvo como: {filename}")
                return True
            else:
                print("✗ Falha ao salvar frame")
                return False
        else:
            print("✗ Falha ao capturar frame")
            return False
            
    finally:
        manager.release()


def test_4_capture_multiple_frames():
    """
    Teste 4: Capturar múltiplos frames
    """
    print("\n" + "="*60)
    print("TESTE 4: Capturar Múltiplos Frames")
    print("="*60)
    
    manager = CameraManager(device_id=0)
    
    if not manager.start():
        print("✗ Falha ao iniciar câmera")
        return False
    
    try:
        num_frames = 30
        successful_captures = 0
        
        print(f"Capturando {num_frames} frames...")
        
        for i in range(num_frames):
            ret, frame = manager.capture_frame()
            if ret:
                successful_captures += 1
            
            # Pequeno delay
            time.sleep(0.033)  # ~30 FPS
        
        success_rate = (successful_captures / num_frames) * 100
        print(f"\n✓ Taxa de sucesso: {successful_captures}/{num_frames} ({success_rate:.1f}%)")
        
        return successful_captures == num_frames
        
    finally:
        manager.release()


def test_5_live_preview():
    """
    Teste 5: Visualização ao vivo (5 segundos)
    """
    print("\n" + "="*60)
    print("TESTE 5: Visualização ao Vivo")
    print("="*60)
    print("A janela será exibida por 5 segundos")
    print("Pressione 'q' para encerrar antes\n")
    
    return CameraManager.test_camera(device_id=0, duration=5)


def test_6_frame_with_info():
    """
    Teste 6: Capturar frame com informações
    """
    print("\n" + "="*60)
    print("TESTE 6: Frame com Informações")
    print("="*60)
    print("Exibindo feed com informações por 5 segundos...")
    print("Pressione 'q' para encerrar antes\n")
    
    manager = CameraManager(device_id=0)
    
    if not manager.start():
        print("✗ Falha ao iniciar câmera")
        return False
    
    try:
        start_time = time.time()
        duration = 5
        
        while time.time() - start_time < duration:
            ret, frame = manager.get_frame_with_info()
            
            if not ret:
                print("✗ Falha ao capturar frame")
                return False
            
            cv2.imshow('Camera com Info', frame)
            
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
        
        print("✓ Teste concluído com sucesso")
        return True
        
    finally:
        manager.release()
        cv2.destroyAllWindows()


def test_7_different_resolutions():
    """
    Teste 7: Testar diferentes resoluções
    """
    print("\n" + "="*60)
    print("TESTE 7: Diferentes Resoluções")
    print("="*60)
    
    resolutions = [
        (320, 240),   # QVGA
        (640, 480),   # VGA
        (1280, 720),  # HD
        (1920, 1080)  # Full HD
    ]
    
    results = []
    
    for width, height in resolutions:
        print(f"\nTestando {width}x{height}...")
        
        manager = CameraManager(device_id=0, width=width, height=height)
        
        if manager.start():
            ret, frame = manager.capture_frame()
            
            if ret:
                actual_height, actual_width = frame.shape[:2]
                print(f"  Solicitado: {width}x{height}")
                print(f"  Obtido: {actual_width}x{actual_height}")
                
                if actual_width == width and actual_height == height:
                    print(f"  ✓ Resolução exata")
                    results.append(True)
                else:
                    print(f"  ⚠ Resolução diferente (mas funciona)")
                    results.append(True)
            else:
                print(f"  ✗ Falha na captura")
                results.append(False)
            
            manager.release()
        else:
            print(f"  ✗ Falha ao iniciar")
            results.append(False)
        
        time.sleep(0.5)  # Delay entre testes
    
    success_rate = sum(results) / len(results) * 100
    print(f"\n✓ Taxa de sucesso: {sum(results)}/{len(results)} ({success_rate:.1f}%)")
    
    return all(results)


def run_all_tests():
    """
    Executa todos os testes
    """
    print("\n" + "="*60)
    print("INICIANDO BATERIA DE TESTES - FASE 1: CÂMERA")
    print("="*60)
    
    tests = [
        ("Listar Câmeras", test_1_list_cameras),
        ("Iniciar/Parar", test_2_start_stop),
        ("Captura Única", test_3_capture_single_frame),
        ("Múltiplas Capturas", test_4_capture_multiple_frames),
        ("Preview ao Vivo", test_5_live_preview),
        ("Frame com Info", test_6_frame_with_info),
        ("Diferentes Resoluções", test_7_different_resolutions),
    ]
    
    results = {}
    
    for name, test_func in tests:
        try:
            result = test_func()
            results[name] = result
        except Exception as e:
            print(f"\n✗ ERRO no teste '{name}': {e}")
            results[name] = False
        
        time.sleep(1)  # Pausa entre testes
    
    # Relatório final
    print("\n" + "="*60)
    print("RELATÓRIO FINAL")
    print("="*60)
    
    for name, result in results.items():
        status = "✓ PASSOU" if result else "✗ FALHOU"
        print(f"{status}: {name}")
    
    passed = sum(results.values())
    total = len(results)
    percentage = (passed / total) * 100
    
    print(f"\nResultado: {passed}/{total} testes passaram ({percentage:.1f}%)")
    
    if percentage == 100:
        print("\n🎉 TODOS OS TESTES PASSARAM! 🎉")
    elif percentage >= 80:
        print("\n✓ Maioria dos testes passou")
    else:
        print("\n⚠ Vários testes falharam - verifique a câmera")
    
    return percentage == 100


if __name__ == "__main__":
    print("Testes de Câmera - Fase 1")
    print("Certifique-se de que sua câmera está conectada")
    
    input("\nPressione ENTER para iniciar os testes...")
    
    success = run_all_tests()
    
    print("\n" + "="*60)
    sys.exit(0 if success else 1)
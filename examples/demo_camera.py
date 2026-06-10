"""
Demonstração interativa do módulo de câmera
Permite testar diferentes funcionalidades de forma simples
"""

import sys
import os
import cv2
import time
from datetime import datetime

# Adicionar o diretório src ao path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from camera_manager import CameraManager


def clear_screen():
    """Limpa a tela do terminal"""
    os.system('cls' if os.name == 'nt' else 'clear')


def show_menu():
    """Exibe o menu principal"""
    clear_screen()
    print("="*60)
    print("  DEMONSTRAÇÃO - GERENCIADOR DE CÂMERA - FASE 1")
    print("="*60)
    print()
    print("1. Listar câmeras disponíveis")
    print("2. Visualização ao vivo (com informações)")
    print("3. Capturar e salvar foto")
    print("4. Teste de performance (FPS)")
    print("5. Informações da câmera")
    print("6. Testar diferentes resoluções")
    print("7. Modo captura contínua (salvar múltiplas fotos)")
    print()
    print("0. Sair")
    print()
    print("="*60)


def option_1_list_cameras():
    """Opção 1: Listar câmeras"""
    print("\n🔍 Procurando câmeras disponíveis...")
    available = CameraManager.list_available_cameras(max_test=5)
    
    if available:
        print(f"\n✓ Encontradas {len(available)} câmera(s): {available}")
    else:
        print("\n✗ Nenhuma câmera encontrada")
    
    input("\nPressione ENTER para continuar...")


def option_2_live_view():
    """Opção 2: Visualização ao vivo"""
    print("\n📹 Iniciando visualização ao vivo...")
    print("\nControles:")
    print("  [Q] - Sair")
    print("  [S] - Capturar e salvar foto")
    print("  [I] - Mostrar/ocultar informações")
    print()
    
    device_id = int(input("ID da câmera (padrão 0): ") or "0")
    
    manager = CameraManager(device_id=device_id)
    
    if not manager.start():
        print("✗ Falha ao iniciar câmera")
        input("\nPressione ENTER para continuar...")
        return
    
    show_info = True
    photo_count = 0
    
    print("\n✓ Câmera iniciada! Abrindo janela...")
    
    try:
        while True:
            if show_info:
                ret, frame = manager.get_frame_with_info()
            else:
                ret, frame = manager.capture_frame()
            
            if not ret:
                print("✗ Erro ao capturar frame")
                break
            
            # Adicionar instruções na tela
            cv2.putText(frame, "Q:Sair | S:Salvar | I:Info", 
                       (10, frame.shape[0] - 20), 
                       cv2.FONT_HERSHEY_SIMPLEX, 
                       0.5, (255, 255, 255), 1)
            
            cv2.imshow('Camera - Visualizacao ao Vivo', frame)
            
            key = cv2.waitKey(1) & 0xFF
            
            if key == ord('q'):
                print("\n✓ Encerrando visualização")
                break
            elif key == ord('s'):
                filename = f"photo_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg"
                if manager.save_frame(frame, filename):
                    photo_count += 1
                    print(f"✓ Foto {photo_count} salva: {filename}")
            elif key == ord('i'):
                show_info = not show_info
                status = "ativadas" if show_info else "desativadas"
                print(f"ℹ Informações {status}")
        
        if photo_count > 0:
            print(f"\n📸 Total de fotos salvas: {photo_count}")
        
    finally:
        manager.release()
        cv2.destroyAllWindows()
    
    input("\nPressione ENTER para continuar...")


def option_3_capture_photo():
    """Opção 3: Capturar e salvar foto"""
    print("\n📸 Capturar Foto")
    
    device_id = int(input("ID da câmera (padrão 0): ") or "0")
    filename = input("Nome do arquivo (padrão: auto): ") or None
    
    if filename is None:
        filename = f"capture_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg"
    elif not filename.endswith('.jpg'):
        filename += '.jpg'
    
    manager = CameraManager(device_id=device_id)
    
    if not manager.start():
        print("✗ Falha ao iniciar câmera")
        input("\nPressione ENTER para continuar...")
        return
    
    print("\n📹 Preparando câmera...")
    time.sleep(1)  # Dar tempo para ajuste automático
    
    print("📸 Capturando...")
    ret, frame = manager.capture_frame()
    
    if ret:
        if manager.save_frame(frame, filename):
            print(f"\n✓ Foto salva com sucesso: {filename}")
            
            # Mostrar preview
            print("\nDeseja visualizar a foto? (s/n): ", end="")
            if input().lower() == 's':
                cv2.imshow('Foto Capturada', frame)
                print("Pressione qualquer tecla na janela para fechar...")
                cv2.waitKey(0)
                cv2.destroyAllWindows()
        else:
            print("\n✗ Falha ao salvar foto")
    else:
        print("\n✗ Falha ao capturar foto")
    
    manager.release()
    input("\nPressione ENTER para continuar...")


def option_4_performance_test():
    """Opção 4: Teste de performance"""
    print("\n⚡ Teste de Performance (FPS)")
    
    device_id = int(input("ID da câmera (padrão 0): ") or "0")
    duration = int(input("Duração do teste em segundos (padrão 10): ") or "10")
    
    manager = CameraManager(device_id=device_id)
    
    if not manager.start():
        print("✗ Falha ao iniciar câmera")
        input("\nPressione ENTER para continuar...")
        return
    
    print(f"\n🏃 Testando por {duration} segundos...")
    print("Pressione 'q' para interromper\n")
    
    start_time = time.time()
    frame_count = 0
    failed_captures = 0
    
    try:
        while time.time() - start_time < duration:
            ret, frame = manager.capture_frame()
            
            if ret:
                frame_count += 1
                
                # Mostrar progresso
                cv2.imshow('Teste de Performance', frame)
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break
            else:
                failed_captures += 1
        
        elapsed = time.time() - start_time
        avg_fps = frame_count / elapsed
        
        print("\n" + "="*60)
        print("RESULTADOS DO TESTE")
        print("="*60)
        print(f"Tempo total: {elapsed:.2f}s")
        print(f"Frames capturados: {frame_count}")
        print(f"Capturas falhadas: {failed_captures}")
        print(f"FPS médio: {avg_fps:.2f}")
        print(f"Tempo por frame: {(elapsed/frame_count)*1000:.2f}ms")
        print("="*60)
        
    finally:
        manager.release()
        cv2.destroyAllWindows()
    
    input("\nPressione ENTER para continuar...")


def option_5_camera_info():
    """Opção 5: Informações da câmera"""
    print("\nℹ️  Informações da Câmera")
    
    device_id = int(input("ID da câmera (padrão 0): ") or "0")
    
    manager = CameraManager(device_id=device_id)
    
    if not manager.start():
        print("✗ Falha ao iniciar câmera")
        input("\nPressione ENTER para continuar...")
        return
    
    # Capturar alguns frames para obter FPS real
    print("\n📊 Coletando informações...")
    for _ in range(30):
        manager.capture_frame()
        time.sleep(0.033)
    
    info = manager.get_camera_info()
    
    print("\n" + "="*60)
    print("INFORMAÇÕES DA CÂMERA")
    print("="*60)
    for key, value in info.items():
        if key == 'elapsed_time':
            print(f"{key}: {value:.2f}s")
        elif key == 'actual_fps':
            print(f"{key}: {value:.2f}")
        else:
            print(f"{key}: {value}")
    print("="*60)
    
    manager.release()
    input("\nPressione ENTER para continuar...")


def option_6_test_resolutions():
    """Opção 6: Testar resoluções"""
    print("\n🖼️  Teste de Resoluções")
    
    device_id = int(input("ID da câmera (padrão 0): ") or "0")
    
    resolutions = {
        '1': (320, 240, 'QVGA'),
        '2': (640, 480, 'VGA'),
        '3': (800, 600, 'SVGA'),
        '4': (1280, 720, 'HD 720p'),
        '5': (1920, 1080, 'Full HD 1080p'),
    }
    
    print("\nEscolha a resolução:")
    for key, (w, h, name) in resolutions.items():
        print(f"{key}. {name} ({w}x{h})")
    
    choice = input("\nOpção: ")
    
    if choice not in resolutions:
        print("✗ Opção inválida")
        input("\nPressione ENTER para continuar...")
        return
    
    width, height, name = resolutions[choice]
    
    print(f"\n📹 Testando resolução {name}...")
    
    manager = CameraManager(device_id=device_id, width=width, height=height)
    
    if not manager.start():
        print("✗ Falha ao iniciar câmera")
        input("\nPressione ENTER para continuar...")
        return
    
    ret, frame = manager.capture_frame()
    
    if ret:
        actual_h, actual_w = frame.shape[:2]
        print(f"\n✓ Resolução obtida: {actual_w}x{actual_h}")
        
        if actual_w == width and actual_h == height:
            print("✓ Resolução exata!")
        else:
            print("⚠ Resolução aproximada (câmera ajustou automaticamente)")
        
        cv2.imshow(f'Teste - {name}', frame)
        print("\nPressione qualquer tecla na janela para fechar...")
        cv2.waitKey(0)
        cv2.destroyAllWindows()
    else:
        print("✗ Falha ao capturar frame")
    
    manager.release()
    input("\nPressione ENTER para continuar...")


def option_7_continuous_capture():
    """Opção 7: Captura contínua"""
    print("\n📸 Modo Captura Contínua")
    
    device_id = int(input("ID da câmera (padrão 0): ") or "0")
    interval = float(input("Intervalo entre capturas em segundos (padrão 2): ") or "2")
    
    manager = CameraManager(device_id=device_id)
    
    if not manager.start():
        print("✗ Falha ao iniciar câmera")
        input("\nPressione ENTER para continuar...")
        return
    
    print(f"\n📹 Capturando foto a cada {interval}s")
    print("Pressione 'q' na janela para parar\n")
    
    capture_count = 0
    last_capture_time = 0
    
    try:
        while True:
            ret, frame = manager.get_frame_with_info()
            
            if not ret:
                break
            
            current_time = time.time()
            
            # Verificar se é hora de capturar
            if current_time - last_capture_time >= interval:
                filename = f"continuous_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg"
                if manager.save_frame(frame, filename):
                    capture_count += 1
                    print(f"✓ Foto {capture_count} salva: {filename}")
                
                last_capture_time = current_time
            
            # Mostrar tempo até próxima captura
            time_to_next = int(interval - (current_time - last_capture_time))
            cv2.putText(frame, f"Proxima captura em: {time_to_next}s", 
                       (10, frame.shape[0] - 50), 
                       cv2.FONT_HERSHEY_SIMPLEX, 
                       0.7, (0, 255, 255), 2)
            
            cv2.imshow('Captura Continua', frame)
            
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
        
        print(f"\n📸 Total de fotos capturadas: {capture_count}")
        
    finally:
        manager.release()
        cv2.destroyAllWindows()
    
    input("\nPressione ENTER para continuar...")


def main():
    """Função principal"""
    
    options = {
        '1': option_1_list_cameras,
        '2': option_2_live_view,
        '3': option_3_capture_photo,
        '4': option_4_performance_test,
        '5': option_5_camera_info,
        '6': option_6_test_resolutions,
        '7': option_7_continuous_capture,
    }
    
    while True:
        show_menu()
        choice = input("Escolha uma opção: ")
        
        if choice == '0':
            print("\n👋 Encerrando demonstração...")
            break
        
        if choice in options:
            try:
                options[choice]()
            except Exception as e:
                print(f"\n✗ Erro: {e}")
                input("\nPressione ENTER para continuar...")
        else:
            print("\n✗ Opção inválida")
            time.sleep(1)


if __name__ == "__main__":
    print("\n🎥 Demonstração - Gerenciador de Câmera")
    print("Certifique-se de que sua câmera está conectada\n")
    
    input("Pressione ENTER para iniciar...")
    
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Programa interrompido pelo usuário")
    
    print("\nObrigado por usar a demonstração!")
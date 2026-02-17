#!/usr/bin/env python3
import socket
import lgpio
import sys
import time

# --- Configuration ---
UDP_IP = "0.0.0.0"
UDP_PORT = 8887     
PWM_PIN = 13       
PWM_FREQ = 50       # Victor için kritik: 50Hz

# Victor Değerleri (50Hz için)
VAL_OPEN   = 10.0   # Gripper Aç
VAL_NEUTRAL = 7.5   # Dur / Boşa Al
VAL_CLOSE  = 5.0    # Gripper Kapat

# GPIO Başlatma
try:
    h = lgpio.gpiochip_open(4)
    lgpio.gpio_claim_output(h, PWM_PIN)
    print("Sistem Hazır: Victor PWM sinyali bekleniyor...")
except Exception as e:
    print(f"ERROR: {e}")
    sys.exit(1)

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.bind((UDP_IP, UDP_PORT))
sock.settimeout(0.2) # 200ms bekle, gelmezse hata firlat

try:
    while True:
        try:
            # Mesaj bekle (timeout suresi kadar)
            data, addr = sock.recvfrom(1024)
            message = data.decode('utf-8').strip()
            print(f"Komut: {message}")

            if message == "S51F":
                # Nötr / Durdur
                lgpio.tx_pwm(h, PWM_PIN, PWM_FREQ, VAL_NEUTRAL)
            
            elif message == "S71F":
                # Tam Aç
                lgpio.tx_pwm(h, PWM_PIN, PWM_FREQ, VAL_OPEN)
            
            elif message == "S31F":
                # Kapatma (Kademeli sıkıştırma)
                lgpio.tx_pwm(h, PWM_PIN, PWM_FREQ, 6.5)
                time.sleep(0.5)
                lgpio.tx_pwm(h, PWM_PIN, PWM_FREQ, VAL_CLOSE)

        except socket.timeout:
            # Mesaj gelmedi, guvenlik icin durdur
            # print("Timeout: Sinyal yok, durduruluyor...") # Cok spam yapmamasi icin kapali kalabilir
            lgpio.tx_pwm(h, PWM_PIN, PWM_FREQ, VAL_NEUTRAL)

        except ValueError:
            print("Hatalı veri!")

except KeyboardInterrupt:
    print("\nKapatılıyor...")
finally:
    lgpio.tx_pwm(h, PWM_PIN, PWM_FREQ, VAL_NEUTRAL) # Güvenli duruş
    lgpio.gpiochip_close(h)
    sock.close()

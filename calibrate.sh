#!/bin/bash

# Yapılandırma
IP="192.168.1.99"
PORT="8887"

# Fonksiyon: Belirli bir komutu belirli bir süre boyunca gönderir
send_command() {
    local cmd=$1
    local duration=$2
    local end=$((SECONDS + duration))
    
    echo "Komut gönderiliyor: $cmd ($duration saniye boyunca)"
    while [ $SECONDS -lt $end ]; do
        echo -n "$cmd" | nc -u -w1 $IP $PORT
        sleep 0.1  # 100ms aralıklarla gönder (isteğe göre değiştirilebilir)
    done
}

echo "--- Gripper Test Scripti Başlatıldı ---"

# 1. Aşama: S51F komutunu 5 saniye boyunca gönder
send_command "S51F" 5

# 2. Aşama: S71F komutunu 3 saniye boyunca gönder
send_command "S71F" 3

# 3. Aşama: S31F komutunu 3 saniye boyunca gönder
send_command "S31F" 3

# 4. Aşama: Son bir kez S51F gönder (Sistemi durdurmak/nötre almak için)
echo "Final komutu gönderiliyor: S51F"
echo -n "S51F" | nc -u -w1 $IP $PORT

echo "--- Test Tamamlandı ---"

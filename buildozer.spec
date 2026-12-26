      - name: Dosyaları hazırla ve APK derle
        run: |
          if [ ! -f buildozer.spec ] && [ -f Buildozer.spec ]; then
            cp Buildozer.spec buildozer.spec
          fi

          if [ ! -f main.py ] && [ -f DoritosGTA5RP.py ]; then
            cp DoritosGTA5RP.py main.py
          fi

          if [ ! -f buildozer.spec ]; then
            echo "::error::buildozer.spec bulunamadı."
            find . -maxdepth 2 -type f | sort
            exit 1
          fi

          if [ ! -f main.py ]; then
            echo "::error::main.py veya DoritosGTA5RP.py bulunamadı."
            find . -maxdepth 2 -type f | sort
            exit 1
          fi

          buildozer -v android debug

# APRS LoRa+ · repositorio APT

Repositorio Debian/APT del [APRS LoRa+ Rotor](https://github.com/EA7JRS/APRS-LoRa-Plus-Rotor) (EA7JRS).
Permite instalar y actualizar con `apt` el **rotor** en la Raspberry Pi (paquete `aprs-lora-plus-rotor`,
arquitectura `all`: arm64 / armhf / amd64).

Se publica por GitHub Pages en **https://ea7jrs.github.io/apt**. El workflow recoge el último `.deb` de la
release del rotor, arma el repo APT, lo **firma con GPG** y lo despliega. El `.deb` lo construye el propio
repositorio del rotor en su CI; aquí solo se agrega y se firma. Está pensado para crecer: si en el futuro se
empaqueta algún otro equipo, basta añadir su `repo:patrón` a la lista del workflow y aparece solo.

## Uso (en la Raspberry Pi)

```sh
sudo mkdir -p /usr/share/keyrings
curl -fsSL https://ea7jrs.github.io/apt/ea7jrs-apt.gpg | sudo tee /usr/share/keyrings/ea7jrs-apt.gpg >/dev/null
echo "deb [signed-by=/usr/share/keyrings/ea7jrs-apt.gpg] https://ea7jrs.github.io/apt stable main" \
  | sudo tee /etc/apt/sources.list.d/ea7jrs.list >/dev/null
sudo apt update
sudo apt install aprs-lora-plus-rotor
```

Actualizar: `sudo apt update && sudo apt upgrade`.

## Puesta en marcha (una sola vez, la hace Manuel)

1. **Crea el repositorio `EA7JRS/apt` público** (un repo APT tiene que ser accesible sin autenticación).
2. **Pages**: Settings → Pages → *Source: GitHub Actions*.
3. **Clave de firma GPG** (en tu PC):
   ```sh
   gpg --batch --gen-key <<EOF
   Key-Type: eddsa
   Key-Curve: ed25519
   Key-Usage: sign
   Name-Real: APRS LoRa+ APT (EA7JRS)
   Name-Email: ea7jrs.manuel@gmail.com
   Expire-Date: 0
   %no-protection
   EOF
   gpg --armor --export-secret-keys ea7jrs.manuel@gmail.com   # -> contenido del secreto APT_GPG_PRIVATE_KEY
   ```
   (Si la proteges con contraseña, quita `%no-protection` y pon esa contraseña en `APT_GPG_PASSPHRASE`.)
4. **Secretos** (Settings → Secrets and variables → Actions):
   - `APT_GPG_PRIVATE_KEY` — la clave privada en ASCII armor del paso 3.
   - `APT_GPG_PASSPHRASE` — opcional, si la clave la tiene.
   - `FLASHER_TOKEN` — token de grano fino con lectura de *Contents* en `EA7JRS/APRS-LoRa-Plus-Rotor`
     (es privado). El mismo tipo de token que usa el instalador web del tracker.
5. Lanza el workflow **APT repo** (Actions → *APT repo* → *Run workflow*). A partir de ahí corre solo a diario y
   recoge la release nueva; vuelve a lanzarlo a mano cuando publiques un `.deb` y lo quieras ya.

La clave pública se publica sola como `ea7jrs-apt.gpg`; no hay que subirla a mano.

---
APRS LoRa+ · © 2026 Manuel - EA7JRS · GPL-3.0-or-later

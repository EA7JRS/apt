# APRS LoRa+ · repositorio APT

Repositorio Debian/APT del ecosistema [APRS LoRa+](https://github.com/EA7JRS) (EA7JRS). Permite instalar y
actualizar con `apt` los equipos que corren sobre Debian / Raspberry Pi OS:

- **aprs-lora-plus-rotor** — el rotor en la Raspberry Pi (arquitectura `all`: arm64 / armhf / amd64).
- **sat-aprs**, **navtex**, **wefax** — en el PC / NUC (amd64).

Se publica por GitHub Pages en **https://ea7jrs.github.io/apt**. El workflow recoge el último `.deb` de la
release de cada proyecto, arma el repo APT, lo **firma con GPG** y lo despliega. Los `.deb` los construye cada
proyecto en su propia CI; aquí solo se agregan y se firman.

## Uso (en la Raspberry Pi o el NUC)

```sh
sudo mkdir -p /usr/share/keyrings
curl -fsSL https://ea7jrs.github.io/apt/ea7jrs-apt.gpg | sudo tee /usr/share/keyrings/ea7jrs-apt.gpg >/dev/null
echo "deb [signed-by=/usr/share/keyrings/ea7jrs-apt.gpg] https://ea7jrs.github.io/apt stable main" \
  | sudo tee /etc/apt/sources.list.d/ea7jrs.list >/dev/null
sudo apt update
sudo apt install aprs-lora-plus-rotor      # o sat-aprs / navtex / wefax
```

Actualizar: `sudo apt update && sudo apt upgrade`.

## Puesta en marcha (una sola vez, la hace Manuel)

1. **Crea el repositorio `EA7JRS/apt` público** (un repo APT tiene que ser accesible sin autenticación).
2. **Pages**: Settings → Pages → *Source: GitHub Actions*.
3. **Clave de firma GPG** (en tu PC, no caduca-dependiente):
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
   - `FLASHER_TOKEN` — token de grano fino con lectura de *Contents* en los repos de los proyectos (los privados
     incluidos). Es el mismo tipo de token que usa el instalador web del tracker.
5. Lanza el workflow **APT repo** (Actions → *APT repo* → *Run workflow*). A partir de ahí corre solo a diario y
   recoge las releases nuevas; vuelve a lanzarlo a mano cuando publiques un `.deb` y lo quieras ya.

La clave pública se publica sola como `ea7jrs-apt.gpg`; no hay que subirla a mano.

## Cómo se añade un paquete nuevo

Cada proyecto construye su `.deb` en su CI y lo adjunta a su release (ver el `packaging/` de cada repo). Este
repo no se toca: en la siguiente ejecución del workflow recoge el nuevo `.deb` de la release y lo publica. Para
sumar otro proyecto, añade su `repo:patrón` a la lista del paso «Recoger el último .deb» en
`.github/workflows/apt.yml`.

---
APRS LoRa+ · © 2026 Manuel - EA7JRS · GPL-3.0-or-later

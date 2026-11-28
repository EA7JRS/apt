#!/usr/bin/env python3
# Copyright (C) 2026 Manuel - EA7JRS
# SPDX-License-Identifier: GPL-3.0-or-later
"""Repositorio APT del ecosistema APRS LoRa+.

Toma los .deb que publican los proyectos (rotor, sat-aprs, Navtex, Wefax) en sus releases
y genera un repositorio APT plano (dists/stable/main + pool/main) con su pagina de ayuda.
Sin dependencias: solo Python y dpkg-deb (para leer el control de cada .deb). La firma GPG
la hace el workflow despues (InRelease / Release.gpg), fuera de aqui.

Uso: make_apt_repo.py --pool <dir-con-.deb> --out <dir-salida> --baseurl <URL del repo>
"""
import argparse
import email.utils
import gzip
import hashlib
import os
import shutil
import subprocess
import time

DIST = "stable"
COMP = "main"
ARCHES = ["amd64", "arm64", "armhf"]
ORIGIN = "EA7JRS"
LABEL = "APRS LoRa+"


def deb_control(path: str) -> str:
    return subprocess.run(["dpkg-deb", "-f", path], capture_output=True, text=True, check=True).stdout.strip()


def get_field(control: str, name: str) -> str:
    out, cont = "", False
    for line in control.splitlines():
        if line.startswith(name + ":"):
            out = line.split(":", 1)[1].strip()
            cont = True
        elif cont and line[:1] in (" ", "\t"):
            out += "\n" + line.strip()
        elif cont:
            break
    return out


def hashes(path: str):
    data = open(path, "rb").read()
    return len(data), hashlib.md5(data).hexdigest(), hashlib.sha1(data).hexdigest(), hashlib.sha256(data).hexdigest()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pool", required=True, help="carpeta con los .deb")
    ap.add_argument("--out", required=True, help="carpeta de salida del repo APT")
    ap.add_argument("--baseurl", required=True, help="URL publica del repo (p. ej. https://ea7jrs.github.io/apt)")
    a = ap.parse_args()

    pool_rel = os.path.join("pool", COMP)
    pool_dir = os.path.join(a.out, pool_rel)
    os.makedirs(pool_dir, exist_ok=True)

    debs = sorted(f for f in os.listdir(a.pool) if f.endswith(".deb"))
    stanzas = []            # (arch, texto del stanza)
    pkgs = []               # para la pagina: (Package, Version, Architecture, Description corta)
    for name in debs:
        src = os.path.join(a.pool, name)
        shutil.copy2(src, os.path.join(pool_dir, name))
        control = deb_control(src)
        size, md5, sha1, sha256 = hashes(src)
        arch = get_field(control, "Architecture") or "all"
        extra = [f"Filename: {pool_rel}/{name}", f"Size: {size}",
                 f"MD5sum: {md5}", f"SHA1: {sha1}", f"SHA256: {sha256}"]
        stanzas.append((arch, control + "\n" + "\n".join(extra) + "\n"))
        pkgs.append((get_field(control, "Package"), get_field(control, "Version"), arch,
                     get_field(control, "Description").split("\n")[0]))

    # Packages por arquitectura (cada .deb en la suya y los "all" en todas)
    rel_files = []
    for arch in ARCHES:
        d = os.path.join(a.out, "dists", DIST, COMP, f"binary-{arch}")
        os.makedirs(d, exist_ok=True)
        raw = "\n".join(s for ar, s in stanzas if ar in (arch, "all")).encode()
        open(os.path.join(d, "Packages"), "wb").write(raw)
        with gzip.GzipFile(os.path.join(d, "Packages.gz"), "wb", mtime=0) as g:
            g.write(raw)
        rel_files += [os.path.join(COMP, f"binary-{arch}", "Packages"),
                      os.path.join(COMP, f"binary-{arch}", "Packages.gz")]

    # Release (lo firma el workflow despues)
    dist_dir = os.path.join(a.out, "dists", DIST)
    head = [f"Origin: {ORIGIN}", f"Label: {LABEL}", f"Suite: {DIST}", f"Codename: {DIST}",
            f"Date: {email.utils.formatdate(time.time(), usegmt=True)}",
            f"Architectures: {' '.join(ARCHES)}", f"Components: {COMP}",
            "Description: APRS LoRa+ ecosystem (EA7JRS) - Raspberry Pi / Debian packages"]
    md5_lines, sha256_lines = [], []
    for rel in rel_files:
        size, md5, _s1, sha256 = hashes(os.path.join(dist_dir, rel))
        md5_lines.append(f" {md5} {size} {rel}")
        sha256_lines.append(f" {sha256} {size} {rel}")
    release = "\n".join(head) + "\nMD5Sum:\n" + "\n".join(md5_lines) + "\nSHA256:\n" + "\n".join(sha256_lines) + "\n"
    open(os.path.join(dist_dir, "Release"), "w").write(release)

    _write_landing(a.out, a.baseurl, pkgs)
    print(f"Repo APT en {a.out}: {len(debs)} paquete(s), arquitecturas {', '.join(ARCHES)}")


def _write_landing(out: str, baseurl: str, pkgs: list) -> None:
    rows = "\n".join(
        f"      <tr><td><code>{p}</code></td><td>{v}</td><td>{ar}</td><td>{d}</td></tr>"
        for p, v, ar, d in pkgs) or '      <tr><td colspan="4">(aún no hay paquetes publicados)</td></tr>'
    names = " ".join(sorted({p for p, _v, _ar, _d in pkgs})) or "aprs-lora-plus-rotor"
    html = f"""<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>APRS LoRa+ · Repositorio APT (Raspberry / Debian)</title>
<style>
 body{{font-family:system-ui,sans-serif;max-width:52rem;margin:2rem auto;padding:0 1rem;line-height:1.5;color:#0f172a;background:#f8fafc}}
 h1{{font-size:1.5rem}} h2{{font-size:1.15rem;margin-top:1.8rem}}
 pre{{background:#0f172a;color:#e2e8f0;padding:1rem;border-radius:.5rem;overflow-x:auto}}
 code{{font-family:ui-monospace,monospace}} table{{border-collapse:collapse;width:100%}}
 td,th{{border:1px solid #cbd5e1;padding:.35rem .5rem;text-align:left;font-size:.9rem}} a{{color:#0779ab}}
</style></head><body>
<h1>APRS LoRa+ · Repositorio APT</h1>
<p>Instala y actualiza con <code>apt</code> los equipos del ecosistema que corren sobre Debian / Raspberry Pi OS
(el <b>rotor</b> en la Raspberry Pi, y <b>sat-aprs</b>, <b>Navtex</b> y <b>Wefax</b> en el PC / NUC).</p>

<h2>1. Añade la clave y el repositorio (una sola vez)</h2>
<pre>sudo mkdir -p /usr/share/keyrings
curl -fsSL {baseurl}/ea7jrs-apt.gpg | sudo tee /usr/share/keyrings/ea7jrs-apt.gpg &gt;/dev/null
echo "deb [signed-by=/usr/share/keyrings/ea7jrs-apt.gpg] {baseurl} stable main" \\
  | sudo tee /etc/apt/sources.list.d/ea7jrs.list &gt;/dev/null
sudo apt update</pre>

<h2>2. Instala</h2>
<pre>sudo apt install {names}</pre>
<p>El rotor arranca con una configuración por defecto; ajústala en su WebUI o en
<code>/etc/aprs-lora-plus-rotor/config.json</code>. Para los HAT (motores paso a paso, GPS Uputronics) y
los ajustes de arranque de la Raspberry, usa el <code>install.sh</code> del repositorio del rotor.</p>

<h2>3. Actualiza</h2>
<pre>sudo apt update &amp;&amp; sudo apt upgrade</pre>

<h2>Paquetes</h2>
<table><thead><tr><th>Paquete</th><th>Versión</th><th>Arq.</th><th>Descripción</th></tr></thead>
<tbody>
{rows}
</tbody></table>
<p style="margin-top:2rem;font-size:.85rem;color:#475569">APRS LoRa+ · © 2026 Manuel - EA7JRS · GPL-3.0-or-later</p>
</body></html>
"""
    open(os.path.join(out, "index.html"), "w").write(html)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Arnés de pruebas en el emulador con la partida del usuario (SRAM de RetroArch).

Vigila en cada fotograma la caché de tiles de texto (wcd04 = último tile usado,
hffa8 = tope del rango de SetupText): si se llena, hay reciclaje de tiles y el
texto de pantalla puede corromperse. Guarda una captura de cada aviso.

Uso: auditor_emu.py SALIDA 'GUION'
GUION: tokens separados por comas: BOTON[*n][/espera]  |  shot  |  wait/N  |  save/nombre  |  load/nombre
       |  poke/DIR=VAL (hex; escribe un byte en WRAM/HRAM, p. ej. poke/c3f2=01)
"""
import ctypes as C, os, re, sys
sys.path.insert(0, '/opt/codes/traduccion/work/tools')
import emu
from PIL import Image

T = '/opt/codes/traduccion/tcg2'
ROM = os.environ.get('ROM', T + '/fuente/poketcg2.gbc')
SRM = '/home/ninoh-fox/.config/retroarch/saves/Gambatte/poketcg2.srm'
SYM = {}
for l in open(T + '/fuente/poketcg2.sym'):
    m = re.match(r'([0-9a-f]+):([0-9a-f]+) (\S+)', l)
    if m: SYM[m.group(3)] = int(m.group(2), 16)
W_USADO, H_TOPE = SYM['wcd04'], SYM['hffa8']


class Auditor:
    def __init__(self, salida, srm=SRM):
        self.e = emu.Emu(ROM)
        L = self.e.lib
        L.retro_get_memory_data.restype = C.c_void_p; L.retro_get_memory_size.restype = C.c_size_t
        if srm:
            d = open(srm, 'rb').read()
            C.memmove(L.retro_get_memory_data(0), d, min(len(d), L.retro_get_memory_size(0)))
            L.retro_reset()
        self.salida = salida; self.shots = []; self.avisos = []; self.frame = 0; self.lleno = False
        self.claves = None; self.mapa = None; self.pendientes = []; self.corrupciones = []

    def mem(self, a):
        return self.e.read(a, 1)[0]

    def paso(self, n=1, botones=()):
        for _ in range(n):
            self.e.run(1, botones); self.frame += 1
            try:
                usado, tope = self.mem(W_USADO), self.mem(H_TOPE)
            except KeyError:
                continue
            lleno = tope != 0 and usado == tope
            if lleno and not self.lleno:
                self.avisos.append((self.frame, usado, tope, self.e.frame.copy()))
            self.lleno = lleno
            self.vigila()

    def vigila(self):
        """Detecta tiles de texto reciclados que siguen visibles en otra posición."""
        claves = self.e.read(0xc600, 256) + self.e.read(0xc700, 256)
        mapa = self.e.read(0x9800, 0x800)
        if self.claves is not None:
            for t in range(1, 256):
                if (self.claves[t] or self.claves[256 + t]) and \
                   (claves[t], claves[256 + t]) != (self.claves[t], self.claves[256 + t]):
                    pos = [i for i, b in enumerate(self.mapa) if b == t]
                    if pos:
                        self.pendientes.append((self.frame + 60, t, set(pos)))
        quedan = []
        for f, t, pos in self.pendientes:
            pos -= {i for i in pos if mapa[i] != t}  # reescrita: ya no cuenta
            if not pos: continue
            if self.frame < f: quedan.append((f, t, pos)); continue
            mal = sorted(pos)
            # descarta los que ahora vuelven a llevar el mismo par por casualidad: no se puede saber,
            # así que solo se cuentan si el par antiguo no se ha vuelto a generar en otro tile
            if mal:
                self.corrupciones.append((self.frame, t, mal, self.e.frame.copy()))
        self.pendientes = quedan
        self.claves, self.mapa = claves, mapa

    def boton(self, b, espera=40):
        self.paso(5, [b]); self.paso(espera)

    def guion(self, g):
        for tok in [t for t in g.split(',') if t]:
            if tok == 'shot': self.shots.append(self.e.frame.copy()); continue
            if tok.startswith('wait/'): self.paso(int(tok[5:])); continue
            if tok.startswith('save/'): self.e.save(f'{self.salida}_{tok[5:]}.state'); continue
            if tok.startswith('poke/'):
                a, v = (int(x, 16) for x in tok[5:].split('='))
                for start, (ptr, ln) in self.e.mem.items():
                    if start <= a < start + ln: C.memmove(ptr + a - start, bytes([v]), 1); break
                else: raise KeyError(hex(a))
                continue
            if tok.startswith('load/'): self.e.load(f'{tok[5:]}'); self.lleno = False; continue
            m = re.match(r'(\w+)(?:\*(\d+))?(?:/(\d+))?$', tok)
            b, n, esp = m.group(1), int(m.group(2) or 1), int(m.group(3) or 40)
            for _ in range(n): self.boton(b, esp)

    def informe(self):
        def hoja(ims, nombre):
            if not ims: return
            o = Image.new('RGB', (min(len(ims), 8) * 164, ((len(ims) + 7) // 8) * 148), 'white')
            for i, s in enumerate(ims): o.paste(s, ((i % 8) * 164, (i // 8) * 148))
            o.save(f'{self.salida}_{nombre}.png')
        hoja(self.shots, 'shots')
        hoja([a[3] for a in self.avisos], 'avisos')
        vistos = set(); cs = []
        for c in self.corrupciones:
            if c[0] // 120 not in vistos: vistos.add(c[0] // 120); cs.append(c)
        hoja([c[3] for c in cs], 'corrupcion')
        for f, t, mal, _ in cs:
            print(f'CORRUPCIÓN: fotograma {f}, tile {t:#04x} reciclado y aún visible en {len(mal)} casillas (p. ej. fila {mal[0] // 32}, col {mal[0] % 32})')
        for f, u, t, _ in self.avisos:
            print(f'AVISO caché llena: fotograma {f}, tile {u:#04x} = tope {t:#04x}')
        print('avisos:', len(self.avisos), 'capturas:', len(self.shots))


if __name__ == '__main__':
    a = Auditor(sys.argv[1])
    a.guion(sys.argv[2])
    a.e.save(sys.argv[1] + '.state')
    a.informe()

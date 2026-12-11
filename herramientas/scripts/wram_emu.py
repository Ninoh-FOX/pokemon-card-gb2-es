import sys, ctypes as C
sys.path.insert(0, '/opt/codes/traduccion/work/tools')
import emu
WRAM = 0x4400  # desplazamiento de $C000 en el estado de mGBA (bancos 0..7 seguidos)
def state(e):
    n = e.lib.retro_serialize_size(); b = C.create_string_buffer(n); e.lib.retro_serialize(b, C.c_size_t(n)); return b.raw
def wram(e, addr, n, bank=1):
    s = state(e); off = WRAM + (addr - 0xc000 if addr < 0xd000 else 0x1000 * bank + addr - 0xd000)
    return s[off:off+n]

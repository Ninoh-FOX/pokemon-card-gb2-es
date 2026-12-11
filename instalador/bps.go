package main

import (
	"encoding/binary"
	"fmt"
	"hash/crc32"
)

// aplicarBPS aplica un parche BPS (formato beat) y comprueba los CRC32 de origen, destino y parche.
func aplicarBPS(p, src []byte) ([]byte, error) {
	if len(p) < 16 || string(p[:4]) != "BPS1" {
		return nil, fmt.Errorf("el parche interno no es un BPS válido")
	}
	n := len(p) - 12
	if crc32.ChecksumIEEE(p[:len(p)-4]) != binary.LittleEndian.Uint32(p[len(p)-4:]) {
		return nil, fmt.Errorf("el parche interno está dañado")
	}
	if crc32.ChecksumIEEE(src) != binary.LittleEndian.Uint32(p[n:]) {
		return nil, fmt.Errorf("la ROM de origen no es la esperada")
	}
	i := 4
	num := func() (int, error) {
		data, shift := 0, 1
		for {
			if i >= n {
				return 0, fmt.Errorf("parche truncado")
			}
			x := int(p[i])
			i++
			data += (x & 0x7f) * shift
			if x&0x80 != 0 {
				return data, nil
			}
			shift <<= 7
			data += shift
		}
	}
	ss, err := num()
	if err != nil {
		return nil, err
	}
	ts, err := num()
	if err != nil {
		return nil, err
	}
	ms, err := num()
	if err != nil {
		return nil, err
	}
	if ss != len(src) {
		return nil, fmt.Errorf("la ROM de origen no tiene el tamaño esperado")
	}
	i += ms
	out := make([]byte, ts)
	o, srcRel, tgtRel := 0, 0, 0
	for i < n {
		d, err := num()
		if err != nil {
			return nil, err
		}
		act, ln := d&3, (d>>2)+1
		if o+ln > ts {
			return nil, fmt.Errorf("parche inválido")
		}
		switch act {
		case 0: // SourceRead
			if o+ln > len(src) {
				return nil, fmt.Errorf("parche inválido")
			}
			copy(out[o:o+ln], src[o:o+ln])
		case 1: // TargetRead
			if i+ln > n {
				return nil, fmt.Errorf("parche truncado")
			}
			copy(out[o:o+ln], p[i:i+ln])
			i += ln
		case 2, 3: // SourceCopy / TargetCopy
			v, err := num()
			if err != nil {
				return nil, err
			}
			off := v >> 1
			if v&1 != 0 {
				off = -off
			}
			if act == 2 {
				srcRel += off
				if srcRel < 0 || srcRel+ln > len(src) {
					return nil, fmt.Errorf("parche inválido")
				}
				copy(out[o:o+ln], src[srcRel:srcRel+ln])
				srcRel += ln
			} else {
				tgtRel += off
				if tgtRel < 0 || tgtRel+ln > o+ln {
					return nil, fmt.Errorf("parche inválido")
				}
				for k := 0; k < ln; k++ {
					out[o+k] = out[tgtRel+k]
				}
				tgtRel += ln
			}
		}
		o += ln
	}
	if o != ts || crc32.ChecksumIEEE(out) != binary.LittleEndian.Uint32(p[n+4:]) {
		return nil, fmt.Errorf("el resultado del parche no coincide (CRC32)")
	}
	return out, nil
}

package main

import (
	"runtime"
	"syscall"
	"unicode/utf16"
	"unsafe"
)

// Windows: MessageBoxW y GetOpenFileNameW (sin cgo). Se compila con -H windowsgui (sin ventana de consola).
var (
	user32      = syscall.NewLazyDLL("user32.dll")
	comdlg32    = syscall.NewLazyDLL("comdlg32.dll")
	pMessageBox = user32.NewProc("MessageBoxW")
	pOpenFile   = comdlg32.NewProc("GetOpenFileNameW")
	pDlgError   = comdlg32.NewProc("CommDlgExtendedError")
)

type winUI struct{}

func elegirUI(consola, auto bool) ui {
	if consola {
		return consolaUI{auto}
	}
	return winUI{}
}

func u16(s string) *uint16 { p, _ := syscall.UTF16PtrFromString(s); return p }

func caja(msg string, flags uintptr) uintptr {
	m, t := u16(msg), u16(titulo)
	r, _, _ := pMessageBox.Call(0, uintptr(unsafe.Pointer(m)), uintptr(unsafe.Pointer(t)), flags|0x10000 /*SETFOREGROUND*/)
	runtime.KeepAlive(m)
	runtime.KeepAlive(t)
	return r
}

func (winUI) info(m string)  { caja(m, 0x40) }
func (winUI) error(m string) { caja(m, 0x10) }
func (winUI) pregunta(m string) (bool, error) {
	switch caja(m, 0x24) {
	case 6: // IDYES
		return true, nil
	case 0:
		return false, ventanaErr("no se pudo mostrar la ventana de Windows")
	}
	return false, nil
}
func (winUI) fin() {}

type openfilename struct {
	lStructSize       uint32
	hwndOwner         uintptr
	hInstance         uintptr
	lpstrFilter       *uint16
	lpstrCustomFilter *uint16
	nMaxCustFilter    uint32
	nFilterIndex      uint32
	lpstrFile         *uint16
	nMaxFile          uint32
	lpstrFileTitle    *uint16
	nMaxFileTitle     uint32
	lpstrInitialDir   *uint16
	lpstrTitle        *uint16
	Flags             uint32
	nFileOffset       uint16
	nFileExtension    uint16
	lpstrDefExt       *uint16
	lCustData         uintptr
	lpfnHook          uintptr
	lpTemplateName    *uint16
	pvReserved        uintptr
	dwReserved        uint32
	FlagsEx           uint32
}

func (winUI) elegir(t string) (string, bool, error) {
	filtro := utf16.Encode([]rune("ROM de Game Boy Color (*.gbc)\x00*.gbc;*.gb\x00Todos los archivos\x00*.*\x00\x00"))
	buf := make([]uint16, 32768)
	dir, tit := u16(carpeta()), u16(t)
	o := openfilename{
		lpstrFilter:     &filtro[0],
		nFilterIndex:    1,
		lpstrFile:       &buf[0],
		nMaxFile:        uint32(len(buf)),
		lpstrInitialDir: dir,
		lpstrTitle:      tit,
		Flags:           0x1000 | 0x800 | 0x80000 | 0x8, // FILEMUSTEXIST, PATHMUSTEXIST, EXPLORER, NOCHANGEDIR
	}
	o.lStructSize = uint32(unsafe.Sizeof(o))
	r, _, _ := pOpenFile.Call(uintptr(unsafe.Pointer(&o)))
	runtime.KeepAlive(&o) // la estructura y sus cadenas deben vivir mientras el diálogo está abierto
	runtime.KeepAlive(filtro)
	runtime.KeepAlive(buf)
	runtime.KeepAlive(dir)
	runtime.KeepAlive(tit)
	if r == 0 {
		if e, _, _ := pDlgError.Call(); e != 0 {
			return "", false, ventanaErr("no se pudo abrir el selector de archivos (código %X)", e)
		}
		return "", false, nil // cancelado
	}
	return syscall.UTF16ToString(buf), true, nil
}

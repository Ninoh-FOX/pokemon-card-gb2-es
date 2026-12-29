// Instalador de la traducción al español de Pokémon Card GB2: ¡Llega el Team GR! (Game Boy Color).
//
// Para todos los públicos: doble clic. Si la ROM japonesa está en la misma carpeta la encuentra sola; si no, abre
// una ventana para elegirla, y guarda «Pokemon Card GB2 (ES).gbc» junto a ella. Usa las ventanas del propio
// sistema (Windows, macOS; zenity o kdialog en Linux) y, si no hay escritorio, funciona en modo texto.
package main

import (
	_ "embed"
	"errors"
	"fmt"
	"hash/crc32"
	"os"
	"path/filepath"
	"sort"
	"strings"
)

//go:embed parche/pokemon_card_gb2_es.bps
var parche []byte

const (
	titulo    = "Pokémon Card GB2 en español"
	crcJP     = 0x6C933A14 // Pokemon Card GB 2 - GR Dan Sanjou! (Japan)
	crcES     = 0x1C1A733F // resultado del parche
	nombreSal = "Pokemon Card GB2 (ES).gbc"
	version   = "1.0.2"
)

func main() {
	var args []string
	consola, auto := false, false
	for _, a := range os.Args[1:] {
		switch strings.TrimLeft(a, "-") {
		case "consola":
			consola = true
		case "sin-pausa": // pruebas automáticas: modo texto sin preguntas
			consola, auto = true, true
		default:
			args = append(args, a)
		}
	}
	u := elegirUI(consola, auto)
	fmt.Println("Pokémon Card GB2: ¡Llega el Team GR! — traducción al español  v" + version)
	sal, err := instalar(u, args)
	var ev errVentana
	if errors.As(err, &ev) && hayTerminal() { // sin ventanas: se repite en modo texto
		fmt.Println("Aviso: " + err.Error() + ". Sigo en modo texto.")
		u = consolaUI{}
		sal, err = instalar(u, args)
	}
	switch {
	case err == errCancelado:
		u.fin()
	case err != nil:
		u.error("No se ha podido crear la ROM en español.\n\n" + err.Error())
		u.fin()
		os.Exit(1)
	default:
		u.info("¡Listo! Se ha creado la ROM en español:\n\n" + sal +
			"\n\nÁbrela con tu emulador (mGBA, SameBoy, Gambatte, RetroArch…) o cópiala a tu cartucho flash.")
		u.fin()
	}
}

var errCancelado = fmt.Errorf("cancelado")

func carpeta() string {
	exe, err := os.Executable()
	if err != nil {
		return "."
	}
	if r, err := filepath.EvalSymlinks(exe); err == nil {
		exe = r
	}
	return filepath.Dir(exe)
}

func esROM(p string) bool {
	e := strings.ToLower(filepath.Ext(p))
	return e == ".gbc" || e == ".gb"
}

// candidatas: las ROMs arrastradas encima y los .gbc/.gb de la carpeta del programa y de la carpeta actual.
func candidatas(args []string) []string {
	vistos := map[string]bool{}
	var out []string
	add := func(p string) {
		if a, err := filepath.Abs(p); err == nil && !vistos[a] {
			vistos[a] = true
			out = append(out, a)
		}
	}
	for _, a := range args {
		add(a)
	}
	for _, dir := range []string{carpeta(), "."} {
		ms, _ := filepath.Glob(filepath.Join(dir, "*"))
		sort.Strings(ms)
		for _, m := range ms {
			if esROM(m) && filepath.Base(m) != nombreSal {
				add(m)
			}
		}
	}
	return out
}

var leidas = map[string]bool{}

func leerROM(p string) ([]byte, uint32, error) {
	leidas[mismoArchivo(p)] = true
	info, err := os.Stat(p)
	if err != nil {
		return nil, 0, err
	}
	if !info.Mode().IsRegular() || info.Size() > 8<<20 { // ni carpetas ni FIFOs ni dispositivos
		return nil, 0, fmt.Errorf("%s no es una ROM de Game Boy Color", filepath.Base(p))
	}
	d, err := os.ReadFile(p)
	if err != nil {
		return nil, 0, err
	}
	return d, crc32.ChecksumIEEE(d), nil
}

func instalar(u ui, args []string) (string, error) {
	var jp []byte
	var rutaJP string
	entradas := leidas // rutas de las ROMs leídas: la salida nunca se escribe encima
	for _, p := range candidatas(args) {
		d, c, err := leerROM(p)
		if err != nil {
			continue
		}
		if c == crcJP {
			jp, rutaJP = d, p
			fmt.Println("ROM japonesa encontrada: " + p)
			break
		}
	}
	for jp == nil {
		si, err := u.pregunta("No encuentro la ROM japonesa de Pokémon Card GB2 (GR Dan Sanjou!) en la carpeta que contiene este programa.\n\n" +
			"¿Quieres buscarla tú? (Tiene que ser la ROM japonesa sin modificar.)")
		if err != nil {
			return "", err
		}
		if !si {
			return "", errCancelado
		}
		p, ok, err := u.elegir("Elige tu ROM japonesa de Pokémon Card GB2")
		if err != nil {
			return "", err
		}
		if !ok {
			return "", errCancelado
		}
		d, c, err := leerROM(p)
		switch {
		case err != nil:
			u.error("No se puede leer el archivo:\n" + err.Error())
		case c == crcJP:
			jp, rutaJP = d, p
		case c == crcES:
			u.error("Esa ROM ya está traducida al español. Elige la ROM japonesa original.")
		default:
			u.error(fmt.Sprintf("Ese archivo no es la ROM japonesa original de Pokémon Card GB2\n"+
				"(CRC32 %08X, se esperaba %08X). Puede estar modificada o ser otra versión.", c, uint32(crcJP)))
		}
	}
	fmt.Println("Aplicando la traducción (textos y gráficos)...")
	rom, err := aplicarBPS(parche, jp)
	if err != nil {
		return "", err
	}
	if crc32.ChecksumIEEE(rom) != crcES {
		return "", fmt.Errorf("el resultado del parche no es el esperado")
	}
	var fallos []string
	probadas := map[string]bool{}
	for _, dir := range []string{filepath.Dir(rutaJP), carpeta()} {
		if probadas[mismoArchivo(dir)] { // la ROM suele estar junto al instalador: no repetir la carpeta
			continue
		}
		probadas[mismoArchivo(dir)] = true
		sal := filepath.Join(dir, nombreSal)
		if entradas[mismoArchivo(sal)] {
			fallos = append(fallos, sal+": es una de las ROMs de entrada")
			continue
		}
		fi, err := os.Lstat(sal)
		existe := err == nil
		if err != nil && !os.IsNotExist(err) {
			fallos = append(fallos, sal+": "+err.Error())
			continue
		}
		if existe {
			if fi.IsDir() {
				fallos = append(fallos, sal+": es una carpeta")
				continue
			}
			si, err := u.pregunta("Ya existe «" + nombreSal + "» en\n" + dir + "\n\n¿Quieres reemplazarla?")
			if err != nil {
				return "", err
			}
			if !si {
				return "", errCancelado
			}
		}
		if err := guardar(sal, rom, existe); err != nil {
			fallos = append(fallos, sal+": "+err.Error())
			continue
		}
		return sal, nil
	}
	return "", fmt.Errorf("no puedo guardar la ROM:\n%s", strings.Join(fallos, "\n"))
}

func mismoArchivo(p string) string {
	if a, err := filepath.Abs(p); err == nil {
		p = a
	}
	if r, err := filepath.EvalSymlinks(p); err == nil {
		p = r
	}
	return strings.ToLower(p)
}

// guardar: si el destino no existía, lo crea en exclusiva (falla si otro proceso lo ha creado mientras tanto);
// si existía y el usuario aceptó reemplazarlo, escribe un temporal y lo renombra encima. Un fallo no deja la ROM a medias.
func guardar(sal string, rom []byte, reemplazar bool) error {
	if !reemplazar {
		f, err := os.OpenFile(sal, os.O_WRONLY|os.O_CREATE|os.O_EXCL, 0o644)
		if err != nil {
			return err
		}
		_, err = f.Write(rom)
		if e := f.Close(); err == nil {
			err = e
		}
		if err != nil {
			os.Remove(sal)
		}
		return err
	}
	f, err := os.CreateTemp(filepath.Dir(sal), ".pokecard-gb2-es-*.tmp")
	if err != nil {
		return err
	}
	tmp := f.Name()
	_, err = f.Write(rom)
	if e := f.Close(); err == nil {
		err = e
	}
	if err == nil {
		err = os.Rename(tmp, sal) // sustituye la salida anterior de una vez (también en Windows)
	}
	if err != nil {
		os.Remove(tmp)
	}
	return err
}

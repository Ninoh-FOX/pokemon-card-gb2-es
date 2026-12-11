package main

import (
	"bufio"
	"fmt"
	"os"
	"strings"
)

// ui: ventanas del sistema o, si no hay, modo texto.
type ui interface {
	info(msg string)
	error(msg string)
	// pregunta y elegir devuelven error si la ventana no se pudo mostrar (distinto de «No» o «Cancelar»)
	pregunta(msg string) (bool, error)
	elegir(tit string) (string, bool, error)
	fin()
}

type consolaUI struct{ auto bool }

var stdin = bufio.NewReader(os.Stdin)

func (c consolaUI) leer(p string) string {
	if c.auto {
		fmt.Println(p)
		return ""
	}
	fmt.Print(p)
	s, _ := stdin.ReadString('\n')
	return strings.TrimSpace(s)
}
func (c consolaUI) info(m string)  { fmt.Println("\n" + m) }
func (c consolaUI) error(m string) { fmt.Println("\n✗ " + m) }
func (c consolaUI) pregunta(m string) (bool, error) {
	r := strings.ToLower(c.leer("\n" + m + " [s/n]: "))
	return strings.HasPrefix(r, "s") || strings.HasPrefix(r, "y"), nil
}
func (c consolaUI) elegir(t string) (string, bool, error) {
	p := strings.Trim(c.leer(t+" (escribe la ruta o arrastra el archivo aquí): "), "'\" ")
	return p, p != "", nil
}
func (c consolaUI) fin() {
	if !c.auto {
		c.leer("\nPulsa Intro para cerrar...")
	}
}

// errVentana: la ventana del sistema no se pudo mostrar (no es una cancelación del usuario).
type errVentana struct{ error }

func ventanaErr(format string, a ...any) error { return errVentana{fmt.Errorf(format, a...)} }

// hayTerminal: el programa se abrió desde una terminal y puede seguir en modo texto.
func hayTerminal() bool {
	fi, err := os.Stdin.Stat()
	if err != nil || fi.Mode()&os.ModeCharDevice == 0 {
		return false
	}
	if nul, err := os.Stat(os.DevNull); err == nil && os.SameFile(fi, nul) { // /dev/null no es una terminal
		return false
	}
	return true
}

package main

import (
	"bytes"
	"fmt"
	"os/exec"
	"strings"
)

// macOS: diálogos de AppleScript (osascript viene con el sistema). Los textos van como argumentos, sin escapar.
type macUI struct{}

func elegirUI(consola, auto bool) ui {
	if consola {
		return consolaUI{auto}
	}
	if _, err := exec.LookPath("osascript"); err != nil {
		return consolaUI{}
	}
	return macUI{}
}

// osa devuelve ok=false si el usuario canceló (error -128 de AppleScript) y err si el diálogo falló.
func osa(script string, args ...string) (string, bool, error) {
	a := []string{"-e", "on run argv", "-e", script, "-e", "end run"}
	var se bytes.Buffer
	cmd := exec.Command("osascript", append(a, args...)...)
	cmd.Stderr = &se
	out, err := cmd.Output()
	if err != nil {
		if strings.Contains(se.String(), "(-128)") {
			return "", false, nil
		}
		return "", false, ventanaErr("no se pudo mostrar la ventana de macOS: %v %s", err, strings.TrimSpace(se.String()))
	}
	return strings.TrimRight(string(out), "\r\n"), true, nil
}

func (macUI) info(m string) {
	_, _, err := osa(`display dialog (item 1 of argv) with title (item 2 of argv) buttons {"Aceptar"} default button 1 with icon note`, m, titulo)
	if err != nil {
		fmt.Println(m)
	}
}
func (macUI) error(m string) {
	_, _, err := osa(`display dialog (item 1 of argv) with title (item 2 of argv) buttons {"Aceptar"} default button 1 with icon stop`, m, titulo)
	if err != nil {
		fmt.Println("✗ " + m)
	}
}
func (macUI) pregunta(m string) (bool, error) {
	r, ok, err := osa(`button returned of (display dialog (item 1 of argv) with title (item 2 of argv) buttons {"No", "Sí"} default button "Sí")`, m, titulo)
	return ok && r == "Sí", err
}
func (macUI) elegir(t string) (string, bool, error) {
	r, ok, err := osa(`POSIX path of (choose file with prompt (item 1 of argv) default location (POSIX file (item 2 of argv)))`, t, carpeta())
	return r, ok && r != "", err
}
func (macUI) fin() {}

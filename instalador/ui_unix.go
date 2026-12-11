//go:build !windows && !darwin

package main

import (
	"errors"
	"fmt"
	"os"
	"os/exec"
	"strings"
)

// Linux y otros: zenity (GNOME, XFCE, Cinnamon…) o kdialog (KDE); sin escritorio, modo texto.
type dlgUI struct{ zenity bool }

func elegirUI(consola, auto bool) ui {
	if consola || (os.Getenv("DISPLAY") == "" && os.Getenv("WAYLAND_DISPLAY") == "") {
		return consolaUI{auto}
	}
	if _, err := exec.LookPath("zenity"); err == nil {
		return dlgUI{true}
	}
	if _, err := exec.LookPath("kdialog"); err == nil {
		return dlgUI{false}
	}
	return consolaUI{}
}

// run: ok=false si el usuario respondió «No» o canceló (código de salida 1); err si el diálogo falló.
func run(name string, args ...string) (string, bool, error) {
	out, err := exec.Command(name, args...).Output()
	if err != nil {
		var ee *exec.ExitError
		if errors.As(err, &ee) && ee.ExitCode() == 1 {
			// zenity también sale con 1 si no puede abrir la pantalla: eso es un fallo, no un «No»
			if e := strings.ToLower(string(ee.Stderr)); strings.Contains(e, "cannot open display") || strings.Contains(e, "unable to init server") {
				return "", false, ventanaErr("no se pudo mostrar la ventana (%s): %s", name, strings.TrimSpace(string(ee.Stderr)))
			}
			return "", false, nil
		}
		return "", false, ventanaErr("no se pudo mostrar la ventana (%s): %v", name, err)
	}
	return strings.TrimRight(string(out), "\r\n"), true, nil
}

func (d dlgUI) caja(tipo, m string) (bool, error) {
	if d.zenity {
		_, ok, err := run("zenity", "--"+tipo, "--no-markup", "--width=420", "--title="+titulo, "--text="+m)
		return ok, err
	}
	k := map[string]string{"info": "--msgbox", "error": "--error", "question": "--yesno"}[tipo]
	_, ok, err := run("kdialog", "--title", titulo, k, m)
	return ok, err
}

func (d dlgUI) info(m string) {
	if _, err := d.caja("info", m); err != nil {
		fmt.Println(m)
	}
}
func (d dlgUI) error(m string) {
	if _, err := d.caja("error", m); err != nil {
		fmt.Println("✗ " + m)
	}
}
func (d dlgUI) pregunta(m string) (bool, error) { return d.caja("question", m) }
func (d dlgUI) fin()                            {}
func (d dlgUI) elegir(t string) (string, bool, error) {
	var r string
	var ok bool
	var err error
	if d.zenity {
		r, ok, err = run("zenity", "--file-selection", "--title="+t, "--filename="+carpeta()+"/",
			"--file-filter=ROM de Game Boy Color | *.gbc *.GBC *.gb *.GB", "--file-filter=Todos los archivos | *")
	} else {
		r, ok, err = run("kdialog", "--title", t, "--getopenfilename", carpeta(), "ROM de Game Boy Color (*.gbc *.GBC *.gb *.GB);;Todos los archivos (*)")
	}
	return r, ok && r != "", err
}

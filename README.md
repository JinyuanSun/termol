# TerMoL

View molecular structures in your terminal!

![image](./assets/screenshot.png)

It embeds a PyMOL session, renders the current 3D view into an image, and displays it in a rich, keyboard-driven TUI.  
You get:

- A live 3D structure viewer in your terminal
- A PyMOL command input line
- A log panel showing commands and messages
- Keyboard shortcuts for rotation and zoom


## Installation

```bash
# install pymol first if you don't have it
pip install git+https://github.com/JinyuanSun/termol.git
```


## Usage

After installation, you should have a `termol` command in your environment.

```bash
# Start with a specific PDB ID (e.g., 1PGA)
termol 1PGA
```

## Controls

### Keyboard shortcuts

In the viewer:

* `w` – Rotate up (around X axis)
* `s` – Rotate down (around X axis)
* `a` – Rotate left (around Y axis)
* `d` – Rotate right (around Y axis)
* `q` – Rotate around Z axis (negative)
* `e` – Rotate around Z axis (positive)
* `+` – Zoom in (move camera toward the object)
* `-` – Zoom out (move camera away from the object)

Focus management:

* `/` – Focus the command input box
* `Esc` – Focus back to the viewer panel

### Command input

* Type any PyMOL command in the bottom input line.
* Press **Enter** to execute.
* Output/logging will appear in the right-side log panel.
* Example commands:

  * `fetch 1crn`
  * `show cartoon`
  * `color red, chain A`
  * `hide everything`
  * `zoom`

When you run `fetch` from the input line, `termol` automatically re-applies rendering settings to keep the view consistent.

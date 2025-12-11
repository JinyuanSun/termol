import os
import sys
import tempfile
from PIL import Image, ImageEnhance
from textual import on
from textual.app import App, ComposeResult
from textual.containers import Horizontal
from textual.widgets import Input, Static, Header, Footer, RichLog
from textual.binding import Binding
from rich_pixels import Pixels
from textual.events import Resize

# --- PyMOL initialization ---
try:
    import pymol
    from pymol import cmd

    # -c: command-line mode, -q: quiet mode, -k: do not load .pymolrc
    pymol.finish_launching(["pymol", "-c", "-q", "-k"])
except ImportError:
    print("Error: pymol module not found.")
    sys.exit(1)

# Default PDB ID from command-line arguments
DEFAULT_PDB = sys.argv[1] if len(sys.argv) > 1 else "1CRN"


class ViewerPanel(Static):
    """3D display panel for rendering the PyMOL view."""

    can_focus = True

    def show_image(self, image_path: str) -> None:
        if not os.path.exists(image_path):
            return

        w, h = self.content_size.width, self.content_size.height
        if w == 0 or h == 0:
            return

        try:
            with Image.open(image_path) as img:
                # Enhance image sharpness and contrast
                img = ImageEnhance.Sharpness(img).enhance(1.5)
                img = ImageEnhance.Contrast(img).enhance(1.2)

                # Adjust size (character grid -> pixel grid)
                target_width = w
                target_height = h * 2
                img = img.resize(
                    (target_width, target_height),
                    resample=Image.Resampling.LANCZOS,
                )
                self.update(Pixels.from_image(img))
        except Exception as e:
            self.update(f"Error: {e}")

    def on_click(self, event) -> None:
        self.focus()


class PyMolConsoleApp(App):
    """Textual TUI application embedding a PyMOL viewer and console."""

    CSS = """
    Screen { background: #121212; }

    #top_area {
        height: 1fr;
        width: 100%;
    }

    #main_view {
        width: 75%;
        height: 100%;
        border: heavy $accent;
        background: black;
    }

    #log_panel {
        width: 25%;
        height: 100%;
        border-left: solid $secondary;
        background: #1e1e1e;
        color: #00ff00;
    }

    #cmd_input {
        dock: bottom;
        height: 3;
        margin: 0;
        border-top: solid $accent;
        background: #262626;
        color: white;
    }

    ViewerPanel:focus { border: double $success; }
    Input:focus { border-top: double $warning; }
    """

    BINDINGS = [
        Binding("w", "rotate('x', -10)", "Rot Up"),
        Binding("s", "rotate('x', 10)", "Rot Down"),
        Binding("a", "rotate('y', -10)", "Rot Left"),
        Binding("d", "rotate('y', 10)", "Rot Right"),
        Binding("q", "rotate('z', -10)", "Rot Z-"),
        Binding("e", "rotate('z', 10)", "Rot Z+"),
        Binding("+", "zoom(-5)", "Zoom In"),
        Binding("-", "zoom(5)", "Zoom Out"),
        Binding("slash", "focus_input", "Type Command"),
        Binding("escape", "focus_viewer", "Control View"),
    ]

    def compose(self) -> ComposeResult:
        yield Header(show_clock=True)
        with Horizontal(id="top_area"):
            yield ViewerPanel(id="main_view")
            yield RichLog(id="log_panel", highlight=True, markup=True)
        yield Input(placeholder="PyMOL command >", id="cmd_input")
        yield Footer()

    def on_mount(self) -> None:
        """Run at startup."""
        self.console_log("[bold yellow]System Initialized.[/]")
        self.console_log(f"Loading default PDB: [bold cyan]{DEFAULT_PDB}[/]")

        self.run_pymol_command(f"fetch {DEFAULT_PDB}")
        self.setup_hd_render()

        # Initial view setup
        cmd.bg_color("black")
        cmd.show("cartoon")
        cmd.util.cbc()
        cmd.zoom()

        self.refresh_view()
        self.query_one("#main_view").focus()

    def on_resize(self, event: Resize) -> None:
        self.call_after_refresh(self.refresh_view)

    @on(Input.Submitted, "#cmd_input")
    def on_command_submit(self, event: Input.Submitted) -> None:
        command = event.value.strip()
        if not command:
            return

        self.console_log(f"[white]> {command}[/]")

        try:
            if command.startswith("fetch"):
                # Special case: fetch resets the view; re-apply HD parameters after
                self.run_pymol_command(command)
                self.setup_hd_render()
            else:
                self.run_pymol_command(command)

            self.refresh_view()
            event.input.value = ""

        except Exception as e:
            self.console_log(f"[bold red]Error: {e}[/]")

    def console_log(self, message: str) -> None:
        """Write a message to the right-side log panel."""
        self.query_one("#log_panel", RichLog).write(message)

    def run_pymol_command(self, command_str: str) -> None:
        """Execute a PyMOL command."""
        cmd.do(command_str)

    def setup_hd_render(self) -> None:
        """Set up nicer rendering defaults for screenshots."""
        cmd.set("specular", 0)
        cmd.set("depth_cue", 0)

    def action_focus_input(self) -> None:
        self.query_one("#cmd_input").focus()

    def action_focus_viewer(self) -> None:
        self.query_one("#main_view").focus()

    def action_rotate(self, axis: str, angle: float) -> None:
        cmd.turn(axis, angle)
        self.refresh_view()

    def action_zoom(self, val: float) -> None:
        cmd.move("z", val)
        self.refresh_view()

    def refresh_view(self) -> None:
        """Render the current PyMOL view into an image and show it in the viewer."""
        viewer = self.query_one("#main_view", ViewerPanel)
        w, h = viewer.content_size.width, viewer.content_size.height
        if w <= 0 or h <= 0:
            return

        # Render at a higher resolution, then downscale for better quality
        render_w = w * 3
        render_h = h * 6

        cmd.viewport(render_w, render_h)
        cmd.draw(render_w, render_h)
        temp_path = os.path.join(tempfile.gettempdir(), "pymol_view.png")
        cmd.png(temp_path, width=render_w, height=render_h, ray=1)

        viewer.show_image(temp_path)


def main() -> None:
    PyMolConsoleApp().run()


if __name__ == "__main__":
    main()

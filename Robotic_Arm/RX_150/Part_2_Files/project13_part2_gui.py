#!/usr/bin/env python3
# ================================================================
# EE 573 Project 13 (Part 2)
# April Tag Calibration Utility - Full GUI
# ================================================================

import os
import json
import subprocess
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, colorchooser, ttk
from datetime import datetime

# --------------------------------------------------------------
# CONFIG MANAGEMENT
# --------------------------------------------------------------

CONFIG_FILE = "config.json"
DEFAULT_CONFIG = {
    "yaml_path": "",
    "theme": "light",
    "run_mode": "ask",
    "custom_bg": "#FFFFFF",
    "custom_fg": "#000000"
}

def load_config():
    if not os.path.exists(CONFIG_FILE):
        save_config(DEFAULT_CONFIG)
        return DEFAULT_CONFIG
    try:
        with open(CONFIG_FILE, "r") as f:
            return json.load(f)
    except:
        save_config(DEFAULT_CONFIG)
        return DEFAULT_CONFIG

def save_config(cfg):
    with open(CONFIG_FILE, "w") as f:
        json.dump(cfg, f, indent=4)


# --------------------------------------------------------------
# MAIN GUI CLASS
# --------------------------------------------------------------

class Project13GUI:

    def __init__(self, root):
        self.root = root
        # Updated title with quit instruction
        self.root.title("EE 573 Project 13 (Part 2) : April Tag Calibration Utility — Press 'q' to quit script windows")
        self.root.geometry("1300x800")

        self.base_dir = os.path.dirname(os.path.abspath(__file__))

        # Load config
        self.config = load_config()

        # Setup theme
        self.theme = self.config["theme"]
        self.set_theme(self.theme, init=True)

        # Build UI
        self.build_layout()
        self.bind_shortcuts()

        # At startup, check for required files
        self.check_required_files()

    # ----------------------------------------------------------
    # THEME MANAGEMENT
    # ----------------------------------------------------------

    def set_theme(self, theme, init=False):
        """Apply light, dark, or custom theme."""
        self.theme = theme

        if theme == "light":
            self.bg = "#FFFFFF"
            self.fg = "#000000"
        elif theme == "dark":
            self.bg = "#1E1E1E"
            self.fg = "#DDDDDD"
        elif theme == "custom":
            self.bg = self.config["custom_bg"]
            self.fg = self.config["custom_fg"]
        else:
            self.bg = "#FFFFFF"
            self.fg = "#000000"

        if not init:
            self.apply_theme()
            self.config["theme"] = theme
            save_config(self.config)

    def choose_custom_colors(self):
        bg_color = colorchooser.askcolor(title="Select Background Color")[1]
        fg_color = colorchooser.askcolor(title="Select Text Color")[1]

        if bg_color and fg_color:
            self.config["custom_bg"] = bg_color
            self.config["custom_fg"] = fg_color
            self.set_theme("custom")

    def apply_theme(self):
        try:
            self.root.configure(bg=self.bg)
            self.left_panel.configure(bg=self.bg)
            self.console.configure(bg=self.bg, fg=self.fg)
            self.status_bar.configure(bg=self.bg, fg=self.fg)
        except:
            pass

    # ----------------------------------------------------------
    # LAYOUT
    # ----------------------------------------------------------

    def build_layout(self):

        # --------------------- LEFT PANEL ----------------------
        self.left_panel = tk.Frame(self.root, width=320, bg=self.bg)
        self.left_panel.pack(side=tk.LEFT, fill=tk.Y)

        title = tk.Label(
            self.left_panel,
            text="Project Controls",
            font=("Arial", 18, "bold"),
            bg=self.bg, fg=self.fg
        )
        title.pack(pady=20)

        # Section: RUN SCRIPTS
        self.add_section_label("Run Scripts")

        # NEW BUTTON: Installer for Dependencies
        self.add_button("Run Installer for Dependencies", lambda: self.run_installer())

        self.add_button("Run AprilTag Detector", lambda: self.run_script("apriltag_detector.py"))
        self.add_button("Run Calibration", lambda: self.run_script("apriltag_calibration.py"))
        self.add_button("Run Auto-Check", lambda: self.run_script("calibration_auto_check.py"))

        # Section: FILES
        self.add_section_label("Files")

        self.add_button("Open Known Positions YAML", self.open_yaml)
        self.add_button("Open Script Folder", self.open_folder)

        # Section: SETTINGS
        self.add_section_label("Settings")

        self.add_button("Switch to Light Theme", lambda: self.set_theme("light"))
        self.add_button("Switch to Dark Theme", lambda: self.set_theme("dark"))
        self.add_button("Custom Theme...", self.choose_custom_colors)

        self.add_button("Default Run Mode", self.ask_run_mode)
        self.add_button("Reset Config", self.reset_config)

        # ✅ NEW BUTTON: Create .sh Launcher
        self.add_button("Create Shortcut...", self.create_sh_shortcut)

        # Section: HELP
        self.add_section_label("Help")

        self.add_button("Instructions / ReadME", self.show_readme)

        # --------------------- RIGHT PANEL ---------------------
        right_frame = tk.Frame(self.root, bg=self.bg)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        self.console = tk.Text(
            right_frame,
            bg=self.bg,
            fg=self.fg,
            insertbackground=self.fg,
            font=("Courier", 11)
        )
        self.console.pack(fill=tk.BOTH, expand=True)

        self.status_bar = tk.Label(
            self.root, text="Ready.",
            bg=self.bg, fg=self.fg,
            anchor="w"
        )
        self.status_bar.pack(fill=tk.X, side=tk.BOTTOM)

    # ----------------------------------------------------------
    # UTILITY WIDGET HELPERS
    # ----------------------------------------------------------

    def add_section_label(self, text):
        tk.Label(
            self.left_panel, text=text,
            font=("Arial", 14, "bold"),
            bg=self.bg, fg=self.fg
        ).pack(pady=(20, 5))

    def add_button(self, label, command):
        tk.Button(
            self.left_panel, text=label,
            command=command, width=25,
            font=("Arial", 12)
        ).pack(pady=5)

    # ----------------------------------------------------------
    # SHORTCUTS
    # ----------------------------------------------------------

    def bind_shortcuts(self):
        self.root.bind("<Control-0>", lambda e: self.run_installer())
        self.root.bind("<Control-1>", lambda e: self.run_script("apriltag_detector.py"))
        self.root.bind("<Control-2>", lambda e: self.run_script("apriltag_calibration.py"))
        self.root.bind("<Control-3>", lambda e: self.run_script("calibration_auto_check.py"))
        self.root.bind("<Control-o>", lambda e: self.open_yaml())
        self.root.bind("<Control-t>", lambda e: self.toggle_theme())
        self.root.bind("<Control-h>", lambda e: self.show_readme())

    def toggle_theme(self):
        if self.theme == "light":
            self.set_theme("dark")
        else:
            self.set_theme("light")

    # ----------------------------------------------------------
    # FILE OPENING
    # ----------------------------------------------------------

    def open_yaml(self):
        yaml_path = self.config["yaml_path"]

        if not yaml_path or not os.path.exists(yaml_path):
            yaml_path = filedialog.askopenfilename(
                title="Select apriltag_known_positions.yaml",
                filetypes=[("YAML files", "*.yaml *.yml")]
            )
            if not yaml_path:
                return
            self.config["yaml_path"] = yaml_path
            save_config(self.config)

        try:
            subprocess.Popen(["gedit", yaml_path])
            return
        except:
            pass

        try:
            subprocess.Popen(["x-terminal-emulator", "-e", f"nano {yaml_path}"])
            return
        except:
            messagebox.showerror("Error", "Could not open file in gedit or nano.")

    def open_folder(self):
        subprocess.Popen(["xdg-open", self.base_dir])

    # ----------------------------------------------------------
    # SCRIPT RUNNING
    # ----------------------------------------------------------

    def ask_run_mode(self):
        mode = messagebox.askyesnocancel(
            "Default Run Mode",
            "Select default run mode:\n\n"
            "YES = Run inside GUI\n"
            "NO = Run in external terminal\n"
            "CANCEL = Ask every time"
        )
        if mode is True:
            self.config["run_mode"] = "gui"
        elif mode is False:
            self.config["run_mode"] = "external"
        else:
            self.config["run_mode"] = "ask"

        save_config(self.config)

    def run_script(self, script_name):

        script_path = os.path.join(self.base_dir, script_name)
        if not os.path.exists(script_path):
            messagebox.showerror("Error", f"Script not found:\n{script_name}")
            return

        mode = self.config["run_mode"]

        if mode == "ask":
            resp = messagebox.askyesnocancel(
                "Run Script",
                f"How do you want to run '{script_name}'?\n\n"
                "YES = Inside GUI\n"
                "NO = External Terminal\n"
                "CANCEL = Cancel"
            )
            if resp is True:
                mode = "gui"
            elif resp is False:
                mode = "external"
            else:
                return

        if mode == "external":
            self.run_external(script_path)
        else:
            self.run_inside_gui(script_path)

    def run_external(self, script):
        try:
            subprocess.Popen(["x-terminal-emulator", "-e", f"python3 {script}"])
            self.status("Running externally...")
        except Exception as e:
            messagebox.showerror("Error launching external terminal", str(e))

    # ----------------------------------------------------------
    # SAFE GUI RUN (thread-safe)
    # ----------------------------------------------------------

    def run_inside_gui(self, script):
        self.console.delete("1.0", tk.END)
        self.status(f"Running {os.path.basename(script)}...")

        def worker():
            try:
                process = subprocess.Popen(
                    ["python3", script],
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True
                )

                for line in process.stdout:
                    self.root.after(0, lambda l=line: self.console_insert(l))

                err = process.stderr.read()
                if err.strip():
                    self.root.after(0, lambda: self.console_insert("\n--- ERROR ---\n" + err))

                    lines = err.strip().split("\n")
                    preview = "\n".join(lines[:5])

                    messagebox.showerror(
                        "Script Execution Error",
                        f"An error occurred while running the script.\n\n"
                        f"Script: {os.path.basename(script)}\n\n"
                        f"Details:\n{preview}\n\n"
                        "See the console panel for full error log."
                    )

            except Exception as e:
                messagebox.showerror("Error", str(e))

        threading.Thread(target=worker).start()

    def console_insert(self, text):
        self.console.insert(tk.END, text)
        self.console.see(tk.END)

    # ----------------------------------------------------------
    # STATUS BAR
    # ----------------------------------------------------------

    def status(self, msg):
        self.status_bar.config(text=msg)

    # ----------------------------------------------------------
    # REQUIRED FILE CHECK
    # ----------------------------------------------------------

    def check_required_files(self):
        required = [
            "apriltag_detector.py",
            "apriltag_calibration.py",
            "calibration_auto_check.py",
            "apriltag_known_positions.yaml"
        ]
        missing = [f for f in required if not os.path.exists(os.path.join(self.base_dir, f))]
        if missing:
            messagebox.showerror(
                "Missing Files",
                "The following required files are missing:\n\n" +
                "\n".join(missing) +
                "\n\nAll files must be in the same folder as GUI."
            )

    # ----------------------------------------------------------
    # RESET CONFIG
    # ----------------------------------------------------------

    def reset_config(self):
        if messagebox.askyesno("Reset Config", "Reset all settings to default?"):
            save_config(DEFAULT_CONFIG)
            self.config = DEFAULT_CONFIG.copy()
            self.set_theme(self.config["theme"])
            messagebox.showinfo("Config Reset", "Configuration restored to defaults.")

    # ----------------------------------------------------------
    # ✅ CREATE .sh SHORTCUT
    # ----------------------------------------------------------

    def create_sh_shortcut(self):
        """Create a .sh launcher that runs the GUI."""
        path = filedialog.asksaveasfilename(
            title="Save Launcher Script",
            defaultextension=".sh",
            filetypes=[("Shell Script", "*.sh")]
        )

        if not path:
            return

        script_path = os.path.join(self.base_dir, "project13_part2_launcher.py")

        launcher = f"""#!/bin/bash
python3 "{script_path}"
"""

        try:
            with open(path, "w") as f:
                f.write(launcher)

            os.chmod(path, 0o755)

            messagebox.showinfo("Launcher Created", "Your .sh launcher is ready and executable.")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to create launcher:\n{e}")

    # ----------------------------------------------------------
    # ✅ RUN INSTALLER
    # ----------------------------------------------------------

    def run_installer(self):
        """Run the proj13part2installer.sh script in a terminal."""
        script_path = os.path.join(self.base_dir, "proj13part2installer.sh")
        if not os.path.exists(script_path):
            messagebox.showerror("Error", "Installer script not found: proj13part2installer.sh")
            return

        try:
            subprocess.Popen(["x-terminal-emulator", "-e", f"bash {script_path}"])
            self.status("Running installer...")
        except Exception as e:
            messagebox.showerror("Error launching installer", str(e))

    # ----------------------------------------------------------
    # README / HELP WINDOW
    # ----------------------------------------------------------

    def show_readme(self):
        text = """
EE 573 Project 13 (Part 2)
April Tag Calibration Utility
----------------------------------------------

HOW TO USE:

1) Run AprilTag Detector
   - Live test of detection
   - Ensures the camera is working

2) Run Calibration
   - Keep camera and tags steady for ~10 seconds
   - Generates camera_robot_calibration.yaml

3) Run Auto-Check
   - Applies calibration live
   - Shows real-time positional error of each tag

----------------------------------------------
KEYBOARD SHORTCUTS:
Ctrl+0 = Run installer
Ctrl+1 = Run detector
Ctrl+2 = Run calibration
Ctrl+3 = Run auto-check
Ctrl+O = Open YAML file
Ctrl+T = Toggle theme
Ctrl+H = Show this help

----------------------------------------------
DEFAULT RUN MODES:
- Run inside GUI: Output shown in console
- Run externally: Opens terminal window
- Ask each time: popup dialog

----------------------------------------------
YAML FILE:
apriltag_known_positions.yaml
Contains:
- tag_size
- known positions of tags in robot frame

----------------------------------------------
"""

        win = tk.Toplevel(self.root)
        win.title("Instructions / ReadME")
        win.geometry("700x600")

        txt = tk.Text(win, wrap="word")
        txt.pack(fill=tk.BOTH, expand=True)
        txt.insert(tk.END, text)
        txt.config(state="disabled")


# --------------------------------------------------------------
# MAIN
# --------------------------------------------------------------

if __name__ == "__main__":
    root = tk.Tk()
    app = Project13GUI(root)
    root.mainloop()





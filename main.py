
import tkinter as tk
import subprocess
import re
import threading
import queue
from pathlib import Path


# ==========================================
# PROJECT PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent
SOURCE_PATH = BASE_DIR / "hello.c"
EXE_PATH = BASE_DIR / "program.exe"

VCVARS = Path(
    r"C:\Program Files (x86)\Microsoft Visual Studio\18"
    r"\BuildTools\VC\Auxiliary\Build\vcvarsall.bat"
)


# ==========================================
# COLORS
# ==========================================

BG = "#1e1e1e"
PANEL = "#252526"
EDITOR_BG = "#1e1e1e"
TEXT = "#ffffff"
GREEN = "#4caf50"
BLUE = "#569cd6"
YELLOW = "#dcdcaa"
GREY = "#858585"


# ==========================================
# APPLICATION STATE
# ==========================================

output_queue = queue.Queue()
busy = False


# ==========================================
# MAIN WINDOW
# ==========================================

root = tk.Tk()
root.title("My C Compiler")
root.geometry("1100x750")
root.minsize(850, 600)
root.configure(bg=BG)


# ==========================================
# HEADER
# ==========================================

header = tk.Frame(root, bg=PANEL, height=55)
header.pack(fill="x")
header.pack_propagate(False)

heading = tk.Label(
    header,
    text="MY C COMPILER",
    bg=PANEL,
    fg=GREEN,
    font=("Segoe UI", 16, "bold")
)
heading.pack(side="left", padx=20, pady=10)


# ==========================================
# BUTTON FRAME
# ==========================================

button_frame = tk.Frame(header, bg=PANEL)
button_frame.pack(side="right", padx=10)


def create_button(parent, text, command, color):

    return tk.Button(
        parent,
        text=text,
        command=command,
        bg=color,
        fg="white",
        activebackground=color,
        activeforeground="white",
        font=("Segoe UI", 9, "bold"),
        relief="flat",
        padx=12,
        pady=7,
        cursor="hand2"
    )


# ==========================================
# EDITOR
# ==========================================

editor_container = tk.Frame(root, bg=BG)
editor_container.pack(
    fill="both",
    expand=True,
    padx=10,
    pady=10
)

line_numbers = tk.Text(
    editor_container,
    width=4,
    bg=PANEL,
    fg=GREY,
    font=("Consolas", 12),
    relief="flat",
    state="disabled",
    padx=5,
    pady=10,
    wrap="none"
)
line_numbers.pack(side="left", fill="y")

editor = tk.Text(
    editor_container,
    bg=EDITOR_BG,
    fg=TEXT,
    insertbackground="white",
    selectbackground="#264f78",
    font=("Consolas", 12),
    relief="flat",
    undo=True,
    wrap="none",
    padx=10,
    pady=10
)
editor.pack(side="left", fill="both", expand=True)

editor_scrollbar = tk.Scrollbar(
    editor_container,
    command=editor.yview
)
editor_scrollbar.pack(side="right", fill="y")

editor.configure(
    yscrollcommand=editor_scrollbar.set
)


# ==========================================
# SYNTAX HIGHLIGHTING
# ==========================================

editor.tag_configure("keyword", foreground=BLUE)
editor.tag_configure("string", foreground="#ce9178")
editor.tag_configure("comment", foreground="#6a9955")
editor.tag_configure("number", foreground="#b5cea8")
editor.tag_configure("function", foreground=YELLOW)

KEYWORDS = (
    "int", "float", "double", "char", "void",
    "if", "else", "for", "while", "do",
    "return", "break", "continue", "switch",
    "case", "default", "struct", "typedef",
    "const", "static", "long", "short",
    "unsigned", "signed", "sizeof",
    "enum", "union", "extern", "volatile",
    "auto", "register", "goto", "inline",
    "restrict", "_Bool"
)


def highlight_syntax(event=None):

    code = editor.get("1.0", "end-1c")

    for tag in (
        "keyword",
        "string",
        "comment",
        "number",
        "function"
    ):
        editor.tag_remove(tag, "1.0", "end")

    patterns = [
        ("comment", r"//[^\n]*|/\*[\s\S]*?\*/"),
        (
            "string",
            r'"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\''
        ),
        ("number", r"\b\d+(?:\.\d+)?\b"),
        (
            "keyword",
            r"\b(?:" + "|".join(KEYWORDS) + r")\b"
        ),
        (
            "function",
            r"\b[A-Za-z_]\w*(?=\s*\()"
        )
    ]

    for tag, pattern in patterns:

        for match in re.finditer(pattern, code):

            start = f"1.0 + {match.start()} chars"
            end = f"1.0 + {match.end()} chars"

            editor.tag_add(tag, start, end)


# ==========================================
# LINE NUMBERS
# ==========================================

def update_line_numbers(event=None):

    line_numbers.configure(state="normal")
    line_numbers.delete("1.0", "end")

    total_lines = int(
        editor.index("end-1c").split(".")[0]
    )

    numbers = "\n".join(
        str(number)
        for number in range(1, total_lines + 1)
    )

    line_numbers.insert("1.0", numbers)
    line_numbers.configure(state="disabled")

    line_numbers.yview_moveto(
        editor.yview()[0]
    )


def on_editor_change(event=None):

    update_line_numbers()
    highlight_syntax()


editor.bind("<KeyRelease>", on_editor_change)
editor.bind("<MouseWheel>", update_line_numbers)
editor.bind("<Configure>", update_line_numbers)


# ==========================================
# OUTPUT TERMINAL
# ==========================================

terminal_label = tk.Label(
    root,
    text="OUTPUT TERMINAL",
    bg=PANEL,
    fg=GREEN,
    font=("Segoe UI", 10, "bold"),
    anchor="w",
    padx=10
)
terminal_label.pack(fill="x", padx=10)

terminal = tk.Text(
    root,
    height=8,
    bg="#111111",
    fg="#d4d4d4",
    insertbackground="white",
    font=("Consolas", 10),
    relief="flat",
    padx=10,
    pady=8,
    wrap="word"
)
terminal.pack(
    fill="x",
    padx=10,
    pady=(0, 8)
)


def show_output(message):

    terminal.insert(
        "end",
        str(message) + "\n"
    )

    terminal.see("end")


# ==========================================
# MULTI-LINE INPUT AREA
# ==========================================

input_label = tk.Label(
    root,
    text="PROGRAM INPUT (Enter each input on a new line)",
    bg=PANEL,
    fg=GREEN,
    font=("Segoe UI", 10, "bold"),
    anchor="w",
    padx=10
)
input_label.pack(fill="x", padx=10)

input_frame = tk.Frame(root, bg=BG)
input_frame.pack(
    fill="x",
    padx=10,
    pady=(0, 10)
)

program_input = tk.Text(
    input_frame,
    height=3,
    bg="#111111",
    fg="white",
    insertbackground="white",
    font=("Consolas", 10),
    relief="flat",
    padx=10,
    pady=7,
    wrap="word"
)
program_input.pack(
    side="left",
    fill="both",
    expand=True
)

input_scrollbar = tk.Scrollbar(
    input_frame,
    command=program_input.yview
)
input_scrollbar.pack(side="right", fill="y")

program_input.configure(
    yscrollcommand=input_scrollbar.set
)


# ==========================================
# SAVE SOURCE CODE
# ==========================================

def save_code():

    try:

        code = editor.get("1.0", "end-1c")

        SOURCE_PATH.write_text(
            code,
            encoding="utf-8"
        )

        return True

    except OSError as error:

        show_output(
            f"ERROR: Could not save source code: {error}"
        )

        return False


# ==========================================
# BUTTON STATE
# ==========================================

save_button = None
compile_button = None
run_button = None


def set_busy(value):

    global busy

    busy = value

    state = "disabled" if value else "normal"

    save_button.configure(state=state)
    compile_button.configure(state=state)
    run_button.configure(state=state)


# ==========================================
# COMPILE WORKER
# ==========================================

def compile_worker():

    try:

        if not VCVARS.exists():

            output_queue.put((
                "output",
                "ERROR: Visual Studio compiler setup not found."
            ))

            output_queue.put(("finished", None))
            return

        # Remove an older executable so a failed
        # compilation cannot be mistaken for success.

        if EXE_PATH.exists():

            try:
                EXE_PATH.unlink()

            except OSError as error:

                output_queue.put((
                    "output",
                    f"Could not replace old executable: {error}"
                ))

                output_queue.put(("finished", None))
                return

        command = (
            f'call "{VCVARS}" x64 && '
            f'cl /nologo /std:c17 /TC '
            f'"{SOURCE_PATH}" /Fe:"{EXE_PATH}"'
        )

        result = subprocess.run(
            command,
            cwd=str(BASE_DIR),
            shell=True,
            capture_output=True,
            text=True,
            timeout=60
        )

        if result.stdout:

            output_queue.put((
                "output",
                result.stdout.rstrip()
            ))

        if result.stderr:

            output_queue.put((
                "output",
                result.stderr.rstrip()
            ))

        if result.returncode == 0 and EXE_PATH.exists():

            output_queue.put((
                "output",
                "------------------------------"
            ))

            output_queue.put((
                "output",
                "COMPILATION SUCCESSFUL!"
            ))

            output_queue.put((
                "output",
                "Executable: program.exe"
            ))

        else:

            output_queue.put((
                "output",
                "------------------------------"
            ))

            output_queue.put((
                "output",
                "COMPILATION FAILED!"
            ))

            output_queue.put((
                "output",
                f"Return code: {result.returncode}"
            ))

    except subprocess.TimeoutExpired:

        output_queue.put((
            "output",
            "ERROR: Compilation timed out."
        ))

    except Exception as error:

        output_queue.put((
            "output",
            f"Compilation error: {error}"
        ))

    finally:

        output_queue.put(("finished", None))


# ==========================================
# COMPILE BUTTON FUNCTION
# ==========================================

def compile_code():

    if busy:
        return

    terminal.delete("1.0", "end")

    show_output("MY C COMPILER")
    show_output("------------------------------")
    show_output("Saving C source code...")

    if not save_code():
        return

    show_output("Initializing Microsoft C Compiler...")
    show_output("Compilation in progress...")

    set_busy(True)

    threading.Thread(
        target=compile_worker,
        daemon=True
    ).start()


# ==========================================
# RUN WORKER
# ==========================================

def run_worker(user_input):

    try:

        result = subprocess.run(
            [str(EXE_PATH)],
            cwd=str(BASE_DIR),
            input=user_input,
            capture_output=True,
            text=True,
            timeout=60
        )

        if result.stdout:

            output_queue.put((
                "output",
                result.stdout.rstrip()
            ))

        if result.stderr:

            output_queue.put((
                "output",
                "ERROR OUTPUT:"
            ))

            output_queue.put((
                "output",
                result.stderr.rstrip()
            ))

        output_queue.put((
            "output",
            "------------------------------"
        ))

        output_queue.put((
            "output",
            f"Program finished. Exit code: {result.returncode}"
        ))

    except subprocess.TimeoutExpired:

        output_queue.put((
            "output",
            "ERROR: Execution timed out after 60 seconds."
        ))

    except OSError as error:

        output_queue.put((
            "output",
            f"Execution error: {error}"
        ))

        if getattr(error, "winerror", None) == 4551:

            output_queue.put((
                "output",
                "Windows Application Control blocked this executable."
            ))

    except Exception as error:

        output_queue.put((
            "output",
            f"Unexpected error: {error}"
        ))

    finally:

        output_queue.put(("finished", None))


# ==========================================
# RUN BUTTON FUNCTION
# ==========================================

def run_code():

    if busy:
        return

    if not EXE_PATH.exists():

        show_output("ERROR: program.exe not found.")
        show_output("Please compile your program first.")
        return

    # Read all input lines from the input area.

    user_input = program_input.get(
        "1.0",
        "end-1c"
    )

    # Provide a final newline for the last input.

    if user_input and not user_input.endswith("\n"):
        user_input += "\n"

    terminal.delete("1.0", "end")

    show_output("MY C COMPILER")
    show_output("------------------------------")
    show_output("Running program...")
    show_output("------------------------------")

    set_busy(True)

    threading.Thread(
        target=run_worker,
        args=(user_input,),
        daemon=True
    ).start()


# ==========================================
# CLEAR TERMINAL
# ==========================================

def clear_terminal():

    terminal.delete("1.0", "end")


# ==========================================
# BUTTONS
# ==========================================

save_button = create_button(
    button_frame,
    "SAVE",
    save_code,
    "#3a3d41"
)
save_button.pack(side="left", padx=3)

compile_button = create_button(
    button_frame,
    "COMPILE",
    compile_code,
    "#0e639c"
)
compile_button.pack(side="left", padx=3)

run_button = create_button(
    button_frame,
    "RUN",
    run_code,
    "#2e7d32"
)
run_button.pack(side="left", padx=3)

clear_button = create_button(
    button_frame,
    "CLEAR TERMINAL",
    clear_terminal,
    "#8b3030"
)
clear_button.pack(side="left", padx=3)


# ==========================================
# QUEUE MONITOR
# ==========================================

def check_output_queue():

    try:

        while True:

            message_type, message = (
                output_queue.get_nowait()
            )

            if message_type == "output":

                show_output(message)

            elif message_type == "finished":

                set_busy(False)

    except queue.Empty:
        pass

    root.after(100, check_output_queue)


# ==========================================
# LOAD C SOURCE FILE
# ==========================================

if SOURCE_PATH.exists():

    try:

        existing_code = SOURCE_PATH.read_text(
            encoding="utf-8"
        )

        editor.insert(
            "1.0",
            existing_code
        )

    except OSError as error:

        show_output(
            f"Could not load source file: {error}"
        )

else:

    editor.insert(
        "1.0",
        '#include <stdio.h>\n\n'
        'int main() {\n'
        '    printf("Hello World!\\n");\n'
        '    return 0;\n'
        '}\n'
    )


# ==========================================
# START APPLICATION
# ==========================================

update_line_numbers()
highlight_syntax()

root.after(100, check_output_queue)

root.mainloop()

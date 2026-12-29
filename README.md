# My C Compiler

A lightweight, Windows-based C programming IDE developed using Python and Tkinter, powered by Microsoft's Visual C Compiler (MSVC).

## Features

- Dark-themed graphical user interface.
- C syntax highlighting.
- Automatic line numbering.
- Create, open and save C source files.
- Support for multiple `.c` and `.h` project files.
- Compile C programs using Microsoft Visual C Compiler.
- Support for C11 and C17 standards.
- Configurable optimization and warning levels.
- External library and include directory configuration.
- Debug information support.
- Execute compiled programs in an interactive Windows console.
- Stop running programs.
- No fixed execution timeout.

## Technologies Used

- Python 3
- Tkinter
- Microsoft Visual C Compiler (MSVC)
- Windows Command Prompt

## Requirements

1. Windows operating system.
2. Python 3.12 or compatible Python 3 version.
3. Microsoft Visual Studio Build Tools.
4. MSVC C++ build tools and Windows SDK.
5. A working MSVC environment.

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/YOUR-USERNAME/my-c-compiler.git
```

### 2. Open the project directory

```bash
cd my-c-compiler
```

### 3. Configure MSVC

Install Visual Studio Build Tools with the C++ build tools and Windows SDK.

Make sure the `VCVARS` path in `main.py` matches your local Visual Studio installation.

### 4. Run the application

```bash
python main.py
```

## How to Use

1. Open My C Compiler.
2. Create a new C file or open an existing project.
3. Write your C program.
4. Save your source code.
5. Click COMPILE to build the project.
6. Click RUN to execute the compiled program.
7. Use the interactive console for program input and output.

## Project Structure

```text
my-c-compiler/
│
├── main.py
├── hello.c
├── compiler_settings.json
├── README.md
├── .gitignore
└── LICENSE
```

## Compiler Information

This project uses Microsoft's MSVC compiler. It is designed for standard C programming and supports multiple source files and configurable compiler options.

Compiler compatibility depends on the installed MSVC version, SDK, dependencies and source code.

## Platform Support

Currently designed for Windows with Microsoft Visual C Build Tools.

## Author

Developed as a personal programming project.

## Contributions

Suggestions, bug reports and improvements are welcome through GitHub Issues and Pull Requests.

---

**My C Compiler — Write. Compile. Run.**
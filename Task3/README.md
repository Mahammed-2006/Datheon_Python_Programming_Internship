# Task 3: Autonomous Desktop Directory Organizer

An autonomous desktop automation utility written in Python that organizes cluttered directories (such as Downloads, Desktop, or temp folders) by inspecting file extensions and relocating files into dynamic category subfolders.

---

## Features

- **Categorization by Extension**:
  - **Documents**: `.pdf`, `.doc`, `.docx`, `.txt`, `.rtf`, `.odt`, `.xls`, `.xlsx`, `.ppt`, `.pptx`, `.csv`, `.epub`
  - **Images**: `.jpg`, `.jpeg`, `.png`, `.gif`, `.bmp`, `.svg`, `.webp`, `.tiff`, `.ico`, `.raw`, `.psd`
  - **Videos**: `.mp4`, `.mkv`, `.avi`, `.mov`, `.wmv`, `.flv`, `.webm`, `.m4v`, `.3gp`
  - **Archives**: `.zip`, `.tar`, `.gz`, `.7z`, `.rar`, `.bz2`, `.xz`, `.iso`, `.tgz`
  - **Code**: `.py`, `.js`, `.ts`, `.html`, `.css`, `.cpp`, `.c`, `.h`, `.java`, `.json`, `.xml`, `.sh`, `.bat`, `.ps1`, `.sql`, `.php`, `.rb`, `.go`, `.rs`, `.md`, `.yaml`, `.yml`
  - **Audio**: `.mp3`, `.wav`, `.aac`, `.flac`, `.ogg`, `.m4a`, `.wma`
  - **Others**: Unmapped files (can be excluded with `--no-others`).

- **Dynamic Folder Creation**: Subfolders are created on-the-fly only when relevant files are present.
- **Collision Handling**: Automatically resolves duplicate names by generating unique filenames (`file_1.ext`, `file_2.ext`, etc.) rather than overwriting.
- **Safe Relocation**: Safely ignores existing category folders and hidden files, preventing recursive moves.
- **Robust Exception Handling**: Catches `PermissionError`, `FileExistsError`, and general `OSError` without crashing.
- **Preview / Dry-Run Mode**: Allows testing what will be relocated before making changes.
- **Formatted Execution Summary**: Displays a clean, detailed report of relocated files and category breakdowns.

---

## Usage

### 1. Interactive Mode
Run the script without arguments and input the target path when prompted:
```bash
python organizer.py
```

### 2. Command-Line Argument Mode
Specify target folder directly:
```bash
python organizer.py "C:/Users/<Username>/Downloads"
```

### 3. Dry-Run / Preview Mode
Simulate file movement without modifying any files:
```bash
python organizer.py "C:/Users/<Username>/Downloads" --dry-run
```

### 4. Exclude Uncategorized Files
Prevent unmapped files from moving to an `Others` directory:
```bash
python organizer.py "C:/Users/<Username>/Downloads" --no-others
```

---

## Running Tests

Run the test suite using `unittest`:
```bash
python test_organizer.py
```


# ArchiveDesk

## Project Overview
ArchiveDesk is a complete, production-ready **Electronic Archiving System** built with **Python 3.11+** and **PySide6 (Qt 6)**, designed to run primarily on Windows 10+, with graceful degradation on other OSes. It enables efficient document management, full-text search with SQLite FTS5, secure file storage, PDF/image preview, and integrated scanning support.

The system is ideal for organizations that need a **professional, offline desktop solution** for archiving, searching, and managing documents, complete with metadata, attachments, and audit trails.

---

## Features
- **Modern UI** (light/dark themes, high-DPI aware) built with PySide6
- **Full-text search** with SQLite FTS5
- **Add/Edit/View/Delete** documents with rich metadata
- **Multi-file attachments** (images, PDFs, DOCX, XLSX, others)
- **Scanning support** via WIA (Windows) with fallback to file import
- **Thumbnails & Previews** for images and PDFs
- **Smart Search Panel** with filters and highlighting
- **Export & Print** documents or attachments
- **Audit trail** for document history
- **Soft/Hard delete** support
- **PyInstaller packaging** for distribution
- **Unit tests** with pytest

---

## Tech Stack
- **Python 3.11+**
- **PySide6 (Qt 6)**
- **SQLite** with **FTS5**
- **SQLAlchemy 2.x** + **Alembic**
- **Pydantic**
- **loguru**
- **Pillow**
- **PyMuPDF**
- **pywin32 / comtypes**
- **pytest**
- **PyInstaller**

---

## Installation & Setup
```bash
# 1. Clone the repository
git clone https://github.com/yourusername/ArchiveDesk.git
cd ArchiveDesk

# 2. Create a virtual environment
python -m venv .venv
source .venv/bin/activate   # On Windows: .venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run migrations
alembic upgrade head

# 5. Start the application
python -m app.main
```

---

## Usage
1. Launch the app
2. Use the toolbar to **Add**, **Edit**, **Delete**, **View**, **Print**, **Export**, or **Refresh** documents
3. Use the search panel to filter and perform full-text searches
4. Double-click a row to open the **View Document** dialog

---

## Project Structure
```
ArchiveDesk/
  app/
    main.py
    config.py
    di.py
    ui/
    services/
    domain/
    data/
  tests/
  scripts/
  alembic.ini
  requirements.txt
  README.md
  LICENSE
```

---

## Detailed Specification
Below is the **full prompt** defining the ArchiveDesk system requirements:

<details>
<summary>Click to expand full specification</summary>

<pre>

**Role:** You are a senior Python engineer. Generate a complete, production-ready desktop application named **ArchiveDesk** that implements a full electronic archiving workflow.

**Language:** All UI text, code comments, docs, and filenames in **English**.

**Primary OS:** Windows (must run well on Windows 10+). Gracefully degrade on other OSes (disable scanning if unsupported).

**Tech Stack (required):**

* **Python 3.11+**
* **PySide6 (Qt 6)** for the GUI (modern, high-DPI aware, dark/light theme toggle)
* **SQLite** with **FTS5** for full-text search
* **SQLAlchemy 2.x** + **Alembic** (migrations)
* **Pydantic** for DTO/validation
* **loguru** for logging
* **Pillow** for images & thumbnails
* **PyMuPDF (fitz)** for PDF page thumbs & page count; use **Qt PDF** viewer if available, else embed a simple PDF preview with PyMuPDF rendering
* **zipfile** from stdlib for ZIP export
* **hashlib (sha256)** for file hashing
* **Printing:** Qt’s **QPrinter/QPrintDialog**
* **Scanning:** Prefer **WIA via pywin32/comtypes** (Windows Image Acquisition). If WIA/TWAIN not available, show a friendly message and fall back to file import.
* **Testing:** **pytest**
* **Packaging:** **PyInstaller** (one-folder build), optional one-file

Deliver everything as a full, ready-to-run project with a single downloadable **ZIP** of the entire solution.

---

## 1) Repository / Project Layout

Create a top-level folder `ArchiveDesk/` with:

```
ArchiveDesk/
  app/                         # Application package
    __init__.py
    main.py                    # Entry point (starts Qt app)
    config.py                  # Paths, app constants, theme settings
    di.py                      # Simple dependency wiring
    ui/                        # PySide6 UI modules
      __init__.py
      main_window.py           # Documents grid + toolbar + filters
      add_edit_dialog.py       # Add/Edit document dialog
      view_dialog.py           # View/preview/print/export dialog
      widgets/
        search_panel.py
        attachments_panel.py
        image_preview.py
        pdf_preview.py
        toast.py
      resources/               # Icons, qrc, styles
        icons/...
        style.qss
    services/
      __init__.py
      scanning_service.py      # WIA/TWAIN layer w/ graceful fallback
      file_storage_service.py  # Save originals, thumbs, hashing
      search_service.py        # FTS queries & highlights
      print_service.py
      export_service.py
      ocr_service.py           # Interface + stub (future Tesseract)
      audit_service.py
    domain/
      __init__.py
      enums.py                 # Status, Priority
      dtos.py                  # Pydantic DTOs
      validators.py
    data/
      __init__.py
      db.py                    # SQLAlchemy engine/session
      models.py                # ORM classes
      fts.py                   # FTS5 virtual table, triggers
      repositories.py
      seed.py
      migrations/              # Alembic
  tests/
    test_repositories.py
    test_search_service.py
  scripts/
    dev_seed.py
    package_win.ps1
  alembic.ini
  requirements.txt
  README.md
  LICENSE
  pyproject.toml or setup.cfg  # optional
```

**requirements.txt** must include:
`PySide6, SQLAlchemy, Alembic, loguru, Pillow, PyMuPDF, pywin32, comtypes, pydantic, pytest`

---

## 2) Database & Search

**SQLite file** `ArchiveDesk.db` stored under `%AppData%/ArchiveDesk/data/` (create at first run).

**Entities (SQLAlchemy models):**

* `Document`

  * `id (GUID, PK)`, `title (str, required)`, `document_number (str|None)`,
    `document_date (date|None)`, `sender (str|None)`, `recipient (str|None)`,
    `description (str|None)`, `status (enum)`, `priority (enum)`,
    `tags_csv (str|None)`, `created_at (datetime UTC)`, `updated_at (datetime UTC)`,
    `added_by (str|None)`, `last_edited_by (str|None)`, `is_deleted (bool, default False)`
* `DocumentFile`

  * `id (GUID, PK)`, `document_id (FK)`, `original_file_name`, `mime_type`, `extension`,
    `file_size_bytes (int)`, `sha256 (str)`, `storage_path (relative str)`,
    `is_primary (bool)`, `page_count (int|None)`, `thumbnail_path (str|None)`,
    `ocr_text (str|None)`

**FTS5:**

* Virtual table `doc_search` indexing: `title, document_number, sender, recipient, description, tags, ocr_text` with hidden `document_id`.
* Implement triggers (or service hooks) to keep FTS in sync on insert/update/delete.
* Index common filters (date, status, priority).

---

## 3) File Storage

* Originals under `%AppData%/ArchiveDesk/files/<document-guid>/...`
* Thumbnails under `%AppData%/ArchiveDesk/thumbs/...`
* Store **relative** paths in DB for portability.
* Generate thumbnails (max dimension 400px) for images; first page render for PDFs using PyMuPDF.

---

## 4) UI/UX (PySide6)

**Main Window (Documents Grid):**

* Professional layout (Segoe UI where available), high-DPI aware, resizable columns.
* **QTableView** (virtualized) with columns:
  `Id, Title, DocumentNumber, DocumentDate, Sender, Recipient, Tags, CreatedAt, UpdatedAt, FileCount, Status, Priority`
* **Toolbar**: **Add**, **Edit**, **Delete**, **View**, **Print**, **Export**, **Refresh**
* **Smart Search Panel** (collapsible):

  * Free-text box → FTS across all fields; debounce 300ms, show count & query time.
  * Filters: date range, sender, recipient, has attachments, status, priority, tags.
  * Highlight matched terms in the table cells.
* Status bar with totals (all docs, this month, with attachments) and last backup time.
* Double-click row → **View Document**.

**Add/Edit Document Dialog:**

* Responsive layout with `QGridLayout`/`QFormLayout`, proper `setSizePolicy`, anchors.
* Fields with validation: Title *(required)*, DocumentNumber, DocumentDate, Sender, Recipient, Description (multiline), Status, Priority, Tags (comma separated).
* **Attachments area**:

  * **Scan** (WIA via pywin32/comtypes): multi-page; options for DPI (default 300), color mode, paper size.
  * **Add Files**: multi-select (PNG/JPG/TIFF, PDF, DOCX, XLSX, others).
  * Gallery/list with filename, type, size, page count, small preview/thumbnail.
  * Actions: **Remove**, **Open Externally**, **Make Primary**.
* Buttons: **Save** and **Save & Add Another**.
* On save: persist metadata + files, generate thumbnails, compute SHA-256, update FTS index (include OCR text when available; currently stub).

**View Document Dialog:**

* Left: read-only metadata (incl. audit trail: CreatedAt/UpdatedAt, AddedBy/LastEditedBy).
* Right: preview panel:

  * Images: show inline (zoom, rotate).
  * PDFs: inline preview (Qt PDF or PyMuPDF render).
  * DOCX/XLSX/unknown: show icon + “Open Externally”.
* Actions: **Print Current**, **Print All**, **Export Selected**, **Export All**, **Open Externally**.
* Printing via `QPrinter`; batch print images/PDFs.

**Theming & UX:**

* Light theme by default + simple dark toggle (override palette + qss).
* Keyboard shortcuts: `Ctrl+N` Add, `Ctrl+F` Search, `F5` Refresh, `Del` Delete.
* Toasts/snackbars for success (Saved, Exported, Printed).
* Accessibility: tab order, tooltips, accessible names.

---

## 5) Services (Design & Behavior)

* **ScanningService**

  * Detect WIA devices; allow device selection and settings (DPI, color mode).
  * Acquire one/many images as `QImage`/Pillow bitmaps.
  * If WIA not present or on non-Windows, disable Scan button and show guidance.
* **FileStorageService**

  * Save originals under document GUID folder, compute SHA-256, detect mime/ext.
  * Generate thumbnails (images + first PDF page).
  * Determine page count for PDFs via PyMuPDF.
* **SearchService**

  * Build FTS5 queries from free-text and structured filters (date ranges, fields, tags).
  * Return paginated results with hit highlighting (simple snippet & <mark>).
* **PrintService**

  * Print single image/PDF or batch (iterate attachments).
* **ExportService**

  * Export selected/all to folder or ZIP. Include optional metadata JSON.
* **OcrService (stub)**

  * Interface ready for Tesseract later; currently returns empty text but wire it so FTS includes `ocr_text` when implemented.
* **Logging**

  * loguru rotating logs under `%AppData%/ArchiveDesk/logs/`.

---

## 6) Validation & Domain

* Use **Pydantic** models for incoming UI data (Add/Edit).
* Enforce: Title required; date formats; tags normalized (lowercase, trimmed).
* Maintain `created_at/updated_at` UTC automatically; set `is_deleted` on soft delete.
* Multi-select delete: confirm soft delete, with option “also remove files from disk” = hard delete.

---

## 7) Smart Search Syntax (User-Friendly)

* Plain text → FTS across all fields.
* Fielded queries supported (parse client-side):
  `sender:"Acme" date:2025-01..2025-06 tags:tax,invoice status:Archived priority:High number:INV-2025-001`
* Show active filter “chips” with an **X** to remove each.

---

## 8) Testing, Seeding, Packaging

* **pytest** unit tests:

  * Repository CRUD (temp SQLite)
  * FTS query parsing & SearchService integration
* **Seed**: create ~30 sample documents with mixed attachments (placeholders).
* **Packaging**: PyInstaller script to build Windows distributable; document steps in README.
* Provide a `scripts/package_win.ps1` that runs tests, freezes, and outputs `dist/ArchiveDesk/`.

---

## 9) Documentation

**README.md** must include:

* Prerequisites (Python version, build tools, optional Visual C++ runtime)
* Setup: create venv, `pip install -r requirements.txt`, `alembic upgrade head`
* Run: `python -m app.main`
* Data locations, backup/restore
* Scanning setup on Windows (WIA), fallbacks, and troubleshooting
* Optional PDF preview note (Qt PDF vs PyMuPDF)
* Screenshots of main views (placeholders ok)
* Known limitations & how to plug in Tesseract OCR

**LICENSE:** MIT.

---

## 10) Delivery

1. Output **all source files** with the directory structure above.
2. Include **Alembic** migrations and DB initialization on first run.
3. Provide a **single downloadable ZIP** of the entire project.
4. Ensure first run creates SQLite DB, applies migrations, and seeds sample data.
5. Verify main scenarios: add (scan/import) → save → view → print/export → search.

---

## 11) Acceptance Criteria (Checklist)

* ✅ App launches on Windows; high-DPI UI looks professional.
* ✅ Main grid with paging/sorting; smart search (FTS5) + filters + highlighting.
* ✅ Add/Edit with validation; **Save** and **Save & Add Another** both work.
* ✅ Multi-file attachments: images, PDFs, DOCX, XLSX stored; previews/fallbacks behave.
* ✅ Scanning via WIA with multi-page; graceful fallback if unavailable.
* ✅ View dialog previews images/PDFs; prints single/all; exports selected/all to folder/ZIP.
* ✅ File storage with thumbnails & SHA-256; soft/hard delete supported.
* ✅ Audit fields maintained; logs written.
* ✅ Tests pass; packaging script builds a runnable distribution.

---

**Now generate the full implementation that meets the above, including all source files and a final ZIP for download.**

</pre>
</details>

---

## License
MIT License

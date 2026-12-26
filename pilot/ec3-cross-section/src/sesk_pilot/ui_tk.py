"""Desktop interface (Tkinter) for the cross-section check.

The view holds widgets and events only. It calls
:mod:`sesk_pilot.ui_presenter` and displays what the presenter returns; it
imports neither the calculation modules nor the report function, and it
computes no engineering quantity.

Run with ``python -m sesk_pilot.ui_tk``.
"""

from __future__ import annotations

import tkinter as tk
from pathlib import Path
from tkinter import filedialog, ttk

from .ui_presenter import (
    FIELDS,
    STATUS_NOTICE,
    UTILISATION_LIMIT,
    VERIFICATION_STATUS,
    InputError,
    UnsupportedError,
    ViewModel,
    calculate,
    default_fields,
    export_report,
    fields_from_example,
)

#: Where the text of a label sits relative to its point (Tk anchor).
ANCHORS = {"left": "e", "right": "w", "above": "s", "below": "n"}


class App(ttk.Frame):
    """One window: input form, results table, section drawing, utilisation diagram."""

    def __init__(self, master: tk.Misc, examples_dir: Path | None = None) -> None:
        super().__init__(master, padding=8)
        self.grid(row=0, column=0, sticky="nsew")
        master.rowconfigure(0, weight=1)
        master.columnconfigure(0, weight=1)

        if examples_dir is not None and examples_dir.is_dir():
            self._examples = sorted(examples_dir.glob("*.json"))
        else:
            self._examples = []
        self._view: ViewModel | None = None
        self.vars = {
            field.key: tk.StringVar(master=self, value=field.default) for field in FIELDS
        }
        self.example_var = tk.StringVar(
            master=self, value=self._examples[0].name if self._examples else ""
        )
        self.verdict_var = tk.StringVar(master=self, value="No result yet.")
        self.message_var = tk.StringVar(master=self, value="")

        self._build_form()
        self._build_results()
        self._build_footer()

    # ----------------------------------------------------------------- layout

    def _build_form(self) -> None:
        form = ttk.LabelFrame(self, text="Input", padding=6)
        form.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        form.columnconfigure(1, weight=1)
        row = 0
        for field in FIELDS:
            ttk.Label(form, text=field.label).grid(row=row, column=0, sticky="w", pady=1)
            if field.choices:
                widget: tk.Widget = ttk.Combobox(
                    form,
                    textvariable=self.vars[field.key],
                    values=list(field.choices),
                    state="readonly",
                    width=12,
                )
            else:
                widget = ttk.Entry(form, textvariable=self.vars[field.key], width=14)
            widget.grid(row=row, column=1, sticky="ew", pady=1)
            row += 1

        if self._examples:
            ttk.Label(form, text="Example file").grid(
                row=row, column=0, sticky="w", pady=(6, 1)
            )
            ttk.Combobox(
                form,
                textvariable=self.example_var,
                values=[path.name for path in self._examples],
                state="readonly",
                width=12,
            ).grid(row=row, column=1, sticky="ew", pady=(6, 1))
            row += 1

        buttons = ttk.Frame(form)
        buttons.grid(row=row, column=0, columnspan=2, sticky="ew", pady=(8, 0))
        for column in range(3):
            buttons.columnconfigure(column, weight=1)
        ttk.Button(buttons, text="Calculate", command=self.calculate).grid(
            row=0, column=0, sticky="ew"
        )
        ttk.Button(buttons, text="Reset", command=self.reset).grid(
            row=0, column=1, sticky="ew", padx=4
        )
        if self._examples:
            ttk.Button(buttons, text="Load example", command=self.load_example).grid(
                row=0, column=2, sticky="ew"
            )
        self.export_button = ttk.Button(
            buttons, text="Export report", command=self.export, state="disabled"
        )
        self.export_button.grid(row=1, column=0, columnspan=3, sticky="ew", pady=(4, 0))

    def _build_results(self) -> None:
        right = ttk.Frame(self)
        right.grid(row=0, column=1, sticky="nsew")
        self.rowconfigure(0, weight=1)
        self.columnconfigure(1, weight=1)
        right.rowconfigure(0, weight=1)
        right.columnconfigure(0, weight=1)

        table_frame = ttk.Frame(right)
        table_frame.grid(row=0, column=0, sticky="nsew")
        table_frame.rowconfigure(0, weight=1)
        table_frame.columnconfigure(0, weight=1)
        self.table = ttk.Treeview(
            table_frame,
            columns=("group", "quantity", "value", "unit", "clause"),
            show="headings",
            height=12,
        )
        for column, heading, width, anchor in (
            ("group", "Group", 110, "w"),
            ("quantity", "Quantity", 110, "w"),
            ("value", "Value", 120, "e"),
            ("unit", "Unit", 50, "w"),
            ("clause", "Clause", 110, "w"),
        ):
            self.table.heading(column, text=heading)
            self.table.column(column, width=width, anchor=anchor)
        self.table.tag_configure("groupstart", background="#eef2f7")
        self.table.grid(row=0, column=0, sticky="nsew")
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.table.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.table.configure(yscrollcommand=scrollbar.set)

        drawings = ttk.Frame(right)
        drawings.grid(row=1, column=0, sticky="nsew", pady=(8, 0))
        drawings.rowconfigure(0, weight=1)
        drawings.columnconfigure(0, weight=1)
        drawings.columnconfigure(1, weight=1)
        self.section_canvas = tk.Canvas(
            drawings, background="white", width=420, height=300
        )
        self.section_canvas.grid(row=0, column=0, sticky="nsew", padx=(0, 4))
        self.bars_canvas = tk.Canvas(drawings, background="white", width=320, height=300)
        self.bars_canvas.grid(row=0, column=1, sticky="nsew")
        self.section_canvas.bind("<Configure>", lambda _event: self._draw_section())
        self.bars_canvas.bind("<Configure>", lambda _event: self._draw_bars())

    def _build_footer(self) -> None:
        footer = ttk.Frame(self)
        footer.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(8, 0))
        footer.columnconfigure(0, weight=1)
        ttk.Label(footer, textvariable=self.verdict_var).grid(row=0, column=0, sticky="w")
        ttk.Label(footer, textvariable=self.message_var, wraplength=900).grid(
            row=1, column=0, sticky="w"
        )
        self.banner = ttk.Label(
            footer,
            text=f"Status: {VERIFICATION_STATUS}. {STATUS_NOTICE}",
            relief="solid",
            padding=4,
        )
        self.banner.grid(row=2, column=0, sticky="w", pady=(4, 0))

    # ---------------------------------------------------------------- actions

    @property
    def view(self) -> ViewModel | None:
        """The result on screen, or ``None`` when there is none."""
        return self._view

    def calculate(self) -> None:
        """Read the form, check the section and show the result."""
        fields = {key: variable.get() for key, variable in self.vars.items()}
        try:
            self._show(calculate(fields))
        except InputError as error:
            self._clear(f"Invalid input: {error}")
        except UnsupportedError as error:
            self._clear(f"Outside the supported scope: {error}")

    def reset(self) -> None:
        """Restore the default input and clear the result."""
        for key, value in default_fields().items():
            self.vars[key].set(value)
        self._clear("")

    def load_example(self) -> None:
        """Fill the form from the selected example file and check it."""
        name = self.example_var.get()
        path = next((item for item in self._examples if item.name == name), None)
        if path is None:
            return
        try:
            fields = fields_from_example(path)
        except (OSError, ValueError, KeyError, TypeError) as error:
            self._clear(f"Could not load the example: {error}")
            return
        for key, value in fields.items():
            self.vars[key].set(value)
        self.calculate()

    def export(self) -> None:
        """Ask for a file name and write the calculation report."""
        if self._view is None:
            return
        path = filedialog.asksaveasfilename(
            parent=self,
            title="Export calculation report",
            defaultextension=".md",
            filetypes=[("Markdown report", "*.md"), ("All files", "*.*")],
            confirmoverwrite=True,
        )
        if path:
            self.export_to(path)

    def export_to(self, path: str | Path) -> None:
        """Write the report of the result on screen to ``path``."""
        if self._view is None:
            return
        try:
            written = export_report(self._view.result, path)
        except OSError as error:
            self.message_var.set(f"Could not write the report: {error}")
            return
        self.message_var.set(f"Report written to {written}")

    # ---------------------------------------------------------------- display

    def _show(self, view: ViewModel) -> None:
        self._view = view
        self.table.delete(*self.table.get_children())
        previous = ""
        for row in view.rows:
            tags = ("groupstart",) if row.group != previous else ()
            self.table.insert(
                "",
                "end",
                values=(row.group, row.quantity, row.value, row.unit, row.clause),
                tags=tags,
            )
            previous = row.group
        governing = next(
            row for row in view.utilisations if row.check == view.governing
        )
        self.verdict_var.set(
            f"Result: {view.status.upper()}. Governing check {governing.check}, "
            f"utilisation {governing.text}."
        )
        self.message_var.set("")
        self.export_button.configure(state="normal")
        self._draw_section()
        self._draw_bars()

    def _clear(self, message: str) -> None:
        self._view = None
        self.table.delete(*self.table.get_children())
        self.section_canvas.delete("all")
        self.bars_canvas.delete("all")
        self.verdict_var.set("No result yet.")
        self.message_var.set(message)
        self.export_button.configure(state="disabled")

    def _draw_section(self) -> None:
        canvas = self.section_canvas
        canvas.delete("all")
        if self._view is None:
            return
        drawing = self._view.drawing
        width = max(canvas.winfo_width(), 50)
        height = max(canvas.winfo_height(), 50)
        left, right, top, bottom = 80, 170, 40, 20
        scale = min(
            (width - left - right) / drawing.width,
            (height - top - bottom) / drawing.height,
        )
        scale = max(scale, 0.01)
        centre_x = left + (width - left - right) / 2.0
        centre_y = top + (height - top - bottom) / 2.0

        def pixel(x: float, y: float) -> tuple[float, float]:
            return centre_x + x * scale, centre_y - y * scale

        points = [coordinate for point in drawing.outline for coordinate in pixel(*point)]
        canvas.create_polygon(*points, outline="#1f2937", fill="#e5e7eb", width=2)
        for segment in drawing.segments:
            canvas.create_line(
                *pixel(segment.x1, segment.y1),
                *pixel(segment.x2, segment.y2),
                fill="#6b7280",
            )
        for label in drawing.labels:
            canvas.create_text(
                *pixel(label.x, label.y),
                text=label.text,
                anchor=ANCHORS[label.side],
                fill="#111827",
            )

    def _draw_bars(self) -> None:
        canvas = self.bars_canvas
        canvas.delete("all")
        if self._view is None:
            return
        rows = self._view.utilisations
        width = max(canvas.winfo_width(), 50)
        height = max(canvas.winfo_height(), 50)
        left, right, top, bottom = 110, 60, 40, 20
        plot = max(width - left - right, 20.0)
        axis_max = max(UTILISATION_LIMIT * 1.25, max(row.value for row in rows) * 1.1)
        row_height = min(60.0, max((height - top - bottom) / len(rows), 10.0))
        limit_x = left + plot * UTILISATION_LIMIT / axis_max
        canvas.create_line(
            limit_x,
            top - 8,
            limit_x,
            top + row_height * len(rows),
            fill="#b91c1c",
            dash=(4, 3),
        )
        canvas.create_text(limit_x, top - 10, text="limit 1.0", anchor="s", fill="#b91c1c")
        canvas.create_line(
            left, top, left, top + row_height * len(rows), fill="#6b7280"
        )
        for index, row in enumerate(rows):
            centre_y = top + index * row_height + row_height / 2.0
            bar_height = min(22.0, row_height * 0.5)
            length = plot * row.value / axis_max
            colour = "#b91c1c" if row.value > UTILISATION_LIMIT else "#2563eb"
            canvas.create_rectangle(
                left,
                centre_y - bar_height / 2.0,
                left + length,
                centre_y + bar_height / 2.0,
                fill=colour,
                outline="",
            )
            canvas.create_text(
                left - 8, centre_y, text=row.check, anchor="e", fill="#111827"
            )
            canvas.create_text(
                left + plot + 8, centre_y, text=row.text, anchor="w", fill="#111827"
            )


def main() -> None:
    """Open the window."""
    root = tk.Tk()
    root.title("SESK pilot: EC3 cross-section resistance")
    root.geometry("1100x720")
    examples = Path(__file__).resolve().parents[2] / "examples"
    App(root, examples_dir=examples)
    root.mainloop()


if __name__ == "__main__":
    main()

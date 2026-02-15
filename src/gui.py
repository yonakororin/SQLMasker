import tkinter as tk
from tkinter import messagebox
import customtkinter as ctk
import sqlparse
import json
import os
import random
import string
from core import MaskerCore

# Basic UI appearance
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class MappingRow(ctk.CTkFrame):
    def __init__(self, master, real_name, dummy_name="", mask=False, on_change=None, **kwargs):
        super().__init__(master, **kwargs)
        self.on_change = on_change
        
        # Define fixed widths - must match header layout
        self.col1_width = 125
        self.col2_width = 125
        self.col3_width = 100

        # Column 1: Real Name
        self.frame_col1 = ctk.CTkFrame(self, width=self.col1_width, height=35, fg_color="transparent")
        self.frame_col1.pack(side="left", fill="both", expand=True)
        self.frame_col1.pack_propagate(False)
        
        self.label = ctk.CTkLabel(self.frame_col1, text=real_name, anchor="w")
        self.label.pack(fill="both", expand=True, padx=10)
        
        # Column 2: Dummy Name
        self.frame_col2 = ctk.CTkFrame(self, width=self.col2_width, height=35, fg_color="transparent")
        self.frame_col2.pack(side="left", fill="both", expand=True)
        self.frame_col2.pack_propagate(False)

        self.entry = ctk.CTkEntry(self.frame_col2, placeholder_text="Dummy Name")
        self.entry.insert(0, dummy_name)
        self.entry.pack(fill="x", pady=5, padx=5)
        # Listen for key input changes in the entry
        self.entry.bind("<KeyRelease>", self._notify_change)
        
        # Column 3: Mask Toggle
        self.frame_col3 = ctk.CTkFrame(self, width=self.col3_width, height=35, fg_color="transparent")
        self.frame_col3.pack(side="left", fill="both")
        self.frame_col3.pack_propagate(False)

        self.mask_var = tk.BooleanVar(value=mask)
        self.switch = ctk.CTkSwitch(self.frame_col3, text="Mask", variable=self.mask_var, command=self._notify_change)
        self.switch.pack(pady=5, padx=5, anchor="e")

    def _notify_change(self, event=None):
        if self.on_change:
            self.on_change()
        
    def get_data(self):
        return {
            "real": self.label.cget("text"),
            "dummy": self.entry.get(),
            "mask": self.mask_var.get()
        }

class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("SQL-Masker: Mapping Builder")
        self.geometry("1200x800")

        # Configure root grid
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        # Use tk.PanedWindow to allow mouse resizing between all three panes
        self.paned_window = tk.PanedWindow(self, orient=tk.HORIZONTAL, bg="#2b2b2b", sashwidth=6, sashpad=1)
        self.paned_window.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)

        # Flag to prevent circular updates between left and right panes
        self._updating = False

        # ===== Left Pane (Original SQL) =====
        self.left_container = ctk.CTkFrame(self.paned_window)
        self.paned_window.add(self.left_container, minsize=150)
        
        self.left_header = ctk.CTkFrame(self.left_container, fg_color="transparent")
        self.left_header.pack(fill="x", padx=10, pady=5)
        
        self.left_label = ctk.CTkLabel(self.left_header, text="Original SQL", font=ctk.CTkFont(size=14, weight="bold"))
        self.left_label.pack(side="left")
        
        self.copy_left_button = ctk.CTkButton(self.left_header, text="Copy", command=lambda: self._copy_textbox(self.sql_textbox), width=60)
        self.copy_left_button.pack(side="right", padx=5)
        
        self.sql_textbox = ctk.CTkTextbox(self.left_container)
        self.sql_textbox.pack(padx=10, pady=(5,10), expand=True, fill="both")
        
        # Auto-analyze on text change (debounced)
        self._parse_timer = None
        self.sql_textbox.bind("<KeyRelease>", self._on_sql_changed)
        self.sql_textbox.bind("<<Paste>>", self._on_sql_changed)
        self.sql_textbox.bind("<Control-v>", self._on_sql_changed)

        # ===== Center Pane (Mapping List) =====
        self.center_container = ctk.CTkFrame(self.paned_window)
        self.paned_window.add(self.center_container, minsize=150)
        
        self.center_header = ctk.CTkFrame(self.center_container, fg_color="transparent")
        self.center_header.pack(fill="x", padx=10, pady=5)
        
        self.center_label = ctk.CTkLabel(self.center_header, text="Mapping Results", font=ctk.CTkFont(size=14, weight="bold"))
        self.center_label.pack(side="left")
        
        self.random_button = ctk.CTkButton(self.center_header, text="Random Names", command=self.generate_random_names, width=120)
        self.random_button.pack(side="right", padx=5)
        
        # Table Headers
        self.header_frame = ctk.CTkFrame(self.center_container, height=30, fg_color="gray25")
        self.header_frame.pack(fill="x", padx=10, pady=(10,0))
        
        h1 = ctk.CTkFrame(self.header_frame, width=125, height=30, fg_color="transparent")
        h1.pack(side="left", fill="both", expand=True)
        h1.pack_propagate(False)
        ctk.CTkLabel(h1, text="Real Name", font=ctk.CTkFont(size=12, weight="bold")).pack(side="left", padx=10)

        h2 = ctk.CTkFrame(self.header_frame, width=125, height=30, fg_color="transparent")
        h2.pack(side="left", fill="both", expand=True)
        h2.pack_propagate(False)
        ctk.CTkLabel(h2, text="Dummy Name", font=ctk.CTkFont(size=12, weight="bold")).pack(side="left", padx=5)

        h3 = ctk.CTkFrame(self.header_frame, width=100, height=30, fg_color="transparent")
        h3.pack(side="left", fill="both")
        h3.pack_propagate(False)
        ctk.CTkLabel(h3, text="Action", font=ctk.CTkFont(size=12, weight="bold")).pack(side="right", padx=5)

        self.scrollable_frame = ctk.CTkScrollableFrame(self.center_container, label_text="")
        self.scrollable_frame.pack(padx=10, pady=(0,10), expand=True, fill="both")
        self.scrollable_frame.grid_columnconfigure(0, weight=1)
        
        self.mapping_rows = []

        # ===== Right Pane (Masked SQL) =====
        self.right_container = ctk.CTkFrame(self.paned_window)
        self.paned_window.add(self.right_container, minsize=150)

        self.right_header = ctk.CTkFrame(self.right_container, fg_color="transparent")
        self.right_header.pack(fill="x", padx=10, pady=5)

        self.right_label = ctk.CTkLabel(self.right_header, text="Masked SQL", font=ctk.CTkFont(size=14, weight="bold"))
        self.right_label.pack(side="left")

        self.copy_right_button = ctk.CTkButton(self.right_header, text="Copy", command=lambda: self._copy_textbox(self.output_textbox), width=60)
        self.copy_right_button.pack(side="right", padx=5)

        self.output_textbox = ctk.CTkTextbox(self.right_container)
        self.output_textbox.pack(padx=10, pady=(5,10), expand=True, fill="both")
        
        # Auto-unmask on right pane text change (debounced)
        self._unmask_timer = None
        self.output_textbox.bind("<KeyRelease>", self._on_masked_changed)
        self.output_textbox.bind("<<Paste>>", self._on_masked_changed)
        self.output_textbox.bind("<Control-v>", self._on_masked_changed)

        # ===== Bottom Bar (Save/Project) =====
        self.bottom_frame = ctk.CTkFrame(self)
        self.bottom_frame.grid(row=1, column=0, padx=10, pady=10, sticky="ew")
        
        self.project_label = ctk.CTkLabel(self.bottom_frame, text="Project Name:")
        self.project_label.pack(side="left", padx=10)
        
        self.project_entry = ctk.CTkEntry(self.bottom_frame, width=200)
        self.project_entry.insert(0, "NewProject")
        self.project_entry.pack(side="left", padx=10)
        
        self.save_button = ctk.CTkButton(self.bottom_frame, text="Save mapping.json", command=self.save_mapping, fg_color="green", hover_color="darkgreen")
        self.save_button.pack(side="right", padx=10)

        # Load existing mapping on startup
        self.known_mappings = {}
        self.load_mapping()

        # Set equal 1/3 splits after window renders
        self.after(100, self._set_equal_panes)

    def _set_equal_panes(self):
        """Position sashes to divide window into equal thirds."""
        total_width = self.paned_window.winfo_width()
        if total_width > 1:
            third = total_width // 3
            self.paned_window.sash_place(0, third, 0)
            self.paned_window.sash_place(1, third * 2, 0)

    # ========================
    # Methods
    # ========================

    def load_mapping(self):
        file_path = "mapping.json"
        if os.path.exists(file_path):
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.project_entry.delete(0, "end")
                    self.project_entry.insert(0, data.get("project", "NewProject"))
                    
                    for item in data.get("mappings", []):
                        self.known_mappings[item["real"]] = item
                print(f"Loaded mapping from {file_path}")
            except Exception as e:
                print(f"Failed to load mapping: {e}")

    def _on_sql_changed(self, event=None):
        """Debounced handler for left pane: waits 500ms after last keystroke before parsing."""
        if self._updating:
            return
        if self._parse_timer:
            self.after_cancel(self._parse_timer)
        self._parse_timer = self.after(500, self._do_parse_and_mask)

    def _on_masked_changed(self, event=None):
        """Debounced handler for right pane: waits 500ms after last keystroke before unmasking."""
        if self._updating:
            return
        if self._unmask_timer:
            self.after_cancel(self._unmask_timer)
        self._unmask_timer = self.after(500, self._do_unmask)

    def _do_parse_and_mask(self):
        """Parse left pane SQL, update mappings, then mask to right pane."""
        sql_text = self.sql_textbox.get("1.0", "end")
        if not sql_text.strip():
            self.clear_mappings()
            self._updating = True
            self.output_textbox.delete("1.0", "end")
            self._updating = False
            return

        extracted_names = set()
        parsed = sqlparse.parse(sql_text)
        
        for statement in parsed:
            for token in statement.flatten():
                if token.is_keyword or token.ttype in [sqlparse.tokens.Whitespace, sqlparse.tokens.Punctuation]:
                    continue
                if token.ttype in [sqlparse.tokens.Name, sqlparse.tokens.String.Symbol, sqlparse.tokens.Name.Builtin]:
                    val = token.value.strip('"`[]')
                    if len(val) > 1:
                        extracted_names.add(val.lower())
        
        data_types = {
            "int", "integer", "tinyint", "smallint", "mediumint", "bigint",
            "decimal", "numeric", "float", "double", "precision", "real",
            "bit", "boolean", "serial",
            "datetime", 
            "char", "varchar", "nchar", "nvarchar", "tinytext", "mediumtext", "longtext",
            "binary", "varbinary", "blob", "tinyblob", "mediumblob", "longblob",
            "unsigned", "zerofill", "signed", "not", "null", "primary", "key", "unique", 
            "default", "auto_increment", "autoincrement", "references", "constraint", "on", "delete", "update", "cascade"
        }
        filtered_names = [name for name in extracted_names if name not in data_types]
        
        self.clear_mappings()
        for name in sorted(filtered_names):
            existing = self.known_mappings.get(name, {})
            dummy = existing.get("dummy", "")
            mask_val = existing.get("mask", False)
            
            row = MappingRow(self.scrollable_frame, real_name=name, dummy_name=dummy, mask=mask_val, on_change=self.export_masked_sql)
            row.pack(fill="x", padx=5, pady=2)
            self.mapping_rows.append(row)
        
        # Auto-generate masked output
        self.export_masked_sql()

    def _get_current_mappings(self):
        """Get mappings from UI rows if available, otherwise from known_mappings (loaded from file)."""
        if self.mapping_rows:
            return [row.get_data() for row in self.mapping_rows]
        elif self.known_mappings:
            return list(self.known_mappings.values())
        return []

    def _do_unmask(self):
        """Unmask right pane content and show result in left pane."""
        masked_text = self.output_textbox.get("1.0", "end")
        if not masked_text.strip():
            return
        
        mappings = self._get_current_mappings()
        
        masker = MaskerCore("dummy_path")
        masker.mappings = mappings
        
        unmasked_sql = masker.unmask(masked_text)
        
        self._updating = True
        self.sql_textbox.delete("1.0", "end")
        self.sql_textbox.insert("1.0", unmasked_sql)
        self._updating = False
        
        # Show used mappings in the center pane
        self.clear_mappings()
        for item in mappings:
            row = MappingRow(
                self.scrollable_frame,
                real_name=item.get("real", ""),
                dummy_name=item.get("dummy", ""),
                mask=item.get("mask", False),
                on_change=self.export_masked_sql
            )
            row.pack(fill="x", padx=5, pady=2)
            self.mapping_rows.append(row)

    def generate_random_names(self):
        for i, row in enumerate(self.mapping_rows):
            if not row.entry.get():
                prefix = "col" if "_" not in row.label.cget("text") else row.label.cget("text").split('_')[0]
                row.entry.insert(0, f"{prefix}_{i+1:03d}")

    def clear_mappings(self):
        for row in self.mapping_rows:
            row.destroy()
        self.mapping_rows = []

    def save_mapping(self):
        data = {
            "project": self.project_entry.get(),
            "mappings": [row.get_data() for row in self.mapping_rows]
        }
        
        file_path = "mapping.json"
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
        
        self.known_mappings = {}
        for item in data["mappings"]:
            self.known_mappings[item["real"]] = item
            
        messagebox.showinfo("Success", f"Mapping saved to {file_path}")

    def export_masked_sql(self):
        """Mask left pane content and show in right pane."""
        sql_text = self.sql_textbox.get("1.0", "end")
        if not sql_text.strip():
            return
            
        masker = MaskerCore("dummy_path")
        masker.mappings = [row.get_data() for row in self.mapping_rows]
        
        masked_sql = masker.mask(sql_text)
        
        self._updating = True
        self.output_textbox.delete("1.0", "end")
        self.output_textbox.insert("1.0", masked_sql)
        self._updating = False

    def _copy_textbox(self, textbox):
        """Copy content of the given textbox to clipboard."""
        content = textbox.get("1.0", "end").strip()
        if not content:
            messagebox.showwarning("Warning", "No content to copy.")
            return
        self.clipboard_clear()
        self.clipboard_append(content)
        messagebox.showinfo("Copied", "Copied to clipboard!")

if __name__ == "__main__":
    app = App()
    app.mainloop()

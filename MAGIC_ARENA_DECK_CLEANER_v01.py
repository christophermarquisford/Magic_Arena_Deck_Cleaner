import re
import tkinter as tk
from collections import defaultdict

class MTGDeckCleaner:
    def __init__(self, root):
        self.root = root
        self.dark_mode = True  # Default to dark mode
        self.previous_input = ""  # Store previous input for undo feature

        self.create_ui()
        self.apply_theme()

    def process_decklist(self, decklist):
        cleaned_deck = defaultdict(int)
        cleaned_sideboard = defaultdict(int)
        section = None
        unparsed_lines = []

        for line in decklist.split("\n"):
            line = line.strip()
            if not line:
                continue

            if line.lower() == "deck":
                section = "deck"
                continue
            elif line.lower() == "sideboard":
                section = "sideboard"
                continue

            match = re.match(r'^(\d+)\s+(.+?)(?:\s*\(.+\)\s*\d+)?$', line)
            if match:
                quantity, card_name = int(match.group(1)), match.group(2).strip()
                if section == "deck":
                    cleaned_deck[card_name] += quantity
                elif section == "sideboard":
                    cleaned_sideboard[card_name] += quantity
            else:
                unparsed_lines.append(line)

        deck_list = "\n".join(f"{qty} {name}" for name, qty in sorted(cleaned_deck.items()))
        sideboard_list = "\n".join(f"{qty} {name}" for name, qty in sorted(cleaned_sideboard.items()))

        cleaned_decklist = "Deck\n" + deck_list
        if sideboard_list:
            cleaned_decklist += "\n\nSideboard\n" + sideboard_list

        if unparsed_lines:
            cleaned_decklist += "\n\nUnrecognized Lines:\n" + "\n".join(unparsed_lines)

        return cleaned_decklist

    def process_input(self):
        decklist = self.input_text.get("1.0", tk.END).strip()
        if not decklist:
            self.output_text.insert("1.0", "Error: Please enter a decklist.")
            return

        self.previous_input = decklist  # Store input for undo
        cleaned_decklist = self.process_decklist(decklist)

        self.output_text.delete("1.0", tk.END)
        self.output_text.insert("1.0", cleaned_decklist)

    def copy_to_clipboard(self):
        text = self.output_text.get("1.0", tk.END).strip()
        if text:
            self.root.clipboard_clear()
            self.root.clipboard_append(text)
            self.root.update()
        else:
            self.output_text.insert("1.0", "Error: No decklist to copy.")

    def undo_input(self, event=None):
        self.input_text.delete("1.0", tk.END)
        self.input_text.insert("1.0", self.previous_input)

    def toggle_theme(self):
        self.dark_mode = not self.dark_mode
        self.apply_theme()

    def apply_theme(self):
        themes = {
            True: {"bg": "#2E2E2E", "fg": "#FFFFFF", "text_bg": "#1E1E1E", "button_bg": "#3E3E3E", "scroll_bg": "#3E3E3E", "scroll_fg": "#FFFFFF"},
            False: {"bg": "#FFFFFF", "fg": "#000000", "text_bg": "#FFFFFF", "button_bg": "#F0F0F0", "scroll_bg": "#F0F0F0", "scroll_fg": "#000000"}
        }
        theme = themes[self.dark_mode]

        self.root.configure(bg=theme["bg"])
        self.button_frame.configure(bg=theme["bg"])

        for widget in self.root.winfo_children():
            if isinstance(widget, (tk.Label, tk.Button)):
                widget.configure(bg=theme["bg"], fg=theme["fg"], activebackground=theme["button_bg"], activeforeground=theme["fg"])
            elif isinstance(widget, tk.Text):
                widget.configure(bg=theme["text_bg"], fg=theme["fg"], insertbackground=theme["fg"])

        for button in self.button_frame.winfo_children():
            button.configure(bg=theme["button_bg"], fg=theme["fg"], activebackground=theme["bg"], activeforeground=theme["fg"])

        # Apply theme to scrollbars
        self.input_text.configure(bg=theme["text_bg"], fg=theme["fg"], insertbackground=theme["fg"])
        self.output_text.configure(bg=theme["text_bg"], fg=theme["fg"], insertbackground=theme["fg"])
        self.input_scroll.configure(bg=theme["scroll_bg"], activebackground=theme["scroll_bg"], troughcolor=theme["scroll_bg"])
        self.output_scroll.configure(bg=theme["scroll_bg"], activebackground=theme["scroll_bg"], troughcolor=theme["scroll_bg"], highlightbackground=theme["scroll_bg"])

    def create_ui(self):
        self.root.columnconfigure(0, weight=1)
        self.root.columnconfigure(1, weight=0)
        self.root.rowconfigure(1, weight=2)
        self.root.rowconfigure(2, weight=0)
        self.root.rowconfigure(3, weight=1)
        self.root.rowconfigure(4, weight=1)

        tk.Label(self.root, text="Enter Decklist:").grid(row=0, column=0, sticky="w", padx=10, pady=(10, 5))

        # Input text box with scrollbar
        self.input_frame = tk.Frame(self.root)
        self.input_frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))
        self.input_text = tk.Text(self.input_frame, wrap=tk.WORD)
        self.input_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.input_scroll = tk.Scrollbar(self.input_frame, command=self.input_text.yview)
        self.input_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.input_text.config(yscrollcommand=self.input_scroll.set)

        tk.Label(self.root, text="Cleaned Decklist:").grid(row=2, column=0, sticky="w", padx=10, pady=(10, 5))

        # Output text box with scrollbar
        self.output_frame = tk.Frame(self.root)
        self.output_frame.grid(row=3, column=0, sticky="nsew", padx=10, pady=(0, 10))
        self.output_text = tk.Text(self.output_frame, wrap=tk.WORD)
        self.output_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.output_scroll = tk.Scrollbar(self.output_frame, command=self.output_text.yview)
        self.output_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.output_text.config(yscrollcommand=self.output_scroll.set)

        self.button_frame = tk.Frame(self.root)
        self.button_frame.grid(row=0, column=1, rowspan=5, sticky="ns", padx=10, pady=10)

        buttons = [
            ("Process", self.process_input),
            ("Copy", self.copy_to_clipboard),
            ("Undo", self.undo_input),
            ("Toggle Theme", self.toggle_theme)
        ]

        for text, command in buttons:
            btn = tk.Button(self.button_frame, text=text, command=command)
            btn.pack(fill="x", pady=5, expand=True)

        self.apply_theme()

if __name__ == "__main__":
    root = tk.Tk()
    root.title("MTG Arena Deck Cleaner")
    root.geometry("800x600")
    root.minsize(400, 300)
    app = MTGDeckCleaner(root)
    root.mainloop()

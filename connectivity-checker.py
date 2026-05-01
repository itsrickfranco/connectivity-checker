import tkinter as tk
from tkinter import font as tkfont
import urllib.request    # For opening URLs and getting HTTP responses
import urllib.error      # For catching urllib-specific exceptions
import threading         # For running checks in the background
from datetime import datetime   # For getting the current date and time


# =============================================================
# MAIN CLASS
# =============================================================
class WebChecker:

    def __init__(self, window):
        """
        Constructor: configures the window and builds the interface.
        window : tk.Tk() object, the main window
        """
        self.window = window
        self.window.title("🌐 Website Connectivity Checker")
        self.window.geometry("700x620")
        self.window.resizable(False, False)
        self.window.configure(bg="#0f111a")

        # List that stores the check history
        # Each element is a dictionary with url, code, status, and time
        self.history = []

        # Flag that controls whether a check is currently in progress
        # Prevents the user from launching multiple simultaneous checks
        self.checking = False

        self._build_interface()


    # ----------------------------------------------------------
    # INTERFACE BUILDING
    # ----------------------------------------------------------
    def _build_interface(self):
        """Creates and places all visual elements."""

        # ── TITLE ─────────────────────────────────────────────
        frame_title = tk.Frame(self.window, bg="#0f111a")
        frame_title.pack(fill="x", padx=24, pady=(22, 0))

        tk.Label(
            frame_title,
            text="🌐  Website Connectivity Checker",
            font=tkfont.Font(family="Consolas", size=16, weight="bold"),
            bg="#0f111a", fg="#7aa2f7"
        ).pack(side="left")

        # ── URL INPUT ─────────────────────────────────────────
        frame_input = tk.Frame(self.window, bg="#0f111a")
        frame_input.pack(fill="x", padx=24, pady=(18, 0))

        tk.Label(
            frame_input,
            text="Web address:",
            font=tkfont.Font(family="Consolas", size=11),
            bg="#0f111a", fg="#a9b1d6"
        ).pack(anchor="w", pady=(0, 6))

        # Frame that groups the text field and button in a single row
        frame_input_row = tk.Frame(frame_input, bg="#0f111a")
        frame_input_row.pack(fill="x")

        # StringVar: variable linked to the text field
        # Lets us read and write to the field from code
        self.var_url = tk.StringVar()

        self.field_url = tk.Entry(
            frame_input_row,
            textvariable=self.var_url,
            font=tkfont.Font(family="Consolas", size=12),
            bg="#1a1b2e", fg="#c0caf5",
            insertbackground="#7aa2f7",   # Color of the text cursor
            relief="flat",
            bd=0
        )
        self.field_url.pack(side="left", fill="x", expand=True, ipady=10, padx=(0, 10))
        self.field_url.focus()   # Auto-focus on open

        # Pressing Enter in the field triggers the check
        self.field_url.bind("<Return>", lambda e: self._start_check())

        self.btn_check = tk.Button(
            frame_input_row,
            text="Check",
            font=tkfont.Font(family="Consolas", size=11, weight="bold"),
            bg="#7aa2f7", fg="#0f111a",
            activebackground="#5a82d7",
            activeforeground="#0f111a",
            relief="flat",
            padx=18, pady=10,
            cursor="hand2",
            command=self._start_check
        )
        self.btn_check.pack(side="left")

        # ── MULTI-CHECK ───────────────────────────────────────
        # Section for checking multiple sites at once
        frame_multi = tk.Frame(self.window, bg="#0f111a")
        frame_multi.pack(fill="x", padx=24, pady=(14, 0))

        tk.Label(
            frame_multi,
            text="Multi-check (one URL per line):",
            font=tkfont.Font(family="Consolas", size=10),
            bg="#0f111a", fg="#565f89"
        ).pack(anchor="w", pady=(0, 5))

        # Frame with the multi-line text area and its scrollbar
        frame_multi_input = tk.Frame(frame_multi, bg="#0f111a")
        frame_multi_input.pack(fill="x")

        scroll_multi = tk.Scrollbar(frame_multi_input)
        scroll_multi.pack(side="right", fill="y")

        self.text_multi = tk.Text(
            frame_multi_input,
            height=4,                    # 4 visible lines
            font=tkfont.Font(family="Consolas", size=10),
            bg="#1a1b2e", fg="#a9b1d6",
            insertbackground="#7aa2f7",
            relief="flat",
            bd=0,
            padx=8, pady=6,
            yscrollcommand=scroll_multi.set
        )
        self.text_multi.pack(side="left", fill="x", expand=True)
        scroll_multi.config(command=self.text_multi.yview)

        # Example/placeholder text
        self._insert_placeholder()

        self.btn_multi = tk.Button(
            frame_multi,
            text="▶  Check all",
            font=tkfont.Font(family="Consolas", size=10, weight="bold"),
            bg="#1a1b2e", fg="#7aa2f7",
            activebackground="#292e42",
            relief="flat",
            padx=12, pady=6,
            cursor="hand2",
            command=self._check_multiple
        )
        self.btn_multi.pack(anchor="e", pady=(8, 0))

        # ── STATUS INDICATOR ──────────────────────────────────
        # Shows "Checking..." while the request is in progress
        self.lbl_status = tk.Label(
            self.window,
            text="",
            font=tkfont.Font(family="Consolas", size=11),
            bg="#0f111a", fg="#e0af68"
        )
        self.lbl_status.pack(pady=(12, 0))

        # ── MAIN RESULT ───────────────────────────────────────
        # Shows the result of the last check in large text
        self.lbl_result = tk.Label(
            self.window,
            text="",
            font=tkfont.Font(family="Consolas", size=13, weight="bold"),
            bg="#0f111a", fg="#a9b1d6",
            wraplength=650,
            justify="center"
        )
        self.lbl_result.pack(pady=(4, 0))

        # ── HISTORY ───────────────────────────────────────────
        frame_history = tk.Frame(self.window, bg="#0f111a")
        frame_history.pack(fill="both", expand=True, padx=24, pady=(14, 0))

        # History header with clear button
        frame_hist_header = tk.Frame(frame_history, bg="#0f111a")
        frame_hist_header.pack(fill="x", pady=(0, 6))

        tk.Label(
            frame_hist_header,
            text="📋  Check history",
            font=tkfont.Font(family="Consolas", size=10, weight="bold"),
            bg="#0f111a", fg="#565f89"
        ).pack(side="left")

        tk.Button(
            frame_hist_header,
            text="🗑 Clear",
            font=tkfont.Font(family="Consolas", size=9),
            bg="#0f111a", fg="#565f89",
            activebackground="#1a1b2e",
            relief="flat",
            cursor="hand2",
            command=self._clear_history
        ).pack(side="right")

        # Results list (we use a Text widget in read-only mode)
        scroll_hist = tk.Scrollbar(frame_history)
        scroll_hist.pack(side="right", fill="y")

        self.history_list = tk.Text(
            frame_history,
            font=tkfont.Font(family="Consolas", size=10),
            bg="#1a1b2e", fg="#a9b1d6",
            relief="flat",
            bd=0,
            padx=10, pady=8,
            state="disabled",            # Read-only: the user cannot type here
            yscrollcommand=scroll_hist.set
        )
        self.history_list.pack(fill="both", expand=True)
        scroll_hist.config(command=self.history_list.yview)

        # Configure color tags for the history
        # tag_configure() defines the visual style of a tag
        self.history_list.tag_configure("ok",        foreground="#9ece6a")  # Green: up
        self.history_list.tag_configure("error",     foreground="#f7768e")  # Red: down
        self.history_list.tag_configure("url",       foreground="#7dcfff")  # Blue: URL
        self.history_list.tag_configure("timestamp", foreground="#565f89")  # Gray: timestamp
        self.history_list.tag_configure("code",      foreground="#e0af68")  # Orange: HTTP code

        # ── BOTTOM BAR ────────────────────────────────────────
        tk.Label(
            self.window,
            text="Tip: include http:// or https:// in the URL for best results",
            font=tkfont.Font(family="Consolas", size=9),
            bg="#0f111a", fg="#3b4261"
        ).pack(pady=(8, 12))


    # ----------------------------------------------------------
    # MULTI-AREA PLACEHOLDER
    # ----------------------------------------------------------
    def _insert_placeholder(self):
        """Inserts example text into the multi-check area."""
        examples = "https://www.google.com\nhttps://www.github.com\nhttps://www.python.org"
        self.text_multi.insert("1.0", examples)
        self.text_multi.config(fg="#3b4261")   # Gray color for the placeholder

        # On click, clear the placeholder if it's still there
        def _clear_placeholder(event):
            if self.text_multi.cget("fg") == "#3b4261":
                self.text_multi.delete("1.0", tk.END)
                self.text_multi.config(fg="#a9b1d6")

        self.text_multi.bind("<FocusIn>", _clear_placeholder)


    # ----------------------------------------------------------
    # CHECK LOGIC
    # ----------------------------------------------------------
    def _normalize_url(self, url):
        """
        Ensures the URL has a scheme (http:// or https://).
        If the user types 'google.com', it becomes 'https://google.com'.

        url : string with the address typed by the user
        Returns the normalized URL.
        """
        url = url.strip()   # Remove leading and trailing spaces

        if not url:
            return None

        # If it doesn't start with http:// or https://, add https:// by default
        if not url.startswith("http://") and not url.startswith("https://"):
            url = "https://" + url

        return url


    def _check_url(self, url):
        """
        Sends an HTTP request to the URL and returns (code, message, ok).

        url : string with the full web address (with http/https)
        Returns a tuple: (http_code, text_message, is_successful)

        urllib.request.urlopen() opens a connection to the server.
        .getcode() returns the HTTP status code of the response.
        """
        try:
            # Create a request with a User-Agent to avoid blocks
            # Some servers reject requests without a User-Agent
            request = urllib.request.Request(
                url,
                headers={"User-Agent": "Mozilla/5.0 (Python connectivity checker)"}
            )

            # urlopen() sends the request and waits for a response
            # timeout=10 → if no response in 10 seconds, raises an exception
            response = urllib.request.urlopen(request, timeout=10)

            # getcode() gets the HTTP status code from the response
            code = response.getcode()

            if code == 200:
                return (code, f"✅  UP  —  HTTP Code: {code}", True)
            else:
                return (code, f"⚠️  UNUSUAL RESPONSE  —  HTTP Code: {code}", False)

        except urllib.error.HTTPError as e:
            # HTTPError: the server responded with an error code (404, 403, 500...)
            # The site exists but returns an error
            return (e.code, f"❌  HTTP ERROR {e.code}  —  {e.reason}", False)

        except urllib.error.URLError as e:
            # URLError: could not connect to the server
            # Could be DNS not found, no internet, timeout, etc.
            return (0, f"❌  UNAVAILABLE  —  {e.reason}", False)

        except Exception as e:
            # Any other unexpected error
            return (0, f"❌  ERROR  —  {str(e)}", False)


    def _start_check(self):
        """
        Starts the check for the URL in the main input field.
        Uses threading to avoid freezing the interface while waiting for the response.
        """
        if self.checking:
            return   # If a check is already running, do nothing

        raw_url = self.var_url.get()
        url = self._normalize_url(raw_url)

        if not url:
            self.lbl_result.config(
                text="⚠️  Please enter a valid URL.",
                fg="#e0af68"
            )
            return

        self.checking = True
        self.lbl_status.config(text=f"⏳  Checking {url} ...")
        self.lbl_result.config(text="")
        self.btn_check.config(state="disabled", bg="#3b4261")

        # --- Threading: run the check in a separate thread ---
        # Without threading, the window freezes while urllib waits for a response
        # Thread(target=function) creates a thread that runs that function
        # daemon=True makes the thread close if the window is closed
        thread = threading.Thread(
            target=self._run_check,
            args=(url,),      # Arguments passed to the function
            daemon=True
        )
        thread.start()   # Start the thread


    def _run_check(self, url):
        """
        Function that runs in the background thread.
        Performs the check, then updates the interface from the main thread.
        """
        code, message, ok = self._check_url(url)

        # after() schedules a function to run on tkinter's main thread
        # This is IMPORTANT: tkinter is not thread-safe, we must never modify
        # widgets directly from a background thread
        self.window.after(0, self._show_result, url, code, message, ok)


    def _show_result(self, url, code, message, ok):
        """
        Updates the interface with the check result.
        Runs on the main thread thanks to after().
        """
        # Color based on result
        color = "#9ece6a" if ok else "#f7768e"

        self.lbl_status.config(text="")
        self.lbl_result.config(text=f"{message}\n{url}", fg=color)

        # Add to history
        self._add_to_history(url, code, message, ok)

        # Restore the button
        self.checking = False
        self.btn_check.config(state="normal", bg="#7aa2f7")


    def _check_multiple(self):
        """
        Checks all URLs in the multi-check text area.
        Launches a separate thread to avoid blocking the interface.
        """
        if self.checking:
            return

        content = self.text_multi.get("1.0", tk.END).strip()

        # Ignore if the text is the placeholder
        if not content or self.text_multi.cget("fg") == "#3b4261":
            return

        # split("\n") splits the text by line breaks → list of URLs
        raw_urls = content.split("\n")
        # Filter empty lines and normalize each URL
        urls = [self._normalize_url(u) for u in raw_urls if u.strip()]
        urls = [u for u in urls if u]   # Remove None values

        if not urls:
            return

        self.checking = True
        self.lbl_status.config(text=f"⏳  Checking {len(urls)} sites...")
        self.btn_multi.config(state="disabled")

        thread = threading.Thread(
            target=self._run_multiple,
            args=(urls,),
            daemon=True
        )
        thread.start()


    def _run_multiple(self, urls):
        """Checks each URL in the list sequentially in the background thread."""
        for url in urls:
            # Update the status indicator for each URL
            self.window.after(0, self.lbl_status.config,
                              {"text": f"⏳  Checking: {url}"})

            code, message, ok = self._check_url(url)

            # Schedule the interface update on the main thread
            self.window.after(0, self._add_to_history, url, code, message, ok)

        # When all are done, restore the state
        self.window.after(0, self._finish_multiple)


    def _finish_multiple(self):
        """Restores the interface after the multi-check is complete."""
        self.checking = False
        self.lbl_status.config(text=f"✔  Check complete ({len(self.history)} entries)")
        self.btn_multi.config(state="normal")


    # ----------------------------------------------------------
    # HISTORY
    # ----------------------------------------------------------
    def _add_to_history(self, url, code, message, ok):
        """
        Adds an entry to the history with color formatting.

        url     : address that was checked
        code    : HTTP code received
        message : descriptive text of the result
        ok      : True if the site is up
        """
        # Save to the internal list
        entry = {
            "url":  url,
            "code": code,
            "ok":   ok,
            "time": datetime.now().strftime("%H:%M:%S")   # Format: HH:MM:SS
        }
        self.history.append(entry)

        # Enable the widget to write to it
        self.history_list.config(state="normal")

        # insert() with a tag applies the color defined in tag_configure()
        icon = "✅" if ok else "❌"
        self.history_list.insert(tk.END, f"[", "timestamp")
        self.history_list.insert(tk.END, entry["time"], "timestamp")
        self.history_list.insert(tk.END, "]  ", "timestamp")
        self.history_list.insert(tk.END, icon + "  ", "ok" if ok else "error")
        self.history_list.insert(tk.END, url, "url")
        self.history_list.insert(tk.END, "  →  ", "timestamp")
        self.history_list.insert(tk.END, f"HTTP {code}\n", "code")

        # Scroll the history to the bottom to show the most recent entry
        self.history_list.see(tk.END)   # see() scrolls to the given position

        # Disable the widget again
        self.history_list.config(state="disabled")


    def _clear_history(self):
        """Deletes all entries from the history."""
        self.history = []
        self.history_list.config(state="normal")
        self.history_list.delete("1.0", tk.END)
        self.history_list.config(state="disabled")
        self.lbl_result.config(text="")
        self.lbl_status.config(text="")


# =============================================================
# ENTRY POINT
# =============================================================
if __name__ == "__main__":
    window = tk.Tk()
    app = WebChecker(window)
    window.mainloop()
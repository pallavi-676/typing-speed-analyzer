"""
Typing Speed Tester — Python/Tkinter Desktop Application
Premium dark-slate theme with advanced features:
Zen Mode, Cross-platform Audio, Live WPM charts, Leaderboards, Weak Keys analysis, Custom Text.
"""

import tkinter as tk
from tkinter import font as tkfont
import random
import os
import json
import threading
import subprocess
import platform
import wave
import struct
import math
from collections import Counter
from datetime import datetime

# ─────────────────────────────────────────────────────────────────
#  ASSET GENERATION (Cross-platform)
# ─────────────────────────────────────────────────────────────────
def generate_wav(filename, type_name):
    """Generates simple, crisp UI sounds locally so we don't need external files."""
    sample_rate = 44100
    if type_name == "click":
        duration, freq, decay = 0.04, 180, 1400  # Snappy mech click
    elif type_name == "error":
        duration, freq, decay = 0.15, 80, 500    # Low thud
    else: # success
        duration, freq, decay = 0.25, 880, 200   # Bright ding

    with wave.open(filename, 'w') as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(sample_rate)
        for i in range(int(sample_rate * duration)):
            t = i / sample_rate
            env = math.exp(-t * decay)
            # Mix noise and tone
            if type_name == "click":
                val = (random.uniform(-1, 1) * math.exp(-t * 2000) * 0.8 + 
                       math.sin(2 * math.pi * freq * t) * env * 0.2)
            elif type_name == "error":
                val = math.sin(2 * math.pi * freq * t) * env * 0.6
            else:
                val = math.sin(2 * math.pi * freq * t) * env * 0.5
            val = max(-1.0, min(1.0, val))
            f.writeframesraw(struct.pack('<h', int(val * 32767)))

# Define Local Asset Paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SND_KEY  = os.path.join(BASE_DIR, "mx_click.wav")
SND_ERR  = os.path.join(BASE_DIR, "error.wav")
SND_DONE = os.path.join(BASE_DIR, "success.wav")
HIST_FILE = os.path.join(BASE_DIR, "typing_stats.json")

# Ensure assets exist
for path, t in [(SND_KEY, "click"), (SND_ERR, "error"), (SND_DONE, "success")]:
    if not os.path.exists(path):
        generate_wav(path, t)

def play_sound(path):
    if not os.path.exists(path): return
    
    def _run():
        sys_os = platform.system()
        try:
            if sys_os == "Windows":
                import winsound
                winsound.PlaySound(path, winsound.SND_FILENAME | winsound.SND_ASYNC)
            elif sys_os == "Darwin": # MacOS
                subprocess.run(["afplay", path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            else: # Linux
                # Try aplay or paplay
                try: subprocess.run(["aplay", "-q", path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                except: subprocess.run(["paplay", path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except Exception:
            pass
            
    threading.Thread(target=_run, daemon=True).start()

# ─────────────────────────────────────────────────────────────────
#  DATA PERSISTENCE
# ─────────────────────────────────────────────────────────────────
def load_history():
    if os.path.exists(HIST_FILE):
        try: 
            with open(HIST_FILE, "r") as f:
                return json.load(f)
        except Exception: pass
    return []

def save_history(entry):
    h = load_history()
    h.append(entry)
    try:
        with open(HIST_FILE, "w") as f:
            json.dump(h, f)
    except Exception: pass

# ─────────────────────────────────────────────────────────────────
#  PARAGRAPHS
# ─────────────────────────────────────────────────────────────────
PARAGRAPHS = {
    "Easy": [
        "The sun sets slowly behind the hills as birds fly home to rest. The sky turns orange and pink.",
        "A dog runs through the green park chasing a red ball thrown by its happy owner near the pond.",
        "She opened the book and began to read the first page. The story was about a young girl and a cat.",
        "Rain taps softly on the window pane. A warm cup of tea sits on the table beside a good book.",
        "The little boy laughed as he ran down the hill with his arms wide open into the cool breeze.",
    ],
    "Medium": [
        "Programming is the art of telling a computer what to do in a language that both humans and machines can understand.",
        "The ability to focus on one task at a time is becoming increasingly rare in an age of constant digital distraction.",
        "Mountain hiking offers not only physical exercise but also a chance to disconnect from the noise of modern life.",
        "Every great journey begins with a single step, and every great achievement starts with the decision to try.",
        "The library holds thousands of stories waiting to be discovered by anyone willing to open a book and begin.",
    ],
    "Hard": [
        "Cryptography encompasses the study of techniques for secure communication in the presence of adversarial behavior, relying on mathematical algorithms.",
        "The phenomenon of neuroplasticity demonstrates that the human brain retains the capacity to reorganize synaptic connections throughout one's lifetime.",
        "Quantum entanglement describes a physical phenomenon where pairs of particles become correlated so that the quantum state cannot be described independently.",
        "Byzantine fault tolerance refers to a system's capability to continue operating correctly even when some components fail in arbitrary, unpredictable ways.",
        "The epistemological implications of artificial general intelligence challenge traditional philosophical frameworks surrounding consciousness, rationality, and subjective experience.",
    ],
}

# ─────────────────────────────────────────────────────────────────
#  COLOUR TOKENS
# ─────────────────────────────────────────────────────────────────
BG          = "#0D0F1A"
CARD        = "#161825"
CARD2       = "#1E2035"
BORDER      = "#2A2D45"
ACCENT      = "#6C63FF"
ACCENT_H    = "#8A84FF"
GREEN       = "#4ADE80"
GREEN_BG    = "#0D2B1A"
RED         = "#F87171"
RED_BG      = "#2B0D0D"
MUTED       = "#555878"
SUBTEXT     = "#9CA3C5"
TEXT        = "#E2E4F0"
WHITE       = "#FFFFFF"
WARN        = "#FBBF24"
PENDING     = "#3A3D5C"

# ─────────────────────────────────────────────────────────────────
#  UI WIDGETS
# ─────────────────────────────────────────────────────────────────
class CanvasButton(tk.Canvas):
    def __init__(self, parent, text, command, width=140, height=38,
                 bg=ACCENT, fg=WHITE, hover_bg=ACCENT_H,
                 radius=8, font=None, **kw):
        super().__init__(parent, width=width, height=height,
                         bg=parent.cget("bg"), highlightthickness=0,
                         bd=0, **kw)
        self._bg   = bg
        self._hbg  = hover_bg
        self._fg   = fg
        self._text = text
        self._cmd  = command
        self._r    = radius
        self._btn_width  = width
        self._btn_height = height
        self._font = font
        self._draw(bg)
        self.bind("<Enter>", lambda e: self._draw(self._hbg))
        self.bind("<Leave>", lambda e: self._draw(self._bg))
        self.bind("<ButtonPress-1>", lambda e: self._draw(self._bg))
        self.bind("<ButtonRelease-1>", self._on_click)

    def _rounded_rect(self, x1, y1, x2, y2, r, **kw):
        self.create_arc(x1, y1, x1+2*r, y1+2*r, start=90,  extent=90,  **kw)
        self.create_arc(x2-2*r, y1, x2, y1+2*r, start=0,   extent=90,  **kw)
        self.create_arc(x1, y2-2*r, x1+2*r, y2, start=180, extent=90,  **kw)
        self.create_arc(x2-2*r, y2-2*r, x2, y2, start=270, extent=90,  **kw)
        self.create_rectangle(x1+r, y1, x2-r, y2, **kw)
        self.create_rectangle(x1, y1+r, x2, y2-r, **kw)

    def _draw(self, bg_color):
        self.delete("all")
        r, w, h = self._r, self._btn_width, self._btn_height
        self._rounded_rect(1, 1, w-1, h-1, r, fill=bg_color, outline=bg_color)
        self.create_text(w//2, h//2, text=self._text, fill=self._fg,
                         font=self._font or ("Helvetica Neue", 11, "bold"))

    def _on_click(self, e):
        self._draw(self._hbg)
        self.after(80, lambda: self._draw(self._bg))
        if self._cmd: self._cmd()

class SegmentedControl(tk.Frame):
    def __init__(self, parent, options, variable, command=None, **kw):
        super().__init__(parent, bg=CARD2, highlightbackground=BORDER, highlightthickness=1, **kw)
        self._var, self._cmd, self._btns, self._init_done = variable, command, {}, False
        for opt in options:
            btn = tk.Label(self, text=str(opt), font=("Helvetica Neue", 10),
                           bg=CARD2, fg=SUBTEXT, padx=14, pady=5, cursor="hand2")
            btn.pack(side="left")
            btn.bind("<Button-1>", lambda e, o=opt: self._select(o))
            self._btns[opt] = btn
        self._select(variable.get())
        self._init_done = True

    def _select(self, val):
        self._var.set(val)
        for k, b in self._btns.items():
            b.config(bg=ACCENT if k == val else CARD2, fg=WHITE if k == val else SUBTEXT)
        if self._cmd and self._init_done: self._cmd(val)

class IconToggle(tk.Label):
    def __init__(self, parent, text_on, text_off, state_initial, command=None, **kw):
        super().__init__(parent, bg=BG, fg=SUBTEXT, font=("Helvetica Neue", 12), cursor="hand2", **kw)
        self._on, self._off, self._state, self._cmd = text_on, text_off, state_initial, command
        self.bind("<Button-1>", self._toggle)
        self._update()

    def _toggle(self, e):
        self._state = not self._state
        self._update()
        if self._cmd: self._cmd(self._state)

    def _update(self):
        self.config(text=self._on if self._state else self._off, fg=ACCENT if self._state else SUBTEXT)

# ─────────────────────────────────────────────────────────────────
#  MAIN APP
# ─────────────────────────────────────────────────────────────────
class TypingSpeedApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Typing Speed Tester")
        self.root.geometry("1100x780")
        self.root.configure(bg=BG)

        # Cross-platform font selection
        main_font = "Helvetica Neue" if platform.system() == "Darwin" else "Segoe UI" if platform.system() == "Windows" else "DejaVu Sans"
        mono_font = "Menlo" if platform.system() == "Darwin" else "Consolas" if platform.system() == "Windows" else "DejaVu Sans Mono"

        self.f_h1    = tkfont.Font(family=main_font, size=20, weight="bold")
        self.f_sub   = tkfont.Font(family=main_font, size=10)
        self.f_body  = tkfont.Font(family=main_font, size=11)
        self.f_label = tkfont.Font(family=main_font, size=9,  weight="bold")
        self.f_val   = tkfont.Font(family=main_font, size=26, weight="bold")
        self.f_timer = tkfont.Font(family=main_font, size=32, weight="bold")
        self.f_para  = tkfont.Font(family=mono_font, size=14)
        self.f_btn   = tkfont.Font(family=main_font, size=11, weight="bold")
        self.f_badge = tkfont.Font(family=main_font, size=9)

        # State
        self.target_text, self.time_left, self.timer_running = "", 60, False
        self.test_started, self.test_over, self._timer_job = False, False, None
        self.timer_seconds = tk.IntVar(value=60)
        self.difficulty = tk.StringVar(value="Medium")
        
        # Advanced Features
        self.zen_mode, self.sound_mode, self.custom_passage = False, True, ""
        self.wpm_history_log, self.weak_keys = [], Counter()

        self._build_ui()
        self._new_test()

    def _build_ui(self):
        self.wrap = tk.Frame(self.root, bg=BG)
        self.wrap.pack(fill="both", expand=True, padx=40, pady=28)

        # HEADER
        hdr = tk.Frame(self.wrap, bg=BG); hdr.pack(fill="x", pady=(0, 24))
        left = tk.Frame(hdr, bg=BG); left.pack(side="left")
        tk.Label(left, text="⌨  Typing Speed Tester", font=self.f_h1, fg=ACCENT, bg=BG).pack(anchor="w")
        tk.Label(left, text="Measure your WPM and accuracy in real time", font=self.f_sub, fg=MUTED, bg=BG).pack(anchor="w", pady=(2, 0))

        right = tk.Frame(hdr, bg=BG); right.pack(side="right", anchor="center")
        toggles = tk.Frame(right, bg=BG); toggles.pack(anchor="e", pady=(0, 6))
        
        hist_btn = tk.Label(toggles, text="🏆 History", font=self.f_badge, fg=SUBTEXT, bg=BG, cursor="hand2")
        hist_btn.pack(side="left", padx=10)
        hist_btn.bind("<Button-1>", lambda e: self._show_history_popup())
        
        IconToggle(toggles, "👁 Zen: ON", "👁 Zen: OFF", self.zen_mode, self._toggle_zen).pack(side="left", padx=10)
        IconToggle(toggles, "🔊 Sound", "🔈 Mute", self.sound_mode, self._toggle_sound).pack(side="left", padx=10)

        ctrls = tk.Frame(right, bg=BG); ctrls.pack(anchor="e")
        tk.Label(ctrls, text="DIFFICULTY", font=self.f_label, fg=MUTED, bg=BG).pack(side="left", padx=(0, 6))
        SegmentedControl(ctrls, ["Easy", "Medium", "Hard", "Custom"], self.difficulty, command=self._diff_changed).pack(side="left", padx=(0, 18))
        tk.Label(ctrls, text="TIME", font=self.f_label, fg=MUTED, bg=BG).pack(side="left", padx=(0, 6))
        SegmentedControl(ctrls, [15, 30, 60, 120], self.timer_seconds, command=lambda _: self._new_test()).pack(side="left", padx=(0, 18))
        CanvasButton(ctrls, "↺  Restart", self._new_test, width=110, height=34, font=self.f_btn).pack(side="left")

        # STATS
        self.stats_container = tk.Frame(self.wrap, bg=BG); self.stats_container.pack(fill="x", pady=(0, 20))
        self.stats_grid = tk.Frame(self.stats_container, bg=BG); self.stats_grid.pack(fill="x")
        for col in range(4): self.stats_grid.grid_columnconfigure(col, weight=1, uniform="s")

        self.timer_lbl = self._create_stat(self.stats_grid, 0, "TIME LEFT", "60", self.f_timer, GREEN)
        self.wpm_lbl   = self._create_stat(self.stats_grid, 1, "WPM", "0", self.f_val, ACCENT, "words / min")
        self.acc_lbl   = self._create_stat(self.stats_grid, 2, "ACCURACY", "100%", self.f_val, GREEN, "correctness")
        self.char_lbl  = self._create_stat(self.stats_grid, 3, "CHARACTERS", "0", self.f_val, TEXT, "typed so far")

        self.pb_wrap = tk.Frame(self.stats_container, bg=BG); self.pb_wrap.pack(fill="x", pady=(14, 4))
        tk.Label(self.pb_wrap, text="PROGRESS", font=self.f_label, fg=MUTED, bg=BG).pack(anchor="w")
        pt = tk.Frame(self.pb_wrap, bg=BORDER, height=6); pt.pack(fill="x", pady=(5, 0)); pt.pack_propagate(False)
        self.pb_fill = tk.Frame(pt, bg=ACCENT, height=6); self.pb_fill.place(x=0, y=0, relheight=1.0, relwidth=0.0)

        # PASSAGE
        ph = tk.Frame(self.wrap, bg=BG); ph.pack(fill="x", pady=(8, 5))
        tk.Label(ph, text="PASSAGE TO TYPE", font=self.f_label, fg=MUTED, bg=BG).pack(side="left")
        self.diff_badge = tk.Label(ph, text="Medium", font=self.f_badge, fg=ACCENT, bg=CARD2, padx=10, pady=3); self.diff_badge.pack(side="left", padx=(8, 0))

        pp = tk.Frame(self.wrap, bg=CARD, highlightbackground=BORDER, highlightthickness=1); pp.pack(fill="x")
        self.para_box = tk.Text(pp, font=self.f_para, bg=CARD, fg=PENDING, relief="flat", bd=0, wrap="word", height=4, padx=22, pady=18, state="disabled", cursor="arrow")
        self.para_box.pack(fill="x")
        self.para_box.tag_config("correct", foreground=GREEN, background=GREEN_BG)
        self.para_box.tag_config("wrong", foreground=RED, background=RED_BG)
        self.para_box.tag_config("pending", foreground=PENDING)

        # INPUT
        ih = tk.Frame(self.wrap, bg=BG); ih.pack(fill="x", pady=(16, 5))
        tk.Label(ih, text="YOUR INPUT", font=self.f_label, fg=MUTED, bg=BG).pack(side="left")
        self.state_dot = tk.Label(ih, text="● Waiting…", font=self.f_badge, fg=MUTED, bg=BG); self.state_dot.pack(side="left", padx=(8, 0))

        ip = tk.Frame(self.wrap, bg=CARD, highlightbackground=BORDER, highlightthickness=2); ip.pack(fill="x")
        self.input_box = tk.Text(ip, font=self.f_para, bg=CARD, fg=TEXT, relief="flat", bd=0, wrap="word", height=4, padx=22, pady=18, insertbackground=ACCENT)
        self.input_box.pack(fill="x")
        self.input_box.bind("<KeyRelease>", self._on_key_release)
        self.input_box.bind("<FocusIn>", lambda e: ip.config(highlightbackground=ACCENT))
        self.input_box.bind("<FocusOut>", lambda e: ip.config(highlightbackground=BORDER))
        
        self.status_lbl = tk.Label(self.wrap, text="Start typing...", font=self.f_sub, fg=MUTED, bg=BG); self.status_lbl.pack(pady=(10, 0))

    def _create_stat(self, parent, col, title, val, font, color, sub=""):
        c = self._card(parent, col)
        tk.Label(c, text=title, font=self.f_label, fg=MUTED, bg=CARD).pack()
        lbl = tk.Label(c, text=val, font=font, fg=color, bg=CARD); lbl.pack(pady=(2, 0))
        if sub: tk.Label(c, text=sub, font=self.f_badge, fg=MUTED, bg=CARD).pack()
        return lbl

    def _card(self, parent, col):
        o = tk.Frame(parent, bg=CARD, highlightbackground=BORDER, highlightthickness=1); o.grid(row=0, column=col, padx=(0 if col == 0 else 10, 0), sticky="nsew")
        i = tk.Frame(o, bg=CARD); i.pack(padx=22, pady=18); return i

    def _toggle_zen(self, is_zen):
        self.zen_mode = is_zen
        if is_zen: self.stats_container.pack_forget()
        else: self.stats_container.pack(fill="x", pady=(0, 20), after=self.wrap.winfo_children()[0])

    def _toggle_sound(self, state): self.sound_mode = state

    def _diff_changed(self, diff):
        if diff == "Custom": self._prompt_custom_text()
        else: self._new_test()

    def _prompt_custom_text(self):
        popup = tk.Toplevel(self.root); popup.title("Custom Passage"); popup.geometry("600x400"); popup.configure(bg=CARD); popup.grab_set()
        tk.Label(popup, text="Paste Your Custom Text", font=self.f_h1, fg=TEXT, bg=CARD).pack(pady=(20, 5))
        tf = tk.Frame(popup, bg=CARD2, highlightbackground=BORDER, highlightthickness=1); tf.pack(fill="both", expand=True, padx=30, pady=20)
        tb = tk.Text(tf, bg=CARD2, fg=TEXT, font=self.f_para, relief="flat", padx=10, pady=10, insertbackground=ACCENT); tb.pack(fill="both", expand=True)
        def save():
            v = tb.get("1.0", "end-1c").strip()
            if v: self.custom_passage = v; self._new_test()
            popup.destroy()
        CanvasButton(popup, "Start", save, width=160, height=40).pack(pady=(0, 20))

    def _new_test(self, *_):
        if self._timer_job: self.root.after_cancel(self._timer_job)
        self.timer_running = self.test_started = self.test_over = False
        self.time_left = self.timer_seconds.get()
        self.wpm_history_log, self.weak_keys = [], Counter()
        diff = self.difficulty.get()
        if diff == "Custom":
            self.target_text = self.custom_passage or "Enter custom text first."
            self.diff_badge.config(text="Custom", fg=TEXT, bg=CARD2)
        else:
            self.target_text = random.choice(PARAGRAPHS[diff])
            c = {"Easy": (GREEN, GREEN_BG), "Medium": (ACCENT, CARD2), "Hard": (RED, RED_BG)}
            self.diff_badge.config(text=diff, fg=c[diff][0], bg=c[diff][1])
        self.input_box.config(state="normal"); self.input_box.delete("1.0", "end")
        self.timer_lbl.config(text=str(self.time_left), fg=GREEN)
        self.wpm_lbl.config(text="0"); self.acc_lbl.config(text="100%", fg=GREEN); self.char_lbl.config(text="0")
        self.pb_fill.place(relwidth=0.0); self.state_dot.config(text="● Waiting…", fg=MUTED)
        self._render_paragraph("", self.target_text); self.input_box.focus_set()

    def _on_key_release(self, event):
        if self.test_over or event.keysym.startswith(("Shift", "Caps", "Control", "Alt", "Meta")): return
        typed = self.input_box.get("1.0", "end-1c")
        if not self.test_started and typed.strip():
            self.test_started = self.timer_running = True
            self.state_dot.config(text="● Typing…", fg=ACCENT); self._tick()
        if self.test_started:
            self._update_stats(typed); self._render_paragraph(typed, self.target_text)
            if len(typed) > 0 and len(typed) <= len(self.target_text) and event.keysym != "BackSpace":
                if typed[-1] == self.target_text[len(typed)-1]:
                    if self.sound_mode: play_sound(SND_KEY)
                else:
                    if self.sound_mode: play_sound(SND_ERR)
                    self.weak_keys[self.target_text[len(typed)-1]] += 1
            if len(typed) >= len(self.target_text): self._end_test()

    def _tick(self):
        if not self.timer_running: return
        self.time_left -= 1; self.timer_lbl.config(text=str(self.time_left))
        r = self.time_left / self.timer_seconds.get()
        self.timer_lbl.config(fg=GREEN if r > 0.5 else WARN if r > 0.25 else RED)
        w, _, _ = self._calculate(self.input_box.get("1.0", "end-1c"))
        self.wpm_history_log.append(w)
        if self.time_left <= 0: self._end_test()
        else: self._timer_job = self.root.after(1000, self._tick)

    def _end_test(self):
        if self.test_over: return
        self.timer_running, self.test_over = False, True
        if self._timer_job: self.root.after_cancel(self._timer_job)
        if self.sound_mode: play_sound(SND_DONE)
        self.input_box.config(state="disabled"); self.state_dot.config(text="✓ Done", fg=GREEN)
        w, a, c = self._calculate(self.input_box.get("1.0", "end-1c"))
        save_history({"date": datetime.now().strftime("%Y-%m-%d %H:%M"), "wpm": w, "acc": round(a, 1), "diff": self.difficulty.get()})
        self._flash_timer(); self.root.after(500, lambda: self._result_popup(w, a, c))

    def _flash_timer(self, n=6):
        if n <= 0: self.timer_lbl.config(fg=RED); return
        self.timer_lbl.config(fg=BG if self.timer_lbl.cget("fg") == RED else RED)
        self.root.after(140, lambda: self._flash_timer(n - 1))

    def _calculate(self, typed):
        e = (self.timer_seconds.get() - self.time_left) / 60
        if e <= 0: e = self.timer_seconds.get() / 60
        total = len(typed); wpm = int((total / 5) / e) if e > 0 else 0
        correct = sum(1 for a, b in zip(typed, self.target_text) if a == b)
        acc = (correct / total * 100) if total > 0 else 100.0
        return wpm, acc, total

    def _update_stats(self, typed):
        w, a, c = self._calculate(typed)
        self.wpm_lbl.config(text=str(w)); self.acc_lbl.config(text=f"{a:.0f}%", fg=GREEN if a >= 85 else WARN if a >= 65 else RED); self.char_lbl.config(text=str(c))
        p = min(len(typed) / len(self.target_text), 1.0) if self.target_text else 0
        self.pb_fill.place(relwidth=p)

    def _render_paragraph(self, typed, target):
        self.para_box.config(state="normal"); self.para_box.delete("1.0", "end")
        for i, ch in enumerate(target):
            tag = ("correct" if typed[i] == ch else "wrong") if i < len(typed) else "pending"
            self.para_box.insert("end", ch, tag)
        self.para_box.config(state="disabled")

    def _result_popup(self, wpm, acc, chars):
        popup = tk.Toplevel(self.root); popup.title("Results"); popup.geometry("620x580"); popup.configure(bg=CARD); popup.grab_set()
        rx = self.root.winfo_x() + (self.root.winfo_width() - 620) // 2
        ry = self.root.winfo_y() + (self.root.winfo_height() - 580) // 2
        popup.geometry(f"+{rx}+{ry}")
        tk.Frame(popup, bg=ACCENT, height=5).pack(fill="x")
        t = tk.Frame(popup, bg=CARD); t.pack(fill="x", padx=30, pady=20)
        tk.Label(t, text="🏁 Test Complete!", font=self.f_h1, fg=TEXT, bg=CARD).pack(side="left")
        wk = tk.Frame(t, bg=CARD2, highlightbackground=BORDER, highlightthickness=1); wk.pack(side="right")
        tk.Label(wk, text="Weak Keys", font=self.f_badge, fg=MUTED, bg=CARD2).pack(padx=10)
        ws = "None!" if not self.weak_keys else " ".join([f"'{k}'({v})" for k,v in self.weak_keys.most_common(3)])
        tk.Label(wk, text=ws, font=("Helvetica Neue", 11, "bold"), fg=RED, bg=CARD2).pack(padx=10, pady=5)
        
        tk.Label(popup, text="WPM Over Time", font=self.f_label, fg=MUTED, bg=CARD).pack(padx=30, anchor="w")
        canvas = tk.Canvas(popup, width=560, height=140, bg=CARD, highlightthickness=0); canvas.pack(pady=10)
        self._draw_chart(canvas, self.wpm_history_log)
        
        for l, v, c in [("⚡ WPM", str(wpm), ACCENT), ("✓ Accuracy", f"{acc:.1f}%", GREEN), ("■ Total", str(chars), TEXT)]:
            r = tk.Frame(popup, bg=CARD); r.pack(fill="x", padx=40, pady=5)
            tk.Label(r, text=l, font=self.f_body, fg=SUBTEXT, bg=CARD).pack(side="left")
            tk.Label(r, text=v, font=("Helvetica Neue", 14, "bold"), fg=c, bg=CARD).pack(side="right")
        
        br = tk.Frame(popup, bg=CARD); br.pack(pady=20)
        CanvasButton(br, "↺ Try Again", lambda: [popup.destroy(), self._new_test()], width=150, height=42).pack(side="left", padx=10)
        CanvasButton(br, "✕ Close", popup.destroy, width=120, height=42, bg=CARD2, fg=SUBTEXT).pack(side="left", padx=10)

    def _draw_chart(self, canvas, data):
        w, h = 560, 140
        if not data: return
        max_v = max(data) if max(data) > 0 else 1
        pts = []
        for i, v in enumerate(data):
            x = (i / max(1, len(data)-1)) * (w-20) + 10
            y = h - ((v / max_v) * (h-40)) - 20
            pts.extend([x, y])
        if len(data) > 1: canvas.create_line(*pts, fill=ACCENT, width=3, smooth=True)

    def _show_history_popup(self):
        p = tk.Toplevel(self.root); p.title("History"); p.geometry("540x500"); p.configure(bg=CARD); p.grab_set()
        tk.Frame(p, bg=WARN, height=4).pack(fill="x")
        tk.Label(p, text="🏆 Lifetime Stats", font=self.f_h1, fg=TEXT, bg=CARD).pack(pady=20)
        h = load_history()
        if not h: tk.Label(p, text="No tests yet!", font=self.f_body, fg=MUTED, bg=CARD).pack(pady=40)
        else:
            avg = sum([x["wpm"] for x in h]) // len(h); tk.Label(p, text=f"Best: {max([x['wpm'] for x in h])} | Avg: {avg}", font=self.f_body, fg=WARN, bg=CARD).pack()
            lf = tk.Frame(p, bg=CARD2, highlightbackground=BORDER, highlightthickness=1); lf.pack(fill="both", expand=True, padx=30, pady=15)
            c = tk.Canvas(lf, bg=CARD2, highlightthickness=0); f = tk.Frame(c, bg=CARD2); c.pack(fill="both", expand=True); c.create_window((0,0), window=f, anchor="nw")
            for x in reversed(h[-15:]):
                r = tk.Frame(f, bg=CARD2); r.pack(fill="x", pady=2)
                tk.Label(r, text=f"{x['date']} | {x['wpm']} WPM | {x['acc']}%", font=self.f_badge, fg=SUBTEXT, bg=CARD2).pack(padx=10)
            f.bind("<Configure>", lambda e: c.configure(scrollregion=c.bbox("all")))
        CanvasButton(p, "Close", p.destroy, width=120, height=38, bg=CARD2, fg=SUBTEXT).pack(pady=20)

def main():
    root = tk.Tk(); app = TypingSpeedApp(root)
    root.update_idletasks()
    sw, sh = root.winfo_screenwidth(), root.winfo_screenheight(); ww, wh = 1100, 780
    root.geometry(f"{ww}x{wh}+{(sw-ww)//2}+{(sh-wh)//2}"); root.mainloop()

if __name__ == "__main__": main()

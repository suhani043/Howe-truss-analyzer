import tkinter as tk
from tkinter import messagebox
import math

# --- Palette ---
BG      = "#0d1b2a"
PANEL   = "#1b2d42"
CARD    = "#162436"
ACCENT  = "#4fc3f7"
T_CLR   = "#4ade80"   # Tension - Green
C_CLR   = "#f97316"   # Compression - Orange
Z_CLR   = "#64748b"   # Zero - Slate
TEXT_C  = "#e2e8f0"
LOAD_C  = "#fbbf24"   # Loads - Gold
REAC_C  = "#a78bfa"   # Reactions - Violet
DIM_C   = "#475569"   # Dimensions - Grey

class HoweTrussApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Howe Truss Solver · Mathematical Fix")
        self.root.geometry("1280x820")
        self.root.configure(bg=BG)
        
        # UI Control variables
        self.span_str = tk.StringVar(value="8.0")
        self.height_str = tk.StringVar(value="2.0")
        self.load_str = tk.StringVar(value="1.0")
        
        self.results = []
        self.reactions = {"Ay": 0.0, "Ey": 0.0}
        
        self._setup_ui()
        self.update_solution()

    def _setup_ui(self):
        # Header
        header = tk.Frame(self.root, bg="#071a2b", height=70)
        header.pack(fill="x")
        tk.Label(header, text="  ⬡  Dynamic Howe Truss Analyzer", 
                 bg="#071a2b", fg=ACCENT, font=("Helvetica", 18, "bold")).pack(side="left", padx=20)

        # Main Layout
        body = tk.Frame(self.root, bg=BG)
        body.pack(fill="both", expand=True, padx=15, pady=15)

        # Left Controls
        sidebar = tk.Frame(body, bg=PANEL, width=260, padx=20, pady=20)
        sidebar.pack(side="left", fill="y", padx=(0, 10))
        sidebar.pack_propagate(False)

        tk.Label(sidebar, text="INPUT PARAMETERS", bg=PANEL, fg=ACCENT, font=("Arial", 10, "bold")).pack(anchor="w")
        self._add_field(sidebar, "Total Span (m):", self.span_str)
        self._add_field(sidebar, "Apex Height (m):", self.height_str)
        self._add_field(sidebar, "Load per Node (kN):", self.load_str)

        btn = tk.Button(sidebar, text="RECALCULATE", command=self.update_solution,
                        bg=ACCENT, fg=BG, font=("Arial", 10, "bold"), height=2, cursor="hand2", bd=0)
        btn.pack(fill="x", pady=40)

        # Center Canvas
        self.canvas = tk.Canvas(body, bg=CARD, highlightthickness=0)
        self.canvas.pack(side="left", fill="both", expand=True)
        self.canvas.bind("<Configure>", lambda e: self.draw())

        # Right Results
        self.res_sidebar = tk.Frame(body, bg=PANEL, width=340)
        self.res_sidebar.pack(side="right", fill="y", padx=(10, 0))

        # Bottom Status
        self.status = tk.Label(self.root, text="System Ready", bg="#071a2b", fg="#94a3b8", pady=5)
        self.status.pack(fill="x", side="bottom")

    def _add_field(self, parent, label, var):
        tk.Label(parent, text=label, bg=PANEL, fg=TEXT_C, font=("Arial", 9)).pack(anchor="w", pady=(15, 5))
        e = tk.Entry(parent, textvariable=var, bg=BG, fg=TEXT_C, font=("Courier", 11), 
                     insertbackground="white", bd=0, highlightthickness=1, highlightbackground="#334155")
        e.pack(fill="x", ipady=8)

    def update_solution(self):
        try:
            L = float(self.span_str.get())
            H = float(self.height_str.get())
            P = float(self.load_str.get())
            if L <= 0 or H <= 0: raise ValueError
        except ValueError:
            self.status.config(text="⚠ Invalid Input: Please enter positive numeric values.", fg=C_CLR)
            return

        # --- RIGOROUS METHOD OF JOINTS MATH ---
        # alpha = Slope angle of the roof
        alpha = math.atan2(H, L/2)
        s, c = math.sin(alpha), math.cos(alpha)

        # Support Reactions (5 identical downward loads P)
        # Total load = 5P. By symmetry, Ry = 2.5P
        Ry = 2.5 * P
        self.reactions = {"Ay": Ry, "Ey": Ry}

        # Joint A Equilibrium (Ry up, P down, F_AB diagonal, F_AH horizontal)
        # Sum Fy = Ry - P + F_AB*sin(alpha) = 0 => F_AB = -1.5P / sin(alpha)
        F_AB = -1.5 * P / s
        F_AH = -F_AB * c

        # Joint H: F_BH is a zero force member (under vertical loads only)
        F_BH = 0.0
        F_HG = F_AH

        # Joint B: Howe diagonal BG solves to -0.5P / sin(alpha)
        F_BG = -0.5 * P / s
        # F_BC top chord member
        F_BC = F_AB + (0.5 * P / s) # Simplified result: -P/sin(alpha)

        # Joint G/C: Center vertical
        F_CG = P 

        self.results = [
            ("A-B / D-E", F_AB, "Top Chord"),
            ("B-C / C-D", F_BC, "Top Chord"),
            ("A-H / F-E", F_AH, "Bot Chord"),
            ("H-G / G-F", F_HG, "Bot Chord"),
            ("B-G / D-G", F_BG, "Diagonal"),
            ("C-G",        F_CG, "Vertical"),
            ("B-H / D-F", F_BH, "Vertical")
        ]

        self.status.config(text=f"Calculated for L={L}m, H={H}m", fg=T_CLR)
        self._fill_table()
        self.draw()

    def _fill_table(self):
        for w in self.res_sidebar.winfo_children(): w.destroy()
        tk.Label(self.res_sidebar, text="MEMBER FORCES (kN)", bg=PANEL, fg=ACCENT, 
                 font=("Arial", 10, "bold"), pady=20).pack()
        
        container = tk.Frame(self.res_sidebar, bg=PANEL)
        container.pack(fill="both", expand=True, padx=15)

        for i, (name, val, cat) in enumerate(self.results):
            color = T_CLR if val > 0.001 else (C_CLR if val < -0.001 else Z_CLR)
            st = "T" if val > 0.001 else ("C" if val < -0.001 else "Zero")
            row = tk.Frame(container, bg=CARD if i%2==0 else "#1a2e45", pady=6)
            row.pack(fill="x", pady=1)
            tk.Label(row, text=name, bg=row['bg'], fg=TEXT_C, width=11, anchor="w").pack(side="left", padx=5)
            tk.Label(row, text=f"{abs(val):.3f}", bg=row['bg'], fg=color, width=10, font=("Courier", 10, "bold")).pack(side="left")
            tk.Label(row, text=st, bg=row['bg'], fg=color, width=6).pack(side="right", padx=5)

    def draw(self):
        cv = self.canvas
        cv.delete("all")
        w, h = cv.winfo_width(), cv.winfo_height()
        if w < 100: return

        try:
            L, H = float(self.span_str.get()), float(self.height_str.get())
            P = float(self.load_str.get())
        except: return

        # Scaling logic with margins to prevent cut-off at edge nodes
        mx, my = 80, 110
        scale = min((w - 2*mx)/L, (h - 2*my)/H)

        def pt(x, y):
            return mx + x * scale, (h - my) - y * scale

        nodes = {
            "A": (0,0), "H": (L/4,0), "G": (L/2,0), "F": (3*L/4,0), "E": (L,0),
            "B": (L/4, H/2), "C": (L/2, H), "D": (3*L/4, H/2)
        }

        # Draw Members
        links = [("A","B"),("B","C"),("C","D"),("D","E"),("A","H"),("H","G"),
                 ("G","F"),("F","E"),("B","H"),("C","G"),("D","F"),("B","G"),("D","G")]

        for n1, n2 in links:
            p1, p2 = pt(*nodes[n1]), pt(*nodes[n2])
            cv.create_line(p1, p2, fill="#334155", width=2)

        # Draw Nodes and Labels
        for name, pos in nodes.items():
            cx, cy = pt(*pos)
            cv.create_oval(cx-5, cy-5, cx+5, cy+5, fill=BG, outline=ACCENT, width=1)
            
            # Label Spacing: Bottom nodes move down, top nodes move up
            lbl_y = cy + 22 if pos[1] == 0 else cy - 22
            cv.create_text(cx, lbl_y, text=name, fill=TEXT_C, font=("Arial", 9, "bold"))

            # Applied Loads (Arrows)
            if name in "ABCDE":
                cv.create_line(cx, cy-40, cx, cy-8, fill=LOAD_C, arrow="last", width=2)
                cv.create_text(cx, cy-52, text=f"{P}kN", fill=LOAD_C, font=("Arial", 7))

        # Reactions
        for n in ["A", "E"]:
            cx, cy = pt(*nodes[n])
            cv.create_line(cx, cy+55, cx, cy+12, fill=REAC_C, arrow="last", width=2)
            cv.create_text(cx, cy+68, text=f"{self.reactions['Ay']:.2f}kN", fill=REAC_C, font=("Arial", 8, "bold"))

if __name__ == "__main__":
    root = tk.Tk()
    app = HoweTrussApp(root)
    root.mainloop()
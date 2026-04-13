# 🔧 Dynamic Howe Truss Analyzer

A Python GUI application that dynamically analyzes a **Howe Truss structure** using the **Method of Joints** and visually displays:

- Member forces (Tension / Compression / Zero)
- Free Body Diagram (FBD)
- Applied loads and support reactions

---

## 🚀 Features

- Interactive GUI using Tkinter
- Real-time recalculation of forces
- Visual truss diagram with:
  - Nodes and members
  - Load arrows
  - Support reactions
- Color-coded results:
  - 🟢 Tension
  - 🟠 Compression
  - ⚪ Zero force members

---

## 📐 Input Parameters

- Total Span (m)
- Apex Height (m)
- Load per Node (kN)

---

## 🧠 Method Used

This project uses the **Method of Joints** with trigonometric resolution:

- Equilibrium equations:
  - ΣFx = 0
  - ΣFy = 0
- Symmetry of loading for support reactions
- Analytical expressions for member forces

---

## 🖥️ Technologies Used

- Python
- Tkinter (GUI)
- Math module

---

## ▶️ How to Run

1. Clone the repository:
```bash
git clone https://github.com/suhani043/Howe-truss-analyzer.git
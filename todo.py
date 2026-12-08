import json
import tkinter as tk
from pathlib import Path
from tkinter import messagebox, simpledialog, ttk

# tasks are saved next to this script
DATA_FILE = Path(__file__).with_name("tasks.json")

BG, CARD, TEXT, MUTED, ACCENT = "#f4f5f7", "#ffffff", "#1f2937", "#9ca3af", "#4f46e5"


def load_tasks():
    if not DATA_FILE.exists():
        return []
    try:
        data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        # keep the damaged file instead of overwriting it
        DATA_FILE.replace(DATA_FILE.with_suffix(".bak"))
        return []
    for task in data:
        task.setdefault("subs", [])  # tasks saved by the old version
    return data


def save_tasks():
    DATA_FILE.write_text(json.dumps(tasks, indent=2), encoding="utf-8")


def refresh(select=None):
    tree.delete(*tree.get_children())
    for i, task in enumerate(tasks):
        title = task["title"]
        if task["subs"]:
            done = sum(s["done"] for s in task["subs"])
            title += f"   ({done}/{len(task['subs'])})"
        insert_row("", str(i), title, task["done"])
        for j, sub in enumerate(task["subs"]):
            insert_row(str(i), f"{i}.{j}", sub["title"], sub["done"])
    if select and tree.exists(select):
        tree.selection_set(select)
        tree.focus(select)
        tree.see(select)
    left = sum(not t["done"] for t in tasks)
    status.config(text=f"{left} of {len(tasks)} tasks left")


def insert_row(parent, iid, title, done):
    mark = "☑" if done else "☐"
    tree.insert(parent, "end", iid=iid, text=f" {mark}  {title}",
                open=True, tags=("done",) if done else ())


def selected():
    """Return (row id, list holding the item, position) or None."""
    if not tree.selection():
        messagebox.showinfo("To-Do", "Select a task first.")
        return None
    iid = tree.selection()[0]
    parts = [int(p) for p in iid.split(".")]
    if len(parts) == 1:
        return iid, tasks, parts[0]
    return iid, tasks[parts[0]]["subs"], parts[1]


def add_task(event=None):
    title = entry.get().strip()
    if title:
        tasks.append({"title": title, "done": False, "subs": []})
        entry.delete(0, tk.END)
        save_tasks()
        refresh(str(len(tasks) - 1))


def add_subtask():
    item = selected()
    if not item:
        return
    i = int(item[0].split(".")[0])
    title = simpledialog.askstring("Subtask", f"Subtask for '{tasks[i]['title']}':")
    if title and title.strip():
        tasks[i]["subs"].append({"title": title.strip(), "done": False})
        tasks[i]["done"] = False
        save_tasks()
        refresh(str(i))


def toggle_done():
    item = selected()
    if not item:
        return
    iid, items, pos = item
    items[pos]["done"] = not items[pos]["done"]
    i = int(iid.split(".")[0])
    if "." in iid:
        # main task is done when all its subtasks are done
        tasks[i]["done"] = all(s["done"] for s in tasks[i]["subs"])
    else:
        for sub in tasks[i]["subs"]:
            sub["done"] = tasks[i]["done"]
    save_tasks()
    refresh(iid)


def edit_task():
    item = selected()
    if not item:
        return
    iid, items, pos = item
    title = simpledialog.askstring("Edit", "New title:", initialvalue=items[pos]["title"])
    if title and title.strip():
        items[pos]["title"] = title.strip()
        save_tasks()
        refresh(iid)


def delete_task():
    item = selected()
    if not item:
        return
    _, items, pos = item
    if messagebox.askyesno("Delete", f"Delete '{items[pos]['title']}'?"):
        del items[pos]
        save_tasks()
        refresh()


def button(parent, text, command, primary=False):
    return tk.Button(parent, text=text, command=command, relief="flat", cursor="hand2",
                     font=("Segoe UI", 10), padx=12, pady=6,
                     bg=ACCENT if primary else CARD, fg="white" if primary else TEXT,
                     activebackground="#4338ca" if primary else "#e5e7eb",
                     activeforeground="white" if primary else TEXT)


root = tk.Tk()
root.title("To-Do List")
root.geometry("500x560")
root.minsize(420, 400)
root.configure(bg=BG)

style = ttk.Style()
style.theme_use("clam")
style.configure("Treeview", font=("Segoe UI", 11), rowheight=32, borderwidth=0,
                background=CARD, fieldbackground=CARD, foreground=TEXT)
style.map("Treeview", background=[("selected", "#e0e7ff")], foreground=[("selected", TEXT)])

tk.Label(root, text="My Tasks", font=("Segoe UI", 18, "bold"), bg=BG, fg=TEXT).pack(
    anchor="w", padx=16, pady=(14, 0))
status = tk.Label(root, font=("Segoe UI", 10), bg=BG, fg="#6b7280")
status.pack(anchor="w", padx=16)

top = tk.Frame(root, bg=BG)
top.pack(fill="x", padx=16, pady=10)
entry = tk.Entry(top, font=("Segoe UI", 12), relief="flat", bg=CARD, fg=TEXT)
entry.pack(side="left", fill="x", expand=True, ipady=7)
entry.bind("<Return>", add_task)
button(top, "Add task", add_task, primary=True).pack(side="left", padx=(8, 0))

buttons = tk.Frame(root, bg=BG)
buttons.pack(side="bottom", pady=12)
for text, command in (("+ Subtask", add_subtask), ("Done / Undo", toggle_done),
                      ("Edit", edit_task), ("Delete", delete_task)):
    button(buttons, text, command).pack(side="left", padx=4)

tree = ttk.Treeview(root, show="tree", selectmode="browse")
tree.pack(fill="both", expand=True, padx=16)
tree.tag_configure("done", foreground=MUTED)

tasks = load_tasks()
refresh()
entry.focus()
root.mainloop()
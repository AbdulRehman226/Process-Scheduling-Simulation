from tkinter import *
from tkinter import messagebox
import tkinter.font as tkFont
import turtle as t

mode = "None"
n = 5
TimeQuan = None
QuanEn = None
proc4En = None
proc4Arriv = None
proc4Burs = None
proc5En = None
proc5Arriv = None
proc5Burs = None
home_btn_turtle = None
layout_job = None

BG_MAIN = "#0f172a"
BG_CARD = "#1e293b"
BG_INPUT = "#f8fafc"
FG_TEXT = "#f8fafc"
FG_MUTED = "#cbd5e1"
ACCENT = "#38bdf8"


def get_process_color(proc_id):
    colors = {
        1: "#ef4444",
        2: "#22c55e",
        3: "#3b82f6",
        4: "#eab308",
        5: "#a855f7",
    }
    return colors.get(proc_id, "#94a3b8")


def apply_fullscreen_window(win):
    try:
        win.state("zoomed")
    except Exception:
        try:
            win.attributes("-fullscreen", True)
        except Exception:
            w = win.winfo_screenwidth()
            h = win.winfo_screenheight()
            win.geometry(f"{w}x{h}+0+0")


def toggle_fullscreen(event=None):
    try:
        if root.attributes("-fullscreen"):
            root.attributes("-fullscreen", False)
            root.state("zoomed")
        else:
            root.attributes("-fullscreen", True)
    except Exception:
        try:
            if root.state() == "zoomed":
                root.state("normal")
                root.geometry("1100x700")
            else:
                root.state("zoomed")
        except Exception:
            pass
    schedule_layout()


def exit_fullscreen(event=None):
    try:
        root.attributes("-fullscreen", False)
        root.state("zoomed")
    except Exception:
        pass
    schedule_layout()


def bring_home_to_front():
    try:
        root.deiconify()
        apply_fullscreen_window(root)
        root.lift()
        root.focus_force()
        schedule_layout()
    except Exception:
        pass


def back_to_home():
    try:
        screen = t.Screen()
        screen.bye()
    except Exception:
        pass
    bring_home_to_front()


def attach_turtle_home_button(screen):
    global home_btn_turtle
    canvas = screen.getcanvas()
    if home_btn_turtle is not None:
        try:
            home_btn_turtle.destroy()
        except Exception:
            pass
        home_btn_turtle = None

    home_btn_turtle = Button(
        canvas.master,
        borderwidth=1,
        bg="#facc15",
        fg="#0f172a",
        activebackground="#eab308",
        activeforeground="#0f172a",
        font=("Segoe UI", 11, "bold"),
        text="Back to Home",
        command=back_to_home,
    )
    home_btn_turtle.place(x=25, y=20, width=140, height=36)


def draw_template():
    t.reset()
    screen = t.Screen()
    try:
        root_tk = screen._root
        if root_tk is not None:
            apply_fullscreen_window(root_tk)
            root_tk.bind("<F11>", lambda e: toggle_fullscreen())
            root_tk.bind("<Escape>", lambda e: exit_fullscreen())
    except Exception:
        screen.setup(width=1.0, height=1.0)

    t.title("Process Scheduling Simulator - Gantt Chart")
    t.speed(0)
    t.hideturtle()
    t.bgcolor("#0f172a")
    attach_turtle_home_button(screen)

    t.pu()
    t.goto(-200, 20)
    t.pd()
    t.color("#38bdf8", "#1e293b")
    t.begin_fill()
    t.goto(200, 20)
    t.goto(200, -20)
    t.goto(-200, -20)
    t.goto(-200, 20)
    t.end_fill()

    t.pu()
    t.color("#e2e8f0")
    t.goto(-200, -45)
    t.write("0", False, "center", ("Arial", 9, "bold"))
    t.goto(200, -45)
    t.write("100", False, "center", ("Arial", 9, "bold"))

    legend_items = [
        (205, "#ef4444", "Process 1: Red"),
        (185, "#22c55e", "Process 2: Green"),
        (165, "#3b82f6", "Process 3: Blue"),
        (145, "#eab308", "Process 4: Yellow"),
        (125, "#a855f7", "Process 5: Purple"),
    ]
    for y_pos, col, label_text in legend_items:
        t.pu()
        t.goto(115, y_pos)
        t.color(col)
        t.write(label_text, False, "left", ("Arial", 9, "bold"))


def draw_gantt_block(start_t, end_t, proc_id):
    x_start = 4 * start_t - 200
    x_end = 4 * end_t - 200

    t.pu()
    t.goto(x_start, -20)
    t.pd()
    t.color("#0f172a", get_process_color(proc_id))
    t.begin_fill()
    t.goto(x_end, -20)
    t.goto(x_end, 20)
    t.goto(x_start, 20)
    t.goto(x_start, -20)
    t.end_fill()

    if (x_end - x_start) >= 16:
        t.pu()
        t.goto((x_start + x_end) / 2, -6)
        t.color("#ffffff")
        t.write(f"P{proc_id}", False, "center", ("Arial", 8, "bold"))

    t.pu()
    t.color("#f8fafc")
    t.goto(x_start, -45)
    t.write(f"{start_t}", False, "center", ("Arial", 8, "bold"))
    t.goto(x_end, -45)
    t.write(f"{end_t}", False, "center", ("Arial", 8, "bold"))


def Special(seq):
    segments = []
    if not seq:
        return segments

    start = 0
    for current in range(1, len(seq)):
        if seq[current] != seq[start]:
            segments.append([seq[start], start, current])
            start = current

    segments.append([seq[start], start, len(seq)])
    return segments


def Respond(segments):
    seen = set()
    first_start = {}
    for proc_id, start_t, _ in segments:
        if proc_id != 0 and proc_id not in seen:
            seen.add(proc_id)
            first_start[proc_id] = start_t

    if not first_start:
        return 0.0
    return sum(first_start.values()) / float(len(first_start))


def Waiting(segments, original_procs):
    finish_time = {}
    for proc_id, _, end_t in segments:
        if proc_id != 0:
            finish_time[proc_id] = end_t

    waits = []
    for proc_id, arrival, burst in original_procs:
        if proc_id in finish_time:
            wt = finish_time[proc_id] - arrival - burst
            waits.append(wt)

    if not waits:
        return 0.0
    return sum(waits) / float(len(waits))


def Turn(segments, original_procs):
    finish_time = {}
    for proc_id, _, end_t in segments:
        if proc_id != 0:
            finish_time[proc_id] = end_t

    tats = []
    for proc_id, arrival, _ in original_procs:
        if proc_id in finish_time:
            tat = finish_time[proc_id] - arrival
            tats.append(tat)

    if not tats:
        return 0.0
    return sum(tats) / float(len(tats))


def SJF_NON2(procs):
    rem = [[p[0], int(p[1]), int(p[2])] for p in procs]
    timepast = 0
    seq = []

    while rem:
        available = [p for p in rem if p[1] <= timepast]
        if available:
            available.sort(key=lambda x: (x[2], x[1], x[0]))
            chosen = available[0]
            rem.remove(chosen)
            for _ in range(chosen[2]):
                seq.append(chosen[0])
                timepast += 1
        else:
            seq.append(0)
            timepast += 1

    return Special(seq)


def SJF(procs):
    rem = [[p[0], int(p[1]), int(p[2])] for p in procs]
    timepast = 0
    seq = []

    while rem:
        available = [p for p in rem if p[1] <= timepast]
        if available:
            available.sort(key=lambda x: (x[2], x[1], x[0]))
            current = available[0]
            seq.append(current[0])
            current[2] -= 1
            timepast += 1
            if current[2] == 0:
                rem.remove(current)
        else:
            seq.append(0)
            timepast += 1

    return Special(seq)


def RR(procs, ts):
    rem = sorted([[p[0], int(p[1]), int(p[2])] for p in procs], key=lambda x: (x[1], x[0]))
    timepast = 0
    seq = []
    ready = []
    idx = 0

    while idx < len(rem) or ready:
        while idx < len(rem) and rem[idx][1] <= timepast:
            ready.append(rem[idx])
            idx += 1

        if not ready:
            seq.append(0)
            timepast += 1
            continue

        proc = ready.pop(0)
        run_slice = min(ts, proc[2])
        for _ in range(run_slice):
            seq.append(proc[0])
            timepast += 1
            proc[2] -= 1
            while idx < len(rem) and rem[idx][1] <= timepast:
                ready.append(rem[idx])
                idx += 1

        if proc[2] > 0:
            ready.append(proc)

    return Special(seq)


def render_metrics(title_lines, segments, original_procs):
    active_segments = [seg for seg in segments if seg[0] != 0]
    for start_t, end_t, pid in [(s[1], s[2], s[0]) for s in active_segments]:
        draw_gantt_block(start_t, end_t, pid)

    rt = Respond(active_segments)
    wt = Waiting(active_segments, original_procs)
    tat = Turn(active_segments, original_procs)
    total_time = max([s[2] for s in active_segments], default=0)

    t.pu()
    t.color("#f8fafc")
    t.goto(0, -165)
    t.write(f"Average Waiting Time : {wt:.2f}", False, "center", ("Arial", 13, "bold"))
    t.goto(0, -190)
    t.write(f"Average Turnaround Time : {tat:.2f}", False, "center", ("Arial", 13, "bold"))
    t.goto(0, -215)
    t.write(f"Average Response Time : {rt:.2f}", False, "center", ("Arial", 13, "bold"))
    t.goto(0, -240)
    t.color("#38bdf8")
    t.write(f"Total Completion Time : {total_time}", False, "center", ("Arial", 12, "bold"))

    y_title = 205
    t.color("#facc15")
    for line in title_lines:
        t.goto(-140, y_title)
        t.write(line, False, "center", ("Arial", 13, "bold", "underline"))
        y_title -= 20


def collect_inputs():
    rows = []
    entries = [
        (proc1En, proc1Arriv, proc1Burs),
        (proc2En, proc2Arriv, proc2Burs),
        (proc3En, proc3Arriv, proc3Burs),
    ]
    if n >= 4 and proc4En is not None:
        entries.append((proc4En, proc4Arriv, proc4Burs))
    if n >= 5 and proc5En is not None:
        entries.append((proc5En, proc5Arriv, proc5Burs))

    for p_en, a_en, b_en in entries:
        pid = int(p_en.get().strip())
        arr = int(a_en.get().strip())
        burst = int(b_en.get().strip())
        if arr < 0 or burst <= 0:
            raise ValueError("Arrival Time must be >= 0 and Burst Time must be > 0.")
        rows.append([pid, arr, burst])

    q_val = 5
    if mode == "RR":
        if QuanEn is None:
            raise ValueError("Time quantum input is not available.")
        q_val = int(QuanEn.get().strip())
        if q_val <= 0:
            raise ValueError("Time quantum must be greater than 0.")

    return rows, q_val


def Simulate_Click():
    global mode
    if mode == "None":
        messagebox.showwarning("Select Algorithm", "Pehle koi aik Scheduling Algorithm select karein.")
        return

    try:
        proc_list, q_val = collect_inputs()
        draw_template()

        if mode == "FCFS":
            ordered = sorted(proc_list, key=lambda x: (x[1], x[0]))
            segs = []
            current_t = 0
            for pid, arr, burst in ordered:
                start_t = max(current_t, arr)
                end_t = start_t + burst
                segs.append([pid, start_t, end_t])
                current_t = end_t
            render_metrics(["FCFS Scheduling"], segs, proc_list)

        elif mode == "SJFN":
            segs = SJF_NON2(proc_list)
            render_metrics(["SJF (Non-preemptive)", "Scheduling"], segs, proc_list)

        elif mode == "SJF":
            segs = SJF(proc_list)
            render_metrics(["SJF (Preemptive)", "Scheduling"], segs, proc_list)

        elif mode == "RR":
            segs = RR(proc_list, q_val)
            render_metrics([f"Round Robin (Q={q_val})"], segs, proc_list)

    except ValueError as ve:
        messagebox.showerror("Invalid Input", str(ve))
    except Exception as ex:
        messagebox.showerror("Simulation Error", f"Masla aaya:\n{ex}")


def destroy_quantum_widgets():
    global TimeQuan, QuanEn
    for w in (TimeQuan, QuanEn):
        if w is not None:
            try:
                w.destroy()
            except Exception:
                pass
    TimeQuan = None
    QuanEn = None


def position_quantum_widgets(algo_x, algo_y):
    if TimeQuan is not None and QuanEn is not None:
        TimeQuan.place(x=algo_x + 18, y=algo_y + 150, width=120, height=24)
        QuanEn.place(x=algo_x + 43, y=algo_y + 178, width=70, height=26)


def FCFS_Click():
    global mode
    mode = "FCFS"
    algo_var.set("FCFS")
    destroy_quantum_widgets()


def SJFN_Click():
    global mode
    mode = "SJFN"
    algo_var.set("SJFN")
    destroy_quantum_widgets()


def SJF_Click():
    global mode
    mode = "SJF"
    algo_var.set("SJF")
    destroy_quantum_widgets()


def RR_Click():
    global mode, QuanEn, TimeQuan
    mode = "RR"
    algo_var.set("RR")
    destroy_quantum_widgets()

    TimeQuan = Label(root, bg=BG_CARD, fg="#facc15", justify="center", text="Time Quantum")
    TimeQuan["font"] = tkFont.Font(family="Segoe UI", size=10, weight="bold")

    QuanEn = Entry(root, borderwidth=1, bg=BG_INPUT, fg="#0f172a", justify="center")
    QuanEn["font"] = tkFont.Font(family="Segoe UI", size=10, weight="bold")
    QuanEn.insert(END, "5")
    schedule_layout()


def create_proc_row(row_num):
    ft_in = tkFont.Font(family="Segoe UI", size=10, weight="bold")
    p_en = Entry(root, borderwidth=1, bg=BG_INPUT, fg="#0f172a", justify="center", font=ft_in)
    a_en = Entry(root, borderwidth=1, bg=BG_INPUT, fg="#0f172a", justify="center", font=ft_in)
    b_en = Entry(root, borderwidth=1, bg=BG_INPUT, fg="#0f172a", justify="center", font=ft_in)
    p_en.insert(END, str(row_num))
    return p_en, a_en, b_en


def Add_Proc():
    global n, proc4En, proc4Arriv, proc4Burs, proc5En, proc5Arriv, proc5Burs
    if n < 5:
        n += 1
        if n == 4 and proc4En is None:
            proc4En, proc4Arriv, proc4Burs = create_proc_row(4)
        elif n == 5 and proc5En is None:
            proc5En, proc5Arriv, proc5Burs = create_proc_row(5)
        schedule_layout()


def Sub_Proc():
    global n, proc4En, proc4Arriv, proc4Burs, proc5En, proc5Arriv, proc5Burs
    if n > 3:
        if n == 5 and proc5En is not None:
            for w in (proc5En, proc5Arriv, proc5Burs):
                w.destroy()
            proc5En = proc5Arriv = proc5Burs = None
            n = 4
        elif n == 4 and proc4En is not None:
            for w in (proc4En, proc4Arriv, proc4Burs):
                w.destroy()
            proc4En = proc4Arriv = proc4Burs = None
            n = 3
        schedule_layout()


def Load_Sample():
    while n < 5:
        Add_Proc()

    sample = [
        ("1", "0", "10"),
        ("2", "2", "5"),
        ("3", "5", "15"),
        ("4", "10", "20"),
        ("5", "5", "5"),
    ]
    widgets = [
        (proc1En, proc1Arriv, proc1Burs),
        (proc2En, proc2Arriv, proc2Burs),
        (proc3En, proc3Arriv, proc3Burs),
        (proc4En, proc4Arriv, proc4Burs),
        (proc5En, proc5Arriv, proc5Burs),
    ]
    for (pid, arr, brst), (p_w, a_w, b_w) in zip(sample, widgets):
        for w, val in ((p_w, pid), (a_w, arr), (b_w, brst)):
            w.delete(0, END)
            w.insert(END, val)


def Clear_Inputs():
    widgets = [
        (proc1En, proc1Arriv, proc1Burs),
        (proc2En, proc2Arriv, proc2Burs),
        (proc3En, proc3Arriv, proc3Burs),
    ]
    if proc4En is not None:
        widgets.append((proc4En, proc4Arriv, proc4Burs))
    if proc5En is not None:
        widgets.append((proc5En, proc5Arriv, proc5Burs))

    for idx, (p_w, a_w, b_w) in enumerate(widgets, start=1):
        p_w.delete(0, END)
        p_w.insert(END, str(idx))
        a_w.delete(0, END)
        b_w.delete(0, END)


def layout_ui(event=None):
    w = max(root.winfo_width(), 900)
    h = max(root.winfo_height(), 600)

    content_w = min(int(w * 0.86), 1160)
    left_x = int((w - content_w) / 2)
    top_y = max(int(h * 0.06), 24)

    header_h = 62
    HeaderFrame.place(x=left_x, y=top_y, width=content_w, height=header_h)
    LabelHead.place(x=15, y=10, width=content_w - 30, height=40)

    mid_y = top_y + header_h + 22
    card_h = 265

    algo_w = int(content_w * 0.30)
    ctrl_w = 46
    input_w = content_w - algo_w - ctrl_w - 28

    algo_x = left_x
    ctrl_x = algo_x + algo_w + 14
    input_x = ctrl_x + ctrl_w + 14

    AlgoCard.place(x=algo_x, y=mid_y, width=algo_w, height=card_h)
    AlgoTitle.place(x=18, y=14, width=algo_w - 36, height=26)

    FCFSRadio.place(x=algo_x + 22, y=mid_y + 48, width=algo_w - 44, height=28)
    SJFNRadio.place(x=algo_x + 22, y=mid_y + 78, width=algo_w - 44, height=28)
    SJFRadio.place(x=algo_x + 22, y=mid_y + 108, width=algo_w - 44, height=28)
    RRRadio.place(x=algo_x + 22, y=mid_y + 138, width=algo_w - 44, height=28)
    position_quantum_widgets(algo_x, mid_y)

    SubBtn.place(x=ctrl_x + 5, y=mid_y + 75, width=36, height=36)
    AddBtn.place(x=ctrl_x + 5, y=mid_y + 125, width=36, height=36)

    InputCard.place(x=input_x, y=mid_y, width=input_w, height=card_h)

    col_gap = 14
    col_w = min(max(int((input_w - col_gap * 4) / 3), 75), 140)
    total_cols_w = col_w * 3 + col_gap * 2
    cols_start_x = input_x + int((input_w - total_cols_w) / 2)

    ProcNum.place(
        x=cols_start_x - input_x,
        y=14,
        width=col_w,
        height=26,
    )
    ArriveTime.place(
        x=cols_start_x - input_x + col_w + col_gap,
        y=14,
        width=col_w,
        height=26,
    )
    BurstTime.place(
        x=cols_start_x - input_x + (col_w + col_gap) * 2,
        y=14,
        width=col_w,
        height=26,
    )

    row_widgets = [
        (proc1En, proc1Arriv, proc1Burs),
        (proc2En, proc2Arriv, proc2Burs),
        (proc3En, proc3Arriv, proc3Burs),
    ]
    if proc4En is not None:
        row_widgets.append((proc4En, proc4Arriv, proc4Burs))
    if proc5En is not None:
        row_widgets.append((proc5En, proc5Arriv, proc5Burs))

    for idx, (p_w, a_w, b_w) in enumerate(row_widgets):
        ry = mid_y + 52 + idx * 38
        p_w.place(x=cols_start_x, y=ry, width=col_w, height=28)
        a_w.place(x=cols_start_x + col_w + col_gap, y=ry, width=col_w, height=28)
        b_w.place(x=cols_start_x + (col_w + col_gap) * 2, y=ry, width=col_w, height=28)

    action_y = mid_y + card_h + 24
    action_h = 78
    ActionCard.place(x=left_x, y=action_y, width=content_w, height=action_h)

    btns = [
        (SimulateBtn, 125),
        (SampleBtn, 135),
        (ClearBtn, 110),
        (HomeBtn, 145),
        (FullScreenBtn, 135),
    ]
    btn_gap = 16
    total_btn_w = sum(bw for _, bw in btns) + btn_gap * (len(btns) - 1)
    bx = left_x + int((content_w - total_btn_w) / 2)
    by = action_y + int((action_h - 36) / 2)

    for btn, bw in btns:
        btn.place(x=bx, y=by, width=bw, height=36)
        bx += bw + btn_gap

    FooterLabel.place(x=left_x, y=action_y + action_h + 14, width=content_w, height=28)


def schedule_layout(event=None):
    global layout_job
    if layout_job is not None:
        try:
            root.after_cancel(layout_job)
        except Exception:
            pass
    layout_job = root.after(15, layout_ui)


root = Tk()
apply_fullscreen_window(root)
root.configure(bg=BG_MAIN)
root.title("Process Scheduling Simulator")
root.resizable(width=True, height=True)
root.bind("<F11>", toggle_fullscreen)
root.bind("<Escape>", exit_fullscreen)
root.bind("<Configure>", schedule_layout)

algo_var = StringVar(value="None")

ft_title = tkFont.Font(family="Segoe UI", size=18, weight="bold")
ft_sec = tkFont.Font(family="Segoe UI", size=11, weight="bold")
ft_ui = tkFont.Font(family="Segoe UI", size=11)
ft_btn = tkFont.Font(family="Segoe UI", size=10, weight="bold")

HeaderFrame = Frame(root, bg=BG_CARD, highlightbackground="#38bdf8", highlightthickness=1)
LabelHead = Label(
    HeaderFrame,
    bg=BG_CARD,
    fg="#38bdf8",
    justify="center",
    text="Process Scheduling Simulator",
    font=ft_title,
)

AlgoCard = Frame(root, bg=BG_CARD, highlightbackground="#334155", highlightthickness=1)
AlgoTitle = Label(AlgoCard, bg=BG_CARD, fg="#facc15", text="Scheduling Algorithm", font=ft_sec, anchor="w")

FCFSRadio = Radiobutton(
    root,
    variable=algo_var,
    value="FCFS",
    bg=BG_CARD,
    fg=FG_TEXT,
    selectcolor="#0f172a",
    activebackground=BG_CARD,
    activeforeground="#38bdf8",
    text="FCFS",
    font=ft_ui,
    anchor="w",
    command=FCFS_Click,
)

SJFNRadio = Radiobutton(
    root,
    variable=algo_var,
    value="SJFN",
    bg=BG_CARD,
    fg=FG_TEXT,
    selectcolor="#0f172a",
    activebackground=BG_CARD,
    activeforeground="#38bdf8",
    text="SJF (Non-preemptive)",
    font=ft_ui,
    anchor="w",
    command=SJFN_Click,
)

SJFRadio = Radiobutton(
    root,
    variable=algo_var,
    value="SJF",
    bg=BG_CARD,
    fg=FG_TEXT,
    selectcolor="#0f172a",
    activebackground=BG_CARD,
    activeforeground="#38bdf8",
    text="SJF (Preemptive)",
    font=ft_ui,
    anchor="w",
    command=SJF_Click,
)

RRRadio = Radiobutton(
    root,
    variable=algo_var,
    value="RR",
    bg=BG_CARD,
    fg=FG_TEXT,
    selectcolor="#0f172a",
    activebackground=BG_CARD,
    activeforeground="#38bdf8",
    text="Round Robin",
    font=ft_ui,
    anchor="w",
    command=RR_Click,
)

AddBtn = Button(
    root,
    borderwidth=1,
    bg="#10b981",
    fg="#ffffff",
    activebackground="#059669",
    activeforeground="#ffffff",
    font=ft_btn,
    justify="center",
    text="+",
    command=Add_Proc,
)

SubBtn = Button(
    root,
    borderwidth=1,
    bg="#f59e0b",
    fg="#0f172a",
    activebackground="#d97706",
    activeforeground="#0f172a",
    font=ft_btn,
    justify="center",
    text="-",
    command=Sub_Proc,
)

InputCard = Frame(root, bg=BG_CARD, highlightbackground="#334155", highlightthickness=1)
ProcNum = Label(InputCard, bg=BG_CARD, fg=ACCENT, justify="center", text="Process#", font=ft_sec)
ArriveTime = Label(InputCard, bg=BG_CARD, fg=ACCENT, justify="center", text="ArriveTime", font=ft_sec)
BurstTime = Label(InputCard, bg=BG_CARD, fg=ACCENT, justify="center", text="BurstTime", font=ft_sec)

proc1En = Entry(root, borderwidth=1, bg=BG_INPUT, fg="#0f172a", justify="center", font=ft_btn)
proc1En.insert(END, "1")
proc1Arriv = Entry(root, borderwidth=1, bg=BG_INPUT, fg="#0f172a", justify="center", font=ft_btn)
proc1Burs = Entry(root, borderwidth=1, bg=BG_INPUT, fg="#0f172a", justify="center", font=ft_btn)

proc2En = Entry(root, borderwidth=1, bg=BG_INPUT, fg="#0f172a", justify="center", font=ft_btn)
proc2En.insert(END, "2")
proc2Arriv = Entry(root, borderwidth=1, bg=BG_INPUT, fg="#0f172a", justify="center", font=ft_btn)
proc2Burs = Entry(root, borderwidth=1, bg=BG_INPUT, fg="#0f172a", justify="center", font=ft_btn)

proc3En = Entry(root, borderwidth=1, bg=BG_INPUT, fg="#0f172a", justify="center", font=ft_btn)
proc3En.insert(END, "3")
proc3Arriv = Entry(root, borderwidth=1, bg=BG_INPUT, fg="#0f172a", justify="center", font=ft_btn)
proc3Burs = Entry(root, borderwidth=1, bg=BG_INPUT, fg="#0f172a", justify="center", font=ft_btn)

proc4En, proc4Arriv, proc4Burs = create_proc_row(4)
proc5En, proc5Arriv, proc5Burs = create_proc_row(5)

ActionCard = Frame(root, bg=BG_CARD, highlightbackground="#334155", highlightthickness=1)

SimulateBtn = Button(
    root,
    borderwidth=1,
    bg="#22c55e",
    fg="#052e16",
    activebackground="#16a34a",
    activeforeground="#ffffff",
    font=ft_btn,
    justify="center",
    text="Simulate",
    command=Simulate_Click,
)

SampleBtn = Button(
    root,
    borderwidth=1,
    bg="#3b82f6",
    fg="#ffffff",
    activebackground="#2563eb",
    activeforeground="#ffffff",
    font=ft_btn,
    justify="center",
    text="Load Sample",
    command=Load_Sample,
)

ClearBtn = Button(
    root,
    borderwidth=1,
    bg="#ef4444",
    fg="#ffffff",
    activebackground="#dc2626",
    activeforeground="#ffffff",
    font=ft_btn,
    justify="center",
    text="Clear",
    command=Clear_Inputs,
)

HomeBtn = Button(
    root,
    borderwidth=1,
    bg="#facc15",
    fg="#0f172a",
    activebackground="#eab308",
    activeforeground="#0f172a",
    font=ft_btn,
    justify="center",
    text="Back to Home",
    command=bring_home_to_front,
)

FullScreenBtn = Button(
    root,
    borderwidth=1,
    bg="#a855f7",
    fg="#ffffff",
    activebackground="#9333ea",
    activeforeground="#ffffff",
    font=ft_btn,
    justify="center",
    text="Full Screen",
    command=toggle_fullscreen,
)

FooterLabel = Label(
    root,
    bg=BG_MAIN,
    fg=FG_MUTED,
    justify="center",
    text="Tip: Click 'Load Sample' for quick testing, 'Back to Home' after simulation, or F11 for full screen.",
    font=ft_ui,
)

layout_ui()
root.mainloop()
#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import math
import time
import platform
import tkinter as tk
from tkinter import ttk, messagebox

class Node:
    def __init__(self, data):
        self.data = data
        self.prev = None
        self.next = None

class DoublyLinkedList:
    def __init__(self, iterable=None):
        self.head = None
        self.tail = None
        self._size = 0
        if iterable:
            for item in iterable:
                self.append(item)
    def __len__(self):
        return self._size
    def is_empty(self):
        return self._size == 0
    def append(self, data):
        node = Node(data)
        if self.is_empty():
            self.head = self.tail = node
        else:
            node.prev = self.tail
            self.tail.next = node
            self.tail = node
        self._size += 1
        return node
    def remove_node(self, node):
        if node is None:
            return
        if node.prev:
            node.prev.next = node.next
        else:
            self.head = node.next
        if node.next:
            node.next.prev = node.prev
        else:
            self.tail = node.prev
        node.prev = node.next = None
        self._size -= 1
    def __iter__(self):
        cur = self.head
        while cur:
            yield cur.data
            cur = cur.next

BOGOTA_OFFSET_HOURS = -5.0

class ClockApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Reloj Analógico - Bogotá (UTC-05:00)")
        self.geometry("520x500")
        self.resizable(False, False)
        self.use_24h = True
        self.alarm_list = DoublyLinkedList()
        self.canvas_size = 330
        self.cx = self.cy = self.canvas_size // 2
        self.radius = self.canvas_size // 2 - 12
        self._build_ui()
        self._tick()
    def _build_ui(self):
        padding = {"padx": 12, "pady": 8}
        header = ttk.Frame(self)
        header.pack(fill="x", **padding)
        ttk.Label(header, text=f"Zona: Bogotá (UTC-05:00)", font=("Segoe UI", 11, "bold")).pack(side="left")
        self.btn_fmt = ttk.Button(header, text="Usar 12h", command=self.toggle_format)
        self.btn_fmt.pack(side="right")
        self.canvas = tk.Canvas(self, width=self.canvas_size, height=self.canvas_size, bg="white", highlightthickness=0)
        self.canvas.pack(pady=4)
        self._draw_clock_face_static()
        self.lbl_time_small = ttk.Label(self, text="", font=("Segoe UI", 14, "bold"))
        self.lbl_time_small.pack()
        self.lbl_date = ttk.Label(self, text="", font=("Segoe UI", 12))
        self.lbl_date.pack(pady=(0,8))
        ttk.Separator(self, orient="horizontal").pack(fill="x", padx=12, pady=8)
        alarm_frame = ttk.LabelFrame(self, text="Alarmas Bogotá (HH:MM 24h)")
        alarm_frame.pack(fill="both", expand=True, padx=12, pady=8)
        row = ttk.Frame(alarm_frame)
        row.pack(fill="x", padx=8, pady=8)
        ttk.Label(row, text="Hora:").pack(side="left")
        self.ent_alarm = ttk.Entry(row, width=8)
        self.ent_alarm.pack(side="left", padx=6)
        ttk.Button(row, text="Agregar", command=self.add_alarm).pack(side="left", padx=6)
        ttk.Button(row, text="Eliminar seleccionada", command=self.remove_selected_alarm).pack(side="left", padx=6)
        self.lst_alarms = tk.Listbox(alarm_frame, height=6)
        self.lst_alarms.pack(fill="both", expand=True, padx=8, pady=(0,8))
        style = ttk.Style(self)
        if platform.system() == "Windows":
            try:
                style.theme_use("vista")
            except Exception:
                pass
    def _now_bogota(self):
        epoch = time.time()
        shifted = epoch + int(BOGOTA_OFFSET_HOURS * 3600)
        return time.gmtime(shifted)
    def toggle_format(self):
        self.use_24h = not self.use_24h
        self.btn_fmt.config(text="Usar 12h" if self.use_24h else "Usar 24h")
    def _tick(self):
        tm = self._now_bogota()
        if self.use_24h:
            txt_time = f"{tm.tm_hour:02d}:{tm.tm_min:02d}:{tm.tm_sec:02d}"
        else:
            hour12 = tm.tm_hour % 12 or 12
            ampm = "AM" if tm.tm_hour < 12 else "PM"
            txt_time = f"{hour12:02d}:{tm.tm_min:02d}:{tm.tm_sec:02d} {ampm}"
        self.lbl_time_small.config(text=txt_time)
        days = ["lun", "mar", "mié", "jue", "vie", "sáb", "dom"]
        months = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]
        self.lbl_date.config(text=f"{days[(tm.tm_wday+6)%7]}, {tm.tm_mday:02d} {months[tm.tm_mon-1]} {tm.tm_year}")
        self._draw_hands(tm)
        self._check_alarms(tm)
        self.after(200, self._tick)
    def add_alarm(self):
        raw = self.ent_alarm.get().strip()
        if not self._valid_hhmm(raw):
            messagebox.showerror("Formato inválido", "Usa HH:MM en 24h (ej. 07:30, 19:45).")
            return
        item = {"time_str": raw, "enabled": True}
        self.alarm_list.append(item)
        self._refresh_alarm_listbox()
        self.ent_alarm.delete(0, tk.END)
    def remove_selected_alarm(self):
        sel = self.lst_alarms.curselection()
        if not sel:
            return
        idx = sel[0]
        node = self._alarm_node_at(idx)
        if node:
            self.alarm_list.remove_node(node)
            self._refresh_alarm_listbox()
    def _alarm_node_at(self, index):
        cur = self.alarm_list.head
        i = 0
        while cur:
            if i == index:
                return cur
            i += 1
            cur = cur.next
        return None
    def _refresh_alarm_listbox(self):
        self.lst_alarms.delete(0, tk.END)
        cur = self.alarm_list.head
        while cur:
            a = cur.data
            flag = "✓" if a["enabled"] else "✗"
            self.lst_alarms.insert(tk.END, f"[{flag}] {a['time_str']}")
            cur = cur.next
    def _valid_hhmm(self, s):
        try:
            hh, mm = s.split(":")
            hh = int(hh); mm = int(mm)
            return 0 <= hh <= 23 and 0 <= mm <= 59
        except Exception:
            return False
    def _check_alarms(self, tm):
        now_hm = f"{tm.tm_hour:02d}:{tm.tm_min:02d}"
        fired = []
        cur = self.alarm_list.head
        while cur:
            a = cur.data
            if a["enabled"] and a["time_str"] == now_hm:
                fired.append(cur)
            cur = cur.next
        for node in fired:
            node.data["enabled"] = False
            self._alarm_notify(node.data["time_str"])
        if fired:
            self._refresh_alarm_listbox()
    def _alarm_notify(self, hm):
        try:
            self.bell()
        except Exception:
            pass
        messagebox.showinfo("¡Alarma Bogotá!", f"Sonó la alarma de las {hm} (Bogotá)")
    def _draw_clock_face_static(self):
        self.canvas.delete("face")
        r = self.radius
        self.canvas.create_oval(self.cx-r, self.cy-r, self.cx+r, self.cy+r, width=2, tags=("face",))
        for i in range(60):
            angle = math.radians(i * 6 - 90)
            inner = r - (14 if i % 5 == 0 else 7)
            x0 = self.cx + inner * math.cos(angle)
            y0 = self.cy + inner * math.sin(angle)
            x1 = self.cx + (r - 2) * math.cos(angle)
            y1 = self.cy + (r - 2) * math.sin(angle)
            w = 2 if i % 5 == 0 else 1
            self.canvas.create_line(x0, y0, x1, y1, width=w, tags=("face",))
        for h in range(1, 13):
            angle = math.radians(h * 30 - 90)
            rx = self.cx + (r - 34) * math.cos(angle)
            ry = self.cy + (r - 34) * math.sin(angle)
            self.canvas.create_text(rx, ry, text=str(h), font=("Segoe UI", 12, "bold"), tags=("face",))
    def _draw_hands(self, tm):
        self.canvas.delete("hands")
        r = self.radius
        sec = tm.tm_sec
        minute = tm.tm_min + sec/60.0
        hour = (tm.tm_hour % 12) + minute/60.0
        ang_s = math.radians(sec * 6 - 90)
        ang_m = math.radians(minute * 6 - 90)
        ang_h = math.radians(hour * 30 - 90)
        len_s = r - 22
        len_m = r - 34
        len_h = r - 60
        xs = self.cx + len_s * math.cos(ang_s)
        ys = self.cy + len_s * math.sin(ang_s)
        xm = self.cx + len_m * math.cos(ang_m)
        ym = self.cy + len_m * math.sin(ang_m)
        xh = self.cx + len_h * math.cos(ang_h)
        yh = self.cy + len_h * math.sin(ang_h)
        self.canvas.create_line(self.cx, self.cy, xh, yh, width=5, capstyle=tk.ROUND, tags=("hands",))
        self.canvas.create_line(self.cx, self.cy, xm, ym, width=3, capstyle=tk.ROUND, tags=("hands",))
        self.canvas.create_line(self.cx, self.cy, xs, ys, width=1, capstyle=tk.ROUND, tags=("hands",))
        self.canvas.create_oval(self.cx-4, self.cy-4, self.cx+4, self.cy+4, fill="black", outline="", tags=("hands",))

def main():
    app = ClockApp()
    app.mainloop()

if __name__ == "__main__":
    main()

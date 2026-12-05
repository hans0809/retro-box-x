"""Send Wi-Fi settings over the board's USB serial connection."""

import threading
import time
import webbrowser
import tkinter as tk
from tkinter import messagebox, ttk

import serial
from serial.tools import list_ports


def configure(port_name, command):
    with serial.Serial(port=None, baudrate=115200, timeout=0.25, write_timeout=3) as port:
        port.dtr = port.rts = False
        port.port = port_name
        port.open()
        port.reset_input_buffer()

        def request(payload, expected):
            port.write(b"\nWIFI " + payload + b"\n")
            deadline = time.monotonic() + 10
            while time.monotonic() < deadline:
                line = port.readline().strip()
                if line == expected:
                    return
                if line == b"@WIFI OPEN_MANAGER":
                    raise RuntimeError("请先在哈基米机上打开「SD 卡管理」或「设置 → Wi-Fi」。")
                if line.startswith(b"@WIFI ERROR "):
                    raise RuntimeError("设备保存失败：" + line[12:].decode("ascii", errors="replace"))
            raise TimeoutError("设备没有回应，请检查串口及 USB 线。")

        port.write(b"\nhakimi:home\nhakimi:sdmanager\n")
        request(b"PING", b"@WIFI READY")
        request(command, b"@WIFI SAVED")


def main():
    root = tk.Tk()
    root.title("哈基米机 · Wi-Fi 配置")
    root.resizable(False, False)
    form = ttk.Frame(root, padding=18)
    form.grid(sticky="nsew")
    form.columnconfigure(1, weight=1)
    ttk.Label(form, text="在设备上打开「SD 卡管理」，通过 USB 保存 Wi-Fi。").grid(
        row=0, columnspan=2, sticky="w", pady=(0, 12))

    port = tk.StringVar(value="COM10")
    ssid = tk.StringVar()
    password = tk.StringVar()
    status = tk.StringVar(value="请选择支持 2.4 GHz 的家庭 Wi-Fi。")
    ttk.Label(form, text="串口").grid(row=1, column=0, sticky="w")
    ports = ttk.Combobox(form, textvariable=port, width=29)
    ports.configure(postcommand=lambda: ports.configure(values=[p.device for p in list_ports.comports()]))
    ports.grid(row=1, column=1, sticky="ew", pady=3)
    ttk.Label(form, text="Wi-Fi 名称").grid(row=2, column=0, sticky="w")
    ttk.Entry(form, textvariable=ssid).grid(row=2, column=1, sticky="ew", pady=3)
    ttk.Label(form, text="Wi-Fi 密码").grid(row=3, column=0, sticky="w")
    ttk.Entry(form, textvariable=password, show="•").grid(row=3, column=1, sticky="ew", pady=3)
    ttk.Label(form, textvariable=status, wraplength=380).grid(
        row=5, columnspan=2, sticky="w", pady=(10, 0))

    def finished(error):
        root.protocol("WM_DELETE_WINDOW", root.destroy)
        save.state(["!disabled"])
        forget.state(["!disabled"])
        if error:
            status.set(error)
        else:
            status.set("设置已保存。连接成功后，设备屏幕会显示 IP 和网页访问码。")

    def start(command):
        device = port.get().strip()
        if not device:
            status.set("请先选择串口。")
            return
        save.state(["disabled"])
        forget.state(["disabled"])
        status.set("正在通过 USB 配置设备…")
        root.protocol("WM_DELETE_WINDOW", lambda: status.set("请等待配置操作完成。"))

        def worker():
            error = None
            try:
                configure(device, command)
            except (OSError, RuntimeError, ValueError) as exc:
                error = str(exc)
            root.after(0, finished, error)

        threading.Thread(target=worker, daemon=True).start()

    def save_network():
        name = ssid.get().encode("utf-8")
        key = password.get().encode("utf-8")
        if (not 1 <= len(name) <= 32 or not 8 <= len(key) <= 64
                or any(value < 32 or value == 127 for value in name + key)):
            status.set("请检查 Wi-Fi 名称和密码的长度。")
            return
        if len(key) == 64 and any(value not in b"0123456789abcdefABCDEF" for value in key):
            status.set("64 字节密码必须是十六进制密钥。")
            return
        password.set("")
        start(f"SET {name.hex()} {key.hex()}".encode("ascii"))

    def forget_network():
        if messagebox.askyesno("忘记 Wi-Fi", "清除设备已保存的 Wi-Fi？", parent=root):
            start(b"FORGET")

    def open_page():
        try:
            with serial.Serial(port=None, baudrate=115200, timeout=0.25, write_timeout=3) as link:
                link.dtr = link.rts = False
                link.port = port.get().strip()
                link.open()
                link.reset_input_buffer()
                link.write(b"\nWIFI INFO\n")
                deadline = time.monotonic() + 5
                while time.monotonic() < deadline:
                    reply = link.readline().strip().decode("ascii", errors="replace")
                    if reply.startswith("@WIFI WEB "):
                        from ipaddress import IPv4Address
                        fields = reply.split()
                        address = IPv4Address(fields[2])
                        code = fields[3]
                        if len(code) != 6 or not code.isdecimal():
                            raise ValueError("设备访问码格式无效，请确认固件已更新。")
                        webbrowser.open(f"http://{address}/#{code}")
                        status.set("网页已打开，访问码已自动带入。")
                        return
                    if reply in ("@WIFI OPEN_MANAGER", "@WIFI NOT_READY"):
                        break
            status.set("请打开设备的「SD 卡管理」，等待屏幕显示 IP。")
        except (OSError, ValueError) as error:
            status.set(str(error))

    buttons = ttk.Frame(form)
    buttons.grid(row=4, columnspan=2, sticky="w", pady=(9, 0))
    save = ttk.Button(buttons, text="保存并连接", command=save_network)
    save.pack(side="left", padx=(0, 7))
    forget = ttk.Button(buttons, text="忘记 Wi-Fi", command=forget_network)
    forget.pack(side="left")
    ttk.Button(buttons, text="打开管理网页", command=open_page).pack(side="left", padx=(7, 0))
    root.mainloop()


if __name__ == "__main__":
    main()

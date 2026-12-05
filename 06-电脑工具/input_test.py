"""V06 input monitor; serial commands are handled by the device UI task."""
import re
import tkinter as tk
from tkinter import ttk, messagebox
import serial
from serial.tools import list_ports

root = tk.Tk()
root.title('哈基米 V06 输入测试')
root.geometry('760x520')
connection = None
buffer = bytearray()
port = tk.StringVar()
axes = tk.StringVar(value='连接后显示 GPIO21 / GPIO20 原始值')
status = tk.StringVar(value='先烧入 V06 固件，再连接。连接会进入输入测试并停止当前游戏。')
ix, iy = tk.BooleanVar(), tk.BooleanVar()
ports = [p.device for p in list_ports.comports()]
port.set('COM10' if 'COM10' in ports else (ports[0] if ports else ''))
bar = ttk.Frame(root, padding=12)
bar.pack(fill='x')
ttk.Combobox(bar, textvariable=port, values=ports, width=14).pack(side='left')

def send(command):
    if not connection:
        return
    try:
        connection.write(('\n'+command+'\n').encode('ascii'))
    except serial.SerialException as exc:
        status.set(str(exc))

def connect():
    global connection
    if connection:
        return
    try:
        connection = serial.Serial(port=None, baudrate=115200, timeout=0, write_timeout=1)
        connection.dtr = connection.rts = False
        connection.port = port.get()
        connection.open()
        send('hakimi:input')
        status.set('依次按 SW1～SW8 和摇杆，最后测试两个键同时按下及逐个松开。')
    except (serial.SerialException, ValueError) as exc:
        if connection:
            connection.close()
        connection = None
        messagebox.showerror('串口连接失败', str(exc))

ttk.Button(bar, text='连接 / 打开测试', command=connect).pack(side='left', padx=10)
ttk.Label(root, textvariable=axes, padding=12).pack(fill='x')
grid = ttk.Frame(root, padding=12)
grid.pack(fill='x')
names = ['SW1','SW2','SW3','SW4','SW5','SW6','SW7','SW8','JOY']
pins = [50,49,5,28,29,30,31,26,4]
labels = []
for i in range(9):
    label = tk.Label(grid, text=f'{names[i]} GPIO{pins[i]} 未收到', bg='#eeeeee', height=2, width=28)
    label.grid(row=i//3, column=i%3, padx=3, pady=3)
    labels.append(label)
controls = ttk.Frame(root, padding=12)
controls.pack(fill='x')

def calibrate():
    if connection and messagebox.askokcancel('中心校准', '请松开摇杆并保持不动，然后确定。校准值将保存在设备中。'):
        send('hakimi:input calibrate')

ttk.Button(controls, text='松开摇杆后校准中心', command=calibrate).pack(side='left')
ttk.Checkbutton(controls, text='X 反转', variable=ix).pack(side='left', padx=8)
ttk.Checkbutton(controls, text='Y 反转', variable=iy).pack(side='left')
ttk.Button(controls, text='保存反转', command=lambda: send(f'hakimi:input invert {int(ix.get())} {int(iy.get())}')).pack(side='left', padx=8)
ttk.Label(root, textvariable=status, wraplength=730, padding=12).pack(fill='x')
log = tk.Text(root, height=7)
log.pack(fill='both', expand=True, padx=12, pady=8)
pattern = re.compile(r'ADC X=(\d+) Y=(\d+) center=(\d+),(\d+) axis=(-?\d+),(-?\d+) buttons=0x([0-9a-f]+)')

def poll():
    if connection:
        try:
            buffer.extend(connection.read(connection.in_waiting or 1))
            while b'\n' in buffer:
                line, _, rest = buffer.partition(b'\n')
                buffer[:] = rest
                text = line.decode('utf-8', errors='replace').strip()
                if 'input_test' not in text:
                    continue
                match = pattern.search(text)
                if match:
                    x,y,cx,cy,ax,ay,buttons = match.groups()
                    axes.set(f'X GPIO21: {x}   Y GPIO20: {y}   中心: {cx}/{cy}   方向轴: {ax}/{ay}')
                    bits = int(buttons,16)
                    for i,label in enumerate(labels):
                        down = bool(bits & (1<<i))
                        label.config(text=f'{names[i]} GPIO{pins[i]} '+('按下' if down else '释放'), bg='#f4a990' if down else '#eeeeee')
                else:
                    log.insert('end', text+'\n')
                    log.see('end')
                    if int(log.index('end-1c').split('.')[0]) > 200:
                        log.delete('1.0','50.0')
                    if 'CALIBRATE=' in text or 'INVERT=' in text:
                        status.set(text)
                saved = re.search(r'INVERT_(?:SAVED|STATE) X=(\d) Y=(\d)',text)
                if saved:
                    ix.set(saved[1]=='1'); iy.set(saved[2]=='1')
            if len(buffer)>8192:
                buffer.clear()
        except serial.SerialException as exc:
            status.set(str(exc))
    root.after(40,poll)

def close():
    if connection:
        send('hakimi:home')
        connection.close()
    root.destroy()

root.protocol('WM_DELETE_WINDOW',close)
root.after(40,poll)
root.mainloop()

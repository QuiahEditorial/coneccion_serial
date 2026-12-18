import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import threading
import serial
import serial.tools.list_ports

# ========================================================================================
# Ventana principal
# ========================================================================================
root = tk.Tk()
root.title("Generador de funciones")
root.geometry("650x525")
root.minsize(650, 625)
root.configure(bg="#333333")

# ========================================================================================
# Icono de aplicación
# ========================================================================================
try:
    root.iconbitmap("Quiah.ico")  # iconbitmap es el método adecuado para archivos .ico
except Exception:
    pass

# ========================================================================================
# Variables globales
# ========================================================================================
ser = None
grabando = False

# ========================================================================================
# Funciones de conexión serial
# ========================================================================================
def leer_serial():
    """Hilo secundario para escuchar datos entrantes del ESP32."""
    global ser
    while ser and ser.is_open:
        try:
            if ser.in_waiting > 0:
                linea = ser.readline().decode("utf-8", errors="ignore").strip()
                if linea:
                    print(f"ESP32: {linea}")  # Aquí procesarás los datos recibidos
        except Exception:
            break

def list_ports():
    puertos = [p.device for p in serial.tools.list_ports.comports()]
    combo_puertos["values"] = puertos
    if puertos:
        combo_puertos.current(0)
    else:
        combo_puertos.set("Conecte ESP32")

def conectar():
    global ser
    puerto = combo_puertos.get()
    
    # Validar que se haya seleccionado un puerto real y no el mensaje por defecto
    if not puerto or puerto == "Conecte ESP32":
        messagebox.showwarning("Aviso", "Selecciona un puerto válido.")
        return
        
    try:
        ser = serial.Serial(puerto, 115200, timeout=1)
        ser.dtr = True
        ser.rts = True
        ser.reset_input_buffer()
        
        lbl_estado.config(
            text=f" 📡 Conectado a {puerto}",
            foreground="green",
            font=("Arial", 11, "bold")
        )
        btn_conectar.config(state="disabled")
        btn_desconectar.config(state="normal")
        
        threading.Thread(target=leer_serial, daemon=True).start()
        
    except Exception as e:
        messagebox.showerror("Error", f"No se pudo conectar:\n{e}")

def desconectar():
    global ser, grabando
    if ser and ser.is_open:
        try:
            ser.write(b"STOP\n")
            ser.write(b"LED:OFF\n")
        except Exception:
            pass
        ser.close()
        
    ser = None
    grabando = False
    
    lbl_estado.config(
        text=" 🛸 Desconectado",
        foreground="red",
        font=("Arial", 11, "bold")
    )
    btn_conectar.config(state="normal")
    btn_desconectar.config(state="disabled")

# ========================================================================================
# Layout y Widgets
# ========================================================================================
frame_puertos = ttk.LabelFrame(root, text="Puerto Serial")
frame_puertos.pack(fill="x", padx=5, pady=5)

combo_puertos = ttk.Combobox(frame_puertos, state="readonly", width=25)
combo_puertos.pack(side="left", padx=4, pady=4)

ttk.Button(frame_puertos, text="⟳", width=5, command=list_ports).pack(side="left", padx=4)

btn_conectar = ttk.Button(frame_puertos, text="Conectar", command=conectar)
btn_conectar.pack(side="left", padx=4)

btn_desconectar = ttk.Button(frame_puertos, text="Desconectar", command=desconectar, state="disabled")
btn_desconectar.pack(side="left", padx=4)

lbl_estado = ttk.Label(
    frame_puertos,
    text=" 🛸 Desconectado",
    font=("Arial", 11, "bold"),
    foreground="red"
)
lbl_estado.pack(side="right", padx=4)

# ========================================================================================
# Ejecución de aplicación
# ========================================================================================
list_ports()
root.mainloop()

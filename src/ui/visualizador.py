#Ventana para contrastar la demanda real, programada y prevista.
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

from src.data.data import ErrorDatos
from src.data.demanda import GRANULARIDADES, agregar, cargar_demanda
from src.models.persistencia import cargar_modelo
from src.models.prevision import prever

CARPETA_MODELOS = Path("modelos_guardados")
COLORES = {"Real": "#1f77b4", "Programada": "#ff7f0e", "Prevista": "#2ca02c"}


class Grafica(ttk.LabelFrame):
    #Una gráfica con su propio selector de granularidad temporal.
    def __init__(self, padre, titulo, nombres):
        super().__init__(padre, text=titulo, padding=4)
        self.nombres = nombres
        self.series = {}
        barra = ttk.Frame(self)
        barra.pack(fill="x")
        ttk.Label(barra, text="Granularidad:").pack(side="left")
        self.granularidad = ttk.Combobox(
            barra, values=list(GRANULARIDADES), state="readonly", width=16)
        self.granularidad.set("1 hora")
        self.granularidad.pack(side="left", padx=4)
        self.granularidad.bind("<<ComboboxSelected>>", lambda _: self.dibujar())
        self.figura = Figure(figsize=(5, 2.6), dpi=90, layout="constrained")
        self.ejes = self.figura.add_subplot()
        self.lienzo = FigureCanvasTkAgg(self.figura, master=self)
        self.lienzo.get_tk_widget().pack(fill="both", expand=True)
        self.dibujar()

    def actualizar(self, series):
        self.series = series
        self.dibujar()

    def dibujar(self):
        regla = GRANULARIDADES[self.granularidad.get()]
        self.ejes.clear()
        for nombre in self.nombres:
            if nombre in self.series:
                datos = agregar(self.series[nombre], regla)
                self.ejes.plot(datos.index, datos.to_numpy(), label=nombre,
                               color=COLORES[nombre], linewidth=1)
        if self.ejes.lines:
            self.ejes.legend(loc="upper right", fontsize=8)
        else:
            self.ejes.text(0.5, 0.5, "Sin datos", ha="center", va="center",
                           transform=self.ejes.transAxes, color="gray")
        self.ejes.set_ylabel("Demanda (MW)")
        self.ejes.tick_params(axis="x", labelrotation=20, labelsize=8)
        self.ejes.grid(alpha=0.3)
        self.lienzo.draw_idle()


class Visualizador(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Contraste de demanda eléctrica")
        self.geometry("1150x760")
        self.demanda = None
        self.prevista = None
        self.modelo = None
        self.rutas_modelos = {}
        self._crear_controles()
        self._crear_graficas()
        self._buscar_modelos()
        self.estado.set("1. Cargue un CSV con la demanda real y programada.")

    def _crear_controles(self):
        marco = ttk.Frame(self, padding=6)
        marco.pack(fill="x")
        ttk.Button(marco, text="1. Cargar CSV de demanda",
                   command=self.cargar_csv).pack(side="left")
        ttk.Label(marco, text="   2. Modelo:").pack(side="left")
        self.selector = ttk.Combobox(marco, state="readonly", width=28)
        self.selector.pack(side="left", padx=4)
        self.selector.bind("<<ComboboxSelected>>", lambda _: self.elegir_modelo())
        ttk.Button(marco, text="Examinar...",
                   command=self.examinar_modelo).pack(side="left")
        self.boton_prever = ttk.Button(
            marco, text="3. Generar previsión", state="disabled",
            command=self.generar_prevision)
        self.boton_prever.pack(side="left", padx=10)
        self.estado = tk.StringVar()
        ttk.Label(self, textvariable=self.estado, relief="sunken",
                  anchor="w", padding=4).pack(side="bottom", fill="x")

    def _crear_graficas(self):
        rejilla = ttk.Frame(self)
        rejilla.pack(fill="both", expand=True)
        definicion = [("Demanda real", ["Real"]),
                      ("Demanda programada", ["Programada"]),
                      ("Demanda prevista", ["Prevista"]),
                      ("Las tres curvas", ["Real", "Programada", "Prevista"])]
        self.graficas = []
        for i, (titulo, nombres) in enumerate(definicion):
            grafica = Grafica(rejilla, titulo, nombres)
            grafica.grid(row=i // 2, column=i % 2, sticky="nsew", padx=3, pady=3)
            self.graficas.append(grafica)
        for k in range(2):
            rejilla.columnconfigure(k, weight=1)
            rejilla.rowconfigure(k, weight=1)

    def _buscar_modelos(self):
        for ruta in sorted(CARPETA_MODELOS.glob("*")):
            if ruta.suffix in (".pkl", ".joblib"):
                self.rutas_modelos[ruta.name] = ruta
        self.selector["values"] = list(self.rutas_modelos)

    def _refrescar(self):
        series = {}
        if self.demanda is not None:
            series["Real"] = self.demanda["Real"]
            series["Programada"] = self.demanda["Programada"]
        if self.prevista is not None:
            series["Prevista"] = self.prevista
        for grafica in self.graficas:
            grafica.actualizar(series)

    def _actualizar_boton(self):
        listo = self.demanda is not None and self.modelo is not None
        self.boton_prever.config(state="normal" if listo else "disabled")

    def cargar_csv(self):
        ruta = filedialog.askopenfilename(
            title="Datos de demanda", filetypes=[("CSV", "*.csv")])
        if not ruta:
            return
        try:
            self.demanda = cargar_demanda(ruta)
        except ErrorDatos as error:
            messagebox.showerror("No se pudo cargar el archivo", str(error))
            self.estado.set(f"Error: {error}")
            return
        self.prevista = None
        self._refrescar()
        faltan = int(self.demanda["Real"].isna().sum())
        self.estado.set(
            f"Cargados {len(self.demanda)} pasos temporales "
            f"({faltan} sin dato real). 2. Elija un modelo.")
        self._actualizar_boton()

    def elegir_modelo(self):
        self._abrir_modelo(self.rutas_modelos[self.selector.get()])

    def examinar_modelo(self):
        ruta = filedialog.askopenfilename(
            title="Modelo guardado",
            filetypes=[("Modelos", "*.joblib *.pkl")])
        if ruta:
            ruta = Path(ruta)
            self.rutas_modelos[ruta.name] = ruta
            self.selector["values"] = list(self.rutas_modelos)
            self.selector.set(ruta.name)
            self._abrir_modelo(ruta)

    def _abrir_modelo(self, ruta):
        try:
            self.modelo = cargar_modelo(ruta)
        except ErrorDatos as error:
            self.modelo = None
            messagebox.showerror("No se pudo cargar el modelo", str(error))
            self.estado.set(f"Error: {error}")
        else:
            self.estado.set(
                f"Modelo {self.modelo['algoritmo']} "
                f"({self.modelo['horizonte']} plazo) listo.")
        self._actualizar_boton()

    def generar_prevision(self):
        try:
            self.prevista = prever(self.modelo, self.demanda["Real"])
        except ErrorDatos as error:
            messagebox.showerror("No se pudo generar la previsión", str(error))
            self.estado.set(f"Error: {error}")
            return
        self._refrescar()
        self.estado.set(
            f"Previsión generada desde {self.prevista.index[0]:%d/%m/%Y} "
            f"hasta {self.prevista.index[-1]:%d/%m/%Y}.")
        messagebox.showinfo("Previsión generada", self.estado.get())


def ejecutar():
    Visualizador().mainloop()

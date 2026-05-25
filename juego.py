import tkinter as tk
from tkinter import ttk, messagebox
import heapq
import copy


# Matriz objetivo final (GOL)
OBJETIVO = [
    [0, 1, 2],
    [3, 4, 5],
    [6, 7, 8]
]

# Matriz inicial por defecto
INICIAL = [
    [8, 0, 6],
    [5, 4, 7],
    [2, 3, 1]
]

def es_solucionable(matriz):
    arr = []
    for fila in matriz:
        for val in fila:
            if val != 0:
                arr.append(val)
    
    inversiones = 0
    for i in range(len(arr)):
        for j in range(i + 1, len(arr)):
            if arr[i] > arr[j]:
                inversiones += 1
                

    return inversiones % 2 == 0

def buscar_posicion(matriz, elemento):
    for fila in range(3):
        for columna in range(3):
            if matriz[fila][columna] == elemento:
                return fila, columna
    return None

def calcular_manhattan(matriz_actual):
 
    distancia_total = 0
    for numero in range(0, 9):
        fila_actual, col_actual = buscar_posicion(matriz_actual, numero)
        fila_objetivo, col_objetivo = buscar_posicion(OBJETIVO, numero)
        distancia = abs(fila_actual - fila_objetivo) + abs(col_actual - col_objetivo)
        distancia_total += distancia
    return distancia_total

def calcular_desglose_h(matriz_actual):
    desglose = {}
    total_h = 0
    for n in range(0, 9): 
        fa, ca = buscar_posicion(matriz_actual, n)
        fo, co = buscar_posicion(OBJETIVO, n)
        d = abs(fa - fo) + abs(ca - co)
        desglose[n] = d
        total_h += d
    return desglose, total_h




def obtener_movimientos_posibles(matriz):
    """Identifica hacia dónde se puede mover el hueco vacío (0)"""
    fila_vacia, col_vacia = buscar_posicion(matriz, 0)
    movimientos = []
    
    # Arriba
    if fila_vacia > 0: movimientos.append((fila_vacia - 1, col_vacia))
    # Abajo
    if fila_vacia < 2: movimientos.append((fila_vacia + 1, col_vacia))
    # Izquierda
    if col_vacia > 0: movimientos.append((fila_vacia, col_vacia - 1))
    # Derecha
    if col_vacia < 2: movimientos.append((fila_vacia, col_vacia + 1))
        
    return movimientos

def mover(matriz, fila_origen, col_origen):
    
    nueva_matriz = copy.deepcopy(matriz)
    fila_vacia, col_vacia = buscar_posicion(nueva_matriz, 0)
    
    # Intercambiamos los valores
    pieza = nueva_matriz[fila_origen][col_origen]
    nueva_matriz[fila_vacia][col_vacia] = pieza
    nueva_matriz[fila_origen][col_origen] = 0
    
    return nueva_matriz



class Estado:
    """Clase que representa una posible jugada del tablero en el árbol de búsqueda"""
    def __init__(self, matriz, g, padre=None, pieza_movida=0):
        self.matriz = matriz
        self.padre = padre
        self.pieza_movida = pieza_movida
        
        # G: Costo real (movimientos desde el inicio)
        self.g = g
        
        # H: Distancia Manhattan total (incluyendo 0)
        self.h = calcular_manhattan(matriz)
        
        # Fórmula de PESO siempre positivo y sin decimales: 
        # (G * 10) + (H * 10) + Número de Pieza
        self.peso = (self.g * 10) + (self.h * 10) + self.pieza_movida
        
    def __lt__(self, otro):
        """Define qué Estado es 'menor' o 'mejor' para que heapq lo ordene."""
        return self.peso < otro.peso




def resolver_puzzle(matriz_inicio):

    estado_raiz = Estado(matriz_inicio, g=0, padre=None, pieza_movida=0)
    lista_abierta = []
    heapq.heappush(lista_abierta, estado_raiz)
    
    lista_cerrada = set()
    estados_evaluados = 0
    
    while lista_abierta:
        estado_actual = heapq.heappop(lista_abierta)
        estados_evaluados += 1
        
        tupla_matriz = tuple(tuple(fila) for fila in estado_actual.matriz)
        
 
        if estado_actual.matriz == OBJETIVO:
            print(f"¡PUZZLE RESUELTO! Revisamos {estados_evaluados} estados posibles.")
            camino = []
            while estado_actual:
                camino.append(estado_actual)
                estado_actual = estado_actual.padre
            return camino[::-1] 
            
        lista_cerrada.add(tupla_matriz)
        
 

        movimientos = obtener_movimientos_posibles(estado_actual.matriz)
        for f, c in movimientos:
            nuevo_tablero = mover(estado_actual.matriz, f, c)
            numero_movido = estado_actual.matriz[f][c]
            tupla_nuevo = tuple(tuple(fila) for fila in nuevo_tablero)
            
            if tupla_nuevo not in lista_cerrada:
                nuevo_estado = Estado(nuevo_tablero, g=estado_actual.g + 1, padre=estado_actual, pieza_movida=numero_movido)
                heapq.heappush(lista_abierta, nuevo_estado)
                
    print("No se encontró solución.")
    return None




class PuzzleGUI:
    def __init__(self, root, matriz_inicial):
        self.root = root
        self.root.title("8-Puzzle - Análisis Paso a Paso")
        self.root.geometry("1100x750")
        self.root.configure(bg="#2C3E50")
        
        self.camino_ganador = resolver_puzzle(matriz_inicial)
        if not self.camino_ganador:
            messagebox.showerror("Error", "Este puzzle no tiene solución.")
            self.root.destroy()
            return
            
        self.paso_actual = 0
        self.botones_cuadricula = []
        
        self.crear_interfaz()
        self.actualizar_tablero()

    def crear_interfaz(self):
        frame_izq = tk.Frame(self.root, bg="#2C3E50")
        frame_izq.pack(side=tk.LEFT, padx=30, pady=20, fill=tk.Y)
        
        tk.Label(frame_izq, text="Tablero Actual", font=("Helvetica", 18, "bold"), bg="#2C3E50", fg="white").pack(pady=(0, 20))
        
        tablero_frame = tk.Frame(frame_izq, bg="#34495E", bd=5, relief="ridge")
        tablero_frame.pack()
        
        for i in range(3):
            fila_botones = []
            for j in range(3):
                btn = tk.Label(tablero_frame, text="", font=("Helvetica", 32, "bold"), width=3, height=1, borderwidth=2, relief="raised")
                btn.grid(row=i, column=j, padx=5, pady=5)
                fila_botones.append(btn)
            self.botones_cuadricula.append(fila_botones)
            
        # Controles
        controles_frame = tk.Frame(frame_izq, bg="#2C3E50")
        controles_frame.pack(pady=30)
        
        self.lbl_paso = tk.Label(controles_frame, text="Paso: 0", font=("Helvetica", 16, "bold"), bg="#2C3E50", fg="#F1C40F")
        self.lbl_paso.pack(pady=2)
        
        self.lbl_mov = tk.Label(controles_frame, text="Jugada Anterior: Inicio", font=("Helvetica", 12), bg="#2C3E50", fg="#BDC3C7")
        self.lbl_mov.pack(pady=(0, 10))
        
        self.lbl_f = tk.Label(controles_frame, text="PESO Actual = 0", font=("Helvetica", 16, "bold"), bg="#2C3E50", fg="#F1C40F")
        self.lbl_f.pack(pady=5)
        
        self.btn_ant = tk.Button(controles_frame, text="⬅ Iteración Anterior", font=("Helvetica", 12, "bold"), command=self.paso_anterior)
        self.btn_ant.pack(pady=5, fill=tk.X)
        
        self.btn_sig = tk.Button(controles_frame, text="Siguiente Iteración ➡", font=("Helvetica", 12, "bold"), bg="#3498DB", fg="white", command=self.paso_siguiente)
        self.btn_sig.pack(pady=5, fill=tk.X)
        
        # Botón para reiniciar desde cero
        self.btn_reiniciar = tk.Button(frame_izq, text="🔄 Empezar de Nuevo", font=("Helvetica", 12, "bold"), bg="#E74C3C", fg="white", activebackground="#C0392B", activeforeground="white", command=self.reiniciar_todo, cursor="hand2")
        self.btn_reiniciar.pack(pady=10, fill=tk.X)

        # Tablero Objetivo (GOL) - Tamaño más pequeño en la esquina inferior izquierda
        frame_obj_container = tk.Frame(frame_izq, bg="#2C3E50")
        frame_obj_container.pack(pady=10)
        
        tk.Label(frame_obj_container, text="🎯 GOL - TARGET", font=("Helvetica", 12, "bold"), bg="#2C3E50", fg="#2ECC71").pack(pady=(0, 5))
        
        tablero_obj_frame = tk.Frame(frame_obj_container, bg="#34495E", bd=3, relief="ridge")
        tablero_obj_frame.pack()
        
        for i in range(3):
            for j in range(3):
                num = OBJETIVO[i][j]
                if num == 0:
                    lbl = tk.Label(tablero_obj_frame, text="", font=("Helvetica", 16, "bold"), width=3, height=1, bg="#E67E22", fg="white", relief="sunken")
                else:
                    lbl = tk.Label(tablero_obj_frame, text=str(num), font=("Helvetica", 16, "bold"), width=3, height=1, bg="white", fg="black", relief="raised")
                lbl.grid(row=i, column=j, padx=2, pady=2)

        # Frame derecho para las tablas
        frame_der = tk.Frame(self.root, bg="#2C3E50")
        frame_der.pack(side=tk.RIGHT, padx=30, pady=20, fill=tk.BOTH, expand=True)
        
        # 1. Tabla de Análisis Individual
        tk.Label(frame_der, text="MATRIZ AUXILIAR", font=("Helvetica", 14, "bold"), bg="#2C3E50", fg="white").pack()
        cols_h = ("ELEMENTO", "CALCULO", "X", "Y", "JUGADA (G)", "DIST. (H)", "PESO (S)")
        self.tabla_h = ttk.Treeview(frame_der, columns=cols_h, show="headings", height=8)
        for col in cols_h:
            self.tabla_h.heading(col, text=col)
            self.tabla_h.column(col, anchor=tk.CENTER, width=90)
        self.tabla_h.pack(pady=(0, 20), fill=tk.X)
        self.tabla_h.tag_configure("adyacente", background="#A2D9CE")
        
        # 2. Tabla de G y Movimientos (Opciones)
        tk.Label(frame_der, text="OPCIONES DE MOVIMIENTO", font=("Helvetica", 14, "bold"), bg="#2C3E50", fg="white").pack()
        
        # Leyenda de colores para más claridad
        legend_frame = tk.Frame(frame_der, bg="#2C3E50")
        legend_frame.pack(pady=(0, 5))
        tk.Label(legend_frame, text="🟢 Jugada Elegida", bg="#2C3E50", fg="#2ECC71", font=("Helvetica", 10, "bold")).pack(side=tk.LEFT, padx=10)
        tk.Label(legend_frame, text="🟡 Jugada Posible", bg="#2C3E50", fg="#F1C40F", font=("Helvetica", 10, "bold")).pack(side=tk.LEFT, padx=10)
        tk.Label(legend_frame, text="🔴 Jugada Descartada", bg="#2C3E50", fg="#E74C3C", font=("Helvetica", 10, "bold")).pack(side=tk.LEFT, padx=10)
        
        cols_g = ("ELEMENTO", "X", "Y", "JUGADA (G)", "DIST. (H)", "PESO", "ESTADO")
        self.tabla_g = ttk.Treeview(frame_der, columns=cols_g, show="headings", height=5)
        for col in cols_g:
            self.tabla_g.heading(col, text=col)
            self.tabla_g.column(col, anchor=tk.CENTER, width=90)
        self.tabla_g.pack(fill=tk.X)
        self.tabla_g.tag_configure("ganador", background="#2ECC71", foreground="white") # Verde
        self.tabla_g.tag_configure("alternativa", background="#F1C40F", foreground="black") # Amarillo
        self.tabla_g.tag_configure("descartado", background="#E74C3C", foreground="white") # Rojo

    def actualizar_tablero(self):
        estado_actual = self.camino_ganador[self.paso_actual]
        matriz = estado_actual.matriz
        
        self.lbl_paso.config(text=f"Paso: {self.paso_actual}")
        self.lbl_f.config(text=f"PESO Actual = {estado_actual.peso}")
        
        if self.paso_actual == 0:
            self.lbl_mov.config(text="Jugada Anterior: Inicio")
        else:
            matriz_ant = self.camino_ganador[self.paso_actual - 1].matriz
            p_movida = None
            for i in range(3):
                for j in range(3):
                    if matriz_ant[i][j] != matriz[i][j] and matriz[i][j] != 0:
                        p_movida = matriz[i][j]
            self.lbl_mov.config(text=f"Jugada Anterior: Se movió la pieza {p_movida}")
        
        # Actualizar colores en el Grid Visual
        for fila in range(3):
            for col in range(3):
                numero = matriz[fila][col]
                label = self.botones_cuadricula[fila][col]
                if numero == 0:
                    label.config(text="0", bg="#E67E22", fg="white", relief="sunken")
                else:
                    # Pintar de verde si está en su posición final correcta
                    if OBJETIVO[fila][col] == numero:
                        label.config(text=str(numero), bg="#2ECC71", fg="white", relief="raised")
                    else:
                        label.config(text=str(numero), bg="#ECF0F1", fg="#2C3E50", relief="raised")
                    
        # Limpiar tablas
        for item in self.tabla_h.get_children(): self.tabla_h.delete(item)
        for item in self.tabla_g.get_children(): self.tabla_g.delete(item)
        
        # Llenar MATRIZ AUXILIAR
        desglose_actual, total_h_actual = calcular_desglose_h(matriz)
        fv, cv = buscar_posicion(matriz, 0)
        
        # Evaluamos solo 1-8 en la matriz auxiliar para la vista del usuario
        for n in range(1, 9):
            fa, ca = buscar_posicion(matriz, n)
            calculo = abs(fa - fv) + abs(ca - cv) # Distancia al hueco
            
            g_str = estado_actual.g if n == 1 else ""
            h_str = total_h_actual if n == 1 else ""
            s_str = estado_actual.peso if n == 1 else ""
            
            valores_aux = (n, calculo, fa, ca, g_str, h_str, s_str)
            if calculo == 1:
                self.tabla_h.insert("", "end", values=valores_aux, tags=("adyacente",))
            else:
                self.tabla_h.insert("", "end", values=valores_aux)
                
        # Llenar OPCIONES DE MOVIMIENTO
        if self.paso_actual < len(self.camino_ganador) - 1:
            movimientos = obtener_movimientos_posibles(matriz)
            opciones_evaluadas = []
            
            # Identificar la opción elegida por A*
            siguiente_paso = self.camino_ganador[self.paso_actual + 1]
            matriz_siguiente = siguiente_paso.matriz
            
            for f, c in movimientos:
                nuevo_tablero = mover(matriz, f, c)
                numero_movido = matriz[f][c]
                
                # Calcular G y H para esta opción específica usando la profundidad
                g_opcion = estado_actual.g + 1
                _, h_opcion = calcular_desglose_h(nuevo_tablero)
                
                # Fórmula de PESO: (G * 10) + (H * 10) + Número
                peso_opcion = (g_opcion * 10) + (h_opcion * 10) + numero_movido
                
                opciones_evaluadas.append({
                    "numero": numero_movido,
                    "x": f, "y": c,
                    "g": g_opcion, "h": h_opcion,
                    "peso": peso_opcion,
                    "es_siguiente": (nuevo_tablero == matriz_siguiente)
                })
                
            # Ordenamos para mostrar la de menor peso arriba
            opciones_evaluadas.sort(key=lambda x: x['peso'])
            
            for i, op in enumerate(opciones_evaluadas):
                if op["es_siguiente"]:
                    estado_str = "Jugada Elegida"
                    tag = "ganador"
                else:
                    estado_str = "Jugada Posible" if i == 1 else "Jugada Descartada"
                    tag = "alternativa" if i == 1 else "descartado"
                    
                self.tabla_g.insert("", "end", values=(
                    op["numero"], op["x"], op["y"], op["g"], op["h"], op["peso"], estado_str
                ), tags=(tag,))
                
        # Bloquear botones al inicio o final
        self.btn_ant.config(state=tk.NORMAL if self.paso_actual > 0 else tk.DISABLED)
        self.btn_sig.config(state=tk.NORMAL if self.paso_actual < len(self.camino_ganador) - 1 else tk.DISABLED)

    def paso_siguiente(self):
        if self.paso_actual < len(self.camino_ganador) - 1:
            self.paso_actual += 1
            self.actualizar_tablero()

    def paso_anterior(self):
        if self.paso_actual > 0:
            self.paso_actual -= 1
            self.actualizar_tablero()
            
    def reiniciar_todo(self):
        """Cierra la ventana actual y abre la de ingreso de matriz"""
        self.root.destroy()
        iniciar_aplicacion()


# ==========================================
# PASO 6: INTERFAZ INICIAL (ENTRADA DE MATRIZ)
# ==========================================

class InputGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Configurar Matriz Inicial")
        self.root.geometry("400x450")
        self.root.configure(bg="#2C3E50")
        
        tk.Label(self.root, text="Ingrese Matriz Inicial", font=("Helvetica", 16, "bold"), bg="#2C3E50", fg="white").pack(pady=20)
        
        self.frame_grid = tk.Frame(self.root, bg="#34495E", bd=5, relief="ridge")
        self.frame_grid.pack(pady=10)
        
        self.entradas = []
        for i in range(3):
            fila_entradas = []
            for j in range(3):
                entry = tk.Entry(self.frame_grid, font=("Helvetica", 24, "bold"), width=3, justify="center")
                # Prellenar con la matriz inicial por defecto
                entry.insert(0, str(INICIAL[i][j]))
                entry.grid(row=i, column=j, padx=10, pady=10)
                fila_entradas.append(entry)
            self.entradas.append(fila_entradas)
            
        btn_iniciar = tk.Button(self.root, text="Resolver Puzzle", font=("Helvetica", 14, "bold"), bg="#2ECC71", fg="white", command=self.iniciar_resolucion, cursor="hand2")
        btn_iniciar.pack(pady=20)
        
    def iniciar_resolucion(self):
        try:
            matriz_usuario = []
            numeros_ingresados = set()
            
            for i in range(3):
                fila = []
                for j in range(3):
                    val = self.entradas[i][j].get()
                    if not val.isdigit():
                        raise ValueError("Solo se permiten números.")
                    num = int(val)
                    if num < 0 or num > 8:
                        raise ValueError("Los números deben estar entre 0 y 8.")
                    if num in numeros_ingresados:
                        raise ValueError("No puede haber números repetidos.")
                        
                    numeros_ingresados.add(num)
                    fila.append(num)
                matriz_usuario.append(fila)
                
            if not es_solucionable(matriz_usuario):
                messagebox.showerror("Sin Solución", "Matemáticamente, esa combinación exacta de números NO tiene solución posible (por la regla de paridad del 8-puzzle). Por favor, intenta intercambiando dos números.")
                return # Detenemos aquí sin cerrar la ventana
                
            self.root.destroy()
            root_juego = tk.Tk()
            PuzzleGUI(root_juego, matriz_usuario)
            root_juego.mainloop()
            
        except ValueError as e:
            messagebox.showerror("Error de Entrada", str(e))

def iniciar_aplicacion():
    root = tk.Tk()
    InputGUI(root)
    root.mainloop()

#
if __name__ == "__main__":
    iniciar_aplicacion()

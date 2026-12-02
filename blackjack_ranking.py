
import tkinter as tk
import random
import json
import os

# ---------- CONFIGURACION ----------
fichero_puntuaciones = "puntuacions.json"
saldo_inicial = 1000

usuarios = {}
usuario_actual = None

saldo_total = 0
apuesta = 0

puntuacion = 0
puntuacion_crupier = 0

ases_jugador = 0
ases_crupier = 0

ronda_activa = False
crupier_jugando = False

baraja = []
cartas_jugador = []
cartas_crupier = []

# ---------- CARGAR USUARIOS ----------

def cargar_usuarios():
    global usuarios

    if os.path.exists(fichero_puntuaciones):
        try:
            with open(fichero_puntuaciones, "r") as archivo:
                datos = json.load(archivo)

            for nombre, datos_usuario in datos.items():

                # Compatibilidad con el formato antiguo
                if isinstance(datos_usuario, int):
                    usuarios[nombre] = {
                        "contrasena": "1234",
                        "saldo": datos_usuario
                    }

                else:
                    usuarios[nombre] = datos_usuario

        except:
            usuarios = {}

    else:
        usuarios = {}

    # Usuarios antiguos
    if "iker" not in usuarios:
        usuarios["iker"] = {
            "contrasena": "1234",
            "saldo": saldo_inicial
        }

    if "guim" not in usuarios:
        usuarios["guim"] = {
            "contrasena": "1234",
            "saldo": saldo_inicial
        }

    guardar_usuarios()


def guardar_usuarios():
    with open(fichero_puntuaciones, "w") as archivo:
        json.dump(usuarios, archivo, indent=4)


# ---------- ACTUALIZAR SALDO ----------

def guardar_puntuacion():
    global saldo_total

    if usuario_actual is not None:
        usuarios[usuario_actual]["saldo"] = saldo_total
        guardar_usuarios()


# ---------- RANKING ----------

def mostrar_ranking():

    ventana_ranking = tk.Toplevel(finestra_mare)
    ventana_ranking.title("Ranking de jugadores")
    ventana_ranking.geometry("500x600")
    ventana_ranking.resizable(False, False)

    titulo = tk.Label(
        ventana_ranking,
        text="RANKING DE JUGADORES",
        font=("Arial", 22, "bold")
    )
    titulo.pack(pady=25)

    subtitulo = tk.Label(
        ventana_ranking,
        text="Jugadores con mayor presupuesto",
        font=("Arial", 13)
    )
    subtitulo.pack(pady=5)

    # Ordenar los usuarios por presupuesto
    ranking = sorted(
        usuarios.items(),
        key=lambda usuario: usuario[1]["saldo"],
        reverse=True
    )

    marco = tk.Frame(ventana_ranking)
    marco.pack(pady=20)

    for posicion, (nombre, datos) in enumerate(ranking, start=1):

        presupuesto = datos["saldo"]

        if posicion == 1:
            texto = f"🥇 {posicion}. {nombre} - {presupuesto} puntos"

        elif posicion == 2:
            texto = f"🥈 {posicion}. {nombre} - {presupuesto} puntos"

        elif posicion == 3:
            texto = f"🥉 {posicion}. {nombre} - {presupuesto} puntos"

        else:
            texto = f"{posicion}. {nombre} - {presupuesto} puntos"

        etiqueta = tk.Label(
            marco,
            text=texto,
            font=("Arial", 14, "bold"),
            width=35,
            anchor="w"
        )
        etiqueta.pack(pady=8)

    boton_cerrar = tk.Button(
        ventana_ranking,
        text="Cerrar",
        font=("Arial", 12, "bold"),
        command=ventana_ranking.destroy
    )
    boton_cerrar.pack(pady=20)


# ---------- CREAR CUENTA ----------

def crear_cuenta():

    ventana_registro = tk.Toplevel(finestra_mare)
    ventana_registro.title("Crear cuenta")
    ventana_registro.geometry("400x350")
    ventana_registro.resizable(False, False)

    tk.Label(
        ventana_registro,
        text="CREAR CUENTA",
        font=("Arial", 20, "bold")
    ).pack(pady=20)

    tk.Label(
        ventana_registro,
        text="Nombre de usuario:"
    ).pack()

    entrada_usuario = tk.Entry(ventana_registro)
    entrada_usuario.pack(pady=5)

    tk.Label(
        ventana_registro,
        text="Contraseña:"
    ).pack()

    entrada_contrasena = tk.Entry(
        ventana_registro,
        show="*"
    )
    entrada_contrasena.pack(pady=5)

    mensaje = tk.Label(
        ventana_registro,
        text=""
    )
    mensaje.pack(pady=10)

    def registrar():

        nombre = entrada_usuario.get().lower().strip()
        contrasena = entrada_contrasena.get()

        if nombre == "" or contrasena == "":
            mensaje.config(text="Rellena todos los campos")
            return

        if nombre in usuarios:
            mensaje.config(text="Este usuario ya existe")
            return

        if len(contrasena) < 4:
            mensaje.config(text="La contraseña debe tener 4 caracteres")
            return

        usuarios[nombre] = {
            "contrasena": contrasena,
            "saldo": saldo_inicial
        }

        guardar_usuarios()

        mensaje.config(
            text="Cuenta creada correctamente"
        )

        ventana_registro.after(
            1200,
            ventana_registro.destroy
        )

    tk.Button(
        ventana_registro,
        text="Registrarse",
        font=("Arial", 12, "bold"),
        command=registrar
    ).pack(pady=10)


# ---------- INICIAR SESION ----------

def iniciar_sesion():

    ventana_sesion = tk.Toplevel(finestra_mare)
    ventana_sesion.title("Iniciar sesión")
    ventana_sesion.geometry("500x500")
    ventana_sesion.resizable(False, False)

    fondo_sesion = tk.PhotoImage(
        file="fondo_iniciarsesion.png"
    )

    canvas_sesion = tk.Canvas(
        ventana_sesion,
        width=500,
        height=500,
        highlightthickness=0
    )

    canvas_sesion.pack(fill="both", expand=True)

    canvas_sesion.create_image(
        0,
        0,
        image=fondo_sesion,
        anchor="nw"
    )

    canvas_sesion.image = fondo_sesion

    titulo = tk.Label(
        ventana_sesion,
        text="INICIAR SESIÓN",
        font=("Arial", 20, "bold")
    )

    canvas_sesion.create_window(
        250,
        50,
        window=titulo
    )

    tk.Label(
        ventana_sesion,
        text="Usuario"
    ).place(x=220, y=120)

    entrada_usuario = tk.Entry(ventana_sesion)
    entrada_usuario.place(x=180, y=150)

    tk.Label(
        ventana_sesion,
        text="Contraseña"
    ).place(x=210, y=200)

    entrada_contrasena = tk.Entry(
        ventana_sesion,
        show="*"
    )
    entrada_contrasena.place(x=180, y=230)

    mensaje = tk.Label(
        ventana_sesion,
        text=""
    )
    mensaje.place(x=150, y=340)

    def validar():

        global usuario_actual, saldo_total

        nombre = entrada_usuario.get().lower().strip()
        contrasena = entrada_contrasena.get()

        if nombre in usuarios:

            if usuarios[nombre]["contrasena"] == contrasena:

                usuario_actual = nombre

                saldo_total = usuarios[nombre]["saldo"]

                saldo.config(
                    text=f"Pressupost: {saldo_total}"
                )

                estat.config(
                    text=f"Benvingut, {nombre}!"
                )

                boto_sessio.config(
                    state="disabled"
                )

                boto_registre.config(
                    state="disabled"
                )

                actualizar_botones()

                ventana_sesion.destroy()

            else:
                mensaje.config(
                    text="Contrasenya incorrecta"
                )

        else:
            mensaje.config(
                text="Aquest usuari no existeix"
            )

    tk.Button(
        ventana_sesion,
        text="Entrar",
        font=("Arial", 12, "bold"),
        command=validar
    ).place(x=220, y=280)


# ---------- BARAJA ----------

def crear_baraja():

    cartas = []

    palos = [
        "cor",
        "picas",
        "rombos",
        "trebol"
    ]

    valores = [
        ("2", 2),
        ("3", 3),
        ("4", 4),
        ("5", 5),
        ("6", 6),
        ("7", 7),
        ("8", 8),
        ("9", 9),
        ("10", 10),
        ("J", 10),
        ("Q", 10),
        ("K", 10),
        ("A", 11)
    ]

    for palo in palos:

        for figura, valor in valores:

            nombre_archivo = figura + palo + ".png"

            imagen = tk.PhotoImage(
                file=nombre_archivo
            )

            cartas.append(
                (imagen, valor, figura)
            )

    return cartas


def repartir_carta():

    global baraja

    if len(baraja) == 0:
        baraja = crear_baraja()
        random.shuffle(baraja)

    return baraja.pop()


# ---------- CALCULAR PUNTUACIONES ----------

def calcular_puntuacion(cartas):

    total = 0
    ases = 0

    for carta in cartas:

        valor = carta[1]

        total += valor

        if carta[2] == "A":
            ases += 1

    while total > 21 and ases > 0:
        total -= 10
        ases -= 1

    return total


# ---------- MOSTRAR CARTAS ----------

def mostrar_cartas():

    canvas.delete("cartas")

    # Cartas del jugador
    for i, carta in enumerate(cartas_jugador):

        canvas.create_image(
            250 + i * 100,
            800,
            image=carta[0],
            tags="cartas"
        )

    # Cartas del crupier
    for i, carta in enumerate(cartas_crupier):

        canvas.create_image(
            250 + i * 100,
            500,
            image=carta[0],
            tags="cartas"
        )

    canvas.tag_raise("cartas")


# ---------- EMPEZAR PARTIDA ----------

def apostar():

    global saldo_total, apuesta
    global ronda_activa, puntuacion
    global puntuacion_crupier
    global cartas_jugador, cartas_crupier
    global baraja

    if usuario_actual is None:
        estat.config(
            text="Primero debes iniciar sesión"
        )
        return

    try:
        cantidad = int(entrada_aposta.get())

    except ValueError:
        estat.config(
            text="Introduce un número válido"
        )
        return

    if cantidad <= 0:
        estat.config(
            text="La apuesta debe ser mayor que 0"
        )
        return

    if cantidad > saldo_total:
        estat.config(
            text="No tienes suficiente presupuesto"
        )
        return

    apuesta = cantidad

    saldo_total -= apuesta

    ronda_activa = True

    baraja = crear_baraja()
    random.shuffle(baraja)

    cartas_jugador = []
    cartas_crupier = []

    # Repartir dos cartas a cada uno
    cartas_jugador.append(repartir_carta())
    cartas_crupier.append(repartir_carta())

    cartas_jugador.append(repartir_carta())
    cartas_crupier.append(repartir_carta())

    puntuacion = calcular_puntuacion(cartas_jugador)
    puntuacion_crupier = calcular_puntuacion(cartas_crupier)

    mostrar_cartas()

    puntos.config(
        text=f"Puntuació: {puntuacion}"
    )

    rival.config(
        text="Crupier: ?"
    )

    saldo.config(
        text=f"Pressupost: {saldo_total}"
    )

    estat.config(
        text=f"Apuesta: {apuesta}"
    )

    guardar_puntuacion()

    boto_apostar.config(state="disabled")
    entrada_aposta.config(state="disabled")

    boto_carta.config(state="normal")
    boto_plantarse.config(state="normal")

    # Comprobar blackjack inicial
    if puntuacion == 21:

        if puntuacion_crupier == 21:
            finalizar_ronda("empate")

        else:
            finalizar_ronda("blackjack")


# ---------- PEDIR CARTA ----------

def demanar():

    global puntuacion

    if not ronda_activa:
        return

    carta = repartir_carta()

    cartas_jugador.append(carta)

    puntuacion = calcular_puntuacion(
        cartas_jugador
    )

    mostrar_cartas()

    puntos.config(
        text=f"Puntuació: {puntuacion}"
    )

    if puntuacion > 21:

        puntos.config(
            text=f"Puntuació: {puntuacion} - T'has passat!"
        )

        finalizar_ronda("perd")

    elif puntuacion == 21:

        puntos.config(
            text="Puntuació: 21"
        )

        jugar_crupier()


# ---------- PLANTARSE ----------

def plantarse():

    if not ronda_activa:
        return

    jugar_crupier()


# ---------- TURNO DEL CRUPIER ----------

def jugar_crupier():

    global crupier_jugando

    if not ronda_activa or crupier_jugando:
        return

    crupier_jugando = True

    boto_carta.config(state="disabled")
    boto_plantarse.config(state="disabled")

    estat.config(
        text="El crupier está jugando..."
    )

    revelar_crupier()


def revelar_crupier():

    global puntuacion_crupier

    if not ronda_activa:
        return

    puntuacion_crupier = calcular_puntuacion(
        cartas_crupier
    )

    rival.config(
        text=f"Crupier: {puntuacion_crupier}"
    )

    # El crupier roba hasta llegar a 17
    if puntuacion_crupier < 17:

        carta = repartir_carta()

        cartas_crupier.append(carta)

        mostrar_cartas()

        puntuacion_crupier = calcular_puntuacion(
            cartas_crupier
        )

        rival.config(
            text=f"Crupier: {puntuacion_crupier}"
        )

        finestra_mare.after(
            800,
            revelar_crupier
        )

    else:
        comprobar_resultado()


# ---------- COMPROBAR RESULTADO ----------

def comprobar_resultado():

    global puntuacion, puntuacion_crupier

    if puntuacion_crupier > 21:

        finalizar_ronda("guanya")

    elif puntuacion > puntuacion_crupier:

        finalizar_ronda("guanya")

    elif puntuacion == puntuacion_crupier:

        finalizar_ronda("empate")

    else:

        finalizar_ronda("perd")


# ---------- FINALIZAR PARTIDA ----------

def finalizar_ronda(resultado):

    global saldo_total, apuesta
    global ronda_activa, crupier_jugando

    if not ronda_activa:
        return

    if resultado == "guanya":

        saldo_total += apuesta * 2

        estat.config(
            text=f"Has ganado {apuesta} puntos!"
        )

    elif resultado == "blackjack":

        saldo_total += int(apuesta * 2.5)

        estat.config(
            text=f"BLACKJACK! Has ganado {int(apuesta * 1.5)} puntos!"
        )

    elif resultado == "empate":

        saldo_total += apuesta

        estat.config(
            text="Empate. Recuperas tu apuesta"
        )

    else:

        estat.config(
            text=f"Has perdido {apuesta} puntos"
        )

    ronda_activa = False
    crupier_jugando = False

    apuesta = 0

    saldo.config(
        text=f"Pressupost: {saldo_total}"
    )

    guardar_puntuacion()

    boto_carta.config(state="disabled")
    boto_plantarse.config(state="disabled")

    finestra_mare.after(
        2500,
        reiniciar_ronda
    )


# ---------- REINICIAR RONDA ----------

def reiniciar_ronda():

    global puntuacion, puntuacion_crupier
    global cartas_jugador, cartas_crupier

    puntuacion = 0
    puntuacion_crupier = 0

    cartas_jugador = []
    cartas_crupier = []

    canvas.delete("cartas")

    puntos.config(
        text="Puntuació: 0"
    )

    rival.config(
        text="Crupier: 0"
    )

    if usuario_actual is not None and saldo_total > 0:

        estat.config(
            text="Haz tu apuesta para empezar"
        )

        boto_apostar.config(state="normal")
        entrada_aposta.config(state="normal")

    elif saldo_total <= 0 and usuario_actual is not None:

        estat.config(
            text="Te has quedado sin presupuesto"
        )

    actualizar_botones()


# ---------- ACTUALIZAR BOTONES ----------

def actualizar_botones():

    if usuario_actual is None:

        boto_apostar.config(state="disabled")
        entrada_aposta.config(state="disabled")

    else:

        if not ronda_activa and saldo_total > 0:

            boto_apostar.config(state="normal")
            entrada_aposta.config(state="normal")

        else:

            boto_apostar.config(state="disabled")
            entrada_aposta.config(state="disabled")


# ---------- VENTANA PRINCIPAL ----------

cargar_usuarios()

finestra_mare = tk.Tk()

finestra_mare.title("BlackJack 21")
finestra_mare.geometry("1250x1250")
finestra_mare.resizable(False, False)

canvas = tk.Canvas(
    finestra_mare,
    width=1250,
    height=1250,
    highlightthickness=0
)

canvas.pack(fill="both", expand=True)


# ---------- FONDO ----------

fons = tk.PhotoImage(
    file="fondo_blackjack.png"
)

canvas.create_image(
    0,
    0,
    image=fons,
    anchor="nw"
)


# ---------- ETIQUETAS ----------

saldo = tk.Label(
    finestra_mare,
    text="Pressupost: 0",
    font=("Arial", 14, "bold")
)

canvas.create_window(
    625,
    100,
    window=saldo
)

puntos = tk.Label(
    finestra_mare,
    text="Puntuació: 0",
    font=("Arial", 14, "bold")
)

canvas.create_window(
    625,
    150,
    window=puntos
)

rival = tk.Label(
    finestra_mare,
    text="Crupier: 0",
    font=("Arial", 14, "bold")
)

canvas.create_window(
    625,
    200,
    window=rival
)

estat = tk.Label(
    finestra_mare,
    text="Inicia sesión para jugar",
    font=("Arial", 14, "bold")
)

canvas.create_window(
    625,
    250,
    window=estat
)


# ---------- BOTONES ----------

boto_carta = tk.Button(
    finestra_mare,
    text="Demanar Carta",
    font=("Arial", 16, "bold"),
    command=demanar,
    state="disabled"
)

boto_plantarse = tk.Button(
    finestra_mare,
    text="Plantar-se",
    font=("Arial", 16, "bold"),
    command=plantarse,
    state="disabled"
)

boto_sessio = tk.Button(
    finestra_mare,
    text="Iniciar sessió",
    font=("Arial", 16, "bold"),
    command=iniciar_sesion
)

boto_registre = tk.Button(
    finestra_mare,
    text="Crear compte",
    font=("Arial", 16, "bold"),
    command=crear_cuenta
)

boto_ranking = tk.Button(
    finestra_mare,
    text="Ranking",
    font=("Arial", 16, "bold"),
    command=mostrar_ranking
)

text_aposta = tk.Label(
    finestra_mare,
    text="Aposta:",
    font=("Arial", 14, "bold")
)

entrada_aposta = tk.Entry(
    finestra_mare,
    font=("Arial", 14),
    width=10,
    state="disabled"
)

boto_apostar = tk.Button(
    finestra_mare,
    text="Apostar",
    font=("Arial", 16, "bold"),
    command=apostar,
    state="disabled"
)


# ---------- COLOCAR BOTONES ----------

canvas.create_window(
    400,
    900,
    window=boto_carta
)

canvas.create_window(
    850,
    900,
    window=boto_plantarse
)

canvas.create_window(
    625,
    700,
    window=boto_sessio
)

canvas.create_window(
    625,
    750,
    window=boto_registre
)

canvas.create_window(
    625,
    800,
    window=boto_ranking
)

canvas.create_window(
    500,
    980,
    window=text_aposta
)

canvas.create_window(
    625,
    980,
    window=entrada_aposta
)

canvas.create_window(
    780,
    980,
    window=boto_apostar
)


# ---------- INICIAR PROGRAMA ----------

finestra_mare.mainloop()

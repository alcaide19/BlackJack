import tkinter as tk
import random
import json
import os

from urllib.request import Request, urlopen
from urllib.parse import quote

# ---------- API ----------
API_URL = "https://m1713.techcastellet.cat"


def api_login(app, name, passw):

    url = f"{API_URL}?a=login&app={quote(app)}&name={quote(name)}&pass={quote(passw)}"

    req = Request(
        url=url,
        headers={"User-Agent": "Mozilla/5.0"}
    )

    try:
        response = urlopen(req, timeout=10).read()
        data_json = json.loads(response)

        return data_json["status"] == "success"

    except:
        return False


def api_register(app, name, passw):

    url = f"{API_URL}?a=register&app={quote(app)}&name={quote(name)}&pass={quote(passw)}"

    req = Request(
        url=url,
        headers={"User-Agent": "Mozilla/5.0"}
    )

    try:
        response = urlopen(req, timeout=10).read()
        data_json = json.loads(response)

        return data_json["status"] == "success"

    except:
        return False


## fem un canvi
## CANVI guim

puntuacio = 0
asos = 0
posicio_x = 150
puntuacio_rival = 0

asos_rival = 0
posicio_x_rival = 150

# ---------- APOSTES ----------
saldo_total = 1000
aposta = 0
ronda_activa = False
baraja = []

# ---------- USUARIS ----------
fitxer_puntuacions = "puntuacions.json"
usuaris = {"iker": 1000, "guim": 1000}
usuari_actual = None

if os.path.exists(fitxer_puntuacions):
    try:
        with open(fitxer_puntuacions, "r") as fitxer:
            usuaris.update(json.load(fitxer))
    except:
        pass


def guardar_puntuacio():

    if usuari_actual is not None:

        usuaris[usuari_actual] = saldo_total

        with open(fitxer_puntuacions, "w") as fitxer:
            json.dump(usuaris, fitxer)


def finalitzar_ronda(resultat):

    global saldo_total, aposta, ronda_activa

    if not ronda_activa:
        return

    if resultat == "guanya":
        saldo_total += aposta * 2
        estat.config(text=f"Guanyes {aposta}!")

    elif resultat == "blackjack":
        saldo_total += int(aposta * 2.5)
        estat.config(text=f"BlackJack! Guanyes {int(aposta * 1.5)}!")

    elif resultat == "empat":
        saldo_total += aposta
        estat.config(text="Empat, recuperes l'aposta")

    else:
        estat.config(text=f"Perds {aposta}")

    ronda_activa = False
    aposta = 0

    saldo.config(text=f"Pressupost: {saldo_total}")

    guardar_puntuacio()


def apostar():

    global saldo_total, aposta, ronda_activa, baraja

    try:
        quantitat = int(entrada_aposta.get())

    except ValueError:
        estat.config(text="Introdueix un numero valid")
        return

    if quantitat <= 0:
        estat.config(text="L'aposta ha de ser major que 0")
        return

    if quantitat > saldo_total:
        estat.config(text="No tens prou saldo")
        return

    aposta = quantitat
    saldo_total -= aposta
    ronda_activa = True

    # Crear i barrejar una baralla nova per a cada ronda
    baraja = cartas.copy()
    random.shuffle(baraja)

    saldo.config(text=f"Pressupost: {saldo_total}")

    guardar_puntuacio()

    estat.config(text=f"Aposta: {aposta}")

    boto_apostar.config(state="disabled")
    entrada_aposta.config(state="disabled")
    boto_carta.config(state="normal")
    boto_plantarse.config(state="normal")


def demanar():

    global puntuacio, asos, posicio_x
    global puntuacio_rival, asos_rival, baraja

    # Comprovar que queden cartes per repartir al jugador i al rival
    if len(baraja) < 2:
        estat.config(text="No queden prou cartes a la baralla")
        boto_carta.config(state="disabled")
        boto_plantarse.config(state="disabled")

        if puntuacio > puntuacio_rival:
            finalitzar_ronda("guanya")
        elif puntuacio < puntuacio_rival:
            finalitzar_ronda("perd")
        else:
            finalitzar_ronda("empat")
        return

    # ---------- JUGADOR ----------
    carta = random.choice(baraja)
    baraja.remove(carta)
    imatge, valor, figura = carta

    canvas.create_image(posicio_x, 800, image=imatge, tags="cartas")

    puntuacio += valor

    if figura == "A":
        asos += 1

    while puntuacio > 21 and asos > 0:
        puntuacio -= 10
        asos -= 1

    puntos.config(text=f"Puntuació: {puntuacio}")

    # ---------- CROUPIER (RIVAL) ----------
    carta_r = random.choice(baraja)
    baraja.remove(carta_r)
    imatge_r, valor_r, figura_r = carta_r

    canvas.create_image(1250 - posicio_x, 800, image=imatge_r, tags="cartas")

    puntuacio_rival += valor_r

    if figura_r == "A":
        asos_rival += 1

    while puntuacio_rival > 21 and asos_rival > 0:
        puntuacio_rival -= 10
        asos_rival -= 1

    rival.config(text=f"Rival: {puntuacio_rival}")

    posicio_x += 100

    # ---------- COMPROVAR RESULTAT ----------
    if puntuacio > 21:

        puntos.config(text=f"Puntuació: {puntuacio} - T'has passat!")

        boto_carta.config(state="disabled")
        boto_plantarse.config(state="disabled")

        finalitzar_ronda("perd")

    elif puntuacio_rival > 21:

        rival.config(text=f"Rival: {puntuacio_rival} - Es passa, guanyes!")

        boto_carta.config(state="disabled")
        boto_plantarse.config(state="disabled")

        finalitzar_ronda("guanya")

    elif puntuacio == 21:

        puntos.config(text="Puntuació: 21 - BlackJack!")

        boto_carta.config(state="disabled")
        boto_plantarse.config(state="disabled")

        if puntuacio_rival == 21:
            finalitzar_ronda("empat")
        else:
            finalitzar_ronda("blackjack")


def plantarse():

    canvas_plantarse = tk.Label(
        finestra_mare,
        text="Plantado",
        font=("Arial", 32, "bold"),
    )

    canvas.create_window(627, 825, window=canvas_plantarse)

    boto_plantarse.config(state="disabled")
    boto_carta.config(state="disabled")

    finestra_mare.after(2150, finestra_mare.destroy)


def plantarse2():

    if ronda_activa:

        if puntuacio <= 21 and puntuacio < puntuacio_rival <= 21:

            puntos.config(text=f"Puntuació: {puntuacio} - Has perdut!")
            finalitzar_ronda("perd")

        elif puntuacio_rival <= 21 and puntuacio_rival < puntuacio <= 21:

            puntos.config(text=f"Puntuació: {puntuacio} - Has guanyat!")
            finalitzar_ronda("guanya")

        else:

            puntos.config(text=f"Puntuació: {puntuacio} - Empat")
            finalitzar_ronda("empat")

    boto_carta.config(state="disabled")
    boto_plantarse.config(state="disabled")
    boto_plantarse2.config(state="disabled")

    finestra_mare.after(2000, reiniciar_ronda)


def reiniciar_ronda():

    global puntuacio, asos, posicio_x
    global puntuacio_rival, asos_rival, posicio_x_rival

    puntuacio = 0
    asos = 0
    posicio_x = 150
    puntuacio_rival = 0
    asos_rival = 0
    posicio_x_rival = 150

    canvas.delete("cartas")
    canvas.delete("missatge")
    canvas.delete("reiniciar")

    puntos.config(text="Puntuació: 0")
    rival.config(text="Crouper: 0")

    boto_plantarse2.config(state="normal")

    if saldo_total <= 0:

        estat.config(text="T'has quedat sense saldo!")

    else:

        boto_apostar.config(state="normal")
        entrada_aposta.config(state="normal")
        entrada_aposta.delete(0, tk.END)

        estat.config(text="Fes la teva aposta per començar")


# ---------- INICIAR SESSIÓ I CREAR COMPTE ----------
def iniciar_sessio():

    finestra_sessio = tk.Toplevel(finestra_mare)
    finestra_sessio.title("Iniciar sessió")
    finestra_sessio.geometry("500x500")
    finestra_sessio.resizable(False, False)

    canvas_sessio = tk.Canvas(
        finestra_sessio,
        width=500,
        height=500,
        highlightthickness=0
    )

    canvas_sessio.pack(fill="both", expand=True)

    fons2 = tk.PhotoImage(file="fondo_iniciarsesion.png")

    canvas_sessio.create_image(0, 0, image=fons2, anchor="nw")

    canvas_sessio.image = fons2

    titol = tk.Label(
        finestra_sessio,
        text="INICIAR SESSIÓ",
        font=("Arial", 20, "bold")
    )

    canvas_sessio.create_window(250, 50, window=titol)

    tk.Label(finestra_sessio, text="Usuari").place(x=220, y=120)

    entrada_usuari = tk.Entry(finestra_sessio)
    entrada_usuari.place(x=180, y=150)

    tk.Label(finestra_sessio, text="Contrasenya").place(x=210, y=200)

    entrada_contrasenya = tk.Entry(finestra_sessio, show="*")
    entrada_contrasenya.place(x=180, y=230)

    missatge_login = tk.Label(finestra_sessio, text="")
    missatge_login.place(x=100, y=340)

    def validar_sessio():

        global saldo_total, usuari_actual

        nom = entrada_usuari.get().strip().lower()
        contrasenya = entrada_contrasenya.get()

        if nom == "" or contrasenya == "":
            missatge_login.config(text="Omple tots els camps")
            return

        if api_login("blackjack", nom, contrasenya):

            usuari_actual = nom

            saldo_total = usuaris.get(nom, 1000)

            saldo.config(text=f"Pressupost: {saldo_total}")

            estat.config(text=f"Benvingut, {nom}!")

            guardar_puntuacio()

            boto_sessio.config(state="disabled")

            finestra_sessio.destroy()

        else:

            missatge_login.config(text="Usuari o contrasenya incorrectes")

    def crear_compte():

        global saldo_total, usuari_actual

        nom = entrada_usuari.get().strip().lower()
        contrasenya = entrada_contrasenya.get()

        if nom == "" or contrasenya == "":
            missatge_login.config(text="Omple tots els camps")
            return

        if api_register("blackjack", nom, contrasenya):

            usuari_actual = nom

            saldo_total = 1000

            usuaris[nom] = saldo_total

            guardar_puntuacio()

            saldo.config(text=f"Pressupost: {saldo_total}")

            estat.config(text=f"Compte creat! Benvingut, {nom}!")

            boto_sessio.config(state="disabled")

            finestra_sessio.destroy()

        else:

            missatge_login.config(text="No s'ha pogut crear el compte")

    boto_entrar = tk.Button(
        finestra_sessio,
        text="Entrar",
        font=("Arial", 12, "bold"),
        command=validar_sessio
    )

    boto_entrar.place(x=160, y=290)

    boto_crear = tk.Button(
        finestra_sessio,
        text="Crear compte",
        font=("Arial", 12, "bold"),
        command=crear_compte
    )

    boto_crear.place(x=250, y=290)


# ---------- FINESTRA PRINCIPAL ----------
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


# ---------- FONS ----------
fons = tk.PhotoImage(file="fondo_blackjack.png")

canvas.create_image(0, 0, image=fons, anchor="nw")


# ---------- SALDO ----------
saldo = tk.Label(
    finestra_mare,
    text=f"Pressupost: {saldo_total}",
    font=("Arial", 14, "bold")
)

canvas.create_window(625, 100, window=saldo)


puntos = tk.Label(
    finestra_mare,
    text="Puntuació: ,",
    font=("Arial", 14, "bold")
)

canvas.create_window(625, 150, window=puntos)


rival = tk.Label(
    finestra_mare,
    text="Crouper: ,",
    font=("Arial", 14, "bold")
)

canvas.create_window(625, 200, window=rival)


estat = tk.Label(
    finestra_mare,
    text="Fes la teva aposta per començar",
    font=("Arial", 14, "bold")
)

canvas.create_window(625, 250, window=estat)


cartas_reiniciadas = []


# ---------- CARREGAR CARTES ----------
cartas = [
    (tk.PhotoImage(file="2cor.png"), 2, "2"),
    (tk.PhotoImage(file="2picas.png"), 2, "2"),
    (tk.PhotoImage(file="2rombos.png"), 2, "2"),
    (tk.PhotoImage(file="2trebol.png"), 2, "2"),
    (tk.PhotoImage(file="3cor.png"), 3, "3"),
    (tk.PhotoImage(file="3picas.png"), 3, "3"),
    (tk.PhotoImage(file="3rombos.png"), 3, "3"),
    (tk.PhotoImage(file="3trebol.png"), 3, "3"),
    (tk.PhotoImage(file="4cor.png"), 4, "4"),
    (tk.PhotoImage(file="4picas.png"), 4, "4"),
    (tk.PhotoImage(file="4rombos.png"), 4, "4"),
    (tk.PhotoImage(file="4trebol.png"), 4, "4"),
    (tk.PhotoImage(file="5cor.png"), 5, "5"),
    (tk.PhotoImage(file="5picas.png"), 5, "5"),
    (tk.PhotoImage(file="5rombos.png"), 5, "5"),
    (tk.PhotoImage(file="5trebol.png"), 5, "5"),
    (tk.PhotoImage(file="6cor.png"), 6, "6"),
    (tk.PhotoImage(file="6picas.png"), 6, "6"),
    (tk.PhotoImage(file="6rombos.png"), 6, "6"),
    (tk.PhotoImage(file="6trebol.png"), 6, "6"),
    (tk.PhotoImage(file="7cor.png"), 7, "7"),
    (tk.PhotoImage(file="7picas.png"), 7, "7"),
    (tk.PhotoImage(file="7rombos.png"), 7, "7"),
    (tk.PhotoImage(file="7trebol.png"), 7, "7"),
    (tk.PhotoImage(file="8cor.png"), 8, "8"),
    (tk.PhotoImage(file="8picas.png"), 8, "8"),
    (tk.PhotoImage(file="8rombos.png"), 8, "8"),
    (tk.PhotoImage(file="8trebol.png"), 8, "8"),
    (tk.PhotoImage(file="9cor.png"), 9, "9"),
    (tk.PhotoImage(file="9picas.png"), 9, "9"),
    (tk.PhotoImage(file="9rombos.png"), 9, "9"),
    (tk.PhotoImage(file="9trebol.png"), 9, "9"),
    (tk.PhotoImage(file="10cor.png"), 10, "10"),
    (tk.PhotoImage(file="10picas.png"), 10, "10"),
    (tk.PhotoImage(file="10rombos.png"), 10, "10"),
    (tk.PhotoImage(file="10trebol.png"), 10, "10"),
    (tk.PhotoImage(file="Jcor.png"), 10, "J"),
    (tk.PhotoImage(file="Jpicas.png"), 10, "J"),
    (tk.PhotoImage(file="Jrombos.png"), 10, "J"),
    (tk.PhotoImage(file="Jtrebol.png"), 10, "J"),
    (tk.PhotoImage(file="Qcor.png"), 10, "Q"),
    (tk.PhotoImage(file="Qpicas.png"), 10, "Q"),
    (tk.PhotoImage(file="Qrombos.png"), 10, "Q"),
    (tk.PhotoImage(file="Qtrebol.png"), 10, "Q"),
    (tk.PhotoImage(file="Kcor.png"), 10, "K"),
    (tk.PhotoImage(file="Kpicas.png"), 10, "K"),
    (tk.PhotoImage(file="Krombos.png"), 10, "K"),
    (tk.PhotoImage(file="Ktrebol.png"), 10, "K"),
    (tk.PhotoImage(file="Acor.png"), 11, "A"),
    (tk.PhotoImage(file="Apicas.png"), 11, "A"),
    (tk.PhotoImage(file="Arombos.png"), 11, "A"),
    (tk.PhotoImage(file="Atrebol.png"), 11, "A"),
]


# ---------- BOTONS ----------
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


boto_plantarse2 = tk.Button(
    finestra_mare,
    text="Plantar-se i seguir",
    font=("Arial", 16, "bold"),
    command=plantarse2
)


boto_sessio = tk.Button(
    finestra_mare,
    text="Iniciar sessió",
    font=("Arial", 16, "bold"),
    command=iniciar_sessio
)


text_aposta = tk.Label(
    finestra_mare,
    text="Aposta:",
    font=("Arial", 14, "bold")
)


entrada_aposta = tk.Entry(
    finestra_mare,
    font=("Arial", 14),
    width=10
)


boto_apostar = tk.Button(
    finestra_mare,
    text="Apostar",
    font=("Arial", 16, "bold"),
    command=apostar
)


# ---------- COLOCAR BOTONS ----------
canvas.create_window(400, 900, window=boto_carta)
canvas.create_window(850, 900, window=boto_plantarse)
canvas.create_window(850, 850, window=boto_plantarse2)
canvas.create_window(625, 725, window=boto_sessio)
canvas.create_window(500, 980, window=text_aposta)
canvas.create_window(625, 980, window=entrada_aposta)
canvas.create_window(780, 980, window=boto_apostar)

finestra_mare.mainloop()

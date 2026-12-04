
import tkinter as tk
import random
import json
import os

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
crupier_jugant = False

# ---------- USUARIS ----------
fitxer_puntuacions = "puntuacions.json"

# Comptes inicials
usuaris = {
    "iker": {"contrasenya": "1234", "saldo": 1000},
    "guim": {"contrasenya": "1234", "saldo": 1000}
}

usuari_actual = None

# Carregar els comptes guardats
if os.path.exists(fitxer_puntuacions):
    try:
        with open(fitxer_puntuacions, "r", encoding="utf-8") as fitxer:
            dades_guardades = json.load(fitxer)

        for nom, dades in dades_guardades.items():

            if isinstance(dades, (int, float)):
                if nom in usuaris:
                    usuaris[nom]["saldo"] = int(dades)
                else:
                    usuaris[nom] = {
                        "contrasenya": "1234",
                        "saldo": int(dades)
                    }

            elif isinstance(dades, dict):
                usuaris[nom] = {
                    "contrasenya": str(
                        dades.get(
                            "contrasenya",
                            dades.get("password", "1234")
                        )
                    ),
                    "saldo": int(
                        dades.get(
                            "saldo",
                            dades.get("puntos", dades.get("punts", 1000))
                        )
                    )
                }

    except (json.JSONDecodeError, OSError, TypeError, ValueError):
        pass


def guardar_puntuacio():

    if usuari_actual is not None:

        usuaris[usuari_actual]["saldo"] = saldo_total

        with open(fitxer_puntuacions, "w", encoding="utf-8") as fitxer:
            json.dump(usuaris, fitxer, indent=4)


# ---------- FINALITZAR RONDA ----------
def finalitzar_ronda(resultat):

    global saldo_total, aposta, ronda_activa, crupier_jugant

    if not ronda_activa:
        return

    if resultat == "guanya":
        saldo_total += aposta * 2
        estat.config(text=f"Guanyes {aposta}!")

    elif resultat == "blackjack":
        saldo_total += int(aposta * 2.5)
        estat.config(
            text=f"BlackJack! Guanyes {int(aposta * 1.5)}!"
        )

    elif resultat == "empat":
        saldo_total += aposta
        estat.config(text="Empat, recuperes l'aposta")

    else:
        estat.config(text=f"Perds {aposta}")

    ronda_activa = False
    crupier_jugant = False
    aposta = 0

    saldo.config(text=f"Pressupost: {saldo_total}")

    guardar_puntuacio()

    boto_carta.config(state="disabled")
    boto_plantarse.config(state="disabled")
    boto_plantarse2.config(state="disabled")
    boto_apostar.config(state="disabled")
    entrada_aposta.config(state="disabled")

    # Preparar la següent ronda sense tancar el programa
    finestra_mare.after(2500, reiniciar_ronda)


# ---------- APOSTAR ----------
def apostar():

    global saldo_total, aposta, ronda_activa, crupier_jugant

    if usuari_actual is None:
        estat.config(
            text="Primer has d'iniciar sessió o crear un compte"
        )
        return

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
    crupier_jugant = False

    saldo.config(text=f"Pressupost: {saldo_total}")

    guardar_puntuacio()

    estat.config(text=f"Aposta: {aposta}")

    boto_apostar.config(state="disabled")
    entrada_aposta.config(state="disabled")

    boto_carta.config(state="normal")
    boto_plantarse.config(state="normal")
    boto_plantarse2.config(state="normal")


# ---------- DEMANAR CARTA ----------
def demanar():

    global puntuacio, asos, posicio_x
    global puntuacio_rival, asos_rival, posicio_x_rival

    if not ronda_activa or crupier_jugant:
        return

    # ---------- JUGADOR ----------
    imatge, valor, figura = random.choice(cartas)

    canvas.create_image(
        posicio_x,
        800,
        image=imatge,
        tags="cartas"
    )

    puntuacio += valor

    if figura == "A":
        asos += 1

    while puntuacio > 21 and asos > 0:
        puntuacio -= 10
        asos -= 1

    puntos.config(text=f"Puntuació: {puntuacio}")

    posicio_x += 100

    # ---------- CROUPIER ----------
    imatge_r, valor_r, figura_r = random.choice(cartas)

    canvas.create_image(
        1250 - posicio_x_rival,
        800,
        image=imatge_r,
        tags="cartas"
    )

    puntuacio_rival += valor_r

    if figura_r == "A":
        asos_rival += 1

    while puntuacio_rival > 21 and asos_rival > 0:
        puntuacio_rival -= 10
        asos_rival -= 1

    rival.config(text=f"Rival: {puntuacio_rival}")

    posicio_x_rival += 100

    # ---------- COMPROVAR RESULTAT ----------
    if puntuacio > 21:

        puntos.config(
            text=f"Puntuació: {puntuacio} - T'has passat!"
        )

        finalitzar_ronda("perd")

    elif puntuacio == 21:

        puntos.config(
            text="Puntuació: 21 - Et plantes automàticament"
        )

        jugar_crupier()

    elif puntuacio_rival > 21:

        rival.config(
            text=f"Rival: {puntuacio_rival} - Es passa, guanyes!"
        )

        finalitzar_ronda("guanya")


# ---------- TORN DEL CRUPIER ----------
def jugar_crupier():

    global crupier_jugant

    if not ronda_activa or crupier_jugant:
        return

    crupier_jugant = True

    boto_carta.config(state="disabled")
    boto_plantarse.config(state="disabled")
    boto_plantarse2.config(state="disabled")

    estat.config(text="El crupier està jugant...")

    # Les cartes apareixen una per una
    finestra_mare.after(700, demanar_carta_crupier)


# ---------- DEMANAR CARTA DEL CRUPIER ----------
def demanar_carta_crupier():

    global puntuacio_rival, asos_rival, posicio_x_rival

    if not ronda_activa:
        return

    # El crupier demana cartes fins arribar a 17
    if puntuacio_rival < 17:

        imatge_r, valor_r, figura_r = random.choice(cartas)

        canvas.create_image(
            1250 - posicio_x_rival,
            800,
            image=imatge_r,
            tags="cartas"
        )

        puntuacio_rival += valor_r

        if figura_r == "A":
            asos_rival += 1

        while puntuacio_rival > 21 and asos_rival > 0:
            puntuacio_rival -= 10
            asos_rival -= 1

        posicio_x_rival += 100

        rival.config(text=f"Rival: {puntuacio_rival}")

        # Si encara no arriba a 17, continua demanant cartes
        if puntuacio_rival < 17:

            finestra_mare.after(
                700,
                demanar_carta_crupier
            )

            return

    # ---------- RESULTAT FINAL ----------

    if puntuacio_rival > 21:

        rival.config(
            text=f"Rival: {puntuacio_rival} - S'ha passat!"
        )

        puntos.config(
            text=f"Puntuació: {puntuacio} - Has guanyat!"
        )

        finalitzar_ronda("guanya")

    elif puntuacio > puntuacio_rival:

        puntos.config(
            text=f"Puntuació: {puntuacio} - Has guanyat!"
        )

        finalitzar_ronda("guanya")

    elif puntuacio < puntuacio_rival:

        puntos.config(
            text=f"Puntuació: {puntuacio} - Has perdut!"
        )

        finalitzar_ronda("perd")

    else:

        puntos.config(
            text=f"Puntuació: {puntuacio} - Empat!"
        )

        finalitzar_ronda("empat")


# ---------- PLANTAR-SE ----------
def plantarse():

    if ronda_activa:

        canvas_plantarse = tk.Label(
            finestra_mare,
            text="T'has plantat",
            font=("Arial", 32, "bold")
        )

        canvas.create_window(
            627,
            825,
            window=canvas_plantarse
        )

        jugar_crupier()


# ---------- PLANTAR-SE I SEGUIR ----------
def plantarse2():

    plantarse()


# ---------- REINICIAR RONDA ----------
def reiniciar_ronda():

    global puntuacio, asos, posicio_x
    global puntuacio_rival, asos_rival, posicio_x_rival
    global crupier_jugant

    puntuacio = 0
    asos = 0
    posicio_x = 150

    puntuacio_rival = 0
    asos_rival = 0
    posicio_x_rival = 150

    crupier_jugant = False

    canvas.delete("cartas")
    canvas.delete("missatge")
    canvas.delete("reiniciar")

    puntos.config(text="Puntuació: 0")
    rival.config(text="Crupier: 0")

    boto_carta.config(state="disabled")
    boto_plantarse.config(state="disabled")
    boto_plantarse2.config(state="disabled")

    if saldo_total <= 0:

        estat.config(text="T'has quedat sense saldo!")

        boto_apostar.config(state="disabled")
        entrada_aposta.config(state="disabled")

    elif usuari_actual is None:

        estat.config(text="Inicia sessió per jugar")

        boto_apostar.config(state="disabled")
        entrada_aposta.config(state="disabled")

    else:

        boto_apostar.config(state="normal")
        entrada_aposta.config(state="normal")

        entrada_aposta.delete(0, tk.END)

        estat.config(
            text="Fes la teva aposta per començar"
        )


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

    fons2 = tk.PhotoImage(
        file="fondo_iniciarsesion.png"
    )

    canvas_sessio.create_image(
        0,
        0,
        image=fons2,
        anchor="nw"
    )

    canvas_sessio.image = fons2

    titol = tk.Label(
        finestra_sessio,
        text="INICIAR SESSIÓ",
        font=("Arial", 20, "bold")
    )

    canvas_sessio.create_window(
        250,
        50,
        window=titol
    )

    tk.Label(
        finestra_sessio,
        text="Usuari"
    ).place(x=220, y=120)

    entrada_usuari = tk.Entry(finestra_sessio)

    entrada_usuari.place(
        x=180,
        y=150
    )

    tk.Label(
        finestra_sessio,
        text="Contrasenya"
    ).place(x=210, y=200)

    entrada_contrasenya = tk.Entry(
        finestra_sessio,
        show="*"
    )

    entrada_contrasenya.place(
        x=180,
        y=230
    )

    missatge_login = tk.Label(
        finestra_sessio,
        text="",
        fg="red"
    )

    missatge_login.place(
        x=100,
        y=390
    )

    # ---------- VALIDAR SESSIÓ ----------
    def validar_sessio():

        global saldo_total, usuari_actual

        nom = entrada_usuari.get().strip().lower()

        contrasenya = entrada_contrasenya.get()

        if (
            nom in usuaris
            and usuaris[nom]["contrasenya"] == contrasenya
        ):

            usuari_actual = nom

            saldo_total = usuaris[nom]["saldo"]

            saldo.config(
                text=f"Pressupost: {saldo_total}"
            )

            estat.config(
                text=f"Benvingut, {nom}!"
            )

            boto_sessio.config(
                state="disabled"
            )

            boto_apostar.config(
                state="normal"
            )

            entrada_aposta.config(
                state="normal"
            )

            finestra_sessio.destroy()

        else:

            missatge_login.config(
                text="Usuari o contrasenya incorrectes",
                fg="red"
            )

    # ---------- CREAR COMPTE ----------
    def crear_compte():

        nom = entrada_usuari.get().strip().lower()

        contrasenya = entrada_contrasenya.get()

        if not nom or not contrasenya:

            missatge_login.config(
                text="Omple el nom i la contrasenya",
                fg="red"
            )

            return

        if " " in nom:

            missatge_login.config(
                text="El nom no pot tenir espais",
                fg="red"
            )

            return

        if nom in usuaris:

            missatge_login.config(
                text="Aquest usuari ja existeix",
                fg="red"
            )

            return

        if len(contrasenya) < 4:

            missatge_login.config(
                text="La contrasenya ha de tenir 4 caràcters o més",
                fg="red"
            )

            return

        usuaris[nom] = {
            "contrasenya": contrasenya,
            "saldo": 1000
        }

        # Guardar el nou compte
        with open(
            fitxer_puntuacions,
            "w",
            encoding="utf-8"
        ) as fitxer:

            json.dump(
                usuaris,
                fitxer,
                indent=4
            )

        missatge_login.config(
            text="Compte creat! Ja pots iniciar sessió.",
            fg="green"
        )

    # ---------- BOTÓ ENTRAR ----------
    boto_entrar = tk.Button(
        finestra_sessio,
        text="Entrar",
        font=("Arial", 12, "bold"),
        command=validar_sessio
    )

    boto_entrar.place(x=155,y=290)

    # ---------- BOTÓ CREAR COMPTE ----------
    boto_crear = tk.Button(
        finestra_sessio,
        text="Crear compte",
        font=("Arial", 12, "bold"),
        command=crear_compte
    )

    boto_crear.place(x=250,y=290)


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
fons = tk.PhotoImage(
    file="fondo_blackjack.png"
)

canvas.create_image(0,0,image=fons,anchor="nw")


# ---------- SALDO ----------
saldo = tk.Label(
    finestra_mare,
    text=f"Pressupost: {saldo_total}",
    font=("Arial", 14, "bold")
)

canvas.create_window(625,100,window=saldo)

# ---------- PUNTUACIÓ JUGADOR ----------
puntos = tk.Label(
    finestra_mare,
    text="Puntuació: 0",
    font=("Arial", 14, "bold")
)

canvas.create_window(625,150,window=puntos)

# ---------- PUNTUACIÓ RIVAL ----------
rival = tk.Label(
    finestra_mare,
    text="Crupier: 0",
    font=("Arial", 14, "bold")
)

canvas.create_window(625,200,window=rival)


# ---------- ESTAT ----------
estat = tk.Label(
    finestra_mare,
    text="Inicia sessió per començar",
    font=("Arial", 14, "bold")
)

canvas.create_window(625,250,window=estat)


cartas_reiniciadas = []

cartas = [
    
    #-------------------2----------------------#
    (tk.PhotoImage(file="2cor.png"), 2, "2"),
    (tk.PhotoImage(file="2picas.png"), 2, "2"),
    (tk.PhotoImage(file="2rombos.png"), 2, "2"),
    (tk.PhotoImage(file="2trebol.png"), 2, "2"),
    #-------------------3----------------------#
    (tk.PhotoImage(file="3cor.png"), 3, "3"),
    (tk.PhotoImage(file="3picas.png"), 3, "3"),
    (tk.PhotoImage(file="3rombos.png"), 3, "3"),
    (tk.PhotoImage(file="3trebol.png"), 3, "3"),
    #-------------------4----------------------#
    (tk.PhotoImage(file="4cor.png"), 4, "4"),
    (tk.PhotoImage(file="4picas.png"), 4, "4"),
    (tk.PhotoImage(file="4rombos.png"), 4, "4"),
    (tk.PhotoImage(file="4trebol.png"), 4, "4"),
    #-------------------5----------------------#
    (tk.PhotoImage(file="5cor.png"), 5, "5"),
    (tk.PhotoImage(file="5picas.png"), 5, "5"),
    (tk.PhotoImage(file="5rombos.png"), 5, "5"),
    (tk.PhotoImage(file="5trebol.png"), 5, "5"),
    #-------------------6----------------------#
    (tk.PhotoImage(file="6cor.png"), 6, "6"),
    (tk.PhotoImage(file="6picas.png"), 6, "6"),
    (tk.PhotoImage(file="6rombos.png"), 6, "6"),
    (tk.PhotoImage(file="6trebol.png"), 6, "6"),
    #-------------------7----------------------#
    (tk.PhotoImage(file="7cor.png"), 7, "7"),
    (tk.PhotoImage(file="7picas.png"), 7, "7"),
    (tk.PhotoImage(file="7rombos.png"), 7, "7"),
    (tk.PhotoImage(file="7trebol.png"), 7, "7"),
    #-------------------8---------------------#
    (tk.PhotoImage(file="8cor.png"), 8, "8"),
    (tk.PhotoImage(file="8picas.png"), 8, "8"),
    (tk.PhotoImage(file="8rombos.png"), 8, "8"),
    (tk.PhotoImage(file="8trebol.png"), 8, "8"),
    #--------------------9---------------------#
    (tk.PhotoImage(file="9cor.png"), 9, "9"),
    (tk.PhotoImage(file="9picas.png"), 9, "9"),
    (tk.PhotoImage(file="9rombos.png"), 9, "9"),
    (tk.PhotoImage(file="9trebol.png"), 9, "9"),
    #--------------------10---------------------#
    (tk.PhotoImage(file="10cor.png"), 10, "10"),
    (tk.PhotoImage(file="10picas.png"), 10, "10"),
    (tk.PhotoImage(file="10rombos.png"), 10, "10"),
    (tk.PhotoImage(file="10trebol.png"), 10, "10"),
    #-------------------J----------------------#
    (tk.PhotoImage(file="Jcor.png"), 10, "J"),
    (tk.PhotoImage(file="Jpicas.png"), 10, "J"),
    (tk.PhotoImage(file="Jrombos.png"), 10, "J"),
    (tk.PhotoImage(file="Jtrebol.png"), 10, "J"),
    #--------------------Q----------------------#
    (tk.PhotoImage(file="Qcor.png"), 10, "Q"),
    (tk.PhotoImage(file="Qpicas.png"), 10, "Q"),
    (tk.PhotoImage(file="Qrombos.png"), 10, "Q"),
    (tk.PhotoImage(file="Qtrebol.png"), 10, "Q"),
    #-------------------K------------------------#
    (tk.PhotoImage(file="Kcor.png"), 10, "K"),
    (tk.PhotoImage(file="Kpicas.png"), 10, "K"),
    (tk.PhotoImage(file="Krombos.png"), 10, "K"),
    (tk.PhotoImage(file="Ktrebol.png"), 10, "K"),
    #-----------------------A--------------------#
    (tk.PhotoImage(file="Acor.png"), 11, "A"),
    (tk.PhotoImage(file="Apicas.png"), 11, "A"),
    (tk.PhotoImage(file="Arombos.png"), 11, "A"),
    (tk.PhotoImage(file="Atrebol.png"), 11, "A"),
    #--------------------------------------------#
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
    command=plantarse2,
    state="disabled"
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


# ---------- COLOCAR BOTONS ----------
canvas.create_window(400,900,window=boto_carta)
canvas.create_window(850,900,window=boto_plantarse)
canvas.create_window(850,850,window=boto_plantarse2)
canvas.create_window(625,725,window=boto_sessio)
canvas.create_window(500,980,window=text_aposta)
canvas.create_window(625,980,window=entrada_aposta)
canvas.create_window(780,980,window=boto_apostar)

finestra_mare.mainloop()

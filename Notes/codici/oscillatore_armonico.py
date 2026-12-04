# Importazione delle librerie necessarie
from dataclasses import dataclass  # Strumento per definire strutture dati
import numpy as np  # Libreria per il calcolo scientifico e array vettoriali
import matplotlib.pyplot as plt  # Libreria per la creazione di grafici

@dataclass 
class PuntoMateriale:
    # Rappresenta lo stato dinamico (posizione, velocità) di un punto materiale in 1D
    x: float  # Posizione del punto materiale
    v: float  # Velocità del punto materiale
    omega: float = 1.0  # Frequenza angolare del punto materiale (valore di default: 1.0)
    
    # Il decoratore @property trasforma il metodo 'stato' in un attributo calcolato
    # in sola lettura: permette di scrivere p.stato (senza parentesi tonde)
    # ricalcolando al volo l'array [x, v] dai valori correnti di self.x e self.v,
    # evitando di duplicare i dati in memoria e prevenendo disallineamenti.
    
    @property 
    def stato(self) -> np.ndarray: # -> np.ndarray indica che il metodo restituisce un array numpy (Return type annotation)
        # Restituisce lo stato dinamico del punto materiale come array numpy
        return np.array([self.x, self.v], dtype=float)  # Array di tipo float contenente [posizione, velocità]
    
    # Il parametro 'self' rappresenta l'istanza specifica della classe su cui
    # viene chiamato il metodo (es. l'oggetto 'p' in p.energia()). Python lo
    # passa automaticamente come primo argomento, permettendo al metodo di
    # leggere e manipolare gli attributi interni (self.x, self.v, self.omega)
    # propri di quel particolare punto materiale.
    
    def energia(self) -> float: # 
        #Calcola l'energia meccanica specifica E / m = 0.5 * (v^2 + omega^2 * x^2).
        return 0.5 * (self.v**2 + (self.omega * self.x)**2)
    
def derivata_oscillatore(u, t, omega: float = 1.0) -> np.ndarray:
    #Calcola il membro destro f(u, t) del sistema di ODE dell'oscillatore armonico:
    #u = [x, v]  -->  du/dt = [v, -omega^2 * x].
    
    x, v = u
    return np.array([v, -(omega ** 2) * x], dtype=float)

# Procedo con gli integratori temporali generici

# ==============================================================================
# Tutte le funzioni seguenti avanzano lo stato vettoriale 'u' (array NumPy)
# dall'istante 't' all'istante 't + dt' senza dipendere dal problema fisico
# specifico: la fisica del sistema è interamente racchiusa nella funzione 'f'.
# ==============================================================================

def passo_eulero(f, u, t, dt): 
    # Metodo di Eulero esplicito (I ordine in dt).
    # Approssima la traiettoria u(t) sull'intervallo [t, t + dt] con la retta
    # tangente calcolata esclusivamente nel punto iniziale (u, t).
    
    # Calcola la derivata all'inizio dell'intervallo: f(u_n, t_n)
    # e compie un passo intero dt lungo tale direzione.
    # Errore locale di troncatura: O(dt^2); errore globale: O(dt).
    # Nota: per sistemi conservativi (come l'oscillatore armonico) introduce
    # una deriva energetica positiva sistematica (instabilità numerica).
    return u+ dt * f(u,t) 

def passo_eulero_modificato(f, u, t, dt):
    
    # Metodo di Eulero modificato / del punto medio (II ordine in dt).
    # Schema predittore-correttore a due stadi: stima lo stato a metà passo
    # e utilizza la pendenza centrale per eseguire il passo completo.

    # 1. Fase di PREDIZIONE: avanza di mezzo passo (0.5 * dt) usando la
    #    tangente iniziale f(u, t) per stimare lo stato intermedio u^(1)
    #    all'istante t + dt/2.
    u_mezzo = u + 0.5 * dt * f(u, t)

    # 2. Fase di CORREZIONE: valuta la pendenza nel punto medio (u_mezzo, t + dt/2)
    #    e usa questa pendenza centrale (che approssima meglio la pendenza media
    #    sull'intero intervallo) per avanzare dal punto originale 'u' di un passo dt.
    #    Errore locale: O(dt^3); errore globale: O(dt^2).
    return u + dt * f(u_mezzo, t + 0.5 * dt)

def passo_rk2(f, u, t, dt):
    
    # Metodo Runge-Kutta del II ordine / schema di Heun (II ordine in dt).
    # Corrisponde alla scelta dei pesi a_20 = a_21 = 1/2, a_10 = c_2 = 1 nella
    # famiglia RK2: utilizza la media aritmetica tra pendenza iniziale e finale.
    
    # 1. Calcola la pendenza k1 nel punto iniziale (u, t)
    k1 = f(u, t)

    # 2. Esegue un passo di prova completo di ampiezza dt lungo k1 per stimare
    #    la posizione di arrivo provvisoria u^(1) all'istante t + dt
    u_pred = u + dt * k1

    # 3. Calcola la pendenza k2 nel punto di arrivo provvisorio (u_pred, t + dt)
    k2 = f(u_pred, t + dt)

    # 4. Avanza a partire da 'u' usando la media aritmetica delle due pendenze
    #    (analogo alla regola dei trapezi nell'integrazione definita).
    #    Errore locale: O(dt^3); errore globale: O(dt^2).
    return u + 0.5 * dt * (k1 + k2)

def passo_rk4(f, u, t, dt):
    
    # Metodo Runge-Kutta classico del IV ordine (IV ordine in dt).
    # Combina quattro valutazioni del campo vettoriale (inizio, due al centro,
    # fine intervallo) con pesi di Simpson (1, 2, 2, 1) / 6.
    
    # Nota di notazione: qui k1, k2, k3, k4 sono già moltiplicati per dt, quindi
    # rappresentano direttamente gli INCREMENTI (spostamenti) nello spazio delle fasi.

    # 1. Incremento k1 basato sulla pendenza all'inizio dell'intervallo (t)
    k1 = dt * f(u, t)

    # 2. Incremento k2 basato sulla pendenza a metà intervallo (t + dt/2),
    #    raggiunto spostandosi di mezzo incremento k1
    k2 = dt * f(u + 0.5 * k1, t + 0.5 * dt)

    # 3. Incremento k3 basato su una seconda stima a metà intervallo (t + dt/2),
    #    ottenuta correggendo il punto medio tramite k2
    k3 = dt * f(u + 0.5 * k2, t + 0.5 * dt)

    # 4. Incremento k4 basato sulla pendenza all'estremo finale (t + dt),
    #    stimato compiendo un passo intero con k3
    k4 = dt * f(u + k3, t + dt)

    # 5. Media pesata finale: cancella tutti i termini dell'espansione di Taylor
    #    fino all'ordine dt^4. Errore locale: O(dt^5); errore globale: O(dt^4).
    return u + (k1 + 2.0 * k2 + 2.0 * k3 + k4) / 6.0


# Dizionario di dispatch: associa a ciascuna etichetta testuale il riferimento
# diretto (senza parentesi tonde) alla rispettiva funzione integratrice.
# Permette di iterare in modo uniforme su tutti gli algoritmi nel ciclo di test.
INTEGRATORI = {
    "Eulero": passo_eulero,
    "Eulero Modificato": passo_eulero_modificato,
    "Runge-Kutta 2": passo_rk2,
    "Runge-Kutta 4": passo_rk4,
}

# ==============================================================================
# MOTORE DI INTEGRAZIONE TEMPORALE SU N PERIODI
# ==============================================================================

def integra_oscillatore(passo_fn, x0=1.0, v0=0.0, omega=1.0, dt=0.05, n_periodi=10):
    
    # Integra il moto dell'oscillatore armonico per 'n_periodi' utilizzando
    # lo schema numerico passato tramite 'passo_fn'.
    
    # 1. Inizializzazione dello stato fisico ed energia meccanica iniziale E0
    p = PuntoMateriale(x=x0, v=v0, omega=omega)
    E0 = p.energia()

    # 2. Calcolo del periodo T = 2*pi/omega e del numero totale di passi temporali
    T = 2.0 * np.pi / omega
    n_passi = int(n_periodi * T / dt)

    # 3. Pre-allocazione degli array NumPy per memorizzare la storia temporale
    #    (molto più efficiente rispetto all'uso di liste Python con .append())
    tempi = np.zeros(n_passi + 1)
    posizioni = np.zeros(n_passi + 1)
    velocita = np.zeros(n_passi + 1)
    err_energia = np.zeros(n_passi + 1)

    # Salvataggio delle condizioni iniziali all'indice 0 (t = 0)
    posizioni[0], velocita[0] = p.x, p.v

    # Funzione wrapper (lambda) che fissa il parametro 'omega' in modo da
    # adattare derivata_oscillatore(u, t, omega) alla firma standard f(u, t)
    # richiesta dagli integratori generici.
    f_sistema = lambda u, t: derivata_oscillatore(u, t, omega=omega)

    # 4. Ciclo principale di avanzamento temporale
    t = 0.0
    for i in range(1, n_passi + 1):
        # Esegue un passo dt sullo stato attuale [p.x, p.v] e aggiorna il punto
        u_nuovo = passo_fn(f_sistema, p.stato, t, dt)
        p.x, p.v = u_nuovo
        t += dt

        # Registra tempo, posizione, velocità ed errore relativo sull'energia
        # normalizzato sul tempo: |E(t) - E0| / (E0 * t)
        tempi[i] = t
        posizioni[i] = p.x
        velocita[i] = p.v
        err_energia[i] = abs(p.energia() - E0) / (E0 * t)

    return tempi, posizioni, velocita, err_energia


# ==============================================================================
# ESECUZIONE DEL CONFRONTO E RAPPRESENTAZIONE GRAFICA
# ==============================================================================

if __name__ == "__main__":
    # Esegue la simulazione per tutti e 4 gli integratori salvando i risultati
    # in un dizionario indicizzato dal nome del metodo
    risultati = {}
    for nome, fn in INTEGRATORI.items():
        risultati[nome] = integra_oscillatore(
            fn, x0=1.0, v0=0.0, omega=1.0, dt=0.05, n_periodi=10
        )

    # --- FIGURA 1: Orbite nello spazio delle fasi [x(t), v(t)] ---
    fig1, axes = plt.subplots(2, 2, figsize=(10, 9))
    for ax, (nome, (_, x_arr, v_arr, _)) in zip(axes.flat, risultati.items()):
        ax.plot(x_arr, v_arr, color="#18314F", lw=1.2)
        ax.set_title(nome)
        ax.set_xlabel("x")
        ax.set_ylabel("v")
        ax.set_aspect("equal", adjustable="datalim")  # Mantiene le circonferenze non deformate
        ax.grid(True, ls=":", alpha=0.6)

    fig1.suptitle(r"Spazio delle fasi $[x(t), v(t)]$ su $10\,T$ ($\Delta t = 0.05$)")
    plt.tight_layout()
    # Decommenta la riga seguente per esportare il PDF vettoriale per LaTeX:
    fig1.savefig("../Figure/fasi_oscillatore.pdf", bbox_inches="tight")

    # --- FIGURA 2: Deriva energetica normalizzata |dE / E0| / t (scala log) ---
    fig2, ax = plt.subplots(figsize=(9, 5))
    colori = ["#D9534F", "#2A7F7F", "#F0AD4E", "#18314F"]
    for (nome, (t_arr, _, _, err_E)), col in zip(risultati.items(), colori):
        # Si parte dall'indice 1 (t > 0) per evitare la divisione per t = 0
        ax.semilogy(t_arr[1:], err_E[1:], lw=1.8, color=col, label=nome)

    ax.set_title(r"Deriva energetica normalizzata $|\Delta E / E_0| / t$ ($\Delta t = 0.05$)")
    ax.set_xlabel("t")
    ax.set_ylabel(r"$|\Delta E / E_0| / t$")
    ax.grid(True, which="both", ls=":", alpha=0.6)
    ax.legend()

    plt.tight_layout()
    # Decommenta la riga seguente per esportare il PDF vettoriale per LaTeX:
    #fig2.savefig("../Figure/energia_oscillatore.pdf", bbox_inches="tight")

    plt.show()
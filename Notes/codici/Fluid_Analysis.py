# Importazione delle librerie
import numpy as np  # Libreria per il calcolo scientifico e array vettoriali
import matplotlib.pyplot as plt  # Libreria per la creazione di grafici
from dataclasses import dataclass  # Strumento per definire strutture dati

# Creazione della Data-Class
@dataclass
class Gas1D:
    """Struttura dati vettoriale per la catena 1D di N particelle."""
    N: int               # Numero totale di particelle
    m1: float            # Massa della prima specie
    m2: float            # Massa della seconda specie
    m: np.ndarray        # Array delle masse
    x: np.ndarray        # Array delle posizioni in [0, 1]
    v: np.ndarray        # Array delle velocità in [-1, 1]
    specie: np.ndarray   # Identificativo della specie (1 o 2)
    
# Assegnazione dei parametri della simulazione
N = 200000 # Numero totale di particelle
N_COLL = 1_000_000_000_000  # Numero di collisioni da simulare
M1, M2 = 1.0, 2.0  # Masse delle due specie
CAMPIONA_DA = 200_000  # Soglia di termalizzazione per il campionamento
PASSO_CAMP = 500 # Passo di campionamento per la raccolta dei dati

# Inizializzazione della catena di particelle
np.random.seed(44) # Imposta il seed per la riproducibilità dei risultati
x = np.linspace(1 / (N + 1), N / (N + 1), N)  # Posizioni equidistanti in (0, 1)
v = 2.0 * (np.random.random(N) - 0.5)  # Velocità uniformi in [-1, 1)

specie = np.ones(N, dtype=int)   # Assegnazione alternata delle due specie
specie[1::2] = 2 # Assegnazione alternata delle due specie (1 e 2)
m = np.where(specie == 1, M1, M2) # Assegnazione delle masse in base alla specie

gas = Gas1D(N=N, m1=M1, m2=M2, m=m, x=x, v=v, specie=specie) # Creazione dell'oggetto Gas1D con i parametri iniziali

# Salvataggio dei dati iniziali in un file di testo
np.savetxt("gas1D_initial.txt", np.column_stack((gas.x, gas.v, gas.specie)), header="x v specie", comments='') 

# Salvataggio delle velocità iniziali per il confronto finale
v1_init = gas.v[gas.specie == 1].copy() # Salvataggio delle velocità iniziali della specie 1
v2_init = gas.v[gas.specie == 2].copy() # Salvataggio delle velocità iniziali della specie 2
campioni_v1 = [] # Lista per i campioni di velocità della specie 1
campioni_v2 = [] # Lista per i campioni di velocità della specie 2

# Array di supporto per posizioni e velocità relative (incluso bordo x=1)
dx = np.empty(N + 1) # Array per le differenze di posizione tra particelle adiacenti
dv = np.empty(N + 1) # Array per le differenze di velocità tra particelle adiacenti

# Ciclo principale per simulare le collisioni (Event-Driven Molecular Dynamics)
for step in range(N_COLL):
    # Calcolo delle distanze relative tra particelle adiacenti e ai bordi
    dx[0], dv[0] = gas.x[0], gas.v[0]              # Bordo inferiore (x=0)
    dx[1:N] = gas.x[1:] - gas.x[:-1]               # Distanze relative interne
    dv[1:N] = gas.v[1:] - gas.v[:-1]               # Velocità relative interne
    dx[N], dv[N] = 1.0 - gas.x[-1], -gas.v[-1]     # Bordo superiore (x=1)
    
    # Calcolo dei tempi di collisione (solo per coppie in avvicinamento)
    dt = np.where(dv < -1e-15, -dx / dv, np.inf) # Tempi di collisione positivi per coppie in avvicinamento
    icoll = int(np.argmin(dt))                     # Indice del primo urto
    dt_min = dt[icoll]                             # Intervallo fino all'urto
    
    # Aggiornamento delle posizioni al tempo t + dt_min
    gas.x += gas.v * dt_min 

    # Aggiornamento delle velocità dopo l'urto elastico
    if icoll == 0:
        gas.v[0] = -gas.v[0]                       # Rimbalzo parete sinistra
    elif icoll == N:
        gas.v[-1] = -gas.v[-1]                     # Rimbalzo parete destra
    else:
        i1, i2 = icoll - 1, icoll
        m1, m2 = gas.m[i1], gas.m[i2]
        v1, v2 = gas.v[i1], gas.v[i2]
        v_cm = (m1 * v1 + m2 * v2) / (m1 + m2)
        gas.v[i1] = (m2 / (m1 + m2)) * (v2 - v1) + v_cm
        gas.v[i2] = -(m1 / (m1 + m2)) * (v2 - v1) + v_cm

    # Campionamento statistico all'equilibrio
    if step >= CAMPIONA_DA and step % PASSO_CAMP == 0:
        campioni_v1.append(gas.v[gas.specie == 1].copy())
        campioni_v2.append(gas.v[gas.specie == 2].copy())

v1_eq = np.concatenate(campioni_v1)
v2_eq = np.concatenate(campioni_v2)

# Calcolo delle distribuzioni teoriche di Maxwell-Boltzmann
v2_init_medio = 1.0 / 3.0  # Valor medio iniziale di v^2 per distribuzione uniforme
v_th1 = np.sqrt((1.0 + M2 / M1) * v2_init_medio) # Calcolo della velocità termica per la specie 1
v_th2 = np.sqrt((1.0 + M1 / M2) * v2_init_medio) # Calcolo della velocità termica per la specie 2

v_grid = np.linspace(-4, 4, 400) # Creazione di un array di velocità per il confronto con la distribuzione teorica
mb_1 = (1.0 / (np.sqrt(np.pi) * v_th1)) * np.exp(-(v_grid**2) / (v_th1**2)) # Distribuzione di Maxwell-Boltzmann per la specie 1
mb_2 = (1.0 / (np.sqrt(np.pi) * v_th2)) * np.exp(-(v_grid**2) / (v_th2**2)) # Distribuzione di Maxwell-Boltzmann per la specie 2

# Rappresentazione grafica
fig, axes = plt.subplots(1, 2, figsize=(12, 5)) # Creazione di una figura con due pannelli affiancati

# Pannello sinistro: distribuzione iniziale
axes[0].hist(v1_init, bins=25, density=True, histtype="step", color="#18314F", lw=1.8, label="Specie 1 (m=1)") # Traccia l'istogramma delle velocità iniziali della specie 1
axes[0].hist(v2_init, bins=25, density=True, histtype="step", color="#FF5733", lw=1.8, label="Specie 2 (m=9)") # Traccia l'istogramma delle velocità iniziali della specie 2
axes[0].set_title(f"Distribuzione iniziale (N={N})") # Imposta il titolo del pannello sinistro
axes[0].set_xlabel("v") # Etichetta dell'asse x
axes[0].set_ylabel("Densità di probabilità f(v)") # Etichetta dell'asse y
axes[0].set_xlim(-2, 2) # Limiti dell'asse x
axes[0].legend() # Aggiunge la legenda al pannello sinistro

# Pannello destro: equilibrio termodinamico in scala logaritmica
axes[1].hist(v1_eq, bins=60, density=True, histtype="step", linestyle="--", color="#18314F", lw=1.5, label="Simulazione m=1") # Traccia l'istogramma delle velocità della specie 1 all'equilibrio
axes[1].hist(v2_eq, bins=60, density=True, histtype="step", linestyle="--", color="#555555", lw=1.5, label="Simulazione m=9") # Traccia l'istogramma delle velocità della specie 2 all'equilibrio
axes[1].plot(v_grid, mb_1, color="#FF5733", lw=1.8, label="Teoria M-B (m=1)") # Traccia la distribuzione teorica di Maxwell-Boltzmann per la specie 1
axes[1].plot(v_grid, mb_2, color="#18314F", lw=1.8, label="Teoria M-B (m=9)") # Traccia la distribuzione teorica di Maxwell-Boltzmann per la specie 2
axes[1].set_yscale("log") # Imposta la scala logaritmica per l'asse y
axes[1].set_ylim(1e-4, 2) # Imposta i limiti dell'asse y in scala logaritmica
axes[1].set_xlim(-4, 4) # Imposta i limiti dell'asse x
axes[1].set_title(f"Equilibrio dopo {N_COLL} collisioni") # Imposta il titolo del pannello destro
axes[1].set_xlabel("v") # Etichetta dell'asse x
axes[1].set_ylabel("Densità di probabilità f(v)") # Etichetta dell'asse y
axes[1].legend() # Aggiunge la legenda al pannello destro

plt.tight_layout() # Ottimizza il layout della figura per evitare sovrapposizioni
plt.show() # Mostra la figura con i due pannelli affiancati
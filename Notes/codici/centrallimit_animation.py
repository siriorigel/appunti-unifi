# Importiamo le librerie necessarie
import numpy as np # Libreria per il calcolo scientifico e l'analisi numerica
import matplotlib.pyplot as plt # Libreria per la creazione di grafici e visualizzazioni
import time # Libreria per la gesitone delle pause temporali

# Impostiamo i parametri della simulazione
K = 100 # Numero di intervalli (bin) dell'istogramma
N = 1_000_000 # Numero totale di esperimenti (campioni)
minh = 0.0 # Estremo inferiore del dominio
maxh = 1.0 # Estremo superiore del dominio

dx = (maxh - minh) / K # Larghezza di ciascun intervallo (bin)

# Creiamo una figura per l'animazione
plt.ion() # Abilitiamo la modalità interattiva per l'animazione
fig, ax = plt.subplots(figsize=(8, 5)) # Creiamo una figura e un set di assi per il grafico
centri = np.linspace(minh + dx/2, maxh - dx/2, K) # Calcoliamo i punti centrali di ciascun bin
line, = ax.plot([], [], color="#18314F", lw=1.8) # Creiamo una linea iniziale vuota per l'istogramma
ax.set_xlim(minh, maxh) # Impostiamo i limiti dell'asse x
ax.set_ylim(0, 3) # Impostiamo i limiti dell'asse y

ax.set_xlabel("x") # Etichetta dell'asse x
ax.set_ylabel("Densità di probabilità f(x)") # Etichetta dell'asse y

# Generazione di campione di medie di variabili uniformi
for M in range(1,20):
    numeri = np.random.uniform(low=0.0, high=1.0, size=(N, M)) # Genera una matrice (N, M) di numeri uniformi in [0.0, 1.0)
    medie = np.mean(numeri, axis=1) # Calcola la media lungo le righe (axis=1) ottenendo N campioni
    
    # Creazione dell'istogramma e normalizzazione a densità di probabilità
    h, bin_edges = np.histogram(medie, 
                                bins=K, 
                                range=(minh, maxh)
                                ) # Calcola l'istogramma dei dati e normalizza a densità di probabilità

    # Normalizzazione a densità di probabilità
    y = h / (N * dx) # Calcola la densità di probabilità normalizzando i conteggi dell'istogramma

    line.set_data(centri, y) # Aggiorna i dati della linea dell'istogramma
    plt.title(f"Distribuzione delle medie di {M} variabili uniformi") # Imposta il titolo del grafico
    plt.pause(2) # Pausa per visualizzare l'animazione
plt.ioff() # Disabilita la modalità interattiva dopo l'animazione
plt.show() # Mostra il grafico finale
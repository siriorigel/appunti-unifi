# Importazione delle librerie
import numpy as np # Libreria per il calcolo scientifico e l'analisi numerica
import matplotlib.pyplot as plt # Libreria per la creazione di grafici e visualizzazioni
from scipy.stats import norm # Libreria per la distribuzione normale (gaussiana)

# Impostiamo i parametri della simulazione
K = 100 # Numero di intervalli (bin) dell'istogramma
N = 100_000 # Numero di campioni Monte Carlo
M = 5 # Numero di variabili uniformi da mediare

minh = 0.0 # Estremo inferiore del dominio
maxh = 1.0 # Estremo superiore del dominio

# Generazione dei campioni Monte Carlo e calcolo delle medie
np.random.seed(44) # Imposta il seed per la riproducibilità dei risultati
numeri = np.random.uniform(low=0.0, high=1.0, size=(N, M)) # Genera una matrice (N, M) di numeri uniformi in [0.0, 1.0)
medie = np.mean(numeri, axis=1) # Calcola la media lungo le righe (axis=1) ottenendo N campioni

# Creazione dell'istogramma e normalizzazione a densità di probabilità
dx = (maxh - minh) / K # Larghezza di ciascun intervallo (bin)
h, bin_edges = np.histogram(medie, 
                            bins=K, 
                            range=(minh, maxh)
                            ) # Calcola l'istogramma dei dati e normalizza a densità di probabilità

# Normalizzazione a densità di probabilità
y = h / (N * dx) # Calcola la densità di probabilità normalizzando i conteggi dell'istogramma

# Calcolo dei punti centrali di ciascun bin
bin_centers = (bin_edges[:-1] + bin_edges[1:]) * 0.5 # Calcola i punti centrali dei bin dell'istogramma

# Calcoliamo la gaussiana teorica per confronto
mu = 0.5 # Media teorica della distribuzione uniforme
sigma = np.sqrt(1/(12*M)) # Deviazione standard teorica della distribuzione delle medie di M variabili uniformi
gaussiana = norm.pdf(bin_centers, mu, sigma) # Calcola la densità di probabilità della gaussiana teorica

# Creazione del grafico
plt.figure(figsize=(8, 5)) # Crea una figura per il grafico
plt.plot(bin_centers, 
        y, 
        color="#18314F", 
        lw=1.8, 
        label="Istogramma delle medie"
        ) # Traccia l'istogramma delle medie
plt.plot(bin_centers, 
        gaussiana, 
        color="#FF5733", 
        lw=1.8, 
        label="Distribuzione gaussiana teorica"
        ) # Traccia la distribuzione gaussiana teorica
plt.title(f"Distribuzione delle medie di {M} variabili uniformi") # Imposta il titolo del grafico
plt.xlabel("x") # Etichetta dell'asse x
plt.ylabel("Densità di probabilità f(x)") # Etichetta dell'asse y
plt.legend() # Aggiunge la legenda al grafico
plt.show() # Mostra il grafico

# Importazione delle librerie necessarie
import numpy as np  # Libreria per il calcolo scientifico e array vettoriali
import matplotlib.pyplot as plt  # Libreria per la creazione di grafici

# Impostazione dei parametri della griglia
nx = 32 # Numero di punti della griglia
L = 2.0 * np.pi  # Lunghezza del dominio
dx = L / nx  # Passo di discretizzazione

# Costruzione dei punti x_i centrati nelle celle della griglia
i = np.arange(nx)  # Indici dei punti della griglia
x = dx * (i + 0.5)  # Coordinate dei punti centrati nelle celle della griglia

# Generazione di una funzione test e della sua derivata esata (per il confronto)
f = np.sin(x)
df_esatta = np.cos(x)

# Check rapido dei primi 3 valori
print("Passo dx: ", dx)
print("Primi 3 punti su x: ", x[:3])
print("Primi 3 valori di f: ", f[:3] )

# --- PASSO 2: Funzioni per le derivate con condizioni al bordo periodiche --- 

# Definizione della derivata di secondo ordine con condizioni al bordo periodiche
def derivata_ii_ordine(f, dx):
    # f_{i+1} è np.roll(f, -1) e f_{i-1} è np.roll(f, 1)
    return (np.roll(f, -1) - np.roll(f, 1)) / (2 * dx)

def derivata_iv_ordine(f, dx):
    a = 2.0 / 3.0
    b = -1.0 / 12.0
    term1 = a * (np.roll(f, -1) - np.roll(f, 1))
    term2 = b * (np.roll(f, -2) - np.roll(f, 2))
    return (term1 + term2) / dx

# Computazione delle due derivate numeriche
df_2 = derivata_ii_ordine(f, dx) # Chiamata della funzione per la computazione numerica della derivata di ii ordine
df_4 = derivata_iv_ordine(f, dx) # Chiamata della funzione per la computazione numerica della derivata di iv ordine

# Confrontiamo l'errore massimo rispetto a cos(x)
print("Errore max II ordine:", np.max(np.abs(df_2 - df_esatta)))
print("Errore max IV ordine:", np.max(np.abs(df_4 - df_esatta)))

# -- PASSO 3: Errore teorico, salvataggio su file e grafici ---

# Definizione delle derivate analitiche di ordine superiore per sin(x)
df3_esatta = -np.cos(x)
df5_esatta = np.cos(x)

# Errore numerico (calcolato) vs Errore di troncatura (teorico)
err_num_2 = df_2 - df_esatta
err_teo_2 = (dx**2 / 6.0) * df3_esatta

err_num_4 = df_4 - df_esatta
err_teo_4 = -(dx **4 /30.0) * df5_esatta

# Salvataggio su un file di testo delle informazioni
tabella = np.column_stack((x, f, df_2, err_num_2, err_teo_2, df_4, err_num_4, err_teo_4))
np.savetxt(
    "derivazione_risultati.txt",
    tabella,
    header="x f df_II err_num_II err_teo_II df_IV err_teo_IV",
    comments=""
)

# Grafici di confronto
fig, axes = plt.subplots(1, 2, figsize=(12,5))

# Pannello sinistro
axes[0].plot(x, err_num_2, "D", color="#18314F", markersize=5, label="Errore numerico")
axes[0].plot(x, err_teo_2, "--", color="#FF5733", lw=1.8, label=r"Teoria: $\Delta x^2 f^{(3)}/6$")
axes[0].set_title(f"N={nx} - Errore al II ordine")
axes[0].set_xlabel("x")
axes[0].set_ylabel(r"$\Delta f(x)$")
axes[0].legend()

# Pannello destro: IV ordine
axes[1].plot(x, err_num_4, "D", color="#18314F", markersize=5, label="Errore numerico")
axes[1].plot(x, err_teo_4, "--", color="#FF5733", lw=1.8, label=r"Teoria: $-\Delta x^4 f^{(5)}/30$")
axes[1].set_title(f"N={nx} - Errore al IV ordine")
axes[1].set_xlabel("x")
axes[1].set_ylabel(r"$\Delta f(x)$")
axes[1].legend()

plt.tight_layout()
plt.show()
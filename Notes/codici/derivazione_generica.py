# Importazione delle librerie
import numpy as np # Libreria per il calcolo scientifico e l'analisi numerica
import matplotlib.pyplot as plt # Libreria per la creazione di grafici

# Definzione di un dizionario dei pesi per le derivate finite di ordine superiore
diz_PESI_TAYLOR = {
    2: (0.5,), # Pesi per la derivata di secondo ordine
    4: (2.0 / 3.0, -1.0 / 12.0), # Pesi per la derivata di quarto ordine
    6: (3.0 / 4.0, -3.0 / 20.0, 1.0 / 60.0), # Pesi per la derivata di sesto ordine
    8: (4.0 / 5.0, -1.0 / 5.0, 4.0 / 105.0, -1.0 / 280.0), # Pesi per la derivata di ottavo ordine
}

def deriv1d(f, dx, ordine=4):
    """
    Calcola la derivata prima di una funzione f(x) utilizzando il metodo delle differenze finite.
    
    Parametri:
    f : array-like
        Valori della funzione da derivare.
    dx : float
        Passo di discretizzazione.
    ordine : int, opzionale
        Ordine della derivata (default è 4).
        
    Ritorna:
    df : array-like
        Derivata prima della funzione f(x).
    """
    if ordine not in diz_PESI_TAYLOR:
        raise ValueError(f"Ordine {ordine} non supportato. Scegliere tra {list(diz_PESI_TAYLOR.keys())}.")
    
    pesi = diz_PESI_TAYLOR[ordine]
    df = np.zeros_like(f)
    
    # Calcolo della derivata utilizzando i pesi specificati
    for i, coeff in enumerate(pesi):
        df += coeff * (np.roll(f, -(i + 1)) - np.roll(f, i + 1))
    
    return df / dx

def analizza_derivata(func, df_analitica, dominio=(0.0, 2.0 * np.pi), nx=64, ordine=4, nome_f="f(x)"):
    '''
    Costruisce una grigla di punti centrata su [x_min, x_max], calcola la derivata numerica di f(x) all'ordine scelto
    e confronta con la derivata analitica df_analitica.
    '''

    # Creazione della griglia di punti centrata
    x_min, x_max = dominio
    dx = (x_max - x_min) / nx
    x = np.linspace(x_min + dx / 2, x_max - dx / 2, nx)  # Punti centrati nelle celle della griglia
    
    # Valutazione della funzione e della sua derivata analitica
    f_val = func(x)
    df_esatta = df_analitica(x)
    df_num = deriv1d(f_val, dx, ordine=ordine)  # Calcolo della derivata numerica
    errore = df_num - df_esatta  # Calcolo dell'errore numerico
    
    print(f"[{nome_f} | nx={nx} | Ordine {ordine}] Errore massimo: {np.max(np.abs(errore)):.3e}")
    
    # Grafico a due pannelli: funzione/derivata sopra, errore sotto
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 8))
    
    ax1.plot(x, f_val, color='blue', lw=1.5, label=nome_f)
    ax1.plot(x, df_num, "o", color="#18314F", markersize=4, label=f"Derivata numerica (Ordine {ordine})")
    ax1.plot(x, df_esatta, "--", color="#FF5733", lw=1.5, label="Derivata analitica")
    ax1.set_title(f"Derivazione numerica di {nome_f} (nx={nx}, Ordine {ordine})")
    ax1.set_xlabel("x")
    ax1.set_ylabel("f(x)")
    ax1.legend()

    # Grafico dell'errore
    ax2.plot(x, errore, "s", color="#C70039", markersize=4, label=f"Errore (Ordine {ordine})")
    ax2.axhline(0, color='gray', lw=0.8, ls=':')
    ax2.set_title(f"Errore di derivazione di {nome_f} (nx={nx}, Ordine {ordine})")
    ax2.set_xlabel("x")
    ax2.set_ylabel("Errore assoluto")
    ax2.legend()
    
    plt.tight_layout()
    plt.show()
    return x, df_num, errore

# Esempio di utilizzo della funzione deriv1d
if __name__ == "__main__":
    # Test 1: Funzione armonica classica sin(x) al IV ordino con nx=32
    analizza_derivata(
        func=np.sin,
        df_analitica=np.cos,
        dominio=(0.0, 2.0 * np.pi),
        nx=32,
        ordine=4,
        nome_f=r"$\sin(x)$"
    )
    
    # Test 2: Funzione periodica composta f(x) = exp(sin(x)) al VI ordine
    # Derivata analitica: f'(x) = cos(x) * exp(sin(x))
    analizza_derivata(
        func=lambda x: np.exp(np.sin(x)),
        df_analitica=lambda x: np.cos(x) * np.exp(np.sin(x)),
        dominio=(0.0, 2.0 * np.pi),
        nx=64,
        ordine=6,
        nome_f=r"$\exp(\sin(x))$"
    )
    
    # Test 3: Onda modulata su un intervallo arbitrario [-pi, pi]
    # f(x) = sin(2x) + 0.5 * cos(5x) -> f'(x) = 2*cos(2x) - 2.5*sin(5x)
    analizza_derivata(
        func=lambda x: np.sin(2.0 * x) + 0.5 * np.cos(5.0 * x),
        df_analitica=lambda x: 2.0 * np.cos(2.0 * x) - 2.5 * np.sin(5.0 * x),
        dominio=(-np.pi, np.pi),
        nx=128,
        ordine=6,
        nome_f=r"$\sin(2x) + \frac{1}{2}\cos(5x)$"
    )
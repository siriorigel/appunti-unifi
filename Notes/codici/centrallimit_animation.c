#include <stdio.h>   // Per I/O standard (FILE, popen, fprintf, fflush, getchar)
#include <stdlib.h>  // Per allocazione dinamica (calloc, free) e generatori POSIX (srand48, drand48)
#include <time.h>    // Per leggere l'orologio di sistema (time) usato come seed
#include <math.h>    // Libreria matematica (inclusa, anche se non usata in questo listato)
#include <unistd.h>  // Libreria POSIX necessaria per la funzione di pausa sleep()

int main() {
	// --- 1. DICHIARAZIONE VARIABILI ---
	int k;               // Indice del bin dell'istogramma (da 0 a K-1)
	int K;               // Numero totale di intervalli (bin) dell'istogramma
	int n;               // Contatore degli eventi validi caduti dentro [minh, maxh)
	int *h;              // Puntatore all'array dinamico contenente i conteggi di ogni bin
	int N;               // Numero di campioni Monte Carlo generati per ogni valore di M
	int M;               // Numero di variabili casuali uniformi mediate per ogni campione
	
	double x, y;         // Coordinate: x = media / centro del bin; y = densità di probabilità
	double minh, maxh;   // Estremi inferiore (incluso) e superiore (escluso) del dominio
	FILE *f;             // Puntatore allo stream verso il processo esterno Gnuplot

	// --- 2. IMPOSTAZIONE PARAMETRI ---
	K = 100;             // Suddivide [0, 1) in 100 bin di ampiezza dx = 0.01
	N = 1000000;         // Un milione di campioni per fotogramma: riduce il rumore statistico
	minh = 0;            // Estremo inferiore dell'istogramma
	maxh = 1;            // Estremo superiore dell'istogramma
	M = 10;              // Valore iniziale (verrà subito sovrascritto dal ciclo for su M)

	// --- 3. INIZIALIZZAZIONE RISORSE PERSISTENTI ---
	srand48(time(NULL));        // Inizializza il generatore LCG a 48 bit con il tempo attuale
	h = calloc(K, sizeof(int)); // Alloca una sola volta lo spazio per K interi nell'heap
	f = popen("gnuplot", "w");  // Apre una pipe persistente in scrittura verso Gnuplot

	// --- 4. CICLO EVOLUTIVO SU M (ANIMAZIONE) ---
	// Esegue 19 simulazioni complete facendo crescere M da 1 (uniforme) a 19 (gaussiana)
	for (M = 1; M < 20; M++) {
		
		// Azzeramento obbligatorio: ripulisce l'istogramma dai dati dell'iterazione precedente
		for (int i = 0; i < K; i++) {
			h[i] = 0;
		}
		n = 0; // Azzera il contatore dei campioni accettati
		
		// --- 5. CAMPIONAMENTO MONTE CARLO PER IL CORRENTE M ---
		for (int i = 0; i < N; i++) {
			// Calcola la media campionaria di M numeri uniformi indipendenti in [0, 1)
			x = 0;
			for (int j = 0; j < M; j++) {
				x += drand48();
			}
			x /= M; // Per M=1 è uniforme; per M=2 triangolare; per M>=3 tende a una Gaussiana
			
			// Controlla che x sia nel dominio e incrementa il bin corrispondente
			if (x >= minh && x < maxh) {	
				k = (int)((x - minh) / (maxh - minh) * K); // Mappatura lineare -> indice intero
				h[k]++;
				n++;
			}
		}
		
		// --- 6. AGGIORNAMENTO FOTOGRAMMA SU GNUPLOT ---
		// Blocca l'asse Y tra 0 e 3 per osservare visivamente il restringimento della curva
		// (Nota: per M >= 5 il picco teorico sqrt(6M/pi) supera 3 e viene tagliato in alto)
		fprintf(f, "set yrange [0:3]\n");
		
		// Aggiorna dinamicamente il titolo del grafico con il valore corrente di M
		fprintf(f, "set title 'M=%d'\n", M);

		// Indica a Gnuplot di disegnare una linea leggendo i dati direttamente dallo stream
		fprintf(f, "plot '-' with lines\n");
		
		double dx = (maxh - minh) / K; // Ampiezza di ciascun bin
		for (k = 0; k < K; k++) {
			x = (double)(k + 0.5) / K * (maxh - minh) + minh; // Ascissa al centro del bin
			y = (double)h[k] / n / dx;                        // Densità di probabilità (area = 1)
			fprintf(f, "%lf %lf \n", x, y);                   // Invia la coppia (x, y) a Gnuplot
		}
		
		fprintf(f, "end\n"); // Segnala a Gnuplot la fine dei dati del fotogramma corrente
		fflush(f);           // Svuota subito il buffer della pipe forzando il disegno immediato
		sleep(1);            // Sospende l'esecuzione per 1 secondo per rendere visibile l'animazione
	}	
	
	// --- 7. ATTESA FINALE E CHIUSURA ---
	getchar();   // Mantiene aperta la finestra grafica sull'ultimo fotogramma (M=19)
	
	// Nota tecnica: essendo 'f' aperta con popen(), andrebbe chiusa con pclose(f) anziché fclose(f),
	// e prima del return sarebbe buona norma liberare la memoria con free(h);
	fclose(f);
	return 0;
}
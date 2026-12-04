#include <stdio.h>   // Per input/output standard (printf, FILE, popen, fflush, getchar)
#include <stdlib.h>  // Per allocazione dinamica (calloc) e generatori casuali POSIX (srand48, drand48)
#include <time.h>    // Per ottenere il tempo di sistema (time) usato come seed casuale
#include <math.h>    // Libreria matematica (inclusa, anche se in questa versione non vengono usate sue funzioni)

int main() {
	// --- 1. DEFINIZIONE DEI PARAMETRI DELLA SIMULAZIONE ---
	int N = 100000;     // Numero totale di esperimenti (campioni) da generare
	int M = 5;          // Numero di variabili uniformi da mediare per ogni campione (prova ad aumentarlo per vedere la curva stringersi)
	int K = 100;        // Numero di intervalli (bin) in cui suddividere l'istogramma
	
	int k;              // Indice del bin corrente (da 0 a K-1)
	double x, y;        // Coordinate: x = valore medio / centro del bin; y = densità di probabilità stimata
	int *h;             // Puntatore all'array dinamico che conterrà i conteggi di ogni bin dell'istogramma
	int n;              // Contatore dei campioni che cadono effettivamente nell'intervallo [minh, maxh)
	
	double minh = 0;    // Estremo inferiore dell'istogramma (incluso)
	double maxh = 1;    // Estremo superiore dell'istogramma (escluso)
	
	// --- 2. ALLOCAZIONE E INIZIALIZZAZIONE ---
	// Alloca memoria per K interi e la inizializza già a zero.
	// (In alternativa a malloc(K * sizeof(int)), calloc azzera automaticamente i byte allocati)
	h = calloc(K, sizeof(int)); 
	
	// Ciclo di azzeramento esplicito (ridondante avendo usato calloc, ma utile per sicurezza/chiarezza)
	for(k = 0; k < K; k++) {
		h[k] = 0;
	}
	n = 0; // Nessun campione valido raccolto all'inizio
	
	// Inizializza il seed del generatore pseudo-casuale a 48 bit usando l'orologio di sistema
	// Garantisci sequenze diverse a ogni esecuzione del programma
	srand48(time(NULL));
	
	// --- 3. CAMPIONAMENTO MONTE CARLO E RIEMPIMENTO ISTOGRAMMA ---
	for (int i = 0; i < N; i++) {
		// Calcola la media di M estrazioni indipendenti da una distribuzione uniforme U(0,1)
		// (Per M = 1 si ottiene la distribuzione uniforme piatta originale)
		x = 0;
		for (int j = 0; j < M; j++) {
			x += drand48(); // drand48() restituisce un double uniforme in [0.0, 1.0)
		}
		x /= M; // Media campionaria: per il Teorema del Limite Centrale, tende a una Gaussiana
		
		// Controllo dei limiti: verifica che x rientri nel dominio dell'istogramma [minh, maxh)
		if (x >= minh && x < maxh) {
			// Mappatura lineare: trasforma il valore continuo x nell'indice intero k in [0, K-1]
			k = (int)((x - minh) / (maxh - minh) * K);
			h[k]++; // Incrementa il conteggio del bin corrispondente
			n++;    // Incrementa il numero totale di campioni accettati
		}
	}
	
	// --- 4. NORMALIZZAZIONE E GRAFICO IN TEMPO REALE CON GNUPLOT ---
	FILE *gp;
	// Apre una pipe in scrittura verso il processo esterno gnuplot
	gp = popen("gnuplot", "w"); 
	
	// Invia i comandi di configurazione a gnuplot
	fprintf(gp, "set yrange [0:]\n"); // Fissa l'origine dell'asse Y a 0 per evitare distorsioni visive
	fprintf(gp, "plot '-' w l\n");    // Indica a gnuplot di leggere i dati dallo standard input ('-') e unirli con linee ('w l')
	
	double sumy = 0;                  // Accumulatore per verificare che l'integrale (area sottesa) sia 1
	int sumh = 0;                     // Accumulatore per verificare che la somma dei conteggi coincida con n
	double dx = (maxh - minh) / K;    // Ampiezza di ciascun bin dell'istogramma
	
	for (k = 0; k < K; k++) {
		// Calcola l'ascissa al centro del k-esimo bin (evita lo sfasamento di mezzo bin a sinistra)
		x = (double)(k + 0.5) / K * (maxh - minh) + minh;
		
		// Normalizzazione a densità di probabilità (PDF):
		// dividendo per n si ottiene la frequenza relativa; dividendo per dx l'area totale diventa unitaria
		y = (double)h[k] / n / dx;
		
		sumy += y * dx; // Somma l'area del rettangolo corrente (base dx * altezza y)
		sumh += h[k];   // Somma i conteggi grezzi
		
		printf("%f %f\n", x, y);      // Stampa le coordinate (x, y) a terminale
		fprintf(gp, "%f %f\n", x, y); // Invia le stesse coordinate a gnuplot
	}
	
	fprintf(gp, "end\n"); // Segnala a gnuplot la fine del flusso dati inline
	fflush(gp);           // Svuota il buffer della pipe forzando gnuplot a disegnare subito il grafico
	
	// Stampa i controlli di consistenza matematica
	printf("------------\nsumy=%f\n", sumy); // Deve risultare 1.000000
	printf("sumh=%d n=%d\n", sumh, n);       // sumh e n devono coincidere
	
	// Mette in pausa l'esecuzione in attesa di un tasto: impedisce al programma di terminare
	// e chiudere immediatamente la finestra grafica di gnuplot
	getchar();
	
	// Nota: in un codice completo converrebbe aggiungere free(h); e pclose(gp); prima della chiusura
	return 0;
}
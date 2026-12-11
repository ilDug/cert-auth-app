import { computed, Signal, signal } from "@angular/core";
import { Subject } from "rxjs";

export class UploadItem {
    // FileReader necessario per la lettura dei file come DataURL (base64 encoded)
    private readonly reader = new FileReader();

    // Subject per annullare l'upload
    private readonly cancel = new Subject<void>();

    // Observable per notificare quando l'upload è stato annullato
    readonly cancelled$ = this.cancel.asObservable();

    // File associato all'upload
    readonly file: Signal<File>;

    // Nome del file (con prefisso opzionale)
    readonly filename: Signal<string>;

    // Dimensione del file in kilobyte (approssimata)
    readonly size: Signal<number>;

    // Data URL del file (base64 encoded)
    readonly src = signal<string | undefined>(undefined);

    // Contenuto base64 del file
    readonly base64 = signal<string | undefined>(undefined);

    // Progresso dell'upload (0-100)
    readonly progress = signal(0);

    // Messaggio di errore dell'upload (se presente)
    readonly error = signal<string | undefined>(undefined);

    // Stato dell'upload (PENDING, SUCCESS, FAIL)
    readonly status = signal<"PENDING" | "SUCCESS" | "FAIL" | null>(null);

    // Stati derivati dall'upload
    readonly pending = computed(() => this.status() === "PENDING");
    readonly completed = computed(() => this.status() === "SUCCESS");
    readonly failed = computed(() => this.status() === "FAIL");

    // Contenuto testuale del file (se interpretabile come UTF-8)
    readonly text = computed(() => {
        const base64 = this.base64();
        if (base64 === undefined) return "";
        try {
            const bytes = Uint8Array.from(atob(base64), (char) => char.charCodeAt(0));
            if (bytes.some((value) => value < 9 || (value > 13 && value < 32))) {
                return "BINARY FILE";
            }
            return new TextDecoder("utf-8", { fatal: true }).decode(bytes);
		} catch {
			return "BINARY FILE";
		}
	});

    constructor(file: File, prefix = "") {
        this.file = signal(file).asReadonly();
        this.filename = computed(() => prefix + this.file().name.trim().replace(/\s/g, "-"),);
        this.size = computed(() => Math.round(this.file().size / 1000));

        this.reader.onload = () => {
            if (typeof this.reader.result !== "string") return;
            this.src.set(this.reader.result);
            this.base64.set(this.reader.result.slice(this.reader.result.indexOf(",") + 1),);
        };

        this.reader.onerror = () => {
            this.error.set(this.reader.error?.message ?? "Unable to read file");
        };

        this.reader.readAsDataURL(file);
    }


    // Inizia l'upload impostando lo stato su PENDING e azzerando errori e progresso
    start() {
        this.error.set(undefined);
        this.progress.set(0);
        this.status.set("PENDING");
    }

    // Annulla l'upload in corso e pulisce le risorse
	unsubscribe() {
        this.cancel.next();
        this.cancel.complete();
        if (this.reader.readyState === FileReader.LOADING) this.reader.abort();
	}
}

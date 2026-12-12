import { DestroyRef, Directive, inject, input, output } from "@angular/core";
import { takeUntilDestroyed } from "@angular/core/rxjs-interop";
import { finalize } from "rxjs";
import { UploadService, getUploadErrorMessage } from "./upload.service";

@Directive({
	selector: "[uploadStart]",
	host: {
		"(click)": "startUpload()",
		"[style.cursor]": '"pointer"',
	},
})
export class UploadStartDirective {
	#upload = inject(UploadService);
	#destroyRef = inject(DestroyRef);
	#running = false;
	#timers = new Set<ReturnType<typeof setTimeout>>();

    endpoint = input.required<string>({ alias: "uploadStart" });
	load = output<unknown>();
	complete = output();
	fail = output<string>();

	waitAtTheEnd = input(false);
	removeAfterDelay = input<number | null>(null);

	constructor() {
		this.#destroyRef.onDestroy(() => {
			for (const timer of this.#timers) clearTimeout(timer);
		});
	}

	startUpload() {
		if (this.#running || !this.#upload.items().some((item) => !item.completed() && !item.pending())) return;
		this.#running = true;
		let receivedResponse = false;
		this.#upload
            .uploadAll(this.endpoint(), this.waitAtTheEnd())
			.pipe(
				takeUntilDestroyed(this.#destroyRef),
				finalize(() => {
					this.#running = false;
				}),
			)
			.subscribe({
				next: (res) => {
					receivedResponse = true;
					this.load.emit(res);
				},
                error: (err: unknown) => this.fail.emit(getUploadErrorMessage(err)),
				complete: () => {
					if (this.#destroyRef.destroyed || !receivedResponse) return;
					this.complete.emit();
					const delay = this.removeAfterDelay();
					if (delay === null) return;
					const completed = this.#upload.items().filter((item) => item.completed());
					const timer = setTimeout(() => {
						this.#timers.delete(timer);
						for (const item of completed) this.#upload.removeFileFromList(item);
					}, delay);
					this.#timers.add(timer);
				},
			});
	}
}

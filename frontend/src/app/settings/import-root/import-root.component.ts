import { Component, computed, inject, signal } from "@angular/core";
import { ReactiveFormsModule } from "@angular/forms";
import { FormField, form, required, submit } from "@angular/forms/signals";
import { MatProgressBarModule } from "@angular/material/progress-bar";
import { NgxToastService } from "@ildug/ngx-toast";
import { catchError, lastValueFrom, map, of } from "rxjs";
import { FileDropDirective, PKIService } from "../../core";

@Component({
	selector: "ca-import-root",
	imports: [
		MatProgressBarModule,
		ReactiveFormsModule,
		FileDropDirective,
		FormField,
	],
	templateUrl: "./import-root.component.html",
	styles: ``,
})
export class ImportRootComponent {
	pki$ = inject(PKIService);
	toast = inject(NgxToastService);

	model = signal<{ passphrase: string }>({ passphrase: null });
	form = form(this.model, (root) =>
		required(root.passphrase, { message: "Passphrase is required" }),
	);

	// certificate and private key signals to get the values from the file drop directive
	cert = signal<string>(null);
	key = signal<string>(null);

	// invalid signal to check if all values are valid
	invalid = computed(() => {
		return this.form.passphrase().invalid() || !this.cert() || !this.key();
	});

	// send the certificate and private key to the server
	async importRoot() {
		const success = await submit(this.form, async (fields) => {
			if (this.invalid())
				return {
					kind: "compilationError",
					message: "Invalid form or missing files",
				};

			if (fields.passphrase().invalid())
				return {
					kind: "compilationError",
					message: "please fill the passphrase",
				};

			const _ = this.pki$
				.uploadRoot(this.cert(), this.key(), fields.passphrase().value())
				.pipe(
					map((_res) => undefined),
					catchError((err) =>
						of({ kind: "serverError", message: `Server error: ${err}` }),
					),
				);
			return await lastValueFrom(_);
		});

		if (success) {
			this.toast.info("Root certificate imported successfully", 5000);
		}
	}
}

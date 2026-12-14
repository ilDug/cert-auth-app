import { HttpClient, type HttpErrorResponse } from "@angular/common/http";
import { Component, inject, signal } from "@angular/core";
import { FormField, form, required, schema, submit } from "@angular/forms/signals";
import { Router } from "@angular/router";
import type { CertificateInputModel } from "@app/core/interfaces";
import { NgxToastService } from "@ildug/ngx-toast";
import { catchError, lastValueFrom, map, of, tap } from "rxjs";
import { BuilderAlert } from "../components/builder-alert/builder-alert";

@Component({
    imports: [FormField, BuilderAlert],
	selector: "ca-root",
	styles: ``,
	templateUrl: "./root.html",
})
export class RootBuilder {
	http = inject(HttpClient);
	router = inject(Router);
	toast = inject(NgxToastService);

	model = signal<CertificateInputModel>({
		commonName: "",
		organization: "",
		organizationalUnit: "Information and Technology",
		country: "IT",
		state: "*",
		locality: "*",
	});

	schema = schema<CertificateInputModel>((root) => {
		required(root.commonName, { message: "Common Name is required" });
		required(root.organization, { message: "Organization is required" });
	});

	form = form(this.model, this.schema);

	async onSubmit(event: Event) {
		event.preventDefault();

		const success = await submit(this.form, async (field) => {
			const creation$ = this.http.post<boolean>("/api/pki/root", field().value()).pipe(
				tap((_) => console.log("Creating root certificate:", _)),
				map((_) => null),
				catchError((err: HttpErrorResponse) => {
					console.error("Error creating root certificate:", err);
					return of({ kind: "serverError", message: err.error.error });
				}),
			);
			return await lastValueFrom(creation$);
		});

		if (success) {
			this.toast.info("Root certificate created successfully", 3000);
			setTimeout(async () => {
				await this.router.navigate(["/pki/builder/intermediate"]);
			}, 3000);
		}
	}
}

import { CdkCopyToClipboard } from "@angular/cdk/clipboard";
import { CommonModule } from "@angular/common";
import { httpResource } from "@angular/common/http";
import { Component, effect, inject, input, signal } from "@angular/core";
import { MatTooltip } from "@angular/material/tooltip";
import { Router, RouterLink } from "@angular/router";
import { type Certificate, CertificatesService } from "@app/core";
import { PemDownloadDirective } from "@app/core/pem-download.directive";
import { NgxConfirmDirective } from "@ildug/ngx-confirm";

@Component({
	selector: "ca-certs-display",
	imports: [
		CommonModule,
		CdkCopyToClipboard,
		MatTooltip,
		PemDownloadDirective,
		RouterLink,
		NgxConfirmDirective,
	],
	templateUrl: "./certs-display.component.html",
	styles: `
        .description {
            display: grid;
            grid-template-columns: max-content 1fr;
            gap: 0.5rem;
            dt {
                font-weight: bold;
            }
        }
    `,
})
export class CertsDisplayComponent {
	router = inject(Router);
	certs$ = inject(CertificatesService);
	subject = input<string>(null, { alias: "cert" });

	tab = signal<string>("info");

	#parser = (data: Certificate) => ({
		...data,
		expDate: new Date(data.expDate),
	});

	certResource = httpResource<Certificate>(
		() => `/api/server/certificates/${this.subject()}`,
		{
			parse: this.#parser,
		},
	);

	cert = this.certResource.value;

	// pemResource = httpResource.text<string>(() => `/api/display/certificate/pem/${this.subject()}`)
	// infoResource = httpResource.text<string>(() => `/api/display/certificate/info/${this.subject()}`)

	// pem = this.pemResource.value;
	// info = this.infoResource.value;

	remove() {
		this.certs$
			.remove(this.subject())
			.subscribe(() => this.router.navigate(["/certificates"]));
	}
}

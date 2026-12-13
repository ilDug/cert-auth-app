import { CommonModule, DatePipe } from "@angular/common";
import { Component, inject } from "@angular/core";
import { RouterModule } from "@angular/router";
import { CertificatesService, Loader } from "@app/core";

@Component({
	selector: "ca-certs-list",
    imports: [CommonModule, RouterModule, DatePipe, Loader],
	templateUrl: "./certs-list.component.html",
	styles: ``,
})
export class CertsListComponent {
	certs$ = inject(CertificatesService);
}

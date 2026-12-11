import { CdkCopyToClipboard } from "@angular/cdk/clipboard";
import { DatePipe } from "@angular/common";
import { httpResource } from "@angular/common/http";
import { Component, inject } from "@angular/core";
import { MatTooltip } from "@angular/material/tooltip";
import { RouterLink } from "@angular/router";
import { PKIService } from "@app/core";
import type { PkiDetails } from "@app/core/interfaces";
import { PemDownloadDirective } from "@app/core/pem-download.directive";
import { NgxToastService } from "@ildug/ngx-toast";

@Component({
	imports: [RouterLink, CdkCopyToClipboard, MatTooltip, DatePipe],
	selector: "ca-certification-authority",
	styles: ``,
	templateUrl: "./certification-authority.html",
})
export class CertificationAuthority {
	pki$ = inject(PKIService);
	toast = inject(NgxToastService);
	intermediateInfoResource = httpResource<PkiDetails>(
		() => `/api/pki/intermediate`,
	);
	info = this.intermediateInfoResource.value;

	downloadRoot() {
		this.pki$.downloadRoot().subscribe(() => {
			this.toast.info("Root certificate downloaded successfully", 3000);
		});
	}

	splitInfo(info: string) {
		return info.split(",");
	}
}

import { CdkCopyToClipboard } from '@angular/cdk/clipboard';
import { httpResource } from '@angular/common/http';
import type { PkiDetails } from '@app/core/interfaces';
import { Component, inject } from '@angular/core';
import { MatTooltip } from '@angular/material/tooltip';
import { RouterLink } from '@angular/router';
import { PemDownloadDirective } from '@app/core/pem-download.directive';
import { DatePipe } from '@angular/common';
import { PKIService } from '@app/core';
import { NgxToastService } from '@ildug/ngx-toast';

@Component({
    imports: [RouterLink, CdkCopyToClipboard, MatTooltip, PemDownloadDirective, DatePipe],
    selector: 'ca-certification-authority',
    styles: ``,
    templateUrl: './certification-authority.html',
})
export class CertificationAuthority {
    pki$ = inject(PKIService);
    toast = inject(NgxToastService);
    intermediateInfoResource = httpResource<PkiDetails>(() => `/api/pki/intermediate`)
    info = this.intermediateInfoResource.value

    downloadRoot() {
        this.pki$.downloadRoot().subscribe(() => {
            this.toast.info('Root certificate downloaded successfully', 3000);
        });
    }

    splitInfo(info: string) {
        return info.split(',');
    }
}

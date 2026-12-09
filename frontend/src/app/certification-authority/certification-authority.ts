import { CdkCopyToClipboard } from '@angular/cdk/clipboard';
import { httpResource } from '@angular/common/http';
import { Component } from '@angular/core';
import { MatTooltip } from '@angular/material/tooltip';
import { RouterLink } from '@angular/router';
import { PemDownloadDirective } from '@app/core/pem-download.directive';

@Component({
    imports: [RouterLink, CdkCopyToClipboard, MatTooltip, PemDownloadDirective],
    selector: 'ca-certification-authority',
    styles: ``,
    templateUrl: './certification-authority.html',
})
export class CertificationAuthority {

    intermediateInfoResource = httpResource.text(() => `/api/pki/intermediate`)
    info = this.intermediateInfoResource.value

    downloadRoot() {
        throw new Error('Not implemented');
    }
}

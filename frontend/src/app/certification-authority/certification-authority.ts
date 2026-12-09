import { CdkCopyToClipboard } from '@angular/cdk/clipboard';
import { httpResource } from '@angular/common/http';
import type { PkiDetails } from '@app/core/interfaces';
import { Component } from '@angular/core';
import { MatTooltip } from '@angular/material/tooltip';
import { RouterLink } from '@angular/router';
import { PemDownloadDirective } from '@app/core/pem-download.directive';
import { DatePipe } from '@angular/common';

@Component({
    imports: [RouterLink, CdkCopyToClipboard, MatTooltip, PemDownloadDirective, DatePipe],
    selector: 'ca-certification-authority',
    styles: ``,
    templateUrl: './certification-authority.html',
})
export class CertificationAuthority {

    intermediateInfoResource = httpResource<PkiDetails>(() => `/api/pki/intermediate`)
    info = this.intermediateInfoResource.value

    downloadRoot() {
        throw new Error('Not implemented');
    }

    splitInfo(info: string) {
        return info.split(',');
    }
}

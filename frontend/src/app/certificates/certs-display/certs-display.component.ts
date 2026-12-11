import { Component, effect, inject, input, signal } from '@angular/core';
import { Certificate, CertificatesService } from '@app/core';
import { CommonModule } from '@angular/common';
import { CdkCopyToClipboard } from '@angular/cdk/clipboard';
import { MatTooltip } from '@angular/material/tooltip';
import { PemDownloadDirective } from '@app/core/pem-download.directive';
import { Router, RouterLink } from '@angular/router';
import { NgxConfirmDirective } from '@ildug/ngx-confirm';
import { httpResource } from '@angular/common/http';

@Component({
    selector: 'ca-certs-display',
    imports: [
        CommonModule,
        CdkCopyToClipboard,
        MatTooltip,
        PemDownloadDirective,
        RouterLink,
        NgxConfirmDirective,
    ],
    templateUrl: './certs-display.component.html',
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
    subject = input<string>(null, { alias: 'cert' });

    tab = signal<string>('info');

    #parser = (data: Certificate) => ({ ...data, expDate: new Date(data.expDate) });

    certResource = httpResource<Certificate>(() => `/api/server/certificates/${this.subject()}`, {
        parse: this.#parser,
    });

    cert = this.certResource.value;

    // pemResource = httpResource.text<string>(() => `/api/display/certificate/pem/${this.subject()}`)
    // infoResource = httpResource.text<string>(() => `/api/display/certificate/info/${this.subject()}`)

    // pem = this.pemResource.value;
    // info = this.infoResource.value;

    remove() {
        this.certs$.remove(this.subject()).subscribe(() => this.router.navigate(['/certificates']));
    }
}

import { CdkCopyToClipboard } from '@angular/cdk/clipboard';
import { CommonModule } from '@angular/common';
import { Component, computed, input, signal } from '@angular/core';
import { MatTooltip } from '@angular/material/tooltip';
import { RouterLink } from '@angular/router';
import { PemDownloadDirective } from '../../core/pem-download.directive';
import { httpResource } from '@angular/common/http';
import { Certificate } from '@app/core/interfaces';

@Component({
    selector: 'ca-keys-display',
    imports: [CommonModule, CdkCopyToClipboard, MatTooltip, PemDownloadDirective, RouterLink],
    templateUrl: './keys-display.component.html',
    styles: ``
})
export class KeysDisplayComponent {
    subject = input<string>(null, { alias: "key" });
    tab = signal<string>("info");

    #parser = (data: Certificate) => ({ ...data, expDate: new Date(data.expDate) })

    certResource = httpResource<Certificate>(() => `/api/server/certificates/${this.subject()}`, { parse: this.#parser })

    cert = this.certResource.value;

    key = computed(() => this.cert()?.key);
    keyPem = computed(() => this.cert()?.keyPem);
    pubPem = computed(() => this.cert()?.pubPem);
}

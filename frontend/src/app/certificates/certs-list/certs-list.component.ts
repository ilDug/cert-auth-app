import { Component, inject } from '@angular/core';
import { CertificatesService } from '../../core';
import { CommonModule, JsonPipe } from '@angular/common';
import { RouterModule } from '@angular/router';

@Component({
    selector: 'ca-certs-list',
    imports: [CommonModule, RouterModule, JsonPipe],
    templateUrl: './certs-list.component.html',
    styles: ``
})
export class CertsListComponent {
    certs$ = inject(CertificatesService);
}

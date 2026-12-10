import { Component, inject } from '@angular/core';
import { CertificatesService } from '../../core';
import { CommonModule, DatePipe } from '@angular/common';
import { RouterModule } from '@angular/router';

@Component({
    selector: 'ca-certs-list',
    imports: [CommonModule, RouterModule, DatePipe],
    templateUrl: './certs-list.component.html',
    styles: ``
})
export class CertsListComponent {
  certs$ = inject(CertificatesService);
}

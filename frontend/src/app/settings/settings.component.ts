import { Component, inject } from '@angular/core';
import { RouterModule } from '@angular/router';
import { ImportPkiComponent } from './import-pki/import-pki.component';
import { ImportRootComponent } from './import-root/import-root.component';
import { NgxToastModule, NgxToastService } from '@ildug/ngx-toast';
import { NgxConfirmDirective } from '@ildug/ngx-confirm';
import { CertificatesService, KeysService, PKIService } from '../core';
import { delay, lastValueFrom, switchMap, tap } from 'rxjs';

@Component({
    selector: 'ca-settings',
    imports: [
        RouterModule,
        ImportPkiComponent,
        ImportRootComponent,
        NgxToastModule,
        NgxConfirmDirective,
    ],
    templateUrl: './settings.component.html',
    styles: ``,
})
export class SettingsComponent {
    toast = inject(NgxToastService);
    pki$ = inject(PKIService);

    downloadPKI() {
        this.pki$
            .exportPki()
            .subscribe((filename) =>
                this.toast.info(`PKI esportata con successo ${filename}`, 3000),
            );
    }

    resetPKI() {
        this.pki$
            .resetPki()
            .pipe(
                switchMap(() => this.pki$.scan()),
                tap(() => this.toast.info('scan completato', 2000)),
                delay(2000), // aggiunge un ritardo di 2 secondi prima di completare il tap
            )
            .subscribe();
    }
}

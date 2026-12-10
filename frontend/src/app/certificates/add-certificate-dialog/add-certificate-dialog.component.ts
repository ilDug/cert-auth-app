
import { Component, inject, signal } from '@angular/core';
import { ReactiveFormsModule } from '@angular/forms';
import { NgxErrorsModule } from '@ildug/ngx-errors';
import { CertificatesService } from '@app/core/services';
import { MatCheckboxModule } from '@angular/material/checkbox';
import { MatDialogModule, MatDialogRef } from '@angular/material/dialog';
import { NgxToastService } from '@ildug/ngx-toast';
import { form, FormField, required, min, max, submit, applyEach } from '@angular/forms/signals';
import { LeafCertificateInputModel } from '@app/core/interfaces';
import { catchError, lastValueFrom, map, of, tap } from 'rxjs';

interface formModel {
    country: string;
    state: string;
    locality: string;
    organization: string;
    organizationalUnit: string;
    commonName: string;
    days: number;
    wildcard: boolean;
    altNames: string;
}

@Component({
    selector: 'ca-add-certificate-dialog',
    imports: [MatDialogModule, ReactiveFormsModule, NgxErrorsModule, MatCheckboxModule, FormField],
    templateUrl: './add-certificate-dialog.component.html',
    styles: ``
})
export class AddCertificateDialogComponent {
    toast = inject(NgxToastService);
    #ref = inject(MatDialogRef);
    cert$ = inject(CertificatesService);

    model = signal<formModel>({
        country: 'IT',
        state: '*',
        locality: '*',
        organization: '',
        organizationalUnit: 'Information and Technology',
        commonName: '',
        days: 365,
        wildcard: true,
        altNames: ''
    });

    form = form(this.model, (schema) => {
        required(schema.commonName, { message: 'Common Name is required' });
        required(schema.organization, { message: 'Organization is required' });
        required(schema.organizationalUnit, { message: 'Organizational Unit is required' });
        required(schema.country, { message: 'Country is required' });
        required(schema.state, { message: 'State is required' });
        required(schema.locality, { message: 'Locality is required' });
        min(schema.days, 2, { message: 'Minimum value is 2' });
        max(schema.days, 1825, { message: 'Maximum value is 1825' });
    })


    async addCertificate(event: SubmitEvent) {
        event.preventDefault();

        const success = await submit(this.form, async (field) => {
            if (field().invalid())
                return { kind: 'validationError', message: 'Form is invalid' };

            const value = field().value()
            const names = value.altNames
                .split(',')
                .flatMap((part: string) => part.split(' '))
                .filter((n: string) => n.length > 0)
                .map((n: string) => n.trim());

            const body: LeafCertificateInputModel = { ...value, altNames: names };

            const _ = this.cert$.add(body).pipe(
                map(() => undefined),
                catchError(err => of({ kind: 'serverError', message: err })),
                tap(_ => console.log(_))
            );

            return await lastValueFrom(_);
        });

        if (success) {
            this.toast.info('Certificate added successfully', 5000);
            this.#ref.close();
        }

    }



}

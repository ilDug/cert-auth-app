
import { Component, inject, signal } from '@angular/core';
import { ReactiveFormsModule } from '@angular/forms';
import { NgxErrorsModule } from '@ildug/ngx-errors';
import { CertificatesService } from '@app/core/services';
import { MatCheckboxModule } from '@angular/material/checkbox';
import { MatDialogModule, MatDialogRef } from '@angular/material/dialog';
import { NgxToastService } from '@ildug/ngx-toast';
import { form, FormField, required, min, max } from '@angular/forms/signals';
import { LeafCertificateInputModel } from '@app/core/interfaces';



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

    // model = signal<LeafCertificateInputModel>({
    //     country: 'IT',
    //     state: '*',
    //     locality: '*',
    //     organization: '',
    //     organizationalUnit: 'Information and Technology',
    //     commonName: '',
    //     days: 365,
    //     wildcard: true,
    //     altNames: []
    // });

    // form = form(this.model, (schema) => {
    //     required(schema.commonName, { message: 'Common Name is required' });
    //     min(schema.days, 2, { message: 'Minimum value is 2' });
    //     max(schema.days, 1825, { message: 'Maximum value is 1825' });
    // })


    addCertificate(event: SubmitEvent) {
        event.preventDefault();

        // const { commonName, days, wildcard } = this.model();
        // const csr: CertificateSigningRequest = { subject, days, alt_names: [] }

        // if (wildcard) {
        //     csr.alt_names.push(`*.${subject}`);
        // }

        // this.cert$.add(csr).subscribe(() => {
        //     this.toast.info(`${subject} certificate added`, 5000);
        //     this.#ref.close();
        // });
    }



}

import { Component, inject, signal } from '@angular/core';
import { HttpClient, HttpErrorResponse } from '@angular/common/http';
import { CertificateInputModel } from '@app/core/interfaces'
import { form, FormField, required, schema, submit } from '@angular/forms/signals'
import { catchError, lastValueFrom, map, of, tap, throwError } from 'rxjs';
import { Router } from '@angular/router';


@Component({
    imports: [FormField],
    selector: 'ca-root',
    styles: ``,
    templateUrl: './root.html',
})
export class RootBuilder {
    http = inject(HttpClient)
    router = inject(Router)


    model = signal<CertificateInputModel>({
        commonName: '',
        organization: '',
        organizationalUnit: 'Information and Technology',
        country: 'IT',
        state: '*',
        locality: '*'
    });

    schema = schema<CertificateInputModel>((root) => {
        required(root.commonName, { message: 'Common Name is required' })
        required(root.organization, { message: 'Organization is required' })
    })

    form = form(this.model, this.schema)

    async onSubmit(event: Event) {
        event.preventDefault();

        const success = await submit(this.form, async (field) => {
            const creation$ = this.http.post<boolean>('/api/pki/root', field().value())
                .pipe(
                    tap(_ => console.log('Creating root certificate:', _)),
                    map(_ => null),
                    catchError((err: HttpErrorResponse) => {
                        console.error('Error creating root certificate:', err);
                        return of({ kind: 'serverError', message: err.error.error });
                    })
                );
            return await lastValueFrom(creation$)
        })

        if (success) {
            await this.router.navigate(['/certificates']);
        }
    }

}


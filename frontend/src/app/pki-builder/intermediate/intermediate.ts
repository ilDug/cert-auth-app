import { HttpClient, HttpErrorResponse } from '@angular/common/http';
import { Component, inject, signal } from '@angular/core';
import { schema, required, form, submit, FormField } from '@angular/forms/signals';
import { Router } from '@angular/router';
import { CertificateInputModel } from '@app/core';
import { tap, map, catchError, of, lastValueFrom } from 'rxjs';

@Component({
    imports: [FormField],
    selector: 'ca-intermediate',
    styles: ``,
    templateUrl: './intermediate.html',
})
export class IntermediateBuilder {
    http = inject(HttpClient);
    router = inject(Router);

    model = signal<CertificateInputModel>({
        commonName: '',
        organization: '',
        organizationalUnit: 'Information and Technology',
        country: 'IT',
        state: '*',
        locality: '*',
    });

    schema = schema<CertificateInputModel>((root) => {
        required(root.commonName, { message: 'Common Name is required' });
        required(root.organization, { message: 'Organization is required' });
    });

    form = form(this.model, this.schema);

    async onSubmit(event: Event) {
        event.preventDefault();

        const success = await submit(this.form, async (field) => {
            const creation$ = this.http
                .post<boolean>('/api/pki/intermediate', field().value())
                .pipe(
                    tap((_) => console.log('Creating intermediate certificate:', _)),
                    map((_) => null),
                    catchError((err: HttpErrorResponse) => {
                        console.error('Error creating intermediate certificate:', err);
                        return of({ kind: 'serverError', message: err.error.error });
                    }),
                );
            return await lastValueFrom(creation$);
        });

        if (success) {
            await this.router.navigate(['/pki/ca']);
        }
    }
}

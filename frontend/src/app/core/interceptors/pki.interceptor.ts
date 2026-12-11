import { HttpInterceptorFn, HttpErrorResponse } from '@angular/common/http';
import { catchError, throwError } from 'rxjs';
import { inject } from '@angular/core';
import { Router } from '@angular/router';

// PKI Error codes ranges:
// 1000: General PKI errors
// 2000: Root certificate errors
// 3000: Intermediate certificate errors
// 4000: Import errors
// 5000: Builder errors
// 6000: Handler and issuer errors

export const pkiInterceptor: HttpInterceptorFn = (req, next) => {
    const router = inject(Router);

    return next(req).pipe(
        catchError((error: HttpErrorResponse) => {
            const { headers } = error;

            if (headers.has('x-pki-error')) {
                const pkiError = headers.get('x-pki-error');
                const pkiErrorCode = +headers.get('x-pki-error-code');
                console.log(`PKI Error: ${pkiError}, Code: ${pkiErrorCode}`);

                if (1000 <= pkiErrorCode && pkiErrorCode < 2000) {
                    console.log('General PKI error');
                } else if (2000 <= pkiErrorCode && pkiErrorCode < 3000) {
                    console.log('Root certificate error');
                    void router.navigate(['/pki/builder/root'], {
                        queryParams: { error: pkiErrorCode },
                    });
                } else if (3000 <= pkiErrorCode && pkiErrorCode < 4000) {
                    console.log('Intermediate certificate error');
                    void router.navigate(['/pki/builder/intermediate'], {
                        queryParams: { error: pkiErrorCode },
                    });
                } else if (4000 <= pkiErrorCode && pkiErrorCode < 5000) {
                    console.log('Import error');
                } else if (5000 <= pkiErrorCode && pkiErrorCode < 6000) {
                    console.log('Builder error');
                } else if (6000 <= pkiErrorCode && pkiErrorCode < 7000) {
                    console.log('Handler and issuer error');
                }
            }

            return throwError(() => error);
        }),
    );
};

import { HttpClient, httpResource } from '@angular/common/http';
import { Injectable, computed, inject, linkedSignal } from '@angular/core';
import { CertificateInfo, LeafCertificateInputModel } from '../interfaces';
import { finalize, Observable } from 'rxjs';
import type { HttpErrorResponse } from '@angular/common/http';

@Injectable({
    providedIn: 'root'
})
export class CertificatesService {
    private http = inject(HttpClient);

    #parser = (response: any[]): CertificateInfo[] => response.map(item => ({
        ...item,
        expDate: new Date(item.expDate)
    }))


    resource = httpResource<CertificateInfo[]>(() => `/api/server/certificates`, { defaultValue: [], parse: this.#parser })
    list = this.resource.value
    PENDING = linkedSignal<boolean>(() => this.resource.isLoading())
    ERROR = computed(() => {
        const response = (this.resource.error() as HttpErrorResponse);
        return response?.error?.error ?? null;
    })

    /** method to INSERT object to server */
    add(model: LeafCertificateInputModel): Observable<boolean> {
        this.PENDING.set(true);
        return this.http.post<boolean>(`/api/server/certificates`, model)
            .pipe(
                finalize(() => this.resource.reload())
            )
    }

    /** method to DELETE object from server */
    remove(commonName: string): Observable<boolean> {
        this.PENDING.set(true);
        return this.http.delete<boolean>(`/api/server/certificates/${commonName}`)
            .pipe(
                finalize(() => this.resource.reload())
            )
    }
}

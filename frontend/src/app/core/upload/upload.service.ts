import { HttpClient, HttpErrorResponse, HttpEventType } from "@angular/common/http";
import { inject, type OnDestroy, Service, signal } from "@angular/core";
import { UPLOAD_OPTIONS } from "./upload-options";
import { catchError, defaultIfEmpty, defer, filter, finalize, forkJoin, map, merge, type Observable, takeUntil, tap, throwError } from "rxjs";
import { UploadItem } from "./upload-item";

@Service()
export class UploadService implements OnDestroy {
    #http = inject(HttpClient);

    uploadOptions = inject(UPLOAD_OPTIONS);

    /** The list of files to be uploaded. */
    items = signal<UploadItem[]>([]);

    /** Adds a file to the upload list after validating it against the upload options. */
    addFileToList(file: File) {
        const config = this.uploadOptions;

        if (this.items().length >= config.maxFilesNum) {
            throw new Error("UploadService: max number of files reached");
        }

        const extension = file.name.includes(".") ? file.name.split(".").pop()?.toLowerCase() : "";
        if (!config.validExtensions.some((value) => value.toLowerCase() === extension)) {
            throw new Error(`UploadService: file extension not supported. ALLOWED EXT: ${JSON.stringify(config.validExtensions)}`);
        }
        if (file.size > config.maxFileSize) {
            throw new Error(`UploadService: file is too big to be uploaded. MAX SIZE: ${config.maxFileSize / 1000} kb.`);
        }

        this.items.update((items) => [...items, new UploadItem(file, config.prefix)]);
    }

    /** removes a file from the upload list and unsubscribes from it to cancel any ongoing upload */
    removeFileFromList(item: UploadItem) {
        if (!this.items().includes(item)) return;
        item.abortUploadProcess();
        this.items.update((items) => items.filter((current) => current !== item));
    }

    /** Clears the upload list and unsubscribes from all items. */
    clearItemList() {
        for (const item of this.items()) item.abortUploadProcess();
        this.items.set([]);
    }

    ngOnDestroy() {
        this.clearItemList();
    }

    uploadItem(item: UploadItem, endpoint: string): Observable<unknown> {
        if (!endpoint) throw new Error("UploadService: endpoint not set");

        return defer(() => {
            if (item.pending()) throw new Error("UploadService: file already uploading");

            item.initializeUpload();
            const formData = new FormData();
            formData.append("file", item.file(), item.filename());

            return this.#http
                .post<unknown>(endpoint, formData, {
                    reportProgress: true,
                    observe: "events",
                })
                .pipe(
                    tap((event) => {
                        if (event.type === HttpEventType.UploadProgress && event.total) {
                            item.progress.set(Math.min(100, Math.round((100 * event.loaded) / event.total)));
                        }
                        if (event.type === HttpEventType.Response) {
                            item.progress.set(100);
                            item.status.set("SUCCESS");
                        }
                    }),
                    filter((event) => event.type === HttpEventType.Response),
                    map((event) => event.body),
                    catchError((error: unknown) => {
                        item.status.set("FAIL");
                        item.error.set(getUploadErrorMessage(error));
                        return throwError(() => error);
                    }),
                    takeUntil(item.cancelled$),
                    finalize(() => {
                        if (item.pending()) item.status.set(null);
                    }),
                );
        });
    }

    uploadAll(endpoint: string, waitAtTheEnd = false): Observable<unknown> {
        if (!endpoint) throw new Error("UploadService: endpoint not set");

        return defer(() => {
            const requests = this.items()
                .filter((item) => !item.completed() && !item.pending())
                .map((item) => this.uploadItem(item, endpoint));
            if (!waitAtTheEnd) return merge(...requests);

            const cancelled = Symbol("cancelled");
            return forkJoin(requests.map((request) => request
                .pipe(defaultIfEmpty(cancelled))))
                .pipe(
                    map((results) => results.filter((result) => result !== cancelled)),
                    filter((results) => results.length > 0),
                );
        });
    }
}

export function getUploadErrorMessage(error: unknown): string {
    if (error instanceof HttpErrorResponse) {
        const body: unknown = error.error;
        if (typeof body === "string" && body) return body;
        if (body && typeof body === "object") {
            if ("message" in body && typeof body.message === "string") return body.message;
            if ("error" in body && typeof body.error === "string") return body.error;
        }
        return error.message;
    }
    return error instanceof Error ? error.message : String(error);
}

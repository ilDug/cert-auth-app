import { Component, inject, signal } from "@angular/core";
import { MatProgressBarModule } from "@angular/material/progress-bar";
import { UPLOAD_OPTIONS, UploadModule, UploadOptions, UploadService, defaultUploadOptionsProvider } from "@app/core";
import { NgxToastService } from "@ildug/ngx-toast";

@Component({
    selector: "ca-import-pki",
    imports: [UploadModule, MatProgressBarModule],
    templateUrl: "./import-pki.component.html",
    styles: ``,
    providers: [
        UploadService,
        {
            provide: UPLOAD_OPTIONS, useValue: {
                validExtensions: ["zip"],
                maxFileSize: 4000000,
                maxFilesNum: 1,
                prefix: ""
            }
        }],
})
export class ImportPkiComponent {
    private toast = inject(NgxToastService);

    error = signal<string>(null);

    onAdd(e: Event) {
        console.log("File added", e);
    }

    onError(e: string) {
        this.error.set(e);
        setTimeout(() => this.error.set(null), 5000);
    }

    onLoad(e: Event) {
        console.log(e);
    }

    onComplete(e: Event) {
        console.log("Upload complete", e);
        this.toast.info("Upload complete", 5000);
    }
}

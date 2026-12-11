# Upload

The upload directives are standalone and can be imported individually or through
`UploadModule`. Provide `UploadService` at the component level so that each
upload area has its own list and endpoint. Upload progress requires Angular's
XHR backend: configure `provideHttpClient(withXhr())` at the application level.

```typescript
import { Component } from "@angular/core";
import { UploadModule, UploadOptions, UploadService } from "@app/core";

@Component({
  imports: [UploadModule],
  providers: [UploadService],
  template: `
    <div UploadArea [uploadOptions]="options" (error)="onError($event)">
      Select or drop files
    </div>
    <div UploadList #list="UploadList" [endpoint]="endpoint">
      @for (item of list.items(); track item) {
        <p>{{ item.filename() }}: {{ item.progress() }}%</p>
        <button type="button" [uploadRemoveItem]="item">Remove</button>
      }
    </div>
    <button type="button" uploadClear>Clear</button>
    <button type="button" uploadStart
      (load)="onLoad($event)" (fail)="onError($event)"
      (complete)="onComplete()">Upload</button>
  `,
})
export class ExampleComponent {
  endpoint = "/api/upload";
  options = new UploadOptions({
    validExtensions: ["zip"],
    maxFileSize: 4000000,
    maxFilesNum: 2,
  });
  onLoad(result: unknown) { console.log(result); }
  onError(message: string) { console.error(message); }
  onComplete() { console.log("Upload complete"); }
}
```

`UploadArea` validates files when they are selected or dropped and emits `add`
or `error`. Options are reactive inputs: `validExtensions` defaults to jpg,
jpeg, png, tiff and pdf; `maxFileSize` defaults to 3,000,000 bytes;
`maxFilesNum` defaults to 1; and `prefix` defaults to an empty string. Multiple
files can be selected when `maxFilesNum` is greater than 1.

`UploadList` exposes `items`, `length` and `empty` as signals and accepts a
required, reactive `endpoint` input. Each item exposes signals including
`filename`, `size` (kB), `src`, `base64`, `text`, `progress`, `error`, `status`,
`pending`, `completed` and `failed`. The status is initially `null`, then
`PENDING`, `SUCCESS` or `FAIL`. Removing or clearing an item cancels its request.

`uploadStart` uploads all non-completed items concurrently. `load` emits each
response, including an empty response. With `[waitAtTheEnd]="true"`, it emits
an array after all requests finish. `fail` emits an error message on failure;
the failed item can be retried. `complete` fires only after at least one
response and no upload error. `[removeAfterDelay]` optionally removes
successfully uploaded items after the specified number of milliseconds.

## Focused tests

The project has no configured Angular test target. Run the upload service tests
with the installed esbuild and Node:

```shell
set -o pipefail
node_modules/.bin/esbuild src/app/core/upload/upload.service.spec.ts --bundle --platform=node --format=cjs --log-level=error | node
```

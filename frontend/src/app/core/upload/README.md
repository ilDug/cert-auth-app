# UploadModule

`UploadModule` exports standalone directives for selecting files, managing an
upload list and sending files to a server. The directives can also be imported
individually from `@app/core`.

## Setup

Import `UploadModule` in a standalone component and provide both `UploadService`
and `UPLOAD_OPTIONS`. Provide the service separately for each independent upload
list: directives sharing the same service instance share its list. The endpoint
is supplied to `uploadStart`, not to the service or list.

The application must provide `HttpClient`. Upload progress events require the XHR
backend, configured with `provideHttpClient(withXhr())`; this application already
does so in `app.config.ts`.

```typescript
import { Component, signal } from "@angular/core";
import { UPLOAD_OPTIONS, UploadModule, UploadService } from "@app/core";

@Component({
	selector: "app-upload-example",
	imports: [UploadModule],
	providers: [
		UploadService,
		{
			provide: UPLOAD_OPTIONS,
			useValue: {
				validExtensions: ["zip"],
				maxFileSize: 4000000,
				maxFilesNum: 1,
				prefix: "",
			},
		},
	],
	template: `
    <div UploadArea (add)="onAdd($event)" (error)="onError($event)">
      Drop a PKI archive or select a file
    </div>

    <div UploadList #list="UploadList">
      @for (item of list.items(); track item) {
        <div>
          <span>{{ item.filename() }} ({{ item.size() }} kB)</span>
          <span>Progress: {{ item.progress() }}%</span>
          @if (item.failed()) {
            <span>{{ item.error() }}</span>
          }
          @if (item.completed()) {
            <span>Upload complete</span>
          }
          <button type="button" [uploadRemoveItem]="item"
            [attr.aria-label]="'Remove ' + item.filename()">Remove</button>
        </div>
      }
    </div>

    @if (error()) {
      <p role="alert">{{ error() }}</p>
    }

    <button type="button" uploadClear [disabled]="list.empty()">Clear</button>
    <button type="button" uploadStart="/api/pki/import"
      [removeAfterDelay]="5000" [waitAtTheEnd]="false"
      [disabled]="list.empty()" (load)="onLoad($event)"
      (fail)="onError($event)" (complete)="onComplete()">Upload</button>
  `,
})
export class UploadExampleComponent {
	error = signal<string | null>(null);

	onAdd(file: File) {
		console.log("File added", file);
		this.error.set(null);
	}

	onLoad(response: unknown) {
		console.log("Upload response", response);
	}

	onError(message: string) {
		this.error.set(message);
	}

	onComplete() {
		console.log("Upload complete");
	}
}
```

### Options

Alternatively, include `defaultUploadOptionsProvider` alongside `UploadService`
to use `DEFAULT_UPLOAD_OPTIONS`. Custom options replace the defaults; they are
not merged. Although the `UploadOptions` interface marks its fields optional,
provide all fields when customizing the options:

| Option            | Default                                 | Behavior                                                                                              |
| ----------------- | --------------------------------------- | ----------------------------------------------------------------------------------------------------- |
| `validExtensions` | `["jpg", "jpeg", "png", "tiff", "pdf"]` | Allowed filename extensions without the dot, matched case-insensitively.                              |
| `maxFileSize`     | `3000000`                               | Maximum size of each file in bytes.                                                                   |
| `maxFilesNum`     | `1`                                     | Maximum number of items in the list. The file picker allows multiple selection when greater than one. |
| `prefix`          | `""`                                    | Prefix added to the filename sent to the server.                                                      |

Options are injected through `UPLOAD_OPTIONS`; `[uploadOptions]` is not an
input. The directive uses `validExtensions` for the file picker's `accept`
attribute, and the service validates extensions, size and list capacity when
files are added.

## Directives

### `UploadArea`

Add `UploadArea` to an element to accept dropped files or open the file picker
with a click, Enter or Space. The directive adds button semantics and keyboard
focus. During a drag it adds the `drag-hover` class and `hover` attribute, and
removes them on drag leave or drop.

```css
.drop-area[hover],
.drop-area.drag-hover {
	background: var(--my-hover-bg-color);
}
```

- `(add)` emits each `File` successfully added to the list.
- `(error)` emits a validation error message for a rejected file.

### `UploadList`

Use `UploadList` and `#list="UploadList"` to access the shared list:

- `items()` returns the `UploadItem[]`.
- `length()` returns the number of items.
- `empty()` is true when the list is empty.
- `clear()` removes all items and cancels their ongoing uploads.

Each `UploadItem` exposes signals:

| Signal                                 | Value                                                                                                   |
| -------------------------------------- | ------------------------------------------------------------------------------------------------------- |
| `file()`                               | Original `File`.                                                                                        |
| `filename()`                           | Original filename trimmed and with whitespace replaced by hyphens, preceded by the configured prefix.   |
| `size()`                               | File size in decimal kB, rounded to the nearest integer.                                                |
| `src()`                                | Data URL after the file is read, otherwise `undefined`.                                                 |
| `base64()`                             | Base64 content after the file is read, otherwise `undefined`.                                           |
| `text()`                               | Decoded UTF-8 text, `""` before reading, or `"BINARY FILE"` when content cannot be interpreted as text. |
| `progress()`                           | Upload progress percentage.                                                                             |
| `error()`                              | Read or upload error message, otherwise `undefined`.                                                    |
| `status()`                             | Initially `null`, then `"PENDING"`, `"SUCCESS"` or `"FAIL"`.                                            |
| `pending()`, `completed()`, `failed()` | Booleans derived from `status()`.                                                                       |

### `uploadRemoveItem` and `uploadClear`

`[uploadRemoveItem]="item"` removes that item. `uploadClear` removes all items.
Both cancel ongoing requests for the removed items. Use buttons for keyboard
accessibility, as shown above.

### `uploadStart`

`uploadStart` requires an endpoint, for example
`uploadStart="/api/pki/import"` or `[uploadStart]="endpoint"`. Clicking it
uploads all items that are neither completed nor already pending, concurrently.
Each file is sent in a separate `POST` request as `FormData` under the `file`
field. Failed items can be retried; completed items are skipped.

- `(load)` emits each response body when `waitAtTheEnd` is `false` (the default).
  When `true`, it emits an array of response bodies after all requests finish,
  excluding cancelled requests.
- `(fail)` emits an error message if an upload fails.
- `(complete)` emits without a value when the operation completes without error
  and at least one response was received. It does not fire for an empty list or
  when every request is cancelled.
- `[removeAfterDelay]` optionally removes successfully completed items after
  the given number of milliseconds following completion. The default `null`
  leaves them in the list.

If an upload fails, the combined operation errors and the remaining requests
are unsubscribed. Clearing or removing items also cancels their requests.

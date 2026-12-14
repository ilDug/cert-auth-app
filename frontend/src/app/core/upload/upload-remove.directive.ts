import { Directive, inject, input } from "@angular/core";
import { UploadService } from "./upload.service";
import type { UploadItem } from "./upload-item";

@Directive({
	selector: "[uploadRemoveItem]",
	host: {
		"(click)": "removeFileFromList()",
		"[style.cursor]": '"pointer"',
	},
})
export class UploadRemoveDirective {
	#upload = inject(UploadService);

	item = input.required<UploadItem>({ alias: "uploadRemoveItem" });

	removeFileFromList() {
		this.#upload.removeFileFromList(this.item());
		return false;
	}
}

import { Directive, inject } from "@angular/core";
import { UploadService } from "./upload.service";

@Directive({
	selector: "[uploadClear]",
	host: {
		"(click)": "clearItemList()",
		"[style.cursor]": '"pointer"',
	},
})
export class UploadClearDirective {
	#upload$ = inject(UploadService);

	clearItemList() {
		this.#upload$.clearItemList();
		return false;
	}
}

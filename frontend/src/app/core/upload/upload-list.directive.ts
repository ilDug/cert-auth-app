import { computed, Directive, inject, input, type Signal } from "@angular/core";
import { UploadService } from "./upload.service";
import type { UploadItem } from "./upload-item";

@Directive({
	selector: "[UploadList]",
	exportAs: "UploadList",
})
export class UploadListDirective {
	// UploadService instance
	#upload$ = inject(UploadService);

	// SIGNAL<UploadItem[]>([]) from UploadService
	items: Signal<UploadItem[]> = this.#upload$.items;

	// the number of items in the list
	length: Signal<number> = computed(() => this.items().length);

	// true if the list is empty
	empty: Signal<boolean> = computed(() => this.length() === 0);

	// the server endpoint for the upload
	endpoint = input.required<string>();

	// add an item to the list of uploads in the UploadService
	clear() {
		this.#upload$.clearItemList();
	}
}

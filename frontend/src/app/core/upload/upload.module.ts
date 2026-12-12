import { NgModule } from "@angular/core";
import { UploadAreaDirective } from "./upload-area.directive";
import { UploadClearDirective } from "./upload-clear.directive";
import { UploadListDirective } from "./upload-list.directive";
import { UploadRemoveDirective } from "./upload-remove.directive";
import { UploadStartDirective } from "./upload-start.directive";
import { UPLOAD_OPTIONS } from "./upload-options";

@NgModule({
    imports: [UploadAreaDirective, UploadListDirective, UploadClearDirective, UploadStartDirective, UploadRemoveDirective],
    exports: [UploadAreaDirective, UploadListDirective, UploadClearDirective, UploadStartDirective, UploadRemoveDirective],
})
export class UploadModule { }

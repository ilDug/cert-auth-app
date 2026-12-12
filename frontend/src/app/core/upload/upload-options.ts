import { InjectionToken } from "@angular/core";

export interface UploadOptions {
    /** Supported file extensions */
    validExtensions?: string[];
    /** Maximum file size in bytes */
    maxFileSize?: number;
    /** Prefix for the file name */
    prefix?: string;
    /** Maximum number of files */
    maxFilesNum?: number;
}


export const UPLOAD_OPTIONS = new InjectionToken<UploadOptions>("UPLOAD OPTIONS");

export const DEFAULT_UPLOAD_OPTIONS: UploadOptions = {
    validExtensions: ["jpg", "jpeg", "png", "tiff", "pdf"],
    maxFileSize: 3000000,
    prefix: "",
    maxFilesNum: 1,
};


export const defaultUploadOptionsProvider = {
    provide: UPLOAD_OPTIONS,
    useValue: DEFAULT_UPLOAD_OPTIONS
};


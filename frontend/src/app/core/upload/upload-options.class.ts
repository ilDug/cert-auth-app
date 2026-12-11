export class UploadOptions {
	constructor(o: Partial<UploadOptions> = {}) {
		this.validExtensions = o.validExtensions ?? [
			"jpg",
			"jpeg",
			"png",
			"tiff",
			"pdf",
		];
		this.maxFileSize = o.maxFileSize ?? 3000000;
		this.prefix = o.prefix ?? "";
		this.maxFilesNum = o.maxFilesNum ?? 1;
	}

	/** estensioni suportate */
	validExtensions: string[];

	/** dimensione massima del file in byte */
	maxFileSize: number;

	/** prefisso del nomefile */
	prefix: string;

	/** numero massimo di files */
	maxFilesNum: number;
}

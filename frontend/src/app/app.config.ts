import { registerLocaleData } from "@angular/common";
import {
	provideHttpClient,
	withInterceptors,
	withXhr,
} from "@angular/common/http";
import localeIt from "@angular/common/locales/it";
import {
	type ApplicationConfig,
	LOCALE_ID,
	provideBrowserGlobalErrorListeners,
} from "@angular/core";
import { provideRouter, withComponentInputBinding } from "@angular/router";
import { logInterceptor, pkiInterceptor } from "@app/core/interceptors";
import { routes } from "./app.routes";

registerLocaleData(localeIt);

export const appConfig: ApplicationConfig = {
	providers: [
		provideBrowserGlobalErrorListeners(),
		provideRouter(routes, withComponentInputBinding()),
		provideHttpClient(
			withXhr(),
			withInterceptors([logInterceptor, pkiInterceptor]),
		),
		{ provide: LOCALE_ID, useValue: "it-IT" },
	],
};

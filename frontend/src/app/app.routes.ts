import type { Routes } from "@angular/router";
import { CertificationAuthority } from "@app/certification-authority/certification-authority";
import { IntermediateBuilder } from "@app/pki-builder/intermediate/intermediate";
import { RootBuilder } from "@app/pki-builder/root/root";
import { CertificatesComponent } from "./certificates/certificates.component";
import { CertsDisplayComponent } from "./certificates/certs-display/certs-display.component";
import { CertsListComponent } from "./certificates/certs-list/certs-list.component";
import { KeysComponent } from "./keys/keys.component";
import { KeysDisplayComponent } from "./keys/keys-display/keys-display.component";
import { KeysListComponent } from "./keys/keys-list/keys-list.component";
import { SettingsComponent } from "./settings/settings.component";

export const routes: Routes = [
	{ path: "", pathMatch: "full", redirectTo: "certificates" },
	{
		path: "certificates",
		component: CertificatesComponent,
		title: "Certificates",
		children: [
			{ path: "", component: CertsListComponent },
			{ path: ":cert", component: CertsDisplayComponent },
		],
	},
	{
		path: "keys",
		component: KeysComponent,
		title: "Keys",
		children: [
			{ path: "", component: KeysListComponent },
			{ path: ":key", component: KeysDisplayComponent },
		],
	},
	{ path: "pki", redirectTo: "pki/ca", pathMatch: "full" },
	{
		path: "pki/ca",
		component: CertificationAuthority,
		title: "Certification Authority",
	},
	{
		path: "pki/builder/root",
		component: RootBuilder,
		title: "Generate Root Certificate",
	},
	{
		path: "pki/builder/intermediate",
		component: IntermediateBuilder,
		title: "Generate Intermediate Certificate",
	},
	{ path: "settings", component: SettingsComponent, title: "Settings" },
];

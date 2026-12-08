import { Routes } from '@angular/router';
import { CertificatesComponent } from './certificates/certificates.component';
import { CertsListComponent } from './certificates/certs-list/certs-list.component';
import { SettingsComponent } from './settings/settings.component';
import { KeysComponent } from './keys/keys.component';
import { KeysListComponent } from './keys/keys-list/keys-list.component';
import { KeysDisplayComponent } from './keys/keys-display/keys-display.component';
import { CertsDisplayComponent } from './certificates/certs-display/certs-display.component';
import { RootComponent } from './root/root.component';
import { CertificationAuthority } from '@app/certification-authority/certification-authority'
import { RootBuilder } from '@app/pki-builder/root/root'
import { IntermediateBuilder } from '@app/pki-builder/intermediate/intermediate'

export const routes: Routes = [
    { path: "", pathMatch: "full", redirectTo: "certificates" },
    {
        path: "certificates",
        component: CertificatesComponent,
        title: "Certificates",
        children: [
            { path: "", component: CertsListComponent },
            { path: ":cert", component: CertsDisplayComponent },
        ]
    },
    {
        path: "keys",
        component: KeysComponent,
        title: "Keys",
        children: [
            { path: "", component: KeysListComponent },
            { path: ":key", component: KeysDisplayComponent }
        ]
    },
    { path: "pki", redirectTo: "pki/ca", pathMatch: "full" },
    { path: "pki/ca", component: CertificationAuthority, title: "Certification Authority" },
    { path: "pki/builder/root", component: RootBuilder, title: "Generate Root Certificate" },
    { path: "pki/builder/intermediate", component: IntermediateBuilder, title: "Generate Intermediate Certificate" },
    { path: "settings", component: SettingsComponent, title: "Settings" }
];

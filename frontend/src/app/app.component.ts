import { Component } from '@angular/core';
import { RouterLink, RouterLinkActive, RouterOutlet } from '@angular/router';
import { ToastDirective } from '@ildug/ngx-toast';
import { APP_VERSION } from './core/version';

@Component({
    selector: 'app-root',
    imports: [RouterOutlet, ToastDirective, RouterLink, RouterLinkActive],
    template: `
        <header dagToast class="w-100" style="height: 2rem;"></header>
        <section id="main-container">
            <nav>
                <div id="logo">
                    <i class="fa-duotone fa-landmark-dome"></i>
                    <p>CERT-AUTH</p>
                </div>
                <div id="nav-links">
                    <ul>
                        <li [routerLink]="['/certificates']" routerLinkActive="active">
                            <i class="fa-solid fa-file-certificate"></i>
                            <span class="link-description">certificati</span>
                        </li>
                        <li [routerLink]="['/keys']" routerLinkActive="active">
                            <i class="fa-solid fa-key-skeleton-left-right"></i>
                            <span class="link-description">chiavi</span>
                        </li>
                        <li [routerLink]="['/pki/ca']" routerLinkActive="active">
                            <i class="fa-solid fa-route-interstate"></i>
                            <span class="link-description">Cert. Auth.</span>
                        </li>
                        <li [routerLink]="['/settings']" routerLinkActive="active">
                            <i class="fa-solid fa-cog"></i>
                            <span class="link-description">impostazioni</span>
                        </li>
                    </ul>
                </div>
                <div id="footer">
                    <p>
                        © {{ year }} ilDug <br />
                        {{ version }}
                    </p>
                </div>
            </nav>

            <div id="application">
                <router-outlet />
            </div>
        </section>
    `,
    styles: [],
})
export class AppComponent {
    year = new Date().getFullYear();
    version = APP_VERSION;
}

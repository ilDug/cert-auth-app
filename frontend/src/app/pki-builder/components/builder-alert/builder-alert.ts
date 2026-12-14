import { Component, ElementRef, inject, output, TemplateRef, ViewContainerRef } from '@angular/core';

@Component({
    imports: [],
    selector: 'ca-builder-alert',
    styles: ``,
    templateUrl: './builder-alert.html',
})
export class BuilderAlert {
    elRef = inject(ElementRef);

    close(){
        this.elRef.nativeElement.remove();
    }
}

export interface PkiDetails {
    subject: string;
    issuer: string;
    subjectExp: string;
    rootExp: string;
    info?: string;
}


export interface RootPackage {
    crt: string;
    key: string;
    passphrase: string;
}
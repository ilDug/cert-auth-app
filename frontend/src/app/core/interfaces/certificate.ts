export interface CertificateInfo {
    commonName: string;
    serial: number;
    fingerprint: string;
    expDate: string;
    subject: string;
    altNames: string[];
    isExpired: boolean;
}

export interface Certificate extends CertificateInfo {
    crtPem: string;
    fullchainPem: string;
    keyPem: string;
    pubPem: string;
    crt: string;
    key: string;
}

export interface CertificateInputModel {
    country: string;
    state?: string;
    locality?: string;
    organization: string;
    organizational_unit?: string;
    common_name: string;
}


export interface LeafCertificateInputModel extends CertificateInputModel {
    days: number;
    wildcard: boolean;
    alt_names: string[];
} 
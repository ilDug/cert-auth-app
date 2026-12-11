"""OpenSSL command definitions for passphrase generation."""


# Command parser for OpenSSL commands with placeholders.
def parse_cmd(cmd: str, values: dict[str, str]) -> list[str]:
    # ic(cmd.format(**values))
    return cmd.replace(" ", "÷").format(**values).split("÷")


# Opzione                         | Significato
# openssl rand                    | Genera byte casuali.
# -base64                         | Codifica il risultato in Base64.
# 32                              | Genera 32 byte prima della codifica.
# Genera una passphrase casuale codificata in Base64.
PASSPHRASE = "openssl rand -base64 32"

# Opzione                         | Significato
# openssl genpkey                 | Genera una chiave privata.
# -algorithm RSA                  | Usa l'algoritmo RSA.
# -aes-256-cbc                    | Cifra la chiave privata con AES-256-CBC.
# -pass pass:<passphrase>         | Usa la passphrase indicata per cifrare la chiave.
# -pkeyopt rsa_keygen_bits:<bits> | Imposta la dimensione della chiave RSA in bit.
# -out <output>                   | Scrive la chiave nel file indicato.
# Genera una chiave privata RSA cifrata con una passphrase.
KEY_GEN_PROTECTED = "openssl genpkey -algorithm RSA -aes-256-cbc -pass pass:{passphrase} -pkeyopt rsa_keygen_bits:{bits} -out {output}"

# Opzione                         | Significato
# openssl genpkey                 | Genera una chiave privata.
# -algorithm RSA                  | Usa l'algoritmo RSA.
# -pkeyopt rsa_keygen_bits:<bits> | Imposta la dimensione della chiave RSA in bit.
# -out <output>                   | Scrive la chiave nel file indicato.
# Genera una chiave privata RSA non cifrata.
KEY_GEN = "openssl genpkey -algorithm RSA -pkeyopt rsa_keygen_bits:{bits} -out {output}"

# Opzione                         | Significato
# openssl pkey                    | Elabora una chiave.
# -in <keypath>                   | Legge la chiave dal file indicato.
# -noout                          | Non stampa la chiave codificata.
# -text                           | Mostra i componenti della chiave in formato leggibile.
# Mostra i dettagli di una chiave privata.
KEY_SHOW = "openssl pkey -in {keypath} -noout -text"

# Opzione                         | Significato
# openssl req                     | Crea una richiesta di certificato.
# -config <configpath>            | Legge la configurazione dal file indicato.
# -new                            | Crea una nuova richiesta.
# -sha256                         | Usa SHA-256 per la firma.
# -batch                          | Evita le domande interattive per la richiesta.
# -verbose                        | Mostra informazioni aggiuntive durante l'esecuzione.
# -key <keypath>                  | Usa la chiave privata indicata per firmare la richiesta.
# -out <csrpath>                  | Scrive la richiesta nel file indicato.
# Genera una richiesta di certificato firmata con una chiave privata esistente.
CSR_GEN = "openssl req -config {configpath} -new -sha256 -batch -verbose -key {keypath} -out {csrpath}"

# Opzione                         | Significato
# openssl req                     | Elabora una richiesta di certificato.
# -in <csrpath>                   | Legge la richiesta dal file indicato.
# -noout                          | Non stampa la richiesta codificata.
# -verify                         | Verifica la firma della richiesta.
# -text                           | Mostra la richiesta in formato leggibile.
# Verifica la firma di una richiesta di certificato e ne mostra i dettagli.
CSR_VERIFY = "openssl req -in {csrpath} -noout -verify -text"

# Opzione                         | Significato
# openssl pkey                    | Elabora una chiave.
# -in <keypath>                   | Legge la chiave privata dal file indicato.
# -pubout                         | Usa la parte pubblica della chiave per l'output.
# -noout                          | Non stampa la chiave codificata.
# -text                           | Mostra la chiave in formato leggibile.
# -passin file:<passphrasepath>   | Legge dal file la passphrase della chiave privata.
# Mostra in formato leggibile la chiave pubblica associata a una chiave privata.
# PUBLICKEY_FROM_KEY_SHOW = (
#     "openssl pkey -in {keypath} -pubout -noout -text -passin file:{passphrasepath}"
# )

# Opzione                         | Significato
# openssl ca                      | Firma una richiesta tramite una CA.
# -config <intermediateconfigpath> | Legge la configurazione della CA intermedia.
# -batch                          | Evita le richieste di conferma interattive.
# -notext                         | Non aggiunge la rappresentazione testuale al certificato.
# -verbose                        | Mostra informazioni aggiuntive durante l'esecuzione.
# -extfile <extpath>              | Legge le estensioni dal file indicato.
# -extensions <extension>         | Usa la sezione di estensioni indicata.
# -md sha256                      | Usa SHA-256 per la firma.
# -in <csrpath>                   | Legge la richiesta dal file indicato.
# -passin file:<intermediatepassphrasepath> | Legge dal file la passphrase della chiave della CA.
# -out <output>                   | Scrive il certificato nel file indicato.
# Firma una richiesta di certificato usando la CA intermedia e le estensioni indicate.
CRT_SIGN = "openssl ca -config {intermediateconfigpath} -batch -notext -verbose -extfile {extpath} -extensions {extension} -md sha256 -in {csrpath} -passin file:{intermediatepassphrasepath} -out {output}"

# Opzione                         | Significato
# openssl x509                    | Elabora un certificato X.509.
# -in <crtpath>                   | Legge il certificato dal file indicato.
# -noout                          | Non stampa il certificato codificato.
# -text                           | Mostra il certificato in formato leggibile.
# Mostra i dettagli di un certificato X.509.
CRT_SHOW = "openssl x509 -in {crtpath} -noout -text"

# Opzione                         | Significato
# openssl verify                  | Verifica un certificato e la sua catena di fiducia.
# -CAfile <CAcrtpath>             | Usa i certificati CA presenti nel file indicato.
# <crtpath>                       | Indica il certificato da verificare.
# Verifica la catena di fiducia di un certificato usando il file CA indicato.
CRT_VERIFY = "openssl verify -CAfile {CAcrtpath} {crtpath}"

# Opzione                         | Significato
# openssl x509                    | Elabora un certificato X.509.
# -in <crtpath>                   | Legge il certificato dal file indicato.
# -noout                          | Non stampa il certificato codificato.
# -serial                         | Mostra il numero seriale.
# -sha256                         | Usa SHA-256 per calcolare l'impronta.
# -fingerprint                    | Mostra l'impronta del certificato.
# -enddate                        | Mostra la data di scadenza.
# -subject                        | Mostra il soggetto del certificato.
# -ext subjectAltName             | Mostra l'estensione Subject Alternative Name.
# -nameopt compat                 | Usa il formato di compatibilità per i nomi.
# -dateopt iso_8601               | Usa il formato ISO 8601 per le date.
# Mostra seriale, impronta, scadenza, soggetto e nomi alternativi del certificato.
CRT_DETAILS = "openssl x509 -in {crtpath} -noout -serial -sha256 -fingerprint -enddate -subject -ext subjectAltName -nameopt compat -dateopt iso_8601"

# Opzione                         | Significato
# openssl x509                    | Elabora un certificato X.509.
# -in <crtpath>                   | Legge il certificato dal file indicato.
# -pubkey                         | Mostra la chiave pubblica in formato PEM.
# -noout                          | Non stampa il certificato codificato.
# Estrae in formato PEM la chiave pubblica da un certificato.
PUBLICKEY_FROM_CRT_SHOW = "openssl x509 -in {crtpath} -pubkey -noout"


# Opzione                         | Significato
# openssl req                     | Crea una richiesta o un certificato.
# -config <configpath>            | Legge la configurazione dal file indicato.
# -new                            | Crea una nuova richiesta.
# -x509                           | Produce un certificato X.509 autofirmato.
# -sha256                         | Usa SHA-256 per la firma.
# -batch                          | Evita le domande interattive per la richiesta.
# -extensions v3_root_ca          | Applica le estensioni della sezione v3_root_ca.
# -passin file:<passphrasepath>   | Legge dal file la passphrase della chiave privata.
# -key <cakeypath>                | Usa la chiave privata esistente indicata.
# -out <cacrtpath>                | Scrive il certificato nel file indicato.
# Genera un certificato CA root autofirmato usando una chiave privata esistente.
ROOT_CRT_GEN = "openssl req -config {configpath} -new -x509 -sha256 -batch -extensions v3_root_ca -days {days} -passin file:{passphrasepath} -key {cakeypath} -out {cacrtpath}"

# Opzione                         | Significato
# openssl ca                      | Firma una richiesta tramite una CA.
# -config <rootconfigpath>        | Legge la configurazione della CA root.
# -batch                          | Evita le richieste di conferma interattive.
# -notext                         | Non aggiunge la rappresentazione testuale al certificato.
# -extensions v3_intermediate_ca  | Usa la sezione di estensioni v3_intermediate_ca.
# -md sha256                      | Usa SHA-256 per la firma.
# -in <csrpath>                   | Legge la richiesta dal file indicato.
# -out <output>                   | Scrive il certificato nel file indicato.
# -passin file:<passphrasepath>   | Legge dal file la passphrase della chiave della CA.
# Firma il certificato della CA intermedia usando la CA root.
ROOT_SIGN_INTERMEDIATE_CRT = "openssl ca -config {rootconfigpath} -batch -notext -extensions v3_intermediate_ca -md sha256 -in {csrpath} -out {output} -passin file:{passphrasepath}"

# Opzione                         | Significato
# openssl req                     | Crea una richiesta di certificato.
# -config <intermediateconfigpath> | Legge la configurazione della CA intermedia.
# -new                            | Crea una nuova richiesta.
# -sha256                         | Usa SHA-256 per la firma.
# -batch                          | Evita le domande interattive per la richiesta.
# -verbose                        | Mostra informazioni aggiuntive durante l'esecuzione.
# -reqexts v3_intermediate_req    | Usa la sezione di estensioni v3_intermediate_req.
# -passin file:<passphrasepath>   | Legge dal file la passphrase della chiave privata.
# -key <intermediatekeypath>      | Usa la chiave privata indicata per firmare la richiesta.
# -out <csrpath>                  | Scrive la richiesta nel file indicato.
# Genera una richiesta di certificato per la CA intermedia usando la sua chiave privata.
INTERMEDIATE_CSR_GEN = "openssl req -config {intermediateconfigpath} -new -sha256 -batch -verbose -reqexts v3_intermediate_req -passin file:{passphrasepath} -key {intermediatekeypath} -out {csrpath}"

# Opzione                         | Significato
# openssl req                     | Elabora una richiesta di certificato.
# -in <csrpath>                   | Legge la richiesta dal file indicato.
# -noout                          | Non stampa la richiesta codificata.
# -verify                         | Verifica la firma della richiesta.
# -text                           | Mostra la richiesta in formato leggibile.
# Verifica la firma della richiesta della CA intermedia e ne mostra i dettagli.
INTERMEDIATE_CSR_VERIFY = "openssl req -in {csrpath} -noout -verify -text"

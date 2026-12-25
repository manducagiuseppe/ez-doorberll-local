# Ez Doorberll local

Integrazione indipendente per Home Assistant dedicata a EZVIZ HP7 e BC1C.

**0.1.0 · Anteprima di sviluppo.** Questa versione importa i dispositivi nel registro di Home Assistant. Il primo accesso richiede il cloud EZVIZ. Dopo il caricamento l’inventario resta disponibile localmente. Le entità, il video LAN, le notifiche e l’apertura dei varchi sono in sviluppo. Il login è stato provato con risposte simulate, senza conferma su un account reale.

## Prova in un ambiente di test

1. Usa Home Assistant 2026.11.0 o successivo. Copia la cartella `custom_components/ez_doorberll_local` nella cartella `custom_components` della configurazione e riavvia Home Assistant.
2. In **Impostazioni → Dispositivi e servizi → Aggiungi integrazione** cerca **Ez Doorberll local**. Home Assistant carica automaticamente la dipendenza EZVIZ Core. Non occorre configurare un altro account in Core.
3. Scegli la regione, inserisci email e password EZVIZ e, se richiesto, il codice entro tre minuti.
4. Seleziona i dispositivi riconosciuti e controlla il registro. La presenza di dispositivi senza entità è prevista in questa versione.

L’importazione è una fotografia dell’account. Per cambiare la selezione in questa anteprima occorre rimuovere la voce e importare nuovamente. Il Marketplace è previsto per la beta. Il progetto non è ancora nel catalogo.

## Dati e sicurezza

La voce conserva regione, nomi, modelli e seriali selezionati. Un identificativo derivato da email e regione evita importazioni duplicate. La configurazione non conserva password, codici monouso o token. Proteggi i backup di Home Assistant e non condividere dati personali nei ticket. L’integrazione non invia comandi ai relè.

## Sviluppo

Vedi la [matrice di compatibilità](docs/capabilities.md) e il [workflow di test](.github/workflows/test.yml). I test usano Home Assistant Core reale, una configurazione temporanea e risposte EZVIZ sintetiche. Dopo aver installato le dipendenze della matrice, esegui `python -m pytest -q`. Le verifiche Marketplace si avviano manualmente in GitHub Actions.

Progetto indipendente, senza affiliazione con EZVIZ o Home Assistant.

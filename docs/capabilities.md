# Compatibilità 0.1.0

| Home Assistant Core | pyezvizapi di Core | Prova locale |
| --- | --- | --- |
| 2026.11.0 | 1.0.5.0 | Configurazione simulata e registro dispositivi |
| 2026.12.3 | 2.6.0 | Configurazione simulata e registro dispositivi |

La dipendenza dal dominio integrato `ezviz` lascia a Core la scelta della versione della libreria. La configurazione del plugin è separata. Il test inizializza il componente Core senza un secondo account attivo. Un aggiornamento di Core richiede una nuova verifica delle API.

| Capacità | HP7 | BC1C |
| --- | --- | --- |
| Riconoscimento da deviceInfos e selezione | Simulato | Simulato |
| Ripristino del registro senza nuove chiamate cloud | Testato | Testato |
| Lettura di eventi e stati | Pianificata | Pianificata |
| Live | LAN da integrare | Relay da integrare, offline da verificare |
| Apertura varchi | Esclusa fino a collaudo supervisionato | Non prevista |

## Prossimi passi

- 0.2 — Confermare accesso e codice con un account di prova, gestire rinnovo, nuovo accesso e modifica della selezione.
- 0.3 — Verificare capacità per modello e firmware, aggiungere eventi e sensori.
- 0.4 — Provare video condiviso e installazione tramite link Marketplace.
- 0.5–1.0 — Archivio, accessi protetti, audio, prove offline, release e candidatura al catalogo.

Non pubblicare risposte API reali. Per riprodurre un problema sostituire i dati con esempi inventati come quelli in tests/fixtures.

# Resa in riscaldamento dei multisplit e confronto con la caldaia

Le tabelle Mitsubishi coprono tutte le combinazioni effettive **per classe di capacità**, con potenza termica per split e assorbimento tabellato dell’unità esterna. Ogni pagina raggruppa più modelli. Le curve coprono da −16 a +18 °C esterni a bulbo umido e riportano tre temperature interne a bulbo secco, 15, 20 e 26 °C. Applicarle alle righe di combinazione produce una stima del COP alle condizioni di esercizio. Il rendimento della caldaia installata resta da documentare. Il 92% su PCS è l’ipotesi economica registrata durante la raccolta dei dati. [Tabelle Mitsubishi VF, pp. 7–8 e 13–16](https://library.mitsubishielectric.co.uk/pdf/download_full/3824) · [Manuale Mitsubishi OBH790P, pp. 123–124](https://library.mitsubishielectric.co.uk/pdf/download_full/5366#page=123) · [Raccogliere modelli, schede tecniche e tariffe](https://github.com/enryIT/shvac/issues/2#issuecomment-7716590957)

## Combinazioni installate

Il dual MXZ-2F53VF serve Cucina (MSZ-AY25VGKP) e Salotto (MSZ-AY35VGKP). Il trial MXZ-3F54VF serve Studio (MSZ-AY25VGKP), Camera e Disagio (entrambi MSZ-AY35VGKP). Il Bagno ha il solo radiatore. I valori nominali sotto si riferiscono alle classi 25 e 35. I valori della scheda AY italiana identificano coppie monosplit con unità esterne MUZ-AY. [Inventario degli split](https://github.com/enryIT/shvac/issues/2#issuecomment-7716590957) · [Specifica V1 del riscaldamento ibrido in Home Assistant](https://github.com/enryIT/shvac/issues/1) · [Scheda Mitsubishi MSZ-AY](https://climatizzazione.mitsubishielectric.it/sites/default/files/2023-12/MSZ-AY-Scheda-Tecnica-2024.pdf#page=1)

| Gruppo | Split attivi | Classi | Calore per split (kW) | Totale (kW) | Assorbimento esterna (kW) | COP tabellare¹ |
| --- | --- | --- | --- | ---: | ---: | ---: |
| Dual | Cucina | 25 | 3,60 | 3,60 | 0,720 | 5,00 |
| Dual | Salotto | 35 | 4,00 | 4,00 | 0,830 | 4,82 |
| Dual | Cucina + Salotto | 25 + 35 | 3,03 + 3,37 | 6,40 | 1,609 | 3,98 |
| Trial | Studio | 25 | 3,60 | 3,60 | 0,830 | 4,34 |
| Trial | Camera oppure Disagio | 35 | 4,00 | 4,00 | 0,960 | 4,17 |
| Trial | Studio + Camera oppure Studio + Disagio | 25 + 35 | 3,22 + 3,58 | 6,80 | 1,548 | 4,39 |
| Trial | Camera + Disagio | 35 + 35 | 3,40 + 3,40 | 6,80 | 1,548 | 4,39 |
| Trial | Studio + Camera + Disagio | 25 + 35 + 35 | 2,17 + 2,41 + 2,41 | 7,00 | 1,479 | 4,73 |

¹ Rapporto calcolato sul totale termico e sull’assorbimento tabellato dell’unità esterna. Per il trial a tre split, i valori per stanza sono arrotondati dalla fonte. Le righe riportano anche intervalli min–max al punto di prova. Per esempio, con tutti gli split il dual riporta 1,00–7,00 kW termici e il trial 2,60–9,00 kW termici. Il dimensionamento va verificato sul gruppo e sulla ripartizione tra stanze. [Mitsubishi OBH790_COMBINATION, pp. 7–8 e 13–16](https://library.mitsubishielectric.co.uk/pdf/download_full/3824#page=7)

## Correzione con la temperatura

Il manuale usa 20 °C interni a bulbo secco e +7 °C esterni a bulbo secco / +6 °C a bulbo umido nelle condizioni nominali di riscaldamento. La sezione 9-1 usa temperatura dell’aria in aspirazione esterna **a bulbo umido** e interna **a bulbo secco** in riscaldamento, con ventilazione al massimo nelle condizioni di prova. Usare bulbo umido misurato oppure stimato da temperatura secca e umidità esterne e registrare la provenienza del dato. Per ogni combinazione si stimano `Q = Q_nom × KQ`, `P = P_nom × KP` e `COP = (Q_nom / P_nom) × (KQ / KP)`. [OBH790P, specifiche §4 e curve §9-1, pp. 122–124](https://library.mitsubishielectric.co.uk/pdf/download_full/5366#page=122)

Valori approssimati mediante lettura delle curve vettoriali di riscaldamento per 20 °C interni. Il punto +6 °C ha fattori nominali pari a 1 entro la precisione di lettura. [OBH790P, p. 123 (dual) e p. 124 (trial)](https://library.mitsubishielectric.co.uk/pdf/download_full/5366#page=123)

| Esterno °C, bulbo umido | KQ dual | KP dual | KQ trial | KP trial | KQ / KP (entrambi, arrotondato) |
| ---: | ---: | ---: | ---: | ---: | ---: |
| −10 | 0,590 | 0,679 | 0,590 | 0,680 | 0,87 |
| −5 | 0,718 | 0,810 | 0,719 | 0,810 | 0,89 |
| 0 | 0,848 | 0,920 | 0,848 | 0,920 | 0,92 |
| +6 | 1,003 | 1,002 | 1,003 | 1,002 | 1,00 |
| +10 | 1,106 | 1,045 | 1,106 | 1,045 | 1,06 |
| +15 | 1,236 | 1,100 | 1,235 | 1,100 | 1,12 |

A −10 °C a bulbo umido e 20 °C interni, la stima con tutti gli split attivi dà circa 3,8 kW e COP 3,46 per il dual, 4,1 kW e COP 4,11 per il trial. Sono stime di gruppo al punto nominale corretto. Per una tabella iniziale, interpolare ciascun fattore tra i punti riportati e dichiarare fuori dominio le condizioni esterne a −10…+15 °C WB per questa digitalizzazione e quelle interne che richiedono altre curve. Il dominio dei punti digitalizzati e il campo di funzionamento dell’apparecchio vanno gestiti come grandezze distinte. [Tabelle Mitsubishi VF](https://library.mitsubishielectric.co.uk/pdf/download_full/3824) · [OBH790P, pp. 123–124](https://library.mitsubishielectric.co.uk/pdf/download_full/5366#page=123)

### Vincoli e limiti della stima

- Ogni unità esterna sceglie una modalità comune in base al primo comando ricevuto. Un gruppo con richieste contemporanee di caldo e freddo richiede quindi una verifica della modalità prima di considerare disponibile il riscaldamento. [OBH790P, p. 203](https://library.mitsubishielectric.co.uk/pdf/download_full/5366#page=203)
- Le lunghezze massime per ramo e complessive sono rispettivamente 20/30 m sul dual e 25/50 m sul trial. Il manuale indica anche 15 m di dislivello massimo tra esterna e interne e 10 m tra le interne. Servono la revisione esatta delle targhette e i dati d’installazione per verificare il caso reale. [OBH790P, §8, pp. 112–113](https://library.mitsubishielectric.co.uk/pdf/download_full/5366#page=112)
- La curva correttiva §9-1 descrive condizioni di prova. La §9-2 fornisce correzioni per frequenza dell’inverter in funzionamento singolo. Per stimare il rendimento in esercizio con più split servono evidenze su modulazione, cicli, sbrinamento, ausiliari e potenza elettrica completa del gruppo. Per decidere se il gruppo riesce a soddisfare la domanda di una stanza serve anche osservare la risposta termica della stanza. [OBH790P, §9 e diagnostica sbrinamento](https://library.mitsubishielectric.co.uk/pdf/download_full/5366#page=122)

## Caldaia e costo del calore

La raccolta dei dati documenta le tariffe marginali e il PCS del gas e assume rendimento del 92% su PCS. Marca, modello e rendimento dichiarato della caldaia installata restano da acquisire. Con la sigla di targa, cercare scheda del fabbricante e voce EPREL. Per il confronto servono il rendimento utile a potenza nominale e a carico parziale, le condizioni di prova e la base PCS/PCI. Il regolamento UE 813/2013 distingue potenza nominale ad alta temperatura, punto a carico parziale (30%) a bassa temperatura ed efficienza energetica stagionale. Usare il rendimento utile coerente con il regime di lavoro e la base del combustibile. La conversione è `η_PCS = η_PCI × PCI / PCS`. [Raccogliere modelli, schede tecniche e tariffe](https://github.com/enryIT/shvac/issues/2#issuecomment-7716590957) · [Regolamento UE 813/2013, allegati I e II](https://eur-lex.europa.eu/eli/reg/2013/813/oj) · [Registro UE EPREL](https://eprel.ec.europa.eu/)

Per stimare il rendimento effettivo servono temperatura di mandata e ritorno, carico e frequenza dei cicli, consumo di gas attribuibile al riscaldamento e, se disponibile, misura del calore consegnato su un intervallo rappresentativo. Rilevare anche il consumo elettrico degli ausiliari della caldaia se rilevante al costo marginale. La misura del gas va isolata dagli altri usi del contatore. Il costo utile sotto assume 92% su PCS e considera il solo gas per la caldaia. [Raccogliere modelli, schede tecniche e tariffe](https://github.com/enryIT/shvac/issues/2#issuecomment-7716590957) · [Regolamento UE 813/2013, allegati I e III](https://eur-lex.europa.eu/eli/reg/2013/813/oj)

| Riferimento | Luce (€/kWh elettrico) | Gas (€/Smc) | PCS (kWh/Smc) | Gas utile (€/kWh termico) | COP di pareggio |
| --- | ---: | ---: | ---: | ---: | ---: |
| Bolletta set–ott 2026, scaglione 121–480 Smc/anno | 0,19762 | 1,0604 | 10,8961 | 0,1058 | 1,87 |
| Scenario del modello, stessa tariffa luce | 0,19762 | 1,148 | 10,7817 | 0,1157 | 1,71 |

Calcoli con `c_gas = prezzo_Smc / (PCS × η_PCS)`, `c_split = prezzo_elettrico / COP` e `COP_pareggio = prezzo_elettrico / c_gas`. Prezzi marginali riferiti al periodo e allo scaglione osservati. Per il confronto in esercizio, aggiornare i prezzi allo scaglione marginale effettivo e sostituire l’ipotesi di rendimento con i dati della caldaia. Nella fase di osservazione usare il pareggio come riferimento economico e verificare a parte disponibilità della fonte e comfort delle singole stanze. [Raccogliere modelli, schede tecniche e tariffe](https://github.com/enryIT/shvac/issues/2#issuecomment-7716590957) · [Specifica V1 del riscaldamento ibrido in Home Assistant](https://github.com/enryIT/shvac/issues/1)

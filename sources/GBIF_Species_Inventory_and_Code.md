# Modern Ambalaj (2025–2026) — Standalone GBIF / OBIS / iNaturalist / IUCN EOO Species Inventory & Processing Code

> **Companion Technical Dossier:** Full, uncondensed, programmatically generated species tables extracted from live public biodiversity APIs (`GBIF`, `OBIS`, `iNaturalist`) and exact Python processing code used for the Modern Ambalaj 2025–2026 biodiversity assessment.

> **Important Methodological Note:** Citizen-science occurrence databases carry strong **Observer Effort Bias** and occasional **georeferencing/ornamental outliers**. Every flagged outlier or marine bay spillover record is explicitly labeled in the tables below and excluded from terrestrial/freshwater risk attribution.


---
## 1. API Extraction Totals Across All 6 Study Nodes

| Study Node | Center (`Lat, Lon`) | Total GBIF (50 km) | Core GBIF (`≤15 km`) | IUCN Records (`CR/EN/VU/NT`) | Preserved Specimens |
| --- | --- | --- | --- | --- | --- |
| **Sakarya_Arifiye** | `40.7145, 30.3805` | `51,641` | `10,468` | `10 / 97 / 748 / 423` | `959` |
| **Corlu_Ergene_Basin** | `41.2380, 27.6850` | `18,852` | `1,249` | `0 / 10 / 435 / 119` | `412` |
| **Zonguldak_Muslu_PM6** | `41.5245, 31.9020` | `23,302` | `12,322` | `0 / 7 / 314 / 235` | `168` |
| **Marmara_TEDDDAS_Outfall** | `40.9550, 27.9400` | `3,265` | `1,331` | `0 / 0 / 32 / 7` | `179` |
| **Manisa_OSB** | `38.6165, 27.3650` | `105,972` | `2,726` | `4 / 22 / 842 / 3951` | — *(see CSV)* |
| **Eskisehir_OSB** | `39.7390, 30.6550` | `26,060` | `6,865` | `5 / 105 / 275 / 410` | — *(see CSV)* |

---
## 2. Complete GBIF IUCN Red List Species Inventory (`CR`, `EN`, `VU`, `NT`)

Source CSVs: [`iucn_threatened_species_summary.csv`](04_primary_datasets_and_gis/iucn_threatened_species_summary.csv) (`130` rows) & [`manisa_eskisehir_iucn_summary.csv`](04_primary_datasets_and_gis/manisa_eskisehir_iucn_summary.csv) (`80` rows) — **`210` total species-site entries**.


### 2.1. `Sakarya_Arifiye` (`53` IUCN species)

| IUCN | Scientific Name | Class (Family) | Records | Min Dist (km) | Latest Yr | Specimen | Audit Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **CR** | *Oxynoemacheilus simavicus* | Actinopterygii/Fish (Nemacheilidae) | 8 | `14.04` | 2006 | Yes | Verified |
| **CR** | *Lampetra lanceolata* | Petromyzonti (Petromyzontidae) | 2 | `16.40` | 2006 | Yes | Verified |
| **EN** | *Oxyura leucocephala* | Aves (Anatidae) | 88 | `4.99` | 2026 | No | Verified |
| **EN** | *Neophron percnopterus* | Aves (Accipitridae) | 7 | `10.14` | 2021 | No | Verified |
| **EN** | *Aquila nipalensis* | Aves (Accipitridae) | 1 | `48.22` | 2017 | No | Verified |
| **EN** | *Apostichopus japonicus* | Holothuroidea (Stichopodidae) | 1 | `48.66` | 2024 | No | MARINE BAY SPILLOVER (Izmit Bay edge of 50 km circle) |
| **VU** | *Testudo graeca* | Testudines (Testudinidae) | 26 | `0.60` | 2026 | Yes | Verified |
| **VU** | *Aythya ferina* | Aves (Anatidae) | 409 | `2.75` | 2026 | No | Verified |
| **VU** | *Streptopelia turtur* | Aves (Columbidae) | 109 | `2.75` | 2025 | No | Verified |
| **VU** | *Cedrus libani* | Pinopsida (Pinaceae) | 1 | `5.09` | 2022 | No | CULTIVATED/ORNAMENTAL (urban park planting) |
| **VU** | *Lissotriton kosswigi* | Amphibia (Salamandridae) | 3 | `6.62` | 2026 | No | Verified |
| **VU** | *Aesculus hippocastanum* | Magnoliopsida (Sapindaceae) | 7 | `6.76` | 2022 | No | CULTIVATED/ORNAMENTAL (urban park planting) |
| **VU** | *Falco vespertinus* | Aves (Falconidae) | 9 | `9.06` | 2024 | No | Verified |
| **VU** | *Podiceps auritus* | Aves (Podicipedidae) | 2 | `10.14` | 2017 | No | Verified |
| **VU** | *Syngnathus tenuirostris* | Actinopterygii/Fish (Syngnathidae) | 1 | `11.00` | 1984 | Yes | HISTORICAL/BRACKISH (1984 specimen) |
| **VU** | *Aquila heliaca* | Aves (Accipitridae) | 10 | `18.47` | 2024 | No | Verified |
| **VU** | *Zerynthia caucasica* | Insecta (Papilionidae) | 8 | `21.16` | 2016 | No | Verified |
| **VU** | *Rosalia alpina* | Insecta (Cerambycidae) | 1 | `23.15` | 2023 | No | Verified |
| **VU** | *Branta ruficollis* | Aves (Anatidae) | 1 | `25.91` | 2012 | No | Verified |
| **VU** | *Puffinus yelkouan* | Aves (Procellariidae) | 14 | `25.91` | 2018 | No | Verified |
| **VU** | *Pluvialis squatarola* | Aves (Charadriidae) | 129 | `37.05` | 2025 | No | Verified |
| **VU** | *Calidris falcinellus* | Aves (Scolopacidae) | 1 | `37.46` | 1975 | No | Verified |
| **VU** | *Calidris ferruginea* | Aves (Scolopacidae) | 11 | `37.46` | 2025 | No | Verified |
| **VU** | *Rissa tridactyla* | Aves (Laridae) | 2 | `37.46` | 2013 | No | Verified |
| **VU** | *Dolomedes plantarius* | Arachnida (Pisauridae) | 2 | `45.51` | 2026 | No | Verified |
| **VU** | *Salmo abanticus* | Actinopterygii/Fish (Salmonidae) | 1 | `48.12` | 2020 | No | Verified |
| **VU** | *Morimus funereus* | Insecta (Cerambycidae) | 1 | `48.57` | 2025 | No | Verified |
| **NT** | *Aythya nyroca* | Aves (Anatidae) | 25 | `2.75` | 2025 | No | Verified |
| **NT** | *Emys orbicularis* | Testudines (Emydidae) | 8 | `4.30` | 2026 | Yes | Verified |
| **NT** | *Calidris alpina* | Aves (Scolopacidae) | 134 | `5.62` | 2026 | No | Verified |
| **NT** | *Vanellus vanellus* | Aves (Charadriidae) | 16 | `6.03` | 2025 | No | Verified |
| **NT** | *Proterorhinus marmoratus* | Actinopterygii/Fish (Gobiidae) | 1 | `11.00` | 1984 | Yes | Verified |
| **NT** | *Lanius senator* | Aves (Laniidae) | 11 | `15.19` | 2022 | No | Verified |
| **NT** | *Arenaria interpres* | Aves (Scolopacidae) | 12 | `18.47` | 2025 | No | Verified |
| **NT** | *Haematopus ostralegus* | Aves (Haematopodidae) | 79 | `18.47` | 2025 | No | Verified |
| **NT** | *Barbus plebejus* | Actinopterygii/Fish (Cyprinidae) | 4 | `20.77` | 1999 | Yes | Verified |
| **NT** | *Circus macrourus* | Aves (Accipitridae) | 2 | `22.32` | 2022 | No | Verified |
| **NT** | *Cobitis pontica* | Actinopterygii/Fish (Cobitidae) | 1 | `22.53` | — | Yes | Verified |
| **NT** | *Potamon ibericum* | Malacostraca (Potamidae) | 4 | `23.19` | 2025 | No | Verified |
| **NT** | *Numenius arquata* | Aves (Scolopacidae) | 66 | `25.91` | 2025 | No | Verified |
| **NT** | *Somateria mollissima* | Aves (Anatidae) | 3 | `25.91` | 2012 | No | Verified |
| **NT** | *Lycaena dispar* | Insecta (Lycaenidae) | 2 | `34.94` | 2019 | No | Verified |
| **NT** | *Calidris canutus* | Aves (Scolopacidae) | 4 | `37.05` | 2021 | No | Verified |
| **NT** | *Limosa limosa* | Aves (Scolopacidae) | 24 | `37.19` | 2025 | No | Verified |
| **NT** | *Limosa lapponica* | Aves (Scolopacidae) | 9 | `37.46` | 2022 | No | Verified |
| **NT** | *Pelecanus crispus* | Aves (Pelecanidae) | 1 | `37.48` | 2022 | No | Verified |
| **NT** | *Tetrax tetrax* | Aves (Otididae) | 1 | `37.48` | 2008 | No | Verified |
| **NT** | *Hirudo medicinalis* | Clitellata (Hirudinidae) | 1 | `42.33` | 1986 | Yes | Verified |
| **NT** | *Archon apollinus* | Insecta (Papilionidae) | 1 | `45.08` | — | Yes | Verified |
| **NT** | *Aegypius monachus* | Aves (Accipitridae) | 7 | `45.67` | 2025 | No | Verified |
| **NT** | *Gypaetus barbatus* | Aves (Accipitridae) | 3 | `46.25` | 2013 | No | Verified |
| **NT** | *Emberiza rustica* | Aves (Emberizidae) | 1 | `47.25` | 2008 | No | Verified |
| **NT** | *Libellula pontica* | Insecta (Libellulidae) | 3 | `47.62` | 2004 | No | Verified |

### 2.2. `Corlu_Ergene_Basin` (`26` IUCN species)

| IUCN | Scientific Name | Class (Family) | Records | Min Dist (km) | Latest Yr | Specimen | Audit Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **EN** | *Raja radula* | Elasmobranchii (Rajidae) | 1 | `7.00` | 2009 | No | EXCLUDED OUTLIER (mis-georeferenced marine ray 7.0 km inland) |
| **EN** | *Spermophilus citellus* | Mammalia (Sciuridae) | 5 | `13.72` | 2022 | Yes | Verified |
| **EN** | *Neophron percnopterus* | Aves (Accipitridae) | 4 | `41.47` | 2025 | No | Verified |
| **VU** | *Streptopelia turtur* | Aves (Columbidae) | 175 | `7.65` | 2025 | No | Verified |
| **VU** | *Aquila heliaca* | Aves (Accipitridae) | 229 | `9.83` | 2025 | No | Verified |
| **VU** | *Falco vespertinus* | Aves (Falconidae) | 17 | `14.60` | 2025 | No | Verified |
| **VU** | *Testudo hermanni* | Testudines (Testudinidae) | 2 | `29.85` | 2026 | No | Verified |
| **VU** | *Aythya ferina* | Aves (Anatidae) | 2 | `32.50` | 2023 | No | Verified |
| **VU** | *Cerambyx cerdo* | Insecta (Cerambycidae) | 2 | `33.72` | 2026 | No | Verified |
| **VU** | *Testudo graeca* | Testudines (Testudinidae) | 3 | `34.28` | 2025 | No | Verified |
| **VU** | *Chromovalgus peyroni* | Insecta (Scarabaeidae) | 1 | `35.32` | 2001 | Yes | Verified |
| **VU** | *Morimus funereus* | Insecta (Cerambycidae) | 2 | `41.43` | 2021 | No | Verified |
| **VU** | *Calidris ferruginea* | Aves (Scolopacidae) | 2 | `42.07` | 2025 | No | Verified |
| **NT** | *Lutra lutra* | Mammalia (Mustelidae) | 1 | `6.42` | 2023 | No | Verified |
| **NT** | *Lanius senator* | Aves (Laniidae) | 72 | `14.52` | 2025 | No | Verified |
| **NT** | *Circus macrourus* | Aves (Accipitridae) | 6 | `14.60` | 2025 | No | Verified |
| **NT** | *Emys orbicularis* | Testudines (Emydidae) | 8 | `17.00` | 2026 | No | Verified |
| **NT** | *Vanellus vanellus* | Aves (Charadriidae) | 12 | `25.85` | 2025 | No | Verified |
| **NT** | *Numenius arquata* | Aves (Scolopacidae) | 1 | `25.87` | 2020 | No | Verified |
| **NT** | *Lactarius mediterraneensis* | Agaricomycetes (Russulaceae) | 1 | `32.53` | 2022 | Yes | Verified |
| **NT** | *Aythya nyroca* | Aves (Anatidae) | 10 | `35.70` | 2024 | No | Verified |
| **NT** | *Calidris alpina* | Aves (Scolopacidae) | 2 | `35.70` | 2024 | No | Verified |
| **NT** | *Galanthus nivalis* | Liliopsida (Amaryllidaceae) | 1 | `44.65` | 2026 | No | Verified |
| **NT** | *Pelecanus crispus* | Aves (Pelecanidae) | 1 | `45.91` | 2022 | No | Verified |
| **NT** | *Limosa limosa* | Aves (Scolopacidae) | 1 | `46.61` | 2024 | No | Verified |
| **NT** | *Lycaena dispar* | Insecta (Lycaenidae) | 3 | `56.54` | 2023 | No | Verified |

### 2.3. `Marmara_TEDDDAS_Outfall` (`12` IUCN species)

| IUCN | Scientific Name | Class (Family) | Records | Min Dist (km) | Latest Yr | Specimen | Audit Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **VU** | *Falco vespertinus* | Aves (Falconidae) | 2 | `8.85` | 2015 | No | Verified |
| **VU** | *Streptopelia turtur* | Aves (Columbidae) | 4 | `8.85` | 2025 | No | Verified |
| **VU** | *Aythya ferina* | Aves (Anatidae) | 3 | `9.78` | 2019 | No | Verified |
| **VU** | *Aquila heliaca* | Aves (Accipitridae) | 16 | `13.31` | 2025 | No | Verified |
| **VU** | *Puffinus yelkouan* | Aves (Procellariidae) | 5 | `24.29` | 2024 | No | Verified |
| **VU** | *Pluvialis squatarola* | Aves (Charadriidae) | 2 | `42.98` | 2021 | No | Verified |
| **NT** | *Calidris alpina* | Aves (Scolopacidae) | 2 | `9.78` | 2021 | No | Verified |
| **NT** | *Sciaena umbra* | Actinopterygii/Fish (Sciaenidae) | 1 | `29.72` | 2005 | No | Verified |
| **NT** | *Aythya nyroca* | Aves (Anatidae) | 1 | `40.18` | 2023 | No | Verified |
| **NT** | *Arenaria interpres* | Aves (Scolopacidae) | 1 | `42.98` | 2019 | No | Verified |
| **NT** | *Lanius senator* | Aves (Laniidae) | 1 | `42.98` | 2019 | No | Verified |
| **NT** | *Vanellus vanellus* | Aves (Charadriidae) | 1 | `42.98` | 2019 | No | Verified |

### 2.4. `Eskisehir_OSB` (`32` IUCN species)

| IUCN | Scientific Name | Class (Family) | Records | Min Dist (km) | Latest Yr | Specimen | Audit Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **CR** | *Oxynoemacheilus simavicus* | Actinopterygii/Fish (Nemacheilidae) | 5 | `43.33` | 2006 | Yes | Verified |
| **EN** | *Neophron percnopterus* | Aves (Accipitridae) | 99 | `3.74` | 2025 | No | Verified |
| **EN** | *Unio crassus* | Bivalvia (Unionidae) | 1 | `12.16` | — | Yes | Verified |
| **EN** | *Oxynoemacheilus panthera* | Actinopterygii/Fish (Nemacheilidae) | 1 | `28.55` | — | Yes | Verified |
| **EN** | *Aquila nipalensis* | Aves (Accipitridae) | 2 | `39.20` | 2020 | No | Verified |
| **EN** | *Otis tarda* | Aves (Otididae) | 1 | `41.71` | 2018 | No | Verified |
| **EN** | *Gobio intermedius* | Actinopterygii/Fish (Cyprinidae) | 1 | `47.36` | — | Yes | Verified |
| **VU** | *Aythya ferina* | Aves (Anatidae) | 17 | `2.31` | 2025 | No | Verified |
| **VU** | *Aquila heliaca* | Aves (Accipitridae) | 90 | `2.75` | 2025 | No | Verified |
| **VU** | *Testudo graeca* | Testudines (Testudinidae) | 55 | `6.47` | 2026 | No | Verified |
| **VU** | *Aesculus hippocastanum* | Magnoliopsida (Sapindaceae) | 26 | `9.42` | 2026 | No | CULTIVATED/ORNAMENTAL (urban park planting) |
| **VU** | *Streptopelia turtur* | Aves (Columbidae) | 69 | `9.56` | 2025 | No | Verified |
| **VU** | *Pelodiscus sinensis* | Testudines (Trionychidae) | 1 | `14.47` | 2023 | No | EXCLUDED EXOTIC (escaped Chinese softshell turtle, non-native) |
| **VU** | *Falco vespertinus* | Aves (Falconidae) | 14 | `15.91` | 2026 | No | Verified |
| **VU** | *Pluvialis squatarola* | Aves (Charadriidae) | 1 | `26.44` | 2024 | No | Verified |
| **VU** | *Caretta caretta* | Testudines (Cheloniidae) | 1 | `29.71` | 2006 | No | EXCLUDED OUTLIER (mis-georeferenced sea turtle 29.7 km inland) |
| **VU** | *Squalius recurvirostris* | Actinopterygii/Fish (Cyprinidae) | 1 | `47.36` | — | Yes | Verified |
| **NT** | *Aegypius monachus* | Aves (Accipitridae) | 278 | `6.89` | 2026 | No | Verified |
| **NT** | *Spermophilus xanthoprymnus* | Mammalia (Sciuridae) | 2 | `7.37` | 2025 | No | Verified |
| **NT** | *Gypaetus barbatus* | Aves (Accipitridae) | 48 | `9.56` | 2025 | No | Verified |
| **NT** | *Lanius senator* | Aves (Laniidae) | 60 | `9.56` | 2025 | No | Verified |
| **NT** | *Fraxinus excelsior* | Magnoliopsida (Oleaceae) | 2 | `13.02` | 2025 | No | Verified |
| **NT** | *Vanellus vanellus* | Aves (Charadriidae) | 7 | `13.31` | 2024 | No | Verified |
| **NT** | *Archon apollinus* | Insecta (Papilionidae) | 1 | `14.47` | 1911 | Yes | Verified |
| **NT** | *Emys orbicularis* | Testudines (Emydidae) | 1 | `16.06` | 2026 | No | Verified |
| **NT** | *Limosa limosa* | Aves (Scolopacidae) | 2 | `26.47` | 2024 | No | Verified |
| **NT** | *Chondrostoma nasus* | Actinopterygii/Fish (Cyprinidae) | 2 | `28.08` | 1999 | Yes | Verified |
| **NT** | *Aythya nyroca* | Aves (Anatidae) | 2 | `29.41` | 2025 | No | Verified |
| **NT** | *Pistacia vera* | Magnoliopsida (Anacardiaceae) | 1 | `32.92` | 2021 | No | Verified |
| **NT** | *Pelecanus crispus* | Aves (Pelecanidae) | 2 | `39.23` | 2023 | No | Verified |
| **NT** | *Numenius arquata* | Aves (Scolopacidae) | 1 | `44.04` | 2025 | No | Verified |
| **NT** | *Circus macrourus* | Aves (Accipitridae) | 1 | `45.97` | 2019 | No | Verified |

### 2.5. `Manisa_OSB` (`48` IUCN species)

| IUCN | Scientific Name | Class (Family) | Records | Min Dist (km) | Latest Yr | Specimen | Audit Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **CR** | *Anguilla anguilla* | Actinopterygii/Fish (Anguillidae) | 2 | `16.29` | 1998 | Yes | Verified |
| **CR** | *Aetomylaeus bovinus* | Elasmobranchii (Myliobatidae) | 2 | `30.04` | 2014 | Yes | MARINE BAY SPILLOVER (Izmir Bay edge of 50 km circle) |
| **EN** | *Stalagtia christoi* | Arachnida (Dysderidae) | 6 | `8.95` | 2014 | No | Verified |
| **EN** | *Neophron percnopterus* | Aves (Accipitridae) | 1 | `24.68` | 1966 | No | Verified |
| **EN** | *Squalius kosswigi* | Actinopterygii/Fish (Cyprinidae) | 1 | `25.11` | — | Yes | Verified |
| **EN** | *Alburnus attalus* | Actinopterygii/Fish (Cyprinidae) | 3 | `27.91` | — | No | Verified |
| **EN** | *Aetobatus ocellatus* | Elasmobranchii (Myliobatidae) | 2 | `30.04` | 2014 | Yes | MARINE BAY SPILLOVER (Izmir Bay edge of 50 km circle) |
| **EN** | *Isurus oxyrinchus* | Elasmobranchii (Lamnidae) | 1 | `30.11` | 2024 | No | MARINE BAY SPILLOVER (Izmir Bay edge of 50 km circle) |
| **EN** | *Oxyura leucocephala* | Aves (Anatidae) | 6 | `40.84` | 2024 | No | Verified |
| **EN** | *Oxynoemacheilus eliasi* | Actinopterygii/Fish (Nemacheilidae) | 2 | `49.25` | — | No | Verified |
| **VU** | *Testudo graeca* | Testudines (Testudinidae) | 37 | `6.08` | 2026 | No | Verified |
| **VU** | *Streptopelia turtur* | Aves (Columbidae) | 107 | `13.96` | 2026 | No | Verified |
| **VU** | *Oxynoemacheilus germencicus* | Actinopterygii/Fish (Nemacheilidae) | 11 | `14.85` | 2007 | Yes | Verified |
| **VU** | *Chondrostoma holmwoodii* | Actinopterygii/Fish (Cyprinidae) | 4 | `16.29` | 1998 | Yes | Verified |
| **VU** | *Ophrys argolica* | Liliopsida (Orchidaceae) | 1 | `17.98` | 2012 | No | Verified |
| **VU** | *Aesculus hippocastanum* | Magnoliopsida (Sapindaceae) | 2 | `19.20` | 2022 | No | CULTIVATED/ORNAMENTAL (urban park planting) |
| **VU** | *Puffinus yelkouan* | Aves (Procellariidae) | 19 | `24.68` | 2025 | No | Verified |
| **VU** | *Falco vespertinus* | Aves (Falconidae) | 34 | `25.00` | 2025 | Yes | Verified |
| **VU** | *Aegilops sharonensis* | Liliopsida (Poaceae) | 1 | `25.66` | — | No | Verified |
| **VU** | *Caretta caretta* | Testudines (Cheloniidae) | 9 | `26.33` | 2026 | No | MARINE BAY SPILLOVER (Izmir Bay) |
| **VU** | *Alburnus battalgilae* | Actinopterygii/Fish (Cyprinidae) | 16 | `27.70` | 2007 | Yes | Verified |
| **VU** | *Abies fabri* | Pinopsida (Pinaceae) | 1 | `28.46` | 1867 | Yes | HISTORICAL HERBARIUM OUTLIER (1867 Chinese fir mis-label) |
| **VU** | *Aquila heliaca* | Aves (Accipitridae) | 5 | `29.05` | 2020 | Yes | Verified |
| **VU** | *Pluvialis squatarola* | Aves (Charadriidae) | 413 | `29.83` | 2025 | Yes | Verified |
| **VU** | *Calidris falcinellus* | Aves (Scolopacidae) | 19 | `30.47` | 2025 | No | Verified |
| **VU** | *Calidris ferruginea* | Aves (Scolopacidae) | 88 | `30.47` | 2025 | No | Verified |
| **VU** | *Aythya ferina* | Aves (Anatidae) | 67 | `36.08` | 2025 | No | Verified |
| **VU** | *Rissa tridactyla* | Aves (Laridae) | 2 | `40.84` | 2008 | No | Verified |
| **VU** | *Branta ruficollis* | Aves (Anatidae) | 2 | `45.98` | 2017 | No | Verified |
| **VU** | *Podiceps auritus* | Aves (Podicipedidae) | 1 | `45.98` | 2019 | No | Verified |
| **VU** | *Dentex dentex* | Actinopterygii/Fish (Sparidae) | 1 | `49.09` | 2017 | No | MARINE BAY SPILLOVER (Izmir Bay) |
| **VU** | *Knipowitschia mermere* | Actinopterygii/Fish (Gobiidae) | 2 | `49.78` | 1998 | Yes | Verified |
| **NT** | *Lanius senator* | Aves (Laniidae) | 61 | `9.50` | 2025 | No | Verified |
| **NT** | *Pelecanus crispus* | Aves (Pelecanidae) | 548 | `14.80` | 2026 | No | Verified |
| **NT** | *Hippocampus guttulatus* | Actinopterygii/Fish (Syngnathidae) | 1 | `17.81` | 2026 | No | MARINE BAY SPILLOVER (Izmir Bay) |
| **NT** | *Limosa limosa* | Aves (Scolopacidae) | 42 | `25.48` | 2025 | No | Verified |
| **NT** | *Arenaria interpres* | Aves (Scolopacidae) | 23 | `25.94` | 2025 | No | Verified |
| **NT** | *Calidris alpina* | Aves (Scolopacidae) | 120 | `25.94` | 2026 | No | Verified |
| **NT** | *Chelon ramada* | Actinopterygii/Fish (Mugilidae) | 1 | `29.47` | 2025 | No | Verified |
| **NT** | *Haematopus ostralegus* | Aves (Haematopodidae) | 89 | `29.83` | 2025 | No | Verified |
| **NT** | *Limosa lapponica* | Aves (Scolopacidae) | 11 | `29.83` | 2025 | No | Verified |
| **NT** | *Numenius arquata* | Aves (Scolopacidae) | 220 | `29.83` | 2026 | No | Verified |
| **NT** | *Aythya nyroca* | Aves (Anatidae) | 9 | `37.23` | 2026 | No | Verified |
| **NT** | *Vanellus vanellus* | Aves (Charadriidae) | 34 | `38.24` | 2025 | No | Verified |
| **NT** | *Tetrax tetrax* | Aves (Otididae) | 4 | `39.88` | 2025 | No | Verified |
| **NT** | *Limnodromus scolopaceus* | Aves (Scolopacidae) | 17 | `39.97` | 2025 | No | Verified |
| **NT** | *Circus macrourus* | Aves (Accipitridae) | 1 | `40.24` | 2025 | No | Verified |
| **NT** | *Calidris canutus* | Aves (Scolopacidae) | 19 | `41.38` | 2025 | No | Verified |

### 2.6. `Zonguldak_Muslu_PM6` (`39` IUCN species)

| IUCN | Scientific Name | Class (Family) | Records | Min Dist (km) | Latest Yr | Specimen | Audit Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **EN** | *Oxyura leucocephala* | Aves (Anatidae) | 5 | `11.07` | 2022 | No | Verified |
| **EN** | *Aquila nipalensis* | Aves (Accipitridae) | 1 | `17.93` | 2021 | No | Verified |
| **EN** | *Neophron percnopterus* | Aves (Accipitridae) | 1 | `29.60` | 2020 | No | Verified |
| **VU** | *Puffinus yelkouan* | Aves (Procellariidae) | 38 | `10.14` | 2025 | No | Verified |
| **VU** | *Miniopterus schreibersii* | Mammalia (Miniopteridae) | 31 | `10.25` | 2021 | No | Verified |
| **VU** | *Myotis capaccinii* | Mammalia (Vespertilionidae) | 7 | `10.25` | 2021 | No | Verified |
| **VU** | *Aythya ferina* | Aves (Anatidae) | 56 | `10.91` | 2025 | No | Verified |
| **VU** | *Rissa tridactyla* | Aves (Laridae) | 6 | `11.02` | 2020 | No | Verified |
| **VU** | *Pluvialis squatarola* | Aves (Charadriidae) | 16 | `11.07` | 2025 | No | Verified |
| **VU** | *Streptopelia turtur* | Aves (Columbidae) | 116 | `11.07` | 2025 | No | Verified |
| **VU** | *Melanitta fusca* | Aves (Anatidae) | 2 | `11.27` | 2022 | No | Verified |
| **VU** | *Falco vespertinus* | Aves (Falconidae) | 11 | `11.86` | 2025 | No | Verified |
| **VU** | *Testudo graeca* | Testudines (Testudinidae) | 5 | `13.07` | 2026 | No | Verified |
| **VU** | *Branta ruficollis* | Aves (Anatidae) | 1 | `13.44` | 2010 | No | Verified |
| **VU** | *Calidris falcinellus* | Aves (Scolopacidae) | 9 | `13.44` | 2023 | No | Verified |
| **VU** | *Calidris ferruginea* | Aves (Scolopacidae) | 13 | `13.44` | 2023 | No | Verified |
| **VU** | *Clangula hyemalis* | Aves (Anatidae) | 1 | `13.44` | 2008 | No | Verified |
| **VU** | *Podiceps auritus* | Aves (Podicipedidae) | 1 | `13.44` | 2017 | No | Verified |
| **VU** | *Onychogomphus assimilis* | Insecta (Gomphidae) | 1 | `33.95` | 2005 | No | Verified |
| **NT** | *Calidris alpina* | Aves (Scolopacidae) | 59 | `10.99` | 2025 | No | Verified |
| **NT** | *Calidris canutus* | Aves (Scolopacidae) | 9 | `10.99` | 2017 | No | Verified |
| **NT** | *Vanellus vanellus* | Aves (Charadriidae) | 23 | `10.99` | 2025 | No | Verified |
| **NT** | *Arenaria interpres* | Aves (Scolopacidae) | 13 | `11.07` | 2023 | No | Verified |
| **NT** | *Aythya nyroca* | Aves (Anatidae) | 26 | `11.07` | 2025 | No | Verified |
| **NT** | *Haematopus ostralegus* | Aves (Haematopodidae) | 15 | `11.07` | 2025 | No | Verified |
| **NT** | *Lanius senator* | Aves (Laniidae) | 18 | `11.07` | 2025 | No | Verified |
| **NT** | *Numenius arquata* | Aves (Scolopacidae) | 2 | `11.07` | 2025 | No | Verified |
| **NT** | *Circus macrourus* | Aves (Accipitridae) | 2 | `13.44` | 2021 | No | Verified |
| **NT** | *Gallinago media* | Aves (Scolopacidae) | 6 | `13.44` | 2024 | No | Verified |
| **NT** | *Glareola nordmanni* | Aves (Glareolidae) | 1 | `13.44` | 2025 | No | Verified |
| **NT** | *Limosa limosa* | Aves (Scolopacidae) | 23 | `13.44` | 2025 | No | Verified |
| **NT** | *Pelecanus crispus* | Aves (Pelecanidae) | 1 | `13.44` | 2015 | No | Verified |
| **NT** | *Tetrax tetrax* | Aves (Otididae) | 2 | `13.44` | 2011 | No | Verified |
| **NT** | *Emberiza rustica* | Aves (Emberizidae) | 30 | `17.13` | 2023 | No | Verified |
| **NT** | *Lycaena dispar* | Insecta (Lycaenidae) | 1 | `21.75` | 2023 | No | Verified |
| **NT** | *Lutra lutra* | Mammalia (Mustelidae) | 1 | `26.75` | 2016 | No | Verified |
| **NT** | *Potamon ibericum* | Malacostraca (Potamidae) | 1 | `30.33` | 2026 | No | Verified |
| **NT** | *Zygaena occitanica* | Insecta (Zygaenidae) | 1 | `30.63` | 2026 | No | Verified |
| **NT** | *Lampyris noctiluca* | Insecta (Lampyridae) | 1 | `33.45` | 2026 | No | Verified |

---
## 3. Strict & Anatolian Turkish Endemic Species (`≥80%` Turkey Records, `≤80 km`) & IUCN EOO Overlap

Source CSVs: [`endemic_eoo_overlap_analysis.csv`](04_primary_datasets_and_gis/endemic_eoo_overlap_analysis.csv) & [`manisa_eskisehir_endemic_eoo.csv`](04_primary_datasets_and_gis/manisa_eskisehir_endemic_eoo.csv). Filtered strictly to `turkey_share_pct >= 80%` and `nearest_record_km <= 80 km` to eliminate wide-ranging regional taxa and botanical-garden convex-hull artifacts (such as *Liquidambar orientalis*).


### 3.1. `Sakarya_Arifiye` (`25` strict TR endemics; **`6` factory inside EOO**)

| Endemic Species | Kingdom / Class | IUCN | TR Share (TR/World) | Inside EOO? | Nearest (km) | Recs (`15/30/50/80 km`) |
| --- | --- | --- | --- | --- | --- | --- |
| *Lissotriton kosswigi* | Animalia / Amphibia | VULNERABLE | `100.0%` (8/8) | **YES** | `6.62` | `1 / 1 / 6 / 6` |
| *Alburnus escherichii* | Animalia / Actinopterygii | LEAST_CONCERN | `98.4%` (180/183) | **YES** | `9.69` | `42 / 53 / 53 / 56` |
| *Darevskia bithynica* | Animalia / Squamata | NOT_EVALUATED | `100.0%` (75/75) | **YES** | `14.88` | `3 / 6 / 7 / 10` |
| *Lampetra lanceolata* | Animalia / Petromyzonti | CRITICALLY_ENDANGERED | `100.0%` (23/23) | **YES** | `16.40` | `0 / 4 / 4 / 4` |
| *Ommatotriton nesterovi* | Animalia / Amphibia | LEAST_CONCERN | `100.0%` (24/24) | **YES** | `24.19` | `0 / 1 / 6 / 10` |
| *Salmo abanticus* | Animalia / Actinopterygii | VULNERABLE | `100.0%` (8/8) | **YES** | `48.12` | `0 / 0 / 1 / 7` |
| *Squalius pursakensis* | Animalia / Actinopterygii | LEAST_CONCERN | `100.0%` (57/57) | No (`9.5 km`) | `9.69` | `14 / 14 / 15 / 15` |
| *Oxynoemacheilus simavicus* | Animalia / Actinopterygii | CRITICALLY_ENDANGERED | `100.0%` (213/213) | No (`11.6 km`) | `14.04` | `8 / 8 / 8 / 40` |
| *Capoeta baliki* | Animalia / Actinopterygii | LEAST_CONCERN | `100.0%` (90/90) | No (`10.0 km`) | `14.35` | `1 / 1 / 2 / 2` |
| *Salvia cadmica* | Plantae / Magnoliopsida | NOT_EVALUATED | `80.0%` (12/15) | No (`25.4 km`) | `25.36` | `0 / 4 / 4 / 4` |
| *Lophiolepis sintenisii* | Plantae / Magnoliopsida | NOT_EVALUATED | `100.0%` (10/10) | No (`14.8 km`) | `32.33` | `0 / 0 / 1 / 1` |
| *Aubrieta canescens* | Plantae / Magnoliopsida | NOT_EVALUATED | `100.0%` (12/12) | No (`30.7 km`) | `33.47` | `0 / 0 / 1 / 2` |
| *Grypocoris heinzi* | Animalia / Insecta | NOT_EVALUATED | `100.0%` (12/12) | No (`37.6 km`) | `41.90` | `0 / 0 / 2 / 3` |
| *Triturus anatolicus* | Animalia / Amphibia | LEAST_CONCERN | `92.3%` (12/13) | No (`8.3 km`) | `49.08` | `0 / 0 / 1 / 3` |
| *Centaurea kilaea* | Plantae / Magnoliopsida | NOT_EVALUATED | `100.0%` (10/10) | No (`43.2 km`) | `50.11` | `0 / 0 / 0 / 1` |
| *Iris haussknechtii* | Plantae / Liliopsida | NOT_EVALUATED | `85.7%` (6/7) | No (`50.5 km`) | `50.43` | `0 / 0 / 0 / 1` |
| *Erodium sibthorpianum* | Plantae / Magnoliopsida | NOT_EVALUATED | `100.0%` (4/4) | No (`62.5 km`) | `62.90` | `0 / 0 / 0 / 1` |
| *Astragalus xylobasis* | Plantae / Magnoliopsida | NOT_EVALUATED | `100.0%` (22/22) | No (`42.4 km`) | `71.92` | `0 / 0 / 0 / 1` |
| *Verbascum tossiense* | Plantae / Magnoliopsida | NOT_EVALUATED | `100.0%` (11/11) | No (`42.4 km`) | `71.92` | `0 / 0 / 0 / 1` |
| *Polyommatus cornelia* | Animalia / Insecta | NOT_EVALUATED | `100.0%` (401/401) | No (`26.4 km`) | `75.30` | `0 / 0 / 0 / 1` |
| *Echium orientale* | Plantae / Magnoliopsida | NOT_EVALUATED | `100.0%` (4/4) | No (`76.8 km`) | `76.79` | `0 / 0 / 0 / 3` |
| *Crocus pulchricolor* | Plantae / Liliopsida | NOT_EVALUATED | `100.0%` (10/10) | No (`35.6 km`) | `77.30` | `0 / 0 / 0 / 1` |
| *Arum euxinum* | Plantae / Liliopsida | NOT_EVALUATED | `100.0%` (4/4) | No (`77.4 km`) | `77.35` | `0 / 0 / 0 / 2` |
| *Asperula involucrata* | Plantae / Magnoliopsida | NOT_EVALUATED | `100.0%` (5/5) | No (`77.4 km`) | `77.35` | `0 / 0 / 0 / 1` |
| *Convolvulus galaticus* | Plantae / Magnoliopsida | NOT_EVALUATED | `93.0%` (40/43) | No (`78.1 km`) | `78.21` | `0 / 0 / 0 / 1` |

### 3.2. `Corlu_Ergene` (`3` strict TR endemics; **`0` factory inside EOO**)

| Endemic Species | Kingdom / Class | IUCN | TR Share (TR/World) | Inside EOO? | Nearest (km) | Recs (`15/30/50/80 km`) |
| --- | --- | --- | --- | --- | --- | --- |
| *Lophiolepis baytopae* | Plantae / Magnoliopsida | NOT_EVALUATED | `100.0%` (2/2) | No (`38.2 km`) | `38.14` | `0 / 0 / 1 / 1` |
| *Centaurea hermannii* | Plantae / Magnoliopsida | NOT_EVALUATED | `100.0%` (4/4) | No (`41.6 km`) | `42.25` | `0 / 0 / 1 / 2` |
| *Centaurea kilaea* | Plantae / Magnoliopsida | NOT_EVALUATED | `100.0%` (10/10) | No (`64.5 km`) | `64.50` | `0 / 0 / 0 / 1` |

### 3.3. `Eskisehir_OSB` (`26` strict TR endemics; **`13` factory inside EOO**)

| Endemic Species | Kingdom / Class | IUCN | TR Share (TR/World) | Inside EOO? | Nearest (km) | Recs (`15/30/50/80 km`) |
| --- | --- | --- | --- | --- | --- | --- |
| *Spermophilus xanthoprymnus* | Animalia / Mammalia | NEAR_THREATENED | `94.7%` (433/457) | **YES** | `7.37` | `1 / 2 / 2 / 4` |
| *Astragalus vulnerariae* | Plantae / Magnoliopsida | NOT_EVALUATED | `94.1%` (48/51) | **YES** | `10.21` | `2 / 2 / 2 / 5` |
| *Maltzanella* | Animalia / Gastropoda | NOT_EVALUATED | `100.0%` (28/28) | **YES** | `10.21` | `2 / 3 / 3 / 3` |
| *Alburnus escherichii* | Animalia / Actinopterygii | LEAST_CONCERN | `98.4%` (180/183) | **YES** | `10.90` | `1 / 4 / 14 / 25` |
| *Polyommatus cornelia* | Animalia / Insecta | NOT_EVALUATED | `100.0%` (401/401) | **YES** | `14.47` | `1 / 3 / 4 / 9` |
| *Centaurea patula* | Plantae / Magnoliopsida | NOT_EVALUATED | `87.5%` (7/8) | **YES** | `26.48` | `0 / 1 / 1 / 1` |
| *Eryngium bithynicum* | Plantae / Magnoliopsida | NOT_EVALUATED | `100.0%` (17/17) | **YES** | `41.44` | `0 / 0 / 2 / 3` |
| *Hedysarum cappadocicum* | Plantae / Magnoliopsida | NOT_EVALUATED | `100.0%` (15/15) | **YES** | `43.17` | `0 / 0 / 1 / 3` |
| *Salvia wiedemannii* | Plantae / Magnoliopsida | NOT_EVALUATED | `100.0%` (14/14) | **YES** | `43.22` | `0 / 0 / 1 / 1` |
| *Capoeta baliki* | Animalia / Actinopterygii | LEAST_CONCERN | `100.0%` (90/90) | **YES** | `43.33` | `0 / 0 / 1 / 1` |
| *Oxynoemacheilus simavicus* | Animalia / Actinopterygii | CRITICALLY_ENDANGERED | `100.0%` (213/213) | **YES** | `43.33` | `0 / 0 / 5 / 5` |
| *Squalius pursakensis* | Animalia / Actinopterygii | LEAST_CONCERN | `100.0%` (57/57) | **YES** | `43.37` | `0 / 0 / 17 / 17` |
| *Hedysarum varium* | Plantae / Magnoliopsida | NOT_EVALUATED | `91.7%` (100/109) | **YES** | `59.77` | `0 / 0 / 0 / 2` |
| *Convolvulus phrygius* | Plantae / Magnoliopsida | NOT_EVALUATED | `100.0%` (1/1) | No (`10.2 km`) | `10.21` | `1 / 1 / 1 / 1` |
| *Digitalis lamarckii* | Plantae / Magnoliopsida | NOT_EVALUATED | `100.0%` (24/24) | No (`2.0 km`) | `18.15` | `0 / 1 / 1 / 2` |
| *Cobitis simplicispina* | Animalia / Actinopterygii | LEAST_CONCERN | `99.1%` (112/113) | No (`28.1 km`) | `31.26` | `0 / 0 / 2 / 3` |
| *Hedysarum hasanyildirimii* | Plantae / Magnoliopsida | NOT_EVALUATED | `100.0%` (3/3) | No (`38.3 km`) | `38.23` | `0 / 0 / 1 / 1` |
| *Erodium sibthorpianum* | Plantae / Magnoliopsida | NOT_EVALUATED | `100.0%` (4/4) | No (`49.2 km`) | `49.16` | `0 / 0 / 1 / 1` |
| *Muscari sivrihisardaghlarensis* | Plantae / Liliopsida | NOT_EVALUATED | `100.0%` (13/13) | No (`63.1 km`) | `66.62` | `0 / 0 / 0 / 2` |
| *Quercus vulcanica* | Plantae / Magnoliopsida | LEAST_CONCERN | `94.3%` (33/35) | No (`16.0 km`) | `70.04` | `0 / 0 / 0 / 1` |
| *Astragalus xylobasis* | Plantae / Magnoliopsida | NOT_EVALUATED | `100.0%` (22/22) | No (`18.9 km`) | `73.36` | `0 / 0 / 0 / 1` |
| *Astragalus densifolius* | Plantae / Magnoliopsida | NOT_EVALUATED | `96.7%` (59/61) | No (`72.5 km`) | `76.07` | `0 / 0 / 0 / 1` |
| *Iris haussknechtii* | Plantae / Liliopsida | NOT_EVALUATED | `85.7%` (6/7) | No (`76.6 km`) | `76.38` | `0 / 0 / 0 / 1` |
| *Salvia cadmica* | Plantae / Magnoliopsida | NOT_EVALUATED | `80.0%` (12/15) | No (`4.4 km`) | `78.29` | `0 / 0 / 0 / 1` |
| *Astragalus listoniae* | Plantae / Magnoliopsida | NOT_EVALUATED | `100.0%` (8/8) | No (`78.6 km`) | `78.34` | `0 / 0 / 0 / 3` |
| *Lactuca variabilis* | Plantae / Magnoliopsida | NOT_EVALUATED | `100.0%` (3/3) | No (`78.6 km`) | `78.40` | `0 / 0 / 0 / 1` |

### 3.4. `Manisa_OSB` (`10` strict TR endemics; **`4` factory inside EOO**)

| Endemic Species | Kingdom / Class | IUCN | TR Share (TR/World) | Inside EOO? | Nearest (km) | Recs (`15/30/50/80 km`) |
| --- | --- | --- | --- | --- | --- | --- |
| *Maltzanella* | Animalia / Gastropoda | NOT_EVALUATED | `100.0%` (28/28) | **YES** | `5.66` | `4 / 8 / 8 / 8` |
| *Chondrostoma holmwoodii* | Animalia / Actinopterygii | VULNERABLE | `100.0%` (37/37) | **YES** | `16.29` | `0 / 4 / 4 / 17` |
| *Squalius fellowesii* | Animalia / Actinopterygii | LEAST_CONCERN | `86.1%` (167/194) | **YES** | `27.70` | `0 / 5 / 5 / 49` |
| *Gonocytisus angulatus* | Plantae / Magnoliopsida | NOT_EVALUATED | `95.2%` (20/21) | **YES** | `60.55` | `0 / 0 / 0 / 5` |
| *Lophiolepis sipylea* | Plantae / Magnoliopsida | NOT_EVALUATED | `100.0%` (7/7) | No (`9.6 km`) | `9.58` | `2 / 3 / 3 / 3` |
| *Eryngium bithynicum* | Plantae / Magnoliopsida | NOT_EVALUATED | `100.0%` (17/17) | No (`17.0 km`) | `16.98` | `0 / 1 / 1 / 1` |
| *Capoeta bergamae* | Animalia / Actinopterygii | NEAR_THREATENED | `100.0%` (50/50) | No (`33.5 km`) | `50.75` | `0 / 0 / 0 / 27` |
| *Reuteria atalayi* | Animalia / Insecta | NOT_EVALUATED | `100.0%` (1/1) | No (`68.4 km`) | `68.45` | `0 / 0 / 0 / 1` |
| *Eremocoris praenotatus* | Animalia / Insecta | NOT_EVALUATED | `100.0%` (1/1) | No (`69.1 km`) | `69.15` | `0 / 0 / 0 / 1` |
| *Sideritis tmolea* | Plantae / Magnoliopsida | NOT_EVALUATED | `100.0%` (2/2) | No (`70.0 km`) | `70.01` | `0 / 0 / 0 / 2` |

### 3.5. `Zonguldak_Muslu_PM6` (`10` strict TR endemics; **`1` factory inside EOO**)

| Endemic Species | Kingdom / Class | IUCN | TR Share (TR/World) | Inside EOO? | Nearest (km) | Recs (`15/30/50/80 km`) |
| --- | --- | --- | --- | --- | --- | --- |
| *Darevskia bithynica* | Animalia / Squamata | NOT_EVALUATED | `100.0%` (75/75) | **YES** | `10.10` | `24 / 39 / 41 / 42` |
| *Grypocoris heinzi* | Animalia / Insecta | NOT_EVALUATED | `100.0%` (12/12) | No (`24.8 km`) | `24.79` | `0 / 1 / 1 / 3` |
| *Capoeta baliki* | Animalia / Actinopterygii | LEAST_CONCERN | `100.0%` (90/90) | No (`36.5 km`) | `37.36` | `0 / 0 / 2 / 2` |
| *Oxynoemacheilus banarescui* | Animalia / Actinopterygii | NEAR_THREATENED | `100.0%` (71/71) | No (`38.0 km`) | `39.45` | `0 / 0 / 43 / 43` |
| *Ommatotriton nesterovi* | Animalia / Amphibia | LEAST_CONCERN | `100.0%` (24/24) | No (`27.4 km`) | `47.65` | `0 / 0 / 1 / 3` |
| *Seseli resinosum* | Plantae / Magnoliopsida | NOT_EVALUATED | `100.0%` (10/10) | No (`66.1 km`) | `66.15` | `0 / 0 / 0 / 1` |
| *Astragalus anthylloides* | Plantae / Magnoliopsida | NOT_EVALUATED | `100.0%` (24/24) | No (`70.8 km`) | `70.80` | `0 / 0 / 0 / 2` |
| *Astragalus mesogitanus* | Plantae / Magnoliopsida | NOT_EVALUATED | `95.2%` (40/42) | No (`69.1 km`) | `70.80` | `0 / 0 / 0 / 2` |
| *Salvia hypargeia* | Plantae / Magnoliopsida | NOT_EVALUATED | `100.0%` (37/37) | No (`70.8 km`) | `70.80` | `0 / 0 / 0 / 2` |
| *Asperula involucrata* | Plantae / Magnoliopsida | NOT_EVALUATED | `100.0%` (5/5) | No (`69.5 km`) | `72.34` | `0 / 0 / 0 / 2` |

---
## 4. Complete OBIS Sea of Marmara Marine Species Checklist (TEDDDAŞ Deep-Sea Outfall Zone)

Source CSV: [`obis_marmara_checklist.csv`](04_primary_datasets_and_gis/obis_marmara_checklist.csv) — **`54` marine species (`393` occurrence records)**.

| Species | Phylum | Class | Family | Records | Ecological Note |
| --- | --- | --- | --- | --- | --- |
| *Turborotalita quinqueloba* | Foraminifera | Globothalamea | Globigerinidae | 145 |  |
| *Globigerina bulloides* | Foraminifera | Globothalamea | Globigerinidae | 66 |  |
| *Globigerinoides ruber* | Foraminifera | Globothalamea | Globigerinidae | 35 |  |
| *Neogloboquadrina incompta* | Foraminifera | Globothalamea | Globorotaliidae | 12 |  |
| *Pseudo-nitzschia seriata* | Heterokontophyta | Bacillariophyceae | Bacillariaceae | 7 | HAB / Mucilage Phytoplankton |
| *Gephyrocapsa huxleyi* | Haptophyta | Coccolithophyceae | Noelaerhabdaceae | 7 |  |
| *Thalassiosira parva* | Heterokontophyta | Bacillariophyceae | Thalassiosiraceae | 7 |  |
| *Engraulis encrasicolus* | Chordata | Teleostei | Engraulidae | 6 |  |
| *Larus michahellis* | Chordata | Aves | Laridae | 6 |  |
| *Octactis speculum* | Ochrophyta | Dictyochophyceae | Dictyochaceae | 6 |  |
| *Chaetoceros affinis* | Heterokontophyta | Bacillariophyceae | Chaetocerotaceae | 5 | HAB / Mucilage Phytoplankton |
| *Cyclotella caspia* | Heterokontophyta | Bacillariophyceae | Stephanodiscaceae | 5 |  |
| *Glenodinium paululum* | Myzozoa | Dinophyceae | Peridiniales incertae sedis | 4 |  |
| *Chaetoceros curvisetus* | Heterokontophyta | Bacillariophyceae | Chaetocerotaceae | 4 | HAB / Mucilage Phytoplankton |
| *Rhizosolenia calcar-avis* | Heterokontophyta | Bacillariophyceae | Rhizosoleniaceae | 4 |  |
| *Chaetoceros peruvianum* | Heterokontophyta | Bacillariophyceae | Chaetocerotaceae | 4 | HAB / Mucilage Phytoplankton |
| *Prorocentrum cordatum* | Myzozoa | Dinophyceae | Prorocentraceae | 4 | HAB / Mucilage Phytoplankton |
| *Tripos fusus* | Myzozoa | Dinophyceae | Ceratiaceae | 4 |  |
| *Rhizosolenia fragilissima* | Heterokontophyta | Bacillariophyceae | Rhizosoleniaceae | 4 |  |
| *Larus ridibundus* | Chordata | Aves | Laridae | 3 |  |
| *Anas platyrhynchos* | Chordata | Aves | Anatidae | 3 |  |
| *Ditylum brightwellii* | Heterokontophyta | Bacillariophyceae | Lithodesmiaceae | 3 |  |
| *Thalassionema nitzschioides* | Heterokontophyta | Bacillariophyceae | Thalassionemataceae | 3 |  |
| *Proboscia alata* | Heterokontophyta | Bacillariophyceae | Rhizosoleniaceae | 3 |  |
| *Chaetoceros simplex* | Heterokontophyta | Bacillariophyceae | Chaetocerotaceae | 3 | HAB / Mucilage Phytoplankton |
| *Dictyocha fibula* | Ochrophyta | Dictyochophyceae | Dictyochaceae | 3 |  |
| *Tripos muelleri* | Myzozoa | Dinophyceae | Ceratiaceae | 3 |  |
| *Asteromphalus robustus* | Heterokontophyta | Bacillariophyceae | Asterolampraceae | 3 |  |
| *Diplopsalis lenticula* | Myzozoa | Dinophyceae | Protoperidiniaceae | 2 |  |
| *Xanthoria parietina* | Ascomycota | Lecanoromycetes | Teloschistaceae | 2 |  |
| *Oxytoxum variabile* | Myzozoa | Dinophyceae | Oxytoxaceae | 2 |  |
| *Drieschia pelagica* | Annelida | Polychaeta | Polynoidae | 2 |  |
| *Nitzschia tenuirostris* | Heterokontophyta | Bacillariophyceae | Bacillariaceae | 2 |  |
| *Gyrodinium fusiforme* | Myzozoa | Dinophyceae | Gyrodiniaceae | 1 |  |
| *Gonyaulax spinifera* | Myzozoa | Dinophyceae | Gonyaulacaceae | 1 | HAB / Mucilage Phytoplankton |
| *Protoperidinium steinii* | Myzozoa | Dinophyceae | Protoperidiniaceae | 1 |  |
| *Prorocentrum micans* | Myzozoa | Dinophyceae | Prorocentraceae | 1 | HAB / Mucilage Phytoplankton |
| *Asterias rubens* | Echinodermata | Asteroidea | Asteriidae | 1 |  |
| *Benthosema glaciale* | Chordata | Teleostei | Myctophidae | 1 |  |
| *Caryophyllia (Caryophyllia) smithii* | Cnidaria | Hexacorallia | Caryophylliidae | 1 | Deep-water Stony Coral |
| *Chrysaora hysoscella* | Cnidaria | Scyphozoa | Pelagiidae | 1 |  |
| *Sterna hirundo* | Chordata | Aves | Laridae | 1 |  |
| *Leptocylindrus danicus* | Heterokontophyta | Bacillariophyceae | Leptocylindraceae | 1 |  |
| *Chaetoceros compressus* | Heterokontophyta | Bacillariophyceae | Chaetocerotaceae | 1 | HAB / Mucilage Phytoplankton |
| *Grammatophora marina* | Heterokontophyta | Bacillariophyceae | Striatellaceae | 1 |  |
| *Rhizosolenia flaccida* | Heterokontophyta | Bacillariophyceae | Rhizosoleniaceae | 1 |  |
| *Hemiaulus sinensis* | Heterokontophyta | Bacillariophyceae | Hemiaulaceae | 1 |  |
| *Lauderia mediterranea* | Heterokontophyta | Bacillariophyceae | Lauderiaceae | 1 |  |
| *Aythya nyroca* | Chordata | Aves | Anatidae | 1 | IUCN NT Waterbird |
| *Beta vulgaris* | Tracheophyta | Magnoliopsida | Amaranthaceae | 1 |  |
| *Thalassionema frauenfeldii* | Heterokontophyta | Bacillariophyceae | Thalassionemataceae | 1 |  |
| *Calciosolenia granii* | Haptophyta | Coccolithophyceae | Calciosoleniaceae | 1 |  |
| *Pseudobranchiomma marmarensis* | Annelida | Polychaeta | Sabellidae | 1 | **Marmara Endemic** |
| *Paraphyllina kubanci* | Cnidaria | Scyphozoa | Paraphyllinidae | 1 | **Marmara Endemic** |

---
## 5. Invasive Alien Species Detected Within `0–30 km` (iNaturalist Research-Grade API)

Source CSVs: [`inat_invasives_by_radius.csv`](04_primary_datasets_and_gis/inat_invasives_by_radius.csv) & [`manisa_eskisehir_inat_invasives.csv`](04_primary_datasets_and_gis/manisa_eskisehir_inat_invasives.csv) (excluding domestic pets/livestock *Felis catus*, *Canis familiaris*, *Equus*, *Capra*, *Gallus* from the high-priority biosecurity summary below; full unfiltered tables remain in `04_primary_datasets_and_gis/`).


### 5.1. `Sakarya_Arifiye` (Top `25` Wild IAS within `0–30 km`)

| Invasive Species | Common Name | Group | Min Ring | Obs (`15/30/50/80 km`) |
| --- | --- | --- | --- | --- |
| *Halyomorpha halys* | Brown Marmorated Stink Bug | Insecta | `≤15 km` | `10 / 47 / 59 / 64` |
| *Harmonia axyridis* | Asian Lady Beetle | Insecta | `≤15 km` | `27 / 45 / 59 / 68` |
| *Phytolacca americana* | American pokeweed | Plantae | `≤15 km` | `5 / 23 / 28 / 41` |
| *Podarcis siculus* | Italian Wall Lizard | Reptilia | `≤15 km` | `8 / 19 / 26 / 47` |
| *Nezara viridula* | Southern Green Stink Bug | Insecta | `≤15 km` | `7 / 19 / 24 / 24` |
| *Trachemys scripta* | Pond Slider | Reptilia | `≤15 km` | `7 / 15 / 16 / 20` |
| *Zelus renardii* | Leafhopper Assassin Bug | Insecta | `≤15 km` | `9 / 12 / 18 / 26` |
| *Metcalfa pruinosa* | Citrus Flatid Planthopper | Insecta | `≤15 km` | `5 / 10 / 14 / 15` |
| *Oxalis articulata* | pink-sorrel | Plantae | `≤15 km` | `4 / 7 / 11 / 19` |
| *Leptoglossus occidentalis* | Western Conifer Seed Bug | Insecta | `≤15 km` | `4 / 7 / 10 / 16` |
| *Alcea rosea* | Hollyhock | Plantae | `≤15 km` | `1 / 6 / 11 / 18` |
| *Corythucha arcuata* | oak lace bug | Insecta | `≤15 km` | `1 / 6 / 8 / 11` |
| *Oxalis corniculata* | Creeping Woodsorrel | Plantae | `≤15 km` | `2 / 6 / 7 / 8` |
| *Datura stramonium* | jimsonweed | Plantae | `≤15 km` | `3 / 5 / 6 / 9` |
| *Arion* | ater-group Arion Slugs | Mollusca | `≤15 km` | `3 / 5 / 5 / 6` |
| *Hyphantria cunea* | Fall Webworm Moth | Insecta | `≤15 km` | `1 / 4 / 8 / 10` |
| *Xanthium strumarium* | rough cocklebur | Plantae | `≤15 km` | `1 / 4 / 4 / 6` |
| *Calendula officinalis* | pot marigold | Plantae | `≤15 km` | `1 / 3 / 4 / 8` |
| *Anoplophora chinensis* | Citrus Longhorn Beetle | Insecta | `≤15 km` | `2 / 2 / 4 / 4` |
| *Hermetia illucens* | Black Soldier Fly | Insecta | `≤15 km` | `1 / 2 / 4 / 4` |
| *Corythucha ciliata* | Eastern Sycamore Lace Bug | Insecta | `≤15 km` | `2 / 2 / 2 / 3` |
| *Sceliphron curvatum* | Asian Mud-dauber Wasp | Insecta | `≤15 km` | `2 / 2 / 2 / 2` |
| *Orosanga japonica* | — | Insecta | `≤15 km` | `2 / 2 / 2 / 3` |
| *Chenopodium album* | Common Lambsquarters | Plantae | `≤15 km` | `1 / 1 / 3 / 5` |
| *Diospyros kaki* | Japanese Persimmon | Plantae | `≤15 km` | `1 / 1 / 2 / 4` |

### 5.2. `Corlu_Ergene` (Top `25` Wild IAS within `0–30 km`)

| Invasive Species | Common Name | Group | Min Ring | Obs (`15/30/50/80 km`) |
| --- | --- | --- | --- | --- |
| *Oxalis corniculata* | Creeping Woodsorrel | Plantae | `≤15 km` | `2 / 4 / 5 / 21` |
| *Podarcis siculus* | Italian Wall Lizard | Reptilia | `≤15 km` | `1 / 3 / 4 / 17` |
| *Nezara viridula* | Southern Green Stink Bug | Insecta | `≤15 km` | `1 / 2 / 3 / 15` |
| *Oenothera speciosa* | Pinkladies | Plantae | `≤15 km` | `1 / 2 / 2 / 5` |
| *Ilex aquifolium* | European holly | Plantae | `≤15 km` | `1 / 1 / 1 / 2` |
| *Ricinus communis* | castor bean | Plantae | `≤15 km` | `1 / 1 / 1 / 1` |
| *Papaver somniferum* | opium poppy | Plantae | `≤15 km` | `1 / 1 / 1 / 2` |
| *Ceratitis capitata* | Mediterranean Fruit Fly | Insecta | `≤15 km` | `1 / 1 / 1 / 2` |
| *Zelus renardii* | Leafhopper Assassin Bug | Insecta | `≤30 km` | `0 / 3 / 6 / 35` |
| *Pholcus phalangioides* | Long-bodied Cellar Spider | Arachnida | `≤30 km` | `0 / 3 / 3 / 3` |
| *Oxalis articulata* | pink-sorrel | Plantae | `≤30 km` | `0 / 2 / 6 / 12` |
| *Harmonia axyridis* | Asian Lady Beetle | Insecta | `≤30 km` | `0 / 2 / 5 / 28` |
| *Leptoglossus occidentalis* | Western Conifer Seed Bug | Insecta | `≤30 km` | `0 / 2 / 3 / 3` |
| *Lepomis gibbosus* | Pumpkinseed | Actinopterygii | `≤30 km` | `0 / 2 / 2 / 2` |
| *Albizia julibrissin* | Persian silk tree | Plantae | `≤30 km` | `0 / 1 / 2 / 3` |
| *Lantana camara* | common lantana | Plantae | `≤30 km` | `0 / 1 / 2 / 2` |
| *Xanthium strumarium* | rough cocklebur | Plantae | `≤30 km` | `0 / 1 / 2 / 4` |
| *Helianthus annuus* | Common Sunflower | Plantae | `≤30 km` | `0 / 1 / 2 / 5` |
| *Amaranthus retroflexus* | Redroot Amaranth | Plantae | `≤30 km` | `0 / 1 / 2 / 7` |
| *Trachemys scripta* | Pond Slider | Reptilia | `≤30 km` | `0 / 1 / 1 / 7` |
| *Acer negundo* | box elder | Plantae | `≤30 km` | `0 / 1 / 1 / 5` |
| *Antirrhinum majus* | Snapdragon | Plantae | `≤30 km` | `0 / 1 / 1 / 2` |
| *Commelina communis* | Asiatic dayflower | Plantae | `≤30 km` | `0 / 1 / 1 / 1` |
| *Gleditsia triacanthos* | honey locust | Plantae | `≤30 km` | `0 / 1 / 1 / 4` |
| *Cymbalaria muralis* | Ivy-leaved toadflax | Plantae | `≤30 km` | `0 / 1 / 1 / 3` |

### 5.3. `Eskisehir_OSB` (Top `25` Wild IAS within `0–30 km`)

| Invasive Species | Common Name | Group | Min Ring | Obs (`15/30/50/80 km`) |
| --- | --- | --- | --- | --- |
| *Corythucha arcuata* | oak lace bug | Insecta | `≤15 km` | `70 / 71 / 72 / 78` |
| *Harmonia axyridis* | Asian Lady Beetle | Insecta | `≤15 km` | `23 / 24 / 28 / 33` |
| *Leptoglossus occidentalis* | Western Conifer Seed Bug | Insecta | `≤15 km` | `15 / 15 / 17 / 24` |
| *Zelus renardii* | Leafhopper Assassin Bug | Insecta | `≤15 km` | `7 / 8 / 8 / 12` |
| *Aesculus hippocastanum* | horse-chestnut | Plantae | `≤15 km` | `4 / 6 / 6 / 6` |
| *Acer negundo* | box elder | Plantae | `≤15 km` | `5 / 5 / 5 / 5` |
| *Calendula officinalis* | pot marigold | Plantae | `≤15 km` | `5 / 5 / 5 / 5` |
| *Leptinotarsa decemlineata* | Colorado Potato Beetle | Insecta | `≤15 km` | `2 / 4 / 5 / 7` |
| *Trachemys scripta* | Pond Slider | Reptilia | `≤15 km` | `4 / 4 / 4 / 8` |
| *Ailanthus altissima* | tree-of-heaven | Plantae | `≤15 km` | `3 / 3 / 3 / 5` |
| *Maclura pomifera* | Osage-orange | Plantae | `≤15 km` | `3 / 3 / 3 / 4` |
| *Psittacula krameri* | Rose-ringed Parakeet | Aves | `≤15 km` | `2 / 2 / 2 / 2` |
| *Rattus norvegicus* | Brown Rat | Mammalia | `≤15 km` | `2 / 2 / 2 / 2` |
| *Bidens* | Beggarticks | Plantae | `≤15 km` | `2 / 2 / 2 / 2` |
| *Laburnum anagyroides* | Common Laburnum | Plantae | `≤15 km` | `2 / 2 / 2 / 2` |
| *Robinia pseudoacacia* | black locust | Plantae | `≤15 km` | `2 / 2 / 2 / 2` |
| *Salix babylonica* | weeping willow | Plantae | `≤15 km` | `2 / 2 / 2 / 2` |
| *Syringa vulgaris* | common lilac | Plantae | `≤15 km` | `2 / 2 / 2 / 2` |
| *Sceliphron curvatum* | Asian Mud-dauber Wasp | Insecta | `≤15 km` | `2 / 2 / 2 / 2` |
| *Cotoneaster coriaceus* | Late cotoneaster | Plantae | `≤15 km` | `2 / 2 / 2 / 2` |
| *Oncorhynchus mykiss* | Rainbow Trout | Actinopterygii | `≤15 km` | `1 / 1 / 1 / 1` |
| *Ribes aureum* | golden currant | Plantae | `≤15 km` | `1 / 1 / 1 / 2` |
| *Amorpha fruticosa* | false indigo bush | Plantae | `≤15 km` | `1 / 1 / 1 / 1` |
| *Xanthium strumarium* | rough cocklebur | Plantae | `≤15 km` | `1 / 1 / 1 / 1` |
| *Koelreuteria paniculata* | golden rain tree | Plantae | `≤15 km` | `1 / 1 / 1 / 1` |

### 5.4. `Manisa_OSB` (Top `25` Wild IAS within `0–30 km`)

| Invasive Species | Common Name | Group | Min Ring | Obs (`15/30/50/80 km`) |
| --- | --- | --- | --- | --- |
| *Vespa orientalis* | Oriental Hornet | Insecta | `≤15 km` | `5 / 86 / 104 / 170` |
| *Plexippus paykulli* | Pantropical Jumping Spider | Arachnida | `≤15 km` | `2 / 84 / 127 / 230` |
| *Periplaneta americana* | American Cockroach | Insecta | `≤15 km` | `2 / 47 / 52 / 53` |
| *Zelus renardii* | Leafhopper Assassin Bug | Insecta | `≤15 km` | `2 / 37 / 51 / 83` |
| *Nezara viridula* | Southern Green Stink Bug | Insecta | `≤15 km` | `1 / 14 / 23 / 58` |
| *Alcea rosea* | Hollyhock | Plantae | `≤15 km` | `8 / 11 / 14 / 28` |
| *Ailanthus altissima* | tree-of-heaven | Plantae | `≤15 km` | `2 / 10 / 16 / 30` |
| *Trachemys scripta* | Pond Slider | Reptilia | `≤15 km` | `3 / 6 / 7 / 15` |
| *Xanthium spinosum* | spiny cocklebur | Plantae | `≤15 km` | `3 / 6 / 7 / 17` |
| *Amaranthus albus* | prostrate pigweed | Plantae | `≤15 km` | `2 / 6 / 6 / 16` |
| *Oxalis corniculata* | Creeping Woodsorrel | Plantae | `≤15 km` | `1 / 5 / 5 / 6` |
| *Oxalis pes-caprae* | Bermuda buttercup | Plantae | `≤15 km` | `1 / 4 / 16 / 25` |
| *Ceratitis capitata* | Mediterranean Fruit Fly | Insecta | `≤15 km` | `1 / 4 / 5 / 6` |
| *Amaranthus retroflexus* | Redroot Amaranth | Plantae | `≤15 km` | `1 / 3 / 4 / 6` |
| *Gambusia holbrooki* | Eastern Mosquitofish | Actinopterygii | `≤15 km` | `2 / 3 / 3 / 4` |
| *Euphorbia prostrata* | prostrate sandmat | Plantae | `≤15 km` | `1 / 3 / 3 / 3` |
| *Robinia pseudoacacia* | black locust | Plantae | `≤15 km` | `1 / 1 / 5 / 23` |
| *Albizia julibrissin* | Persian silk tree | Plantae | `≤15 km` | `1 / 1 / 3 / 4` |
| *Mirabilis jalapa* | marvel of Peru | Plantae | `≤15 km` | `1 / 1 / 3 / 6` |
| *Morus nigra* | black mulberry | Plantae | `≤15 km` | `1 / 1 / 2 / 6` |
| *Abutilon theophrasti* | velvetleaf | Plantae | `≤15 km` | `1 / 1 / 1 / 1` |
| *Erigeron canadensis* | horseweed | Plantae | `≤15 km` | `1 / 1 / 1 / 1` |
| *Xanthium orientale* | common cocklebur | Plantae | `≤15 km` | `1 / 1 / 1 / 1` |
| *Oenothera lindheimeri* | clockweed | Plantae | `≤15 km` | `1 / 1 / 1 / 3` |
| *Acridotheres tristis* | Common Myna | Aves | `≤30 km` | `0 / 48 / 49 / 49` |

### 5.5. `Zonguldak_Muslu_PM6` (Top `18` Wild IAS within `0–30 km`)

| Invasive Species | Common Name | Group | Min Ring | Obs (`15/30/50/80 km`) |
| --- | --- | --- | --- | --- |
| *Podarcis siculus* | Italian Wall Lizard | Reptilia | `≤15 km` | `86 / 86 / 89 / 91` |
| *Nezara viridula* | Southern Green Stink Bug | Insecta | `≤15 km` | `2 / 2 / 3 / 3` |
| *Rattus norvegicus* | Brown Rat | Mammalia | `≤15 km` | `1 / 2 / 2 / 2` |
| *Acacia dealbata* | Silver wattle | Plantae | `≤15 km` | `1 / 1 / 1 / 1` |
| *Opuntia ficus-indica* | Indian fig opuntia | Plantae | `≤15 km` | `1 / 1 / 1 / 1` |
| *Canna indica* | Indian shot | Plantae | `≤15 km` | `1 / 1 / 1 / 1` |
| *Sceliphron curvatum* | Asian Mud-dauber Wasp | Insecta | `≤15 km` | `1 / 1 / 1 / 1` |
| *Datura stramonium* | jimsonweed | Plantae | `≤30 km` | `0 / 2 / 2 / 2` |
| *Halyomorpha halys* | Brown Marmorated Stink Bug | Insecta | `≤30 km` | `0 / 1 / 8 / 8` |
| *Harmonia axyridis* | Asian Lady Beetle | Insecta | `≤30 km` | `0 / 1 / 2 / 4` |
| *Alcea rosea* | Hollyhock | Plantae | `≤30 km` | `0 / 1 / 2 / 4` |
| *Rapana venosa* | Veined Rapa Whelk | Mollusca | `≤30 km` | `0 / 1 / 2 / 2` |
| *Poicephalus senegalus* | Senegal Parrot | Aves | `≤30 km` | `0 / 1 / 1 / 1` |
| *Phytolacca americana* | American pokeweed | Plantae | `≤30 km` | `0 / 1 / 1 / 1` |
| *Amaranthus retroflexus* | Redroot Amaranth | Plantae | `≤30 km` | `0 / 1 / 1 / 2` |
| *Euphorbia lathyris* | caper spurge | Plantae | `≤30 km` | `0 / 1 / 1 / 1` |
| *Orosanga japonica* | — | Insecta | `≤30 km` | `0 / 1 / 1 / 1` |
| *Xylotrechus stebbingi* | — | Insecta | `≤30 km` | `0 / 1 / 1 / 2` |

---
## 6. Reproducible Processing Code & Pipeline Documentation

Every script used to query the live APIs, compute distances, build IUCN EOO convex hulls, extract WRI Aqueduct 4.0 indicators, and generate the figures has been copied into `sources/05_analysis_code/`:

| Script File | API / Engine | What It Computes |
| --- | --- | --- |
| [`01_fetch_gbif_obis_modern.py`](05_analysis_code/01_fetch_gbif_obis_modern.py) | GBIF Occurrence API v1 + OBIS API v3 | Queries 50 km / 15 km WKT polygons for Sakarya, Çorlu/Ergene, Zonguldak PM6 & Marmara TEDDDAŞ; paginates all `CR/EN/VU/NT` records, computes Haversine distances & concentric rings (`0–5`, `5–15`, `15–30`, `30–50 km`), and downloads OBIS marine occurrences. |
| [`02_fetch_inat_endemics_and_eoo.py`](05_analysis_code/02_fetch_inat_endemics_and_eoo.py) | iNaturalist API v1 + GBIF Global/Turkey API | Queries `endemic=true` and `introduced=true` Research-Grade observations at 15/30/50/80 km; fetches global vs. Turkey GBIF occurrence coordinates for every candidate endemic; computes `turkey_share_pct`, Convex Hull **IUCN EOO** (`shapely`), `factory_inside_EOO`, and boundary distance. |
| [`03_fetch_manisa_eskisehir_and_aqueduct.py`](05_analysis_code/03_fetch_manisa_eskisehir_and_aqueduct.py) | GBIF + iNaturalist APIs | Extends the exact same IUCN, invasive-ring, and strict Turkish EOO convex-hull pipeline to Modern Ambalaj's **Manisa OSB** and **Eskişehir 75. Yıl OSB** plants. |
| [`04_fetch_aqueduct4_live.py`](05_analysis_code/04_fetch_aqueduct4_live.py) | WRI Aqueduct 4.0 PostGIS (`CARTO SQL API`) | Queries `water_risk_indicators_annual_aqueduct40` across 54 HydroBASINS Level-6 sub-basins covering all 7 permitted Modern Ambalaj provinces (`bws`, `bwd`, `rfr`, `drr`, `ucw`, `cep`, `gtd`, overall risk). |
| [`05_satellite_analysis_sakarya_corlu.py`](05_analysis_code/05_satellite_analysis_sakarya_corlu.py) | Microsoft Planetary Computer STAC (`Sentinel-2 L2A` & `Landsat 8/9 C2 L2`) | Base satellite BACI reference pipeline (extended and upgraded by your own PB04.00-corrected 10 m UTM composite script producing `satellite_baci_summary_metrics.csv`). |
| [`06_generate_minimalist_figures.py`](05_analysis_code/06_generate_minimalist_figures.py) | `matplotlib`, `numpy`, `pandas` | Renders all 6 minimalist 300 DPI journal-grade figures directly from your `.npz` composites, `satellite_baci_summary_metrics.csv`, `aqueduct4_all_sites.csv`, and GBIF/EOO outputs. |

### Core Algorithm Reference (GBIF WKT Query, Haversine Distance & IUCN EOO Hull)

Below is the core processing logic extracted from `01_fetch_gbif_obis_modern.py` and `02_fetch_inat_endemics_and_eoo.py` (full runnable scripts are in `sources/05_analysis_code/`):

```python
# 1. Counter-clockwise WKT circle polygon for GBIF / OBIS spatial API queries
def make_circle_wkt(lat, lon, radius_km=50, n_points=24):
    coords = []
    for i in range(n_points):
        angle = 2.0 * math.pi * i / n_points
        dlat = (radius_km / 111.32) * math.sin(angle)
        dlon = (radius_km / (111.32 * math.cos(math.radians(lat)))) * math.cos(angle)
        coords.append(f"{lon + dlon:.5f} {lat + dlat:.5f}")
    coords.append(coords[0])
    return f"POLYGON(({', '.join(coords)}))"

# 2. GBIF IUCN Red List paginated occurrence query (CR, EN, VU, NT)
# Endpoint: https://api.gbif.org/v1/occurrence/search
# Params: geometry=<WKT>, hasCoordinate=true, hasGeospatialIssue=false,
#         iucnRedListCategory=<CR|EN|VU|NT>, limit=300, offset=...

# 3. Strict Endemic Verification & IUCN EOO Overlap (02_fetch_inat_endemics_and_eoo.py)
# - turkey_share_pct = (gbif_count(country='TR') / gbif_count(world)) * 100
# - Filter strict Turkish endemics: turkey_share_pct >= 80.0 and nearest_record_km <= 80.0
# - Build Minimum Convex Polygon (IUCN Extent of Occurrence) in equal-area / metric projection:
#   eoo_poly = MultiPoint(coords).convex_hull
#   factory_inside_EOO = eoo_poly.contains(factory_point)
```
